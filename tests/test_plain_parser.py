"""lexora-plain-parser-v1: internal documents without "Điều", from parsing to a cited answer. Synthetic texts only."""

from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from legal_ai.extraction.norms import leaf_units, sentences
from legal_ai.ingestion.parser import parse
from legal_ai.ingestion.plain_parser import is_plain, join_wrapped, parse_plain
from legal_ai.kb.import_review import ReviewStore
from legal_ai.normalization.text import normalize
from legal_ai.rag.review_chat import ChatService

RULES = """CÔNG TY GIẢ ĐỊNH
Áp dụng cho toàn bộ nhân viên.
1. Mục đích
Quy định này thống nhất cách xin nghỉ.
2. Nghỉ phép
Trưởng phòng có trách nhiệm duyệt đơn.
2.1. Nhân viên phải nộp đơn xin nghỉ trước 03 ngày.
2.2 Nhân viên phải báo trước:
a) 03 ngày với kỳ nghỉ một ngày;
b) 07 ngày với kỳ nghỉ dài hơn.
3. Kỷ luật
Nhân viên không được hút thuốc trong kho.
"""


def parsed(text):
    normalized = normalize(text)
    return parse_plain(normalized, "doc", normalized["normalized_sha256"])


def ids(result):
    return [u["unit_id"].removeprefix("doc/") for u in result["units"]]


class PlainParserTests(unittest.TestCase):
    def assert_whole(self, text, result):
        self.assertEqual(result["unassigned_text"] + "".join(u["text"] for u in result["units"]), text)

    def test_numbered_sections_nest_and_no_text_is_lost(self):
        result = parsed(RULES)
        self.assert_whole(RULES, result)
        self.assertEqual(ids(result), ["article-doan-1", "article-muc-1", "article-muc-2", "article-muc-2/clause-doan-1", "article-muc-2/clause-muc-2.1",
                                       "article-muc-2/clause-muc-2.2", "article-muc-2/clause-muc-2.2/point-diem-a",
                                       "article-muc-2/clause-muc-2.2/point-diem-b", "article-muc-3"])
        self.assertEqual(result["audit"], [])
        found = [s[2] for u in leaf_units(result["units"]) for s in sentences(u)]
        self.assertIn("Nhân viên phải nộp đơn xin nghỉ trước 03 ngày", found, "the number is no part of the sentence")
        self.assertIn("Trưởng phòng có trách nhiệm duyệt đơn", found, "text between a heading and its items is reviewed too")

    def test_parts_restart_their_numbers(self):
        text = "PHẦN I: CHUNG\n1. A phải làm.\nPhần II\n1. B phải làm.\nMục 3 của quy định này áp dụng.\n"
        self.assertEqual(ids(parsed(text)), ["article-phan-i", "article-phan-i/clause-muc-1", "article-phan-ii", "article-phan-ii/clause-muc-1"])
        titled = "NGHỈ PHÉP\n1. A phải làm.\n2. B phải làm.\nKỶ LUẬT\n1. C phải làm.\n"
        self.assertEqual(ids(parsed(titled))[-2:], ["article-doan-2", "article-doan-2/clause-muc-1"])
        lettered = "".join(f"{c}. Phần {c}\n" for c in "ABCDEFGHI")
        self.assertEqual(ids(parsed(lettered))[-1], "article-phan-i", "I after H is a letter")

    def test_quantities_restarts_and_contents_open_no_unit(self):
        text = "1. Mục đích 2\n2. Phụ cấp 3\n1. Mục đích\nMột câu.\n2. Phụ cấp\n10 ngày là thời hạn.\n1.5 triệu là mức phụ cấp.\n1. Lặp lại số.\n5. Cuối\n"
        result = parsed(text)
        self.assert_whole(text, result)
        self.assertEqual(ids(result), ["article-doan-1", "article-muc-1", "article-muc-2", "article-muc-5"])
        self.assertEqual([a["code"] for a in result["audit"]], ["number_not_in_sequence", "sequence_gap"])

    def test_prose_is_cut_into_passages(self):
        text = "".join(f"Câu số {n} nói rằng nhân viên phải làm việc này.\n" for n in range(20))
        result = parsed(text)
        self.assert_whole(text, result)
        self.assertEqual(ids(result), ["article-doan-1", "article-doan-2", "article-doan-3"])

    def test_wrapped_lines_are_joined_but_new_items_are_not(self):
        text = "Nhân viên nghỉ phép phải báo trước cho quản lý trực tiếp ít nhất\n03 ngày làm việc và phải được\nphê duyệt.\n1. Mục mới\nốm đau"
        self.assertEqual(join_wrapped(text), ("Nhân viên nghỉ phép phải báo trước cho quản lý trực tiếp ít nhất 03 ngày làm việc và phải được phê duyệt.\n1. Mục mới\nốm đau", 2))

    def test_statutes_keep_their_parser(self):
        for text, plain in (("Điều 1. Phạm vi\n1. A phải làm.\n", False), ("Điều 1 Phạm vi thiếu dấu chấm\n1. A phải làm.\n", False), (RULES, True)):
            with self.subTest(text[:20]):
                self.assertEqual(is_plain(text, parse(normalize(text), "doc", "v")), plain)


class PlainImportTests(unittest.TestCase):
    def test_internal_rules_become_a_private_base_with_cited_answers(self):
        with tempfile.TemporaryDirectory() as folder:
            store = ReviewStore(Path(folder) / "s.sqlite")
            target = {"mode": "new", "name": "Nội quy", "data_class": "private"}
            with self.assertRaisesRegex(ValueError, "Điều 1"):
                store.prepare("Luật", "Điều 1 Phạm vi\n1. A phải làm.\n", target=target)
            draft = store.prepare("Nội quy", RULES, target=target)
            view = store.draft_view(draft["id"])
            self.assertEqual(view["parser_audit"][0]["code"], "plain_structure")
            for article in view["articles"]:
                for decision in ("approve_article", "no_norm_article"):
                    store.review(draft["id"], None, decision, {"article_id": article["id"]})
            kb = store.publish(draft["id"], "Người duyệt", "Dữ liệu giả định")["kb_id"]
            chat = ChatService(store)
            session = chat.start([kb])
            answer = chat.ask(session["id"], "nộp đơn xin nghỉ trước mấy ngày")
            self.assertEqual(answer["status"], "sources_found")
            citation = answer["citations"][0]
            self.assertTrue(citation["evidence"]["unit_id"].endswith("/article-muc-2/clause-muc-2.1"))
            source = chat.source(session["id"], 0, citation["id"])
            self.assertEqual(source["text"][source["start"]:source["end"]], citation["evidence"]["quote"])
            self.assertEqual([(p["label"], p["heading"]) for p in source["path"]], [("muc-2", "Nghỉ phép"), ("muc-2.1", None)])
            questions = chat.suggestions([kb])["suggestions"]
            self.assertIn("Tài liệu quy định thế nào về nghỉ phép?", questions)
            self.assertFalse([q for q in questions if q.startswith("Pháp luật")])


if __name__ == "__main__":
    unittest.main()
