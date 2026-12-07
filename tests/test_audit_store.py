"""Rejection audit labelled in the app: blinded items, two annotators, kappa, adjudication, score and CSV."""

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_ai.research.audit import AuditStore

ROWS = [{"item_id": f"R{n}", "context": "Điều 1", "unit_text": f"Câu {n}.", "sentence": f"Câu {n}", "norm": "Chủ thể: A", "label": ""} for n in range(4)]
KEY = {"R0": {"model": "m1", "decision": "rejected", "automatic": "context"}, "R1": {"model": "m1", "decision": "rejected", "automatic": "not_found"},
       "R2": {"model": "m1", "decision": "accepted", "automatic": None}, "R3": {"model": "m2", "decision": "rejected", "automatic": "context"}}


class AuditStoreTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.store = AuditStore(Path(temp.name) / "w.sqlite")
        self.set = self.store.create("Bảng thử", ROWS, KEY, "vu")

    def test_workspace_hides_the_key_and_labels_are_per_account(self):
        workspace = self.store.workspace(self.set["id"], "vu")
        text = repr(workspace)
        self.assertNotIn("m1", text)
        self.assertNotIn("rejected", text)
        self.store.save_label(self.set["id"], "R0", "vu", "Vũ", "dung_ngu_canh")
        self.assertEqual(self.store.workspace(self.set["id"], "vu")["rows"][0]["mine"]["label"], "dung_ngu_canh")
        self.assertIsNone(self.store.workspace(self.set["id"], "kha")["rows"][0]["mine"])
        with self.assertRaisesRegex(ValueError, "Nhãn"):
            self.store.save_label(self.set["id"], "R0", "vu", "Vũ", "đúng")
        with self.assertRaisesRegex(ValueError, "Không tìm thấy dòng"):
            self.store.save_label(self.set["id"], "R9", "vu", "Vũ", "sai")
        with self.assertRaisesRegex(ValueError, "không khớp"):
            self.store.create("Lệch", ROWS + [{"item_id": "R9"}], KEY, "vu")

    def test_compare_adjudicate_score_and_sheet(self):
        for item, (a, b) in zip(("R0", "R1", "R2", "R3"), (("dung_ngu_canh", "dung_ngu_canh"), ("sai", "sai"), ("dung", "dung"), ("sai", "dung_ngu_canh"))):
            self.store.save_label(self.set["id"], item, "vu", "Vũ", a)
            self.store.save_label(self.set["id"], item, "kha", "Kha", b)
        compared = self.store.comparison(self.set["id"], "vu", "kha")
        self.assertEqual([i["agree"] for i in compared["items"]], [True, True, True, False])
        self.assertEqual(compared["agreement"]["labels"]["n"], 4)
        self.assertNotIn("m1", repr(compared))
        self.assertEqual(self.store.accept_agreed(self.set["id"], "vu", "kha", "vu"), {"accepted": 3})
        self.store.adjudicate(self.set["id"], "R3", "dung_ngu_canh", "mượn câu dẫn", "kha")
        score = self.store.score(self.set["id"])
        self.assertEqual(score["by_model"]["m1"]["rejected"]["wrong_rate"], {"value": 0.5, "n": 2})
        self.assertEqual(score["by_model"]["m2"]["rejected"]["labels"], {"dung_ngu_canh": 1})
        self.assertEqual(self.store.score(self.set["id"], "kha")["by_model"]["m1"]["accepted"]["wrong_rate"]["value"], 0)
        sheet = self.store.sheet_csv(self.set["id"], "final")
        self.assertTrue(sheet.startswith("﻿item_id,context"))
        self.assertIn("R3,Điều 1,Câu 3.,Câu 3,Chủ thể: A,dung_ngu_canh,mượn câu dẫn", sheet)

    def test_model_proposals_are_shown_to_everyone_but_never_accepted_as_final(self):
        result = self.store.import_proposals(self.set["id"], "claude-opus-5-5", {"R0": {"label": "sai", "reason": "Sai chủ thể"}})
        self.assertEqual(result, {"imported": 1, "annotator": "model:claude-opus-5-5", "missing": 3})
        for who in ("vu", "kha"):
            rows = self.store.workspace(self.set["id"], who)["rows"]
            self.assertEqual(rows[0]["proposal"], {"label": "sai", "note": "Sai chủ thể", "by": "Model (claude-opus-5-5)"})
            self.assertIsNone(rows[0]["mine"])
            self.assertIsNone(rows[1]["proposal"])
        self.store.save_label(self.set["id"], "R0", "vu", "Vũ", "sai")
        with self.assertRaisesRegex(ValueError, "hai người"):
            self.store.accept_agreed(self.set["id"], "vu", "model:claude-opus-5-5", "vu")
        with self.assertRaisesRegex(ValueError, "không có trong bảng"):
            self.store.import_proposals(self.set["id"], "m", {"R9": {"label": "sai", "reason": "x"}})
        with self.assertRaisesRegex(ValueError, "model"):
            self.store.import_proposals(self.set["id"], "a:b", {})

    def test_propose_reads_only_the_sheet_and_resumes(self):
        import csv
        import json
        from legal_ai.evaluation import audit_propose
        from legal_ai.providers.pilot import ProviderError

        class Fake:
            model, effort = "fake-model", "low"

            def __init__(self, fail_on=None):
                self.seen, self.fail_on = [], fail_on

            def structured(self, system, prompt, schema, purpose):
                item = json.loads(prompt)
                self.seen.append(item)
                if item["unit_text"] == self.fail_on:
                    raise ProviderError("timeout")
                return {"output": {"label": "dung", "reason": "Khớp câu"}, "usage": {}, "cost_usd": 0.01, "model": "fake-model", "duration_ms": 5}

        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        sheet = Path(temp.name) / "sheet.csv"
        with sheet.open("w", encoding="utf-8-sig", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(ROWS[0]) + ["note"])
            writer.writeheader()
            writer.writerows(ROWS)
        run = Path(temp.name) / "run"
        first = Fake(fail_on="Câu 2.")
        self.assertEqual({k: v for k, v in audit_propose.propose(sheet, first, run).items() if k != "usage"},
                         {"items": 4, "already_done": 0, "proposed": 3, "failed": 1})
        self.assertEqual(set(first.seen[0]), {"context", "unit_text", "sentence", "norm"})
        second = Fake()
        self.assertEqual(audit_propose.propose(sheet, second, run)["already_done"], 3)
        self.assertEqual([i["unit_text"] for i in second.seen], ["Câu 2."])
        self.assertEqual(audit_propose.latest(run)["R2"], {"label": "dung", "reason": "Khớp câu"})
        other = Fake()
        other.model = "another"
        with self.assertRaisesRegex(ValueError, "new directory"):
            audit_propose.propose(sheet, other, run)


if __name__ == "__main__":
    unittest.main()
