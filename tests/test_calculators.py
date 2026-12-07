"""calc-rules-v1: statutory minimums and the exact statute text each step cites."""

import json
from pathlib import Path
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_ai import calculators as calc

TEXTS = ROOT / "experiments" / "review-pack-2026-11-24" / "work" / "amend-texts"
# The scope-v3 corpus is a local artifact (data/ is not in Git); its check runs where it was built.
UNITS = ROOT / "data" / "normalized" / "experiment-scope-v3-v48feefc6d53b" / "units.jsonl"


def article_block(document: str, number: str) -> str:
    text = (TEXTS / f"{document}.txt").read_text(encoding="utf-8")
    start = re.search(rf"^Điều {number}\. ", text, re.M)
    end = re.search(r"^Điều \d+\. ", text[start.end():], re.M)
    return text[start.start(): start.end() + end.start() if end else len(text)]


class CitationTests(unittest.TestCase):
    def test_every_quote_is_verbatim_in_its_article(self):
        for cid, (unit_id, quote) in calc.CITES.items():
            document = unit_id.split("/", 1)[0]
            article = re.search(r"/article-(\d+)", unit_id).group(1)
            with self.subTest(cid):
                self.assertIn(document, calc.DOCUMENTS)
                self.assertIn(quote, article_block(document, article))

    @unittest.skipUnless(UNITS.exists(), "scope-v3 corpus not built locally")
    def test_every_quote_is_verbatim_in_its_corpus_unit(self):
        wanted = {unit_id for unit_id, _ in calc.CITES.values()}
        texts = {}
        with UNITS.open(encoding="utf-8") as lines:
            for line in lines:
                unit = json.loads(line)
                if unit["unit_id"] in wanted:
                    texts[unit["unit_id"]] = unit["text"]
        for cid, (unit_id, quote) in calc.CITES.items():
            with self.subTest(cid):
                self.assertIn(quote, texts[unit_id])

    def test_results_carry_only_the_cites_they_use(self):
        result = calc.probation(10_000_000)
        self.assertEqual(set(result["cites"]), {"probation"})
        self.assertEqual(result["cites"]["probation"]["document"], "Bộ luật Lao động 2019")


class SeveranceTests(unittest.TestCase):
    def test_half_month_per_year_after_unemployment_insurance(self):
        result = calc.severance("severance", 62, 50, 0, 10_000_000)
        self.assertEqual(result["amount"], 5_000_000)
        self.assertTrue(result["eligible"])

    def test_odd_months_round_to_half_or_whole_year(self):
        self.assertEqual(calc.severance("severance", 100, 0, 0, 10_000_000)["amount"], 42_500_000)  # 8y4m -> 8.5
        self.assertEqual(calc.severance("severance", 103, 0, 0, 10_000_000)["amount"], 45_000_000)  # 8y7m -> 9
        self.assertEqual(calc.severance("severance", 102, 0, 0, 10_000_000)["amount"], 42_500_000)  # 6 odd months -> 1/2

    def test_under_twelve_months_gets_nothing(self):
        result = calc.severance("severance", 11, 0, 0, 10_000_000)
        self.assertEqual((result["amount"], result["eligible"]), (0, False))

    def test_job_loss_is_one_month_per_year_at_least_two(self):
        self.assertEqual(calc.severance("job_loss", 18, 0, 0, 10_000_000)["amount"], 20_000_000)
        self.assertEqual(calc.severance("job_loss", 40, 0, 0, 10_000_000)["amount"], 35_000_000)
        self.assertEqual(calc.severance("job_loss", 60, 60, 0, 10_000_000)["amount"], 20_000_000)

    def test_money_rounds_up_to_the_dong(self):
        self.assertEqual(calc.severance("severance", 18, 0, 0, 10_000_001)["amount"], 7_500_001)

    def test_deductions_longer_than_service_are_refused(self):
        with self.assertRaises(ValueError):
            calc.severance("severance", 24, 20, 10, 1)
        with self.assertRaises(ValueError):
            calc.severance("bonus", 24, 0, 0, 1)


class OvertimeTests(unittest.TestCase):
    def test_rates_by_day_type_and_night(self):
        cases = [  # (day type, day hours, night hours, pay at 50,000 đ/hour)
            ("weekday", 2, 0, 150_000),
            ("weekday", 0, 2, 200_000),  # 150% + 30% + 20% x 100%
            ("weekday", 2, 2, 150_000 + 210_000),  # daytime overtime first: 20% x 150%
            ("weekly_off", 0, 1, 135_000),  # 200% + 30% + 20% x 200%
            ("holiday", 0, 1, 195_000),  # 300% + 30% + 20% x 300%
            ("weekday", 1.5, 0, 112_500),
        ]
        for day_type, day, night, pay in cases:
            with self.subTest(day_type=day_type, day=day, night=night):
                self.assertEqual(calc.overtime(50_000, day_type, day, night)["amount"], pay)

    def test_impossible_hours_are_refused(self):
        with self.assertRaises(ValueError):
            calc.overtime(50_000, "weekday", 20, 5)
        with self.assertRaises(ValueError):
            calc.overtime(50_000, "sunday", 1, 0)


class LeaveTests(unittest.TestCase):
    def test_base_days_plus_one_per_five_years(self):
        self.assertEqual(calc.annual_leave("normal", 11, 12)["amount"], 14)
        self.assertEqual(calc.annual_leave("very_heavy", 4, 12)["amount"], 16)

    def test_part_year_is_prorated_by_month(self):
        self.assertEqual(calc.annual_leave("heavy", 0, 6)["amount"], 7)
        self.assertEqual(calc.annual_leave("normal", 5, 7)["amount"], 7.58)

    def test_months_outside_one_to_twelve_are_refused(self):
        with self.assertRaises(ValueError):
            calc.annual_leave("normal", 0, 13)


class ProbationTests(unittest.TestCase):
    def test_eighty_five_percent_rounded_up(self):
        self.assertEqual(calc.probation(10_000_001)["amount"], 8_500_001)

    def test_offer_below_minimum_shows_the_shortfall(self):
        result = calc.probation(10_000_000, 8_000_000)
        self.assertEqual((result["meets"], result["shortfall"]), (False, 500_000))
        self.assertTrue(calc.probation(10_000_000, 8_500_000)["meets"])


if __name__ == "__main__":
    unittest.main()
