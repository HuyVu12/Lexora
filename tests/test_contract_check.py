"""contract-check-v1: Điều 21.1 checklist and probation warnings on a synthetic contract (not a real one)."""

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

from test_calculators import article_block
from legal_ai import contract_check

CONTRACT = """HỢP ĐỒNG LAO ĐỘNG (MẪU TỔNG HỢP, KHÔNG PHẢI HỢP ĐỒNG THẬT)
Bên A (người sử dụng lao động): Công ty TNHH Ví Dụ, trụ sở: 1 Đường Giả Định, Hà Nội
Đại diện: Ông Nguyễn Văn A, chức vụ: Giám đốc
Bên B (người lao động): Trần Thị B, sinh ngày 01/01/1995, giới tính: Nữ
Nơi cư trú: 2 Phố Mẫu, Hà Nội; số CCCD: 000000000000
Công việc: kế toán viên; địa điểm làm việc: trụ sở Bên A
Loại hợp đồng: xác định thời hạn 24 tháng
Mức lương: 12.000.000 đồng/tháng; hình thức trả lương: chuyển khoản; trả vào ngày 05 hằng tháng
Phụ cấp ăn trưa 730.000 đồng/tháng
Thời giờ làm việc 8 giờ/ngày; nghỉ hằng tuần vào Chủ nhật
Bảo hiểm xã hội, bảo hiểm y tế, bảo hiểm thất nghiệp theo quy định
Thời gian thử việc 3 tháng, lương thử việc bằng 70% mức lương
"""


class ContractCheckTests(unittest.TestCase):
    def setUp(self):
        self.result = contract_check.check(CONTRACT)
        self.items = {item["key"]: item for item in self.result["items"]}

    def test_main_contents_found_partial_or_missing(self):
        found = {k for k, v in self.items.items() if v["found"]}
        self.assertEqual(found, {"a", "b", "c", "d", "đ", "g", "i"})
        self.assertEqual({k for k, v in self.items.items() if not v["found"] and not v["partial"]}, {"e", "h", "k"})
        self.assertEqual((self.result["found"], self.result["total"]), (7, 10))

    def test_evidence_quotes_exact_contract_lines(self):
        for item in self.result["items"]:
            for quote in item["evidence"]:
                self.assertEqual(self.result["text"][quote["start"]:quote["end"]], quote["text"])
        self.assertIn("CCCD", " ".join(q["text"] for q in self.items["b"]["evidence"]))

    def test_a_single_salary_line_is_partial(self):
        result = contract_check.check("Mức lương: 10.000.000 đồng\nCông việc: lái xe\n")
        items = {item["key"]: item for item in result["items"]}
        self.assertTrue(items["đ"]["partial"])
        self.assertFalse(items["c"]["found"])

    def test_probation_pay_and_length_warnings(self):
        self.assertEqual([(w["key"], w["value"]) for w in self.result["warnings"]], [("probation_pay", 70.0), ("probation_long", 90)])
        too_long = contract_check.check("Thời gian thử việc: 200 ngày\n")["warnings"]
        self.assertEqual([w["key"] for w in too_long], ["probation_too_long"])
        self.assertEqual(contract_check.check("Thử việc 30 ngày, hưởng 85% lương\n")["warnings"], [])

    def test_dates_and_tax_rates_are_not_probation_terms(self):
        def found(text):
            return [(w["key"], w["value"]) for w in contract_check.check(text)["warnings"]]
        for text in ("Thử việc từ ngày 15 tháng 3 năm 2026 đến ngày 14 tháng 5 năm 2026", "Thử việc từ 05 tháng 12 năm 2026",
                     "Lương thử việc bằng 85% lương chính thức, khấu trừ thuế TNCN 10%",
                     "Lương thử việc 100%, trừ bảo hiểm xã hội 8%, y tế 1,5%, thất nghiệp 1%", "Lương thử việc 90%, trừ 10% thuế"):
            with self.subTest(text):
                self.assertEqual(found(text), [])
        self.assertEqual(found("Thử việc 3 tháng 15 ngày từ ngày 15 tháng 3 năm 2026"), [("probation_long", 90)])
        self.assertEqual(found("Thử việc chưa đóng bảo hiểm và hưởng 70% lương, thuế TNCN 10%"), [("probation_pay", 70.0)])

    def test_cue_words_match_whole_words(self):
        self.assertFalse(contract_check._has("ben a", "ben an toan"))
        self.assertTrue(contract_check._has("bhxh", "dong bhxh day du"))

    def test_cited_statute_text_is_verbatim(self):
        cites = [i["cite"] for i in self.result["items"]] + [{"unit_id": u, "quote": q} for u, q in contract_check.PROBATION_LIMITS.values()]
        for cite in cites:
            article = cite["unit_id"].split("/article-")[1].split("/")[0]
            with self.subTest(cite["unit_id"]):
                self.assertIn(cite["quote"], article_block("45-2019-qh14", article))

    def test_empty_or_huge_text_is_refused(self):
        with self.assertRaises(ValueError):
            contract_check.check("  \n")
        with self.assertRaises(ValueError):
            contract_check.check("a" * (contract_check.MAX_CHARS + 1))


if __name__ == "__main__":
    unittest.main()
