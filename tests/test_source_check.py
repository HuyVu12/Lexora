"""Re-checking a base document against a fresh vbpl.vn snapshot (source-check-v1), offline."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from legal_ai.kb.import_review import ReviewStore
from legal_ai.kb.source_check import vbpl_reference
from legal_ai.rag.review_chat import ChatService

URL = "https://vbpl.vn/van-ban/chi-tiet/139264"
SOURCE = ("Điều 1. Ví dụ tổng hợp, không phải luật thật\n"
          "1. Người lao động phải thông báo kết quả thử việc cho người sử dụng lao động.\n"
          "2. Người lao động có quyền nghỉ việc.\n")
# The full document on vbpl.vn: the imported article sits between others.
FULL = "Điều 0. Phạm vi\nVăn bản giả định.\n" + SOURCE + "Điều 2. Hiệu lực\nVăn bản có hiệu lực từ ngày ký.\n"
IN_FORCE = {"effect_status": {"code": "CHL", "name": "Còn hiệu lực"}, "effective_to": None}


def manifest(metadata=IN_FORCE):
    return {"metadata": metadata, "site_url": URL, "source_sha256": "a" * 64}


class SourceCheckTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = ReviewStore(Path(self.temp.name) / "kb.sqlite")
        draft = self.store.prepare("SYNTHETIC - NOT REAL LAW", SOURCE, False, URL,
                                   target={"mode": "new", "name": "Kho vbpl", "data_class": "public"})
        decisions = {n["id"]: "approve" for n in draft["graph"]["nodes"] if n["kind"] == "NormClaim"}
        self.store.publish(draft["id"], "Reviewer", "Synthetic offline test", decisions=decisions)
        self.kb = self.store.knowledge_bases()[0]["id"]
        self.document = self.store.knowledge_base(self.kb)["documents"][0]["document_id"]

    def tearDown(self):
        self.temp.cleanup()

    def check(self, text=FULL, metadata=IN_FORCE, today="2026-12-07"):
        return self.store.check_source(self.kb, self.document, text, manifest(metadata), "phapche", today)

    def test_unchanged_text_in_force_raises_nothing(self):
        result = self.check()
        self.assertEqual((result["ended"], result["partly_ended"], result["changed_units"], result["claims"]), (False, False, [], []))
        self.assertEqual((result["effect_status"], result["actor"], result["units_checked"]), ("Còn hiệu lực", "phapche", 3))

    def test_a_changed_clause_flags_only_the_claims_drawn_from_it(self):
        result = self.check(FULL.replace("thông báo kết quả thử việc", "thông báo bằng văn bản kết quả thử việc"))
        self.assertTrue(result["changed_units"])
        self.assertTrue(all(u.endswith(("article-1", "article-1/clause-1")) for u in result["changed_units"]), result["changed_units"])
        self.assertTrue(result["claims"])
        self.assertEqual({c["unit_id"].rsplit("/", 1)[-1] for c in result["claims"]}, {"clause-1"})

    def test_end_of_effect_comes_from_the_status_or_the_end_date(self):
        self.assertTrue(self.check(metadata={"effect_status": {"code": "HHL", "name": "Hết hiệu lực toàn bộ"}, "effective_to": None})["ended"])
        self.assertTrue(self.check(metadata=IN_FORCE | {"effective_to": "2026-12-05"})["ended"])
        self.assertFalse(self.check(metadata=IN_FORCE | {"effective_to": "2026-12-31"})["ended"])
        partly = self.check(metadata={"effect_status": {"code": "HHL1P", "name": "Hết hiệu lực một phần"}, "effective_to": None})
        self.assertEqual((partly["ended"], partly["partly_ended"]), (False, True))

    def publish_another_document(self):
        draft = self.store.prepare("SYNTHETIC - NOT REAL LAW 2", SOURCE.replace("Điều 1.", "Điều 5."), True,
                                   target={"mode": "merge", "kb_id": self.kb})
        decisions = {n["id"]: "approve" for n in draft["graph"]["nodes"] if n["kind"] == "NormClaim" and n["id"].startswith("claim:")}
        self.store.publish(draft["id"], "Reviewer", "Second document", decisions=decisions)

    def test_the_latest_check_stays_on_the_base_after_a_publish_that_kept_the_text(self):
        self.check()
        latest = self.check(FULL.replace("thông báo kết quả thử việc", "thông báo bằng văn bản kết quả thử việc"))
        self.assertEqual(self.store.knowledge_base(self.kb)["source_checks"], {self.document: latest})
        self.publish_another_document()
        kept = self.store.knowledge_base(self.kb)["source_checks"][self.document]
        self.assertTrue(kept["stale"])
        self.assertEqual(({c["unit_id"] for c in kept["claims"]}, kept["changed_units"]),
                         ({c["unit_id"] for c in latest["claims"]}, latest["changed_units"]))
        self.assertEqual(self.store.changed_unit_versions(self.kb), set(latest["changed_unit_versions"]))

    def test_chat_marks_quotes_whose_text_the_latest_check_did_not_find(self):
        chat = ChatService(self.store)
        session = chat.start([self.kb])["id"]
        question = "Người lao động phải thông báo kết quả thử việc không?"
        self.assertFalse(any(c["needs_recheck"] for c in chat.ask(session, question)["citations"]))
        self.check(FULL.replace("thông báo kết quả thử việc", "thông báo bằng văn bản kết quả thử việc"))
        flagged = {c["evidence"]["quote"]: c["needs_recheck"] for c in chat.ask(session, question)["citations"]}
        self.assertTrue(any(flagged.values()), flagged)
        self.assertTrue(all(v == ("thử việc" in q) for q, v in flagged.items()), flagged)

    def test_a_check_saved_before_unit_versions_were_kept_ends_at_the_next_publish(self):
        self.check()
        with self.store.connect() as db:
            body = db.execute("SELECT body FROM source_checks").fetchone()[0]
            db.execute("UPDATE source_checks SET body=?", (body.replace('"changed_unit_versions"', '"old_field"'),))
        self.assertTrue(self.store.knowledge_base(self.kb)["source_checks"])
        self.publish_another_document()
        self.assertEqual(self.store.knowledge_base(self.kb)["source_checks"], {})

    def test_only_documents_of_the_base_from_vbpl_can_be_checked(self):
        self.assertEqual(vbpl_reference(URL), "139264")
        for url in ("upload://upload-abc", "https://example.com/van-ban/chi-tiet/139264"):
            with self.assertRaises(ValueError):
                vbpl_reference(url)
        with self.assertRaises(ValueError):
            self.store.check_source(self.kb, "upload-missing", FULL, manifest(), "phapche", "2026-12-07")


if __name__ == "__main__":
    unittest.main()
