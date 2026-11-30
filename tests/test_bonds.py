"""Checks for settlement-date bond and bill pricing."""
import unittest
from datetime import date

from bond_demo import bond_metrics
from fixedincome.bonds import (add_years, bill_price, coupon_dates, coupons_paid,
                               modified_duration, price, shift_months, yield_from_price)


class ScheduleTests(unittest.TestCase):
    def test_regular_schedule(self):
        prev, nxt, left = coupon_dates(date(2026, 11, 27), date(2028, 10, 16))
        self.assertEqual((prev, nxt, left), (date(2026, 10, 16), date(2027, 4, 16), 4))

    def test_month_end_schedule(self):
        prev, nxt, left = coupon_dates(date(2028, 1, 15), date(2028, 8, 31))
        self.assertEqual((prev, nxt, left), (date(2027, 8, 31), date(2028, 2, 29), 2))

    def test_coupon_on_settlement_belongs_to_seller(self):
        prev, nxt, left = coupon_dates(date(2027, 4, 16), date(2028, 10, 16))
        self.assertEqual((prev, nxt, left), (date(2027, 4, 16), date(2027, 10, 16), 3))
        self.assertEqual(price(date(2027, 4, 16), date(2028, 10, 16), .0474, .05).accrued, 0)

    def test_shift_months_clamps_short_months(self):
        self.assertEqual(shift_months(date(2026, 8, 30), 6), date(2027, 2, 28))
        self.assertEqual(add_years(date(2024, 2, 29), 1), date(2025, 2, 28))

    def test_settlement_must_precede_maturity(self):
        with self.assertRaises(ValueError):
            coupon_dates(date(2028, 10, 16), date(2028, 10, 16))

    def test_coupons_paid(self):
        maturity = date(2028, 10, 16)
        self.assertEqual(coupons_paid(date(2026, 10, 16), date(2026, 11, 27), maturity, .0474), 0)
        self.assertAlmostEqual(coupons_paid(date(2026, 10, 16), date(2027, 4, 16), maturity, .0474), 2.37)
        self.assertAlmostEqual(coupons_paid(date(2026, 10, 16), date(2027, 10, 16), maturity, .0474), 4.74)


class PriceTests(unittest.TestCase):
    def test_par_note_on_issue_date(self):
        p = price(date(2026, 10, 16), date(2028, 10, 16), .0474, .0474)
        self.assertAlmostEqual(p.clean, 100)
        self.assertAlmostEqual(p.accrued, 0)

    def test_published_reference_price(self):
        """Half-way through a coupon period, 20 coupons left, 5.75% coupon, 6.50% yield.

        This is the cash-flow timing of the example in Microsoft's documentation
        of the PRICE function, whose published answer is 94.63436.
        """
        p = price(date(2007, 8, 15), date(2017, 5, 15), .0575, .065)
        self.assertEqual((p.periods_to_next, p.coupons_left), (0.5, 20))
        self.assertAlmostEqual(p.clean, 94.63436, places=5)

    def test_agrees_with_coupon_date_example(self):
        """On a coupon date the result must equal the repository's first pricer."""
        new = price(date(2026, 10, 16), date(2031, 10, 16), .05, .0625)
        old = bond_metrics(100, .05, .0625, 5)
        self.assertAlmostEqual(new.dirty, old.price, places=9)
        self.assertAlmostEqual(
            modified_duration(date(2026, 10, 16), date(2031, 10, 16), .05, .0625),
            old.modified_duration, places=6)

    def test_accrued_interest_actual_actual(self):
        p = price(date(2026, 11, 27), date(2028, 10, 16), .0474, .0474)
        self.assertAlmostEqual(p.accrued, 2.37 * 42 / 182)
        self.assertAlmostEqual(p.periods_to_next, 140 / 182)

    def test_dirty_price_grows_at_own_yield(self):
        p = price(date(2026, 11, 27), date(2028, 10, 16), .0474, .0474)
        self.assertAlmostEqual(p.dirty, 100 * 1.0237 ** (42 / 182))
        self.assertLess(p.clean, 100)  # the familiar dip between coupon dates

    def test_final_period_uses_simple_interest(self):
        p = price(date(2028, 7, 16), date(2028, 10, 16), .0474, .06)
        w = 92 / 183
        self.assertEqual(p.coupons_left, 1)
        self.assertAlmostEqual(p.dirty, 102.37 / (1 + w * .06 / 2))

    def test_final_period_joins_up_at_coupon_date(self):
        p = price(date(2028, 4, 16), date(2028, 10, 16), .0474, .06)
        self.assertAlmostEqual(p.dirty, 102.37 / 1.03)

    def test_price_falls_as_yield_rises(self):
        low = price(date(2026, 11, 27), date(2036, 10, 16), .0509, .04).clean
        high = price(date(2026, 11, 27), date(2036, 10, 16), .0509, .06).clean
        self.assertGreater(low, high)

    def test_yield_round_trip(self):
        settle, maturity = date(2026, 11, 27), date(2036, 10, 16)
        clean = price(settle, maturity, .0509, .04935).clean
        self.assertAlmostEqual(yield_from_price(settle, maturity, .0509, clean), .04935, places=9)

    def test_duration_rises_with_maturity(self):
        short = modified_duration(date(2026, 10, 16), date(2028, 10, 16), .0474, .0474)
        long = modified_duration(date(2026, 10, 16), date(2036, 10, 16), .0509, .0509)
        self.assertTrue(1.8 < short < 1.95 and 7.5 < long < 8.0)

    def test_bad_inputs(self):
        settle, maturity = date(2026, 11, 27), date(2028, 10, 16)
        for coupon, ytm, frequency in ((-.01, .05, 2), (.05, -2.5, 2), (.05, .05, 3),
                                       (float("nan"), .05, 2)):
            with self.subTest(coupon=coupon, ytm=ytm, frequency=frequency), \
                    self.assertRaises(ValueError):
                price(settle, maturity, coupon, ytm, frequency)
        with self.assertRaises(ValueError):
            yield_from_price(settle, maturity, .05, 0)


class BillTests(unittest.TestCase):
    def test_simple_interest_price(self):
        self.assertAlmostEqual(bill_price(.0426, 91), 100 / (1 + .0426 * 91 / 365))

    def test_zero_yield_is_par(self):
        self.assertEqual(bill_price(0, 30), 100)

    def test_term_limits(self):
        for days in (0, 183):
            with self.subTest(days=days), self.assertRaises(ValueError):
                bill_price(.04, days)


if __name__ == "__main__":
    unittest.main()
