"""statute-lookup-v1: one Article at a date, with unit statuses and the changes that apply. Synthetic texts only."""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_retrieval_run import SYNTHETIC, bundle
from test_validity import AMENDING
from legal_ai.common.io import write_jsonl
from legal_ai.kb.amendments import detect
from legal_ai.kb.lookup import StatuteLookup

UNIT = "1-2020-nd-cp/chapter-i/"


def synthetic_lookup(root):
    """A bundle of one synthetic decree in force 2020-07-01 to 2030-01-01, amended on 2021-07-01, under `root`."""
    documents, units, _ = bundle(None, {"1-2020-nd-cp": SYNTHETIC})
    documents[0] |= {"effective_from": "2020-07-01", "effective_to": "2030-01-01", "title": "Nghị định giả định"}
    edges = detect({"document_id": "2-2021-nd-cp"}, AMENDING, units, "2021-07-01")
    root = Path(root)
    write_jsonl(root / "documents.jsonl", documents)
    write_jsonl(root / "units.jsonl", units)
    (root / "edges").mkdir()
    write_jsonl(root / "edges" / "edges.jsonl", edges)
    return StatuteLookup(root, root / "edges")


class LookupTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.lookup = synthetic_lookup(temp.name)

    def statuses(self, label, as_of):
        return {u["unit_id"]: u["status"] for u in self.lookup.article("1-2020-nd-cp", label, as_of)["units"]}

    def test_a_clause_is_in_force_before_the_amendment_and_amended_after(self):
        self.assertEqual(self.statuses("1", "2021-06-30")[UNIT + "article-1/clause-2"], "in_force")
        after = self.lookup.article("1-2020-nd-cp", "1", "2021-07-01")
        clause = next(u for u in after["units"] if u["unit_id"] == UNIT + "article-1/clause-2")
        self.assertEqual(clause["status"], "amended")
        self.assertEqual([(c["kind"], c["effective_from"], c["amending_document_id"]) for c in clause["changes"]], [("modify", "2021-07-01", "2-2021-nd-cp")])
        self.assertIn("2021-07-01", after["dates"])
        self.assertEqual(after["units"][0]["unit_id"], UNIT + "article-1", "the Article comes first, then its units in order")

    def test_phrase_replacements_and_repeals_are_shown(self):
        clause = next(u for u in self.lookup.article("1-2020-nd-cp", "2", "2022-01-01")["units"] if u["unit_id"] == UNIT + "article-2/clause-1")
        self.assertEqual(clause["changes"][0]["phrases"], [{"old": "khoản 4 Điều 7", "new": "khoản 5 Điều 7"}])
        self.assertEqual(self.statuses("3", "2022-01-01")[UNIT + "article-3"], "repealed")

    def test_document_dates_bound_every_unit(self):
        self.assertEqual(set(self.statuses("1", "2019-01-01").values()), {"not_yet_effective"})
        self.assertEqual(set(self.statuses("1", "2030-01-01").values()), {"expired"})

    def test_catalog_lists_articles_and_unknown_ones_are_refused(self):
        entry = self.lookup.catalog()[0]
        self.assertEqual((entry["title"], entry["articles"][:3]), ("Nghị định giả định", ["1", "2", "3"]))
        with self.assertRaises(KeyError):
            self.lookup.article("1-2020-nd-cp", "99", "2022-01-01")
        with self.assertRaises(KeyError):
            self.lookup.article("9-9999-nd-cp", "1", "2022-01-01")


if __name__ == "__main__":
    unittest.main()
