"""Checks for the carry / roll-down / curve-change split and the bill comparator."""
import unittest
from datetime import date, timedelta

from fixedincome.attribution import par_note_attribution, rolling_bill_return
from fixedincome.bonds import bill_price
from fixedincome.curve import ParCurve

START = date(2026, 1, 15)
LATER = date(2026, 3, 16)   # 60 days on, before the first coupon
AFTER_COUPON = date(2026, 8, 17)

TENORS = (1 / 12, 0.25, 1.0, 2.0, 7.0, 10.0)


def curve(day, yields):
    return ParCurve(day, tuple(zip(TENORS, yields)))


FLAT = (.05,) * 6
STEEP = (.040, .041, .044, .048, .052, .054)


class NoteAttributionTests(unittest.TestCase):
    def test_same_day_is_zero(self):
        a = par_note_attribution({START: curve(START, STEEP)}, START, START, 2)
        self.assertEqual((a.carry, a.roll_down, a.curve_change, a.total), (0, 0, 0, 0))

    def test_flat_unchanged_curve_earns_only_carry(self):
        curves = {START: curve(START, FLAT), LATER: curve(LATER, FLAT)}
        a = par_note_attribution(curves, START, LATER, 2)
        self.assertAlmostEqual(a.roll_down, 0)
        self.assertAlmostEqual(a.curve_change, 0)
        self.assertAlmostEqual(a.carry, 100 * (1.025 ** (60 / 181) - 1))
        self.assertAlmostEqual(a.total, a.carry)

    def test_upward_slope_gives_roll_down(self):
        curves = {START: curve(START, STEEP), LATER: curve(LATER, STEEP)}
        a = par_note_attribution(curves, START, LATER, 2)
        self.assertGreater(a.roll_down, 0)
        self.assertAlmostEqual(a.curve_change, 0)
        self.assertLess(a.rolled_yield, a.coupon)

    def test_parallel_fall_in_yields_is_curve_change(self):
        lower = tuple(y - .0025 for y in STEEP)
        curves = {START: curve(START, STEEP), LATER: curve(LATER, lower)}
        a = par_note_attribution(curves, START, LATER, 10)
        self.assertAlmostEqual(a.end_yield, a.rolled_yield - .0025)
        approx = a.entry_duration * 0.25   # duration x 25 bp, in percent
        self.assertAlmostEqual(a.curve_change, approx, delta=0.08)

    def test_components_add_up(self):
        higher = tuple(y + .004 for y in STEEP)
        curves = {START: curve(START, STEEP), LATER: curve(LATER, higher)}
        a = par_note_attribution(curves, START, LATER, 2)
        self.assertAlmostEqual(a.carry + a.roll_down + a.curve_change, a.total)
        self.assertAlmostEqual(a.total, a.clean_end + a.accrued_end - 100)

    def test_coupon_paid_during_the_period_is_kept(self):
        curves = {START: curve(START, FLAT), AFTER_COUPON: curve(AFTER_COUPON, FLAT)}
        a = par_note_attribution(curves, START, AFTER_COUPON, 2)
        self.assertAlmostEqual(a.coupons_received, 2.5)
        self.assertAlmostEqual(a.total, a.clean_end + a.accrued_end + 2.5 - 100)
        self.assertTrue(2.8 < a.total < 3.0)   # about 5% a year for 214 days

    def test_missing_curve(self):
        with self.assertRaises(KeyError):
            par_note_attribution({START: curve(START, FLAT)}, START, LATER, 2)


class BillTests(unittest.TestCase):
    def test_before_maturity(self):
        curves = {START: curve(START, FLAT), LATER: curve(LATER, FLAT)}
        expected = 100 * (bill_price(.05, 31) / bill_price(.05, 91) - 1)
        self.assertAlmostEqual(rolling_bill_return(curves, START, LATER), expected)

    def test_rolls_at_maturity(self):
        first_roll = START + timedelta(days=91)
        end = START + timedelta(days=120)
        curves = {d: curve(d, FLAT) for d in (START, first_roll, end)}
        grown = 100 / bill_price(.05, 91) * bill_price(.05, 62) / bill_price(.05, 91)
        self.assertAlmostEqual(rolling_bill_return(curves, START, end), 100 * (grown - 1))

    def test_short_end_held_flat_near_maturity(self):
        end = START + timedelta(days=80)
        curves = {START: curve(START, STEEP), end: curve(end, STEEP)}
        expected = 100 * (bill_price(.040, 11) / bill_price(.041, 91) - 1)
        self.assertAlmostEqual(rolling_bill_return(curves, START, end), expected)

    def test_same_day_is_zero(self):
        self.assertEqual(rolling_bill_return({START: curve(START, FLAT)}, START, START), 0)


if __name__ == "__main__":
    unittest.main()
