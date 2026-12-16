import unittest
from datetime import date
from pathlib import Path
from tempfile import TemporaryDirectory

from cornwall_collection import Collection, write_ics_file
from scripts.validate_calendar import validate


class ValidateCalendarTests(unittest.TestCase):
    def test_fresh_feed(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.ics"
            write_ics_file([Collection(date(2027, 1, 4), "Recycling")], filename=str(path))
            self.assertEqual(validate(path, date(2026, 12, 31)), 1)
            with self.assertRaisesRegex(ValueError, "Past collection"):
                validate(path, date(2027, 1, 5))

    def test_missing_empty_malformed_and_duplicate_feed(self):
        with TemporaryDirectory() as directory:
            path = Path(directory) / "candidate.ics"
            with self.assertRaises(FileNotFoundError):
                validate(path)
            write_ics_file([], filename=str(path))
            with self.assertRaisesRegex(ValueError, "no complete"):
                validate(path)
            path.write_text("not a calendar")
            with self.assertRaisesRegex(ValueError, "envelope"):
                validate(path)
            event = Collection(date(2027, 1, 4), "Recycling")
            write_ics_file([event, event], filename=str(path))
            with self.assertRaisesRegex(ValueError, "Duplicate"):
                validate(path, date(2026, 12, 31))
