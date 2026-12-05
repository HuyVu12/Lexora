"""Reranking of the head of a ranked list (`rerank-v1`), a shared setting applied identically to DK1-DK4.

A scorer gives one float per (query, text); higher is more relevant. Two local models (declared 24/11/2026):

- `bge-reranker-v2-m3` (BAAI): a cross-encoder through sentence-transformers `CrossEncoder`, raw logits, `max_length`
  512 as in the model card's own example (longer texts are truncated at the end).
- `qwen3-reranker-0.6b` (Qwen): a causal LM used exactly as its model card's Transformers snippet: the system prefix and
  the `<think>` suffix around `<Instruct>: ...\\n<Query>: ...\\n<Document>: ...`, left padding, `max_length` 8192, the
  score is the probability of "yes" against "no" from the last position's logits. The instruction comes from the config.

`device` is "cpu" or "cuda"; with `fp16` (cuda only) the weights run in half precision, which can change scores in the
last digits, so the precision is part of the cache key. Scores are cached in SQLite (model, revision, instruction,
max length, precision, query SHA-256, text SHA-256) and written per chunk, so an interrupted run restarts where it
stopped. Long jobs print `PROGRESS k/n rerank` to stderr.
"""

from contextlib import closing
from pathlib import Path
import sqlite3
import sys

from legal_ai.common.io import canonical, digest

RERANK_VERSION = "rerank-v1"
MODELS = ("bge-reranker-v2-m3", "qwen3-reranker-0.6b")
DEVICES = ("cpu", "cuda")
RESOLVE_AT_RUN_TIME = "RESOLVE_AT_RUN_TIME"  # Placeholder of a config whose revision the remote kit fills in after download
CHUNK = 64 # pairs scored and stored per step
BGE_MAX_LENGTH = 512
QWEN_MAX_LENGTH = 8192
QWEN_PREFIX = ("<|im_start|>system\nJudge whether the Document meets the requirements based on the Query and the "
               "Instruct provided. Note that the answer can only be \"yes\" or \"no\".<|im_end|>\n<|im_start|>user\n")
QWEN_SUFFIX = "<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"


def qwen_pair(instruction, query, document):
    """The user part of one Qwen3-Reranker input, as the model card's `format_instruction`."""
    return f"<Instruct>: {instruction}\n<Query>: {query}\n<Document>: {document}"


def check_spec(spec):
    """The validated rerank block of the shared settings (a copy with defaults filled)."""
    if not isinstance(spec, dict):
        raise ValueError("shared.rerank must be an object")
    missing = [k for k in ("model", "path", "revision", "top_n", "device") if k not in spec]
    if missing:
        raise ValueError(f"shared.rerank lacks {missing}")
    if spec["model"] not in MODELS:
        raise ValueError(f"rerank model must be one of {MODELS}")
    if spec["device"] not in DEVICES:
        raise ValueError(f"rerank device must be one of {DEVICES}")
    if not isinstance(spec["top_n"], int) or spec["top_n"] < 1:
        raise ValueError("rerank top_n must be a positive integer")
    if not spec["revision"] or spec["revision"] == RESOLVE_AT_RUN_TIME:
        raise ValueError("rerank revision is not pinned: write the model's commit SHA into the config")
    if spec["model"] == "qwen3-reranker-0.6b" and not spec.get("instruction"):
        raise ValueError("the qwen3 reranker needs shared.rerank.instruction")
    if spec.get("fp16") and spec["device"] != "cuda":
        raise ValueError("rerank fp16 needs device cuda")
    return {"batch_size": 16, "fp16": False, **spec}


class CrossEncoderScorer:
    def __init__(self, spec):
        import torch
        from sentence_transformers import CrossEncoder
        self.spec, self.max_length = spec, spec.get("max_length", BGE_MAX_LENGTH)
        kwargs = {"model_kwargs": {"torch_dtype": torch.float16}} if spec["fp16"] else {}
        self.model = CrossEncoder(str(spec["path"]), max_length=self.max_length, device=spec["device"], **kwargs)
        self.identity = {"instruction": None, "max_length": self.max_length}

    def score(self, query, texts):
        import torch
        out = self.model.predict([(query, t) for t in texts], batch_size=self.spec["batch_size"], activation_fn=torch.nn.Identity(),
                                 show_progress_bar=False, convert_to_numpy=True)
        return [float(x) for x in out]


class Qwen3Scorer:
    def __init__(self, spec):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.spec, self.max_length, self.instruction = spec, spec.get("max_length", QWEN_MAX_LENGTH), spec["instruction"]
        self.tokenizer = AutoTokenizer.from_pretrained(str(spec["path"]), padding_side="left")
        kwargs = {"torch_dtype": torch.float16} if spec["fp16"] else {}
        self.model = AutoModelForCausalLM.from_pretrained(str(spec["path"]), **kwargs).to(spec["device"]).eval()
        self.false_id = self.tokenizer.convert_tokens_to_ids("no")
        self.true_id = self.tokenizer.convert_tokens_to_ids("yes")
        self.prefix_tokens = self.tokenizer.encode(QWEN_PREFIX, add_special_tokens=False)
        self.suffix_tokens = self.tokenizer.encode(QWEN_SUFFIX, add_special_tokens=False)
        self.identity = {"instruction": self.instruction, "max_length": self.max_length}

    def score(self, query, texts):
        import torch
        out = []
        for start in range(0, len(texts), self.spec["batch_size"]):
            pairs = [qwen_pair(self.instruction, query, t) for t in texts[start:start + self.spec["batch_size"]]]
            enc = self.tokenizer(pairs, padding=False, truncation="longest_first", return_attention_mask=False,
                                 max_length=self.max_length - len(self.prefix_tokens) - len(self.suffix_tokens))
            enc["input_ids"] = [self.prefix_tokens + ids + self.suffix_tokens for ids in enc["input_ids"]]
            enc = self.tokenizer.pad(enc, padding=True, return_tensors="pt", max_length=self.max_length)
            enc = {k: v.to(self.model.device) for k, v in enc.items()}
            with torch.no_grad():
                logits = self.model(**enc).logits[:, -1, :]
            pair = torch.stack([logits[:, self.false_id], logits[:, self.true_id]], dim=1).float()
            out += torch.nn.functional.log_softmax(pair, dim=1)[:, 1].exp().tolist()
        return out


class LazyScorer:
    """The scorer of a rerank block, loaded on the first pair missing from the cache: a run whose pairs are all cached
    (scored earlier on the declared device and precision) needs neither the GPU nor torch."""

    def __init__(self, spec, load=None):
        if load is None and not (Path(spec["path"]) / "config.json").exists():
            raise ValueError(f"rerank model not found in {spec['path']}; download {spec['model']}@{spec['revision']} first")
        bge = spec["model"] == "bge-reranker-v2-m3"
        self.spec, self.load, self.model = spec, load or load_scorer, None
        self.identity = {"instruction": None if bge else spec["instruction"],
                         "max_length": spec.get("max_length", BGE_MAX_LENGTH if bge else QWEN_MAX_LENGTH)}

    def score(self, query, texts):
        if self.model is None:
            self.model = self.load(self.spec)
        return self.model.score(query, texts)


def load_scorer(spec):
    """The scorer of a checked rerank block (loads the local model; needs the embeddings extra)."""
    folder = Path(spec["path"])
    if not (folder / "config.json").exists():
        raise ValueError(f"rerank model not found in {folder}; download {spec['model']}@{spec['revision']} first")
    return (CrossEncoderScorer if spec["model"] == "bge-reranker-v2-m3" else Qwen3Scorer)(spec)


class Reranker:
    """Cached scoring of (query, texts) with any scorer; `rank` reorders the head of a ranking."""

    def __init__(self, spec, scorer, log=None):
        self.spec, self.scorer = spec, scorer
        identity = getattr(scorer, "identity", {"instruction": spec.get("instruction"), "max_length": spec.get("max_length")})
        self.model_key = digest(canonical([spec["model"], spec["revision"], identity["instruction"], identity["max_length"],
                                           "fp16" if spec.get("fp16") else "fp32"]))
        self.cache = Path(spec["cache"]) if spec.get("cache") else None
        self.log = log or (lambda line: print(line, file=sys.stderr, flush=True))
        self.scored = self.hits = 0
        self.total = self.done = 0
        if self.cache:
            self.cache.parent.mkdir(parents=True, exist_ok=True)
            with closing(sqlite3.connect(self.cache)) as db, db:
                db.execute("CREATE TABLE IF NOT EXISTS scores (model_key TEXT NOT NULL, query_sha TEXT NOT NULL, text_sha TEXT NOT NULL, "
                           "score REAL NOT NULL, PRIMARY KEY (model_key, query_sha, text_sha))")

    def describe(self):
        return {"version": RERANK_VERSION, "model": self.spec["model"], "revision": self.spec["revision"],
                "instruction": self.spec.get("instruction"), "device": self.spec["device"], "fp16": bool(self.spec.get("fp16")),
                "top_n": self.spec["top_n"], "batch_size": self.spec["batch_size"], "model_key": self.model_key}

    def expect(self, total):
        """Announce how many pairs the job will look at, for the PROGRESS lines."""
        self.total, self.done = total, 0

    def scores(self, query, texts):
        """One score per text; texts already scored for this query (and model setting) come from the cache."""
        q = digest(query)
        keys = [digest(t) for t in texts]
        found = {}
        if self.cache:
            with closing(sqlite3.connect(self.cache)) as db:
                for n in range(0, len(keys), 500):
                    part = keys[n:n + 500]
                    found.update(db.execute("SELECT text_sha, score FROM scores WHERE model_key=? AND query_sha=? AND text_sha IN "
                                            f"({','.join('?' * len(part))})", [self.model_key, q, *part]))
        self.hits += sum(1 for k in keys if k in found)
        todo = list(dict.fromkeys(k for k in keys if k not in found))
        text_of = dict(zip(keys, texts))
        for n in range(0, len(todo), CHUNK):
            part = todo[n:n + CHUNK]
            fresh = self.scorer.score(query, [text_of[k] for k in part])
            if len(fresh) != len(part):
                raise ValueError("the scorer returned a different number of scores")
            found.update(zip(part, fresh))
            self.scored += len(part)
            if self.cache:
                with closing(sqlite3.connect(self.cache)) as db, db:
                    db.executemany("INSERT OR REPLACE INTO scores VALUES (?, ?, ?, ?)", [(self.model_key, q, k, s) for k, s in zip(part, fresh)])
        self.done += len(texts)
        if self.total:
            self.log(f"PROGRESS {self.done}/{self.total} rerank")
        return [found[k] for k in keys]

    def rank(self, query, ranked, texts, top_n=None):
        """`ranked` ([(index, score)]) with its first `top_n` entries reordered by rerank score (descending, ties keep
        the earlier rank); the rest keeps its order. `texts[i]` is the text scored for the i-th entry of `ranked`."""
        n = min(top_n or self.spec["top_n"], len(ranked))
        if n < 2:
            return list(ranked), {}
        got = self.scores(query, [texts[i] for i in range(n)])
        order = sorted(range(n), key=lambda i: (-got[i], i))
        return [ranked[i] for i in order] + list(ranked[n:]), {ranked[i][0]: got[i] for i in range(n)}
