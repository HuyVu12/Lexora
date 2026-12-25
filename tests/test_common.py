"""Vietnam dates on any server, and JSONL files that read back what was written."""

from datetime import datetime, timezone
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from legal_ai.common import clock
from legal_ai.common.io import read_jsonl, write_jsonl


class ClockTests(unittest.TestCase):
    def test_the_date_is_the_one_in_vietnam(self):
        with mock.patch.object(clock, "datetime", wraps=datetime) as fake:
            fake.now.return_value = datetime(2026, 12, 31, 18, 30, tzinfo=timezone.utc)
            self.assertEqual(clock.vietnam_today().isoformat(), "2027-01-01")
            fake.now.return_value = datetime(2026, 12, 31, 16, 59, tzinfo=timezone.utc)
            self.assertEqual(clock.vietnam_today().isoformat(), "2026-12-31")

    def test_a_stored_utc_time_is_shown_in_vietnam_time(self):
        self.assertEqual(f"{clock.vietnam_now('2026-12-07T20:05:09.123456+00:00'):%H:%M %d/%m/%Y}", "03:05 08/12/2026")


class JsonlTests(unittest.TestCase):
    def test_unicode_line_separators_inside_a_value(self):
        rows = [{"text": "một\u2028hai\u2029ba\x85bốn"}, {"text": "dòng\nhai"}]
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.jsonl"
            write_jsonl(path, rows)
            self.assertEqual(read_jsonl(path), rows)

    def test_windows_line_ends_and_the_line_number_of_an_error(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "rows.jsonl"
            path.write_bytes(b'{"a":1}\r\n\r\n{"a":2}\r\n')
            self.assertEqual(read_jsonl(path), [{"a": 1}, {"a": 2}])
            path.write_bytes(b'{"a":1}\n{bad\n')
            with self.assertRaisesRegex(ValueError, ":2: invalid JSON"):
                read_jsonl(path)


if __name__ == "__main__":
    unittest.main()
