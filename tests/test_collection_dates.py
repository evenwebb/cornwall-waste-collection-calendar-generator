import unittest
from datetime import date
from unittest.mock import patch

import cornwall_collection as scraper


class FrozenDate(date):
    @classmethod
    def today(cls):
        return cls(2026, 12, 16)


@patch.object(scraper, "date", FrozenDate)
class CollectionDateTests(unittest.TestCase):
    def setUp(self):
        self.source = object.__new__(scraper.Source)

    def test_december_and_january(self):
        self.assertEqual(self.source._parse_collection_date("28 Dec"), date(2026, 12, 28))
        self.assertEqual(self.source._parse_collection_date("4th Jan"), date(2027, 1, 4))

    def test_preserve_explicit_years(self):
        for year in (2025, 2026, 2027, 2028):
            self.assertEqual(self.source._parse_collection_date(f"4 Jan {year}"), date(year, 1, 4))

    def test_invalid_dates(self):
        for raw in ("31 Feb", "29 Feb 2027", "Not scheduled"):
            with self.assertRaises(ValueError):
                self.source._parse_collection_date(raw)
