"""Checks for curve interpolation and for the stored Treasury data."""
import unittest
from datetime import date
from pathlib import Path

from fixedincome.curve import ParCurve, load_par_curves, years_between

DATA = Path(__file__).resolve().parents[1] / "data" / "treasury_par_yields.csv"


class InterpolationTests(unittest.TestCase):
    curve = ParCurve(date(2026, 1, 2), ((1.0, .04), (2.0, .05), (10.0, .06)))

    def test_published_points(self):
        self.assertEqual(self.curve.yield_at(2.0), .05)
        self.assertEqual(self.curve.tenor("2Y"), .05)

    def test_straight_line_between_points(self):
        self.assertAlmostEqual(self.curve.yield_at(1.25), .0425)
        self.assertAlmostEqual(self.curve.yield_at(6.0), .055)

    def test_no_extrapolation(self):
        for years in (0.5, 10.5):
            with self.subTest(years=years), self.assertRaises(ValueError):
                self.curve.yield_at(years)

    def test_flat_short_end_only_when_asked(self):
        self.assertEqual(self.curve.yield_at(0.1, flat_short_end=True), .04)
        with self.assertRaises(ValueError):
            self.curve.yield_at(0, flat_short_end=True)

    def test_missing_tenor(self):
        with self.assertRaises(KeyError):
            self.curve.tenor("5Y")

    def test_years_between(self):
        self.assertAlmostEqual(years_between(date(2026, 1, 1), date(2027, 1, 1)), 365 / 365.25)


class StoredDataTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.curves = load_par_curves(DATA)

    def test_dates_are_trading_days_in_order(self):
        days = list(self.curves)
        self.assertEqual(days, sorted(set(days)))
        self.assertTrue(all(d.weekday() < 5 for d in days))

    def test_bond_market_holidays_are_absent(self):
        for holiday in (date(2026, 10, 12), date(2026, 11, 11), date(2026, 11, 26)):
            self.assertNotIn(holiday, self.curves)

    def test_october_averages_match_the_federal_reserve(self):
        """The Fed publishes monthly averages of the same daily series (H.15).

        October 2026: 4.74 for the 2-year (FRED series GS2) and 5.13 for the
        10-year (GS10). A slip in any daily figure would move these.
        """
        october = [c for d, c in self.curves.items() if (d.year, d.month) == (2026, 10)]
        self.assertEqual(len(october), 21)
        for tenor, published in (("2Y", 4.74), ("10Y", 5.13)):
            average = sum(c.tenor(tenor) for c in october) / len(october) * 100
            self.assertEqual(round(average, 2), published, tenor)

    def test_spot_checks_against_other_publications(self):
        checks = {
            (date(2026, 9, 28), "2Y"): 4.92, (date(2026, 10, 21), "2Y"): 4.81,
            (date(2026, 11, 5), "2Y"): 4.46, (date(2026, 11, 10), "2Y"): 4.73,
            (date(2026, 10, 13), "10Y"): 5.21, (date(2026, 10, 30), "10Y"): 4.94,
            (date(2026, 11, 6), "10Y"): 4.86,
        }
        for (day, tenor), published in checks.items():
            self.assertAlmostEqual(self.curves[day].tenor(tenor) * 100, published, places=6)

    def test_yields_are_plausible(self):
        for curve in self.curves.values():
            for _, value in curve.points:
                self.assertTrue(0.03 < value < 0.07)


if __name__ == "__main__":
    unittest.main()
