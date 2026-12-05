"""rerank-v1: the shared reranking of the head of a ranked list, with a fake scorer (no model is loaded)."""

from contextlib import closing
import json
from pathlib import Path
import sqlite3
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_retrieval_run import SYNTHETIC, bundle
from legal_ai.evaluation.preflight import check
from legal_ai.evaluation.retrieval_run import run
from legal_ai.retrieval.rerank import LazyScorer, Reranker, check_spec, qwen_pair, QWEN_PREFIX, QWEN_SUFFIX

BLOCK = {"model": "bge-reranker-v2-m3", "path": "models/x", "revision": "rev1", "top_n": 3, "device": "cpu"}


class FakeScorer:
    """Scores a text by its length, so the order is easy to predict; counts every scored pair."""

    def __init__(self):
        self.calls = 0

    def score(self, query, texts):
        self.calls += len(texts)
        return [float(len(t)) for t in texts]


def spec(**extra):
    return check_spec({**BLOCK, **extra})


def quiet(block, scorer=None):
    return Reranker(check_spec(block), scorer or FakeScorer(), log=lambda line: None)


class RerankerTests(unittest.TestCase):
    def test_only_the_head_is_reordered_and_the_rest_keeps_its_order(self):
        ranked = [(10, 0.9), (11, 0.8), (12, 0.7), (13, 0.6), (14, 0.5)]
        out, scores = quiet(BLOCK).rank("q", ranked, ["aa", "aaaa", "a"])
        self.assertEqual([i for i, _ in out], [11, 10, 12, 13, 14])
        self.assertEqual(scores, {10: 2.0, 11: 4.0, 12: 1.0})
        self.assertEqual(out[3:], ranked[3:])

    def test_ties_keep_the_earlier_rank_and_short_lists_pass_through(self):
        reranker = quiet(BLOCK)
        out, _ = reranker.rank("q", [(1, 3.0), (2, 2.0), (3, 1.0)], ["xx", "yy", "zz"])
        self.assertEqual([i for i, _ in out], [1, 2, 3])
        self.assertEqual(reranker.rank("q", [(1, 1.0)], ["x"]), ([(1, 1.0)], {}))
        self.assertEqual(reranker.rank("q", [], [])[0], [])

    def test_cache_hit_avoids_rescoring_and_the_key_follows_the_setting(self):
        with tempfile.TemporaryDirectory() as temp:
            cache = (Path(temp) / "scores.sqlite").as_posix()
            scorer = FakeScorer()
            self.assertEqual(quiet({**BLOCK, "cache": cache}, scorer).scores("q", ["a", "bb", "a"]), [1.0, 2.0, 1.0])
            self.assertEqual(scorer.calls, 2, "a repeated text in one call is scored once")
            again = quiet({**BLOCK, "cache": cache}, scorer)
            self.assertEqual(again.scores("q", ["bb", "a"]), [2.0, 1.0])
            self.assertEqual((scorer.calls, again.hits), (2, 2))
            again.scores("another query", ["a"])
            self.assertEqual(scorer.calls, 3)
            quiet({**BLOCK, "cache": cache, "revision": "rev2"}, scorer).scores("q", ["a"])
            self.assertEqual(scorer.calls, 4, "another revision never reuses scores")
            with closing(sqlite3.connect(cache)) as db:
                self.assertEqual(db.execute("SELECT COUNT(*) FROM scores").fetchone()[0], 4)

    def test_lazy_scorer_loads_the_model_only_on_a_cache_miss(self):
        with tempfile.TemporaryDirectory() as temp:
            block = {**BLOCK, "cache": (Path(temp) / "scores.sqlite").as_posix()}
            quiet(block, LazyScorer(check_spec(block), load=lambda s: FakeScorer())).scores("q", ["a", "bb"])
            loads = []
            lazy = LazyScorer(check_spec(block), load=lambda s: loads.append(s) or FakeScorer())
            self.assertEqual(lazy.identity, {"instruction": None, "max_length": 512}, "same identity as CrossEncoderScorer")
            reranker = quiet(block, lazy)
            self.assertEqual(reranker.scores("q", ["bb", "a"]), [2.0, 1.0])
            self.assertEqual(loads, [], "a fully cached call never loads the model")
            reranker.scores("q", ["ccc"])
            self.assertEqual(len(loads), 1)
            reranker.scores("q", ["dddd"])
            self.assertEqual(len(loads), 1, "the model is loaded once")

    def test_progress_goes_to_the_log(self):
        lines = []
        reranker = Reranker(spec(), FakeScorer(), log=lines.append)
        reranker.expect(6)
        reranker.scores("q", ["a", "b", "c"])
        self.assertEqual(lines, ["PROGRESS 3/6 rerank"])

    def test_spec_is_checked(self):
        for bad in ({"model": "other"}, {"device": "tpu"}, {"top_n": 0}, {"revision": ""}, {"revision": "RESOLVE_AT_RUN_TIME"},{"fp16": True}):
            with self.assertRaises(ValueError, msg=bad):
                spec(**bad)
        with self.assertRaisesRegex(ValueError, "instruction"):
            spec(model="qwen3-reranker-0.6b")
        self.assertEqual(spec(device="cuda", fp16=True)["batch_size"], 16)


class Qwen3TemplateTests(unittest.TestCase):
    def test_prompt_follows_the_model_card(self):
        self.assertEqual(qwen_pair("I", "Q", "D"), "<Instruct>: I\n<Query>: Q\n<Document>: D")
        self.assertEqual(QWEN_PREFIX, "<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the "
                                      "Instruct provided. Note that the answer can only be \"yes\" or \"no\".<|im_end|>\n<|im_start|>user\n")
        self.assertEqual(QWEN_SUFFIX, "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n")

    def test_prompt_strings_are_in_the_local_model_card_when_present(self):
        for base in ROOT.parents:  # The card lives in the main checkout's models/ folder (not in Git).
            card = base / "models" / "qwen3-reranker-0.6b" / "README.md"
            if card.exists():
                text = card.read_text(encoding="utf-8")
                self.assertIn(QWEN_PREFIX.replace("\n", "\\n").replace('"', '\\"'), text)
                self.assertIn(QWEN_SUFFIX.replace("\n", "\\n"), text)
                self.assertIn('"<Instruct>: {instruction}\\n<Query>: {query}\\n<Document>: {doc}"', text)
                return


class RunIntegrationTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        bundle(self.root / "bundle", {"syn-a": SYNTHETIC})
        self.questions = self.root / "q.json"
        self.questions.write_text(json.dumps({"questions": [
            {"question_id": "Q1", "question": "Tiền lương trong thời gian thử nghiệm ít nhất bằng bao nhiêu?", "split": "dev",
             "relevant_unit_ids": ["syn-a/chapter-i/article-2/clause-1"]}]}, ensure_ascii=False), encoding="utf-8")
        self.condition = self.root / "dk2.json"
        self.condition.write_text(json.dumps({"condition": "DK2", "representation": "structural_units", "max_tokens": 384}), encoding="utf-8")

    def shared(self, name, block=None):
        body = {"top_k": 3, "retrieval": {"method": "bm25", "tokenizer": "lexora-syllable-v1", "k1": 1.2, "b": 0.75, "recall_k": [1, 3]}}
        if block:
            body["rerank"] = block
        path = self.root / f"{name}.json"
        path.write_text(json.dumps(body), encoding="utf-8")
        return path

    def prediction(self, name):
        return [json.loads(line) for line in (self.root / name / "predictions.jsonl").read_text(encoding="utf-8").splitlines()][0]

    def test_default_run_has_no_rerank_trace_and_a_block_reorders_the_head(self):
        plain = run(self.root / "bundle", self.questions, self.condition, self.shared("plain"), self.root / "plain")
        manifest = json.loads((self.root / "plain" / "manifest.json").read_text(encoding="utf-8"))
        self.assertNotIn("rerank", manifest)
        base = self.prediction("plain")
        self.assertNotIn("rerank_score", base["ranked"][0])

        run(self.root / "bundle", self.questions, self.condition, self.shared("rr", BLOCK), self.root / "rr", reranker=quiet(BLOCK))
        manifest = json.loads((self.root / "rr" / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual((manifest["rerank"]["version"], manifest["rerank"]["revision"], manifest["rerank"]["top_n"]), ("rerank-v1", "rev1", 3))
        self.assertEqual(manifest["shared"]["rerank"], BLOCK)
        moved = self.prediction("rr")
        ids = lambda row: [r["record_id"] for r in row["ranked"]]
        self.assertEqual(sorted(ids(moved)), sorted(ids(base)))
        self.assertEqual(ids(moved)[3:], ids(base)[3:])
        head = [r["rerank_score"] for r in moved["ranked"][:3]]
        self.assertEqual(head, sorted(head, reverse=True))
        self.assertEqual(plain["scored_questions"], 1)

    def test_a_block_without_a_reranker_is_refused(self):
        with self.assertRaisesRegex(ValueError, "reranker"):
            run(self.root / "bundle", self.questions, self.condition, self.shared("rr", BLOCK), self.root / "out")

    def test_preflight_fails_when_conditions_differ_in_the_rerank_block(self):
        runs = []
        for name, block in (("a", BLOCK), ("b", {**BLOCK, "revision": "rev2"})):
            run(self.root / "bundle", self.questions, self.condition, self.shared(name, block), self.root / name, reranker=quiet(block))
            runs.append(self.root / name)
        status = lambda dirs: {c["check"]: c["status"] for c in check(dirs)["checks"]}["same retrieval settings"]
        self.assertEqual(status(runs), "fail")
        run(self.root / "bundle", self.questions, self.condition, self.shared("none"), self.root / "none")
        self.assertEqual(status([runs[0], self.root / "none"]), "fail")
        self.assertEqual(status([runs[0]]), "pass")


if __name__ == "__main__":
    unittest.main()
