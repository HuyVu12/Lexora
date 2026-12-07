"""rules-check-v2: house rules against the statutes with a stand-in model. Synthetic texts only; no model call."""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_lookup import UNIT, synthetic_lookup
from legal_ai import rules_check
from legal_ai.providers.claude_code import ProviderError

RULES = """NỘI QUY LAO ĐỘNG CÔNG TY GIẢ ĐỊNH
Điều 1. Nghỉ ngơi
Người làm việc đủ 12 tháng được nghỉ hằng năm 10 ngày.
Điều 2. Tiền lương
1. Tiền lương trong thời gian thử nghiệm bằng 70% mức lương chính thức.
2. Công ty trả lương bằng chuyển khoản vào ngày cố định mỗi tháng.
"""
LEAVE, PROBATION = UNIT + "article-3", UNIT + "article-2/clause-1"


class StandIn:
    """Answers each batch from `script(clause_index, allowed_ids)`, or fails every call when `fail` is set."""

    model, effort = "stand-in", "medium"

    def __init__(self, script=None, fail=None):
        self.script, self.fail, self.calls = script, fail, []

    def structured(self, system, prompt, schema, purpose="structured"):
        self.calls.append({"system": system, "prompt": prompt, "schema": schema, "purpose": purpose})
        if self.fail:
            raise ProviderError(self.fail)
        item = schema["properties"]["findings"]["items"]["properties"]
        allowed = item["unit_ids"]["items"]["enum"]
        findings = [f for f in (self.script(index, allowed) for index in item["clause"]["enum"]) if f]
        return {"output": {"findings": findings}, "usage": {}, "cost_usd": 0.01, "model": "stand-in-served", "duration_ms": 5}


class RulesCheckTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.lookup = synthetic_lookup(temp.name)

    def test_split_keeps_headings_as_context_and_skips_the_title(self):
        clauses = rules_check.split(RULES)
        self.assertEqual([(c["index"], c["heading"]) for c in clauses], [(1, "Điều 1. Nghỉ ngơi"), (2, "Điều 2. Tiền lương"), (3, "Điều 2. Tiền lương")])
        self.assertTrue(clauses[1]["text"].startswith("1. Tiền lương trong thời gian thử nghiệm"))
        with self.assertRaises(ValueError):
            rules_check.split("NỘI QUY\nngắn")
        with self.assertRaises(ValueError):
            rules_check.split("\n".join(f"{i}. Người lao động thực hiện quy định số {i} của công ty." for i in range(1, 42)))

    def test_candidates_are_units_in_force_on_the_date(self):
        clause = rules_check.split(RULES)[0]
        self.assertIn(LEAVE, [c["unit_id"] for c in rules_check.candidates(self.lookup, clause, "2021-01-01")])
        # Điều 3 was repealed on 2021-07-01, so a check after that never offers it.
        self.assertNotIn(LEAVE, [c["unit_id"] for c in rules_check.candidates(self.lookup, clause, "2022-01-01")])

    def test_a_chosen_point_brings_every_point_of_its_clause_with_the_lead_written_once(self):
        clause = {"index": 1, "heading": "", "text": "Công ty trả lương theo tuần khi làm việc theo giờ."}
        found = [c["unit_id"] for c in rules_check.candidates(self.lookup, clause, "2021-01-01")]
        points = [UNIT + "article-2/clause-2/point-a", UNIT + "article-2/clause-2/point-b"]
        self.assertEqual([u for u in found if u in points], points, "both Points, in document order")
        listed = rules_check._listed(rules_check.candidates(self.lookup, clause, "2021-01-01"))
        self.assertEqual(listed.count("trừ trường hợp hai bên có thỏa thuận khác"), 1, listed)

    def test_verdicts_cite_exact_bundle_text_and_unsupported_ones_become_unclear(self):
        def script(index, allowed):
            if index == 1:
                return {"clause": 1, "verdict": "conflict", "unit_ids": [LEAVE], "explanation": "Luật cho 12 ngày."}
            if index == 2:  # cites a unit that was never a candidate
                return {"clause": 2, "verdict": "conflict", "unit_ids": [UNIT + "article-9"], "explanation": "Sai căn cứ."}
            return None  # clause 3 gets no answer

        provider = StandIn(script)
        result = rules_check.check(provider, self.lookup, RULES, "2021-01-01")
        first, second, third = result["clauses"]
        self.assertEqual((first["verdict"], [c["unit_id"] for c in first["citations"]]), ("conflict", [LEAVE]))
        self.assertIn(self.lookup.by_id[LEAVE]["text"].strip(), first["citations"][0]["text"])
        self.assertEqual((second["verdict"], second["flags"], second["citations"]), ("unclear", ["citation_outside_clause", "no_citation"], []))
        self.assertEqual((third["verdict"], third["flags"]), ("unclear", ["no_answer"]))
        self.assertEqual((result["calls"], len(provider.calls), result["served_by"], result["cost_usd"]), (1, 1, ["stand-in-served"], 0.01))
        self.assertEqual(result["prompt_file"], "rules-check-v1.md")

    def test_the_schema_offers_only_candidate_ids(self):
        provider = StandIn(lambda index, allowed: {"clause": index, "verdict": "unclear", "unit_ids": [], "explanation": ""})
        rules_check.check(provider, self.lookup, RULES, "2021-01-01")
        offered = set(provider.calls[0]["schema"]["properties"]["findings"]["items"]["properties"]["unit_ids"]["items"]["enum"])
        expected = {c["unit_id"] for clause in rules_check.split(RULES) for c in rules_check.candidates(self.lookup, clause, "2021-01-01")}
        self.assertEqual(offered, expected)
        self.assertIn(PROBATION, provider.calls[0]["prompt"])

    def test_a_failed_call_marks_its_clauses_and_is_not_retried(self):
        provider = StandIn(fail="budget_exhausted")
        result = rules_check.check(provider, self.lookup, RULES, "2021-01-01")
        self.assertEqual(result["counts"]["error"], 3)
        self.assertEqual(result["errors"], [{"code": "budget_exhausted", "clauses": [1, 2, 3]}])
        self.assertEqual(len(provider.calls), 1)

    def test_plan_counts_calls_and_prices_only_known_models(self):
        rules = "\n".join(f"{i}. Người lao động thực hiện quy định số {i} về nghỉ hằng năm." for i in range(1, 12))
        plan = rules_check.plan(self.lookup, rules, "2021-01-01", "claude-opus-5-5")
        self.assertEqual((plan["clauses"], plan["calls"]), (11, 3))
        self.assertGreater(plan["cost_usd"], 0)
        self.assertIsNone(rules_check.plan(self.lookup, rules, "2021-01-01", "stand-in")["cost_usd"])


if __name__ == "__main__":
    unittest.main()
