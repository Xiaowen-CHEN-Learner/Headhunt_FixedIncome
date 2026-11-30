"""Split the return on a Treasury position into carry, roll-down and curve change.

The position is a hypothetical note bought at par on the start date, with a
coupon equal to that day's par yield. It is valued off the published par
curve: the yield used for the aged note is the par yield interpolated at its
remaining maturity. That is an approximation (a par yield is the yield of a
par bond of exactly that maturity), small when the coupon is close to the
par yield, as it is over a few months.

All components are in percent of the amount invested and add up exactly:

    carry         the note is repriced on the end date at its purchase yield
    roll-down     ... then at the start-date curve's yield for its shorter maturity
    curve change  ... then at the end-date curve's yield for that maturity

Coupons paid during the holding period are added as cash, without interest.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import date, timedelta

from .bonds import add_years, bill_price, coupons_paid, modified_duration, price
from .curve import ParCurve, years_between


@dataclass(frozen=True)
class NoteAttribution:
    start: date
    end: date
    days: int
    maturity: date
    coupon: float           # = par yield on the start date
    rolled_yield: float     # start-date curve at the remaining maturity
    end_yield: float        # end-date curve at the remaining maturity
    remaining_years: float
    entry_duration: float   # modified duration on the start date
    carry: float
    roll_down: float
    curve_change: float
    total: float
    clean_end: float
    accrued_end: float
    coupons_received: float


def par_note_attribution(curves: dict, start: date, end: date, tenor_years: int,
                         frequency: int = 2) -> NoteAttribution:
    """Attribution for a note bought at par on ``start`` and valued on ``end``."""
    if end < start:
        raise ValueError("end is before start")
    for day in (start, end):
        if day not in curves:
            raise KeyError(f"no curve for {day}")
    start_curve: ParCurve = curves[start]
    end_curve: ParCurve = curves[end]
    coupon = start_curve.yield_at(float(tenor_years))
    maturity = add_years(start, tenor_years)
    duration = modified_duration(start, maturity, coupon, coupon, frequency)
    if end == start:
        return NoteAttribution(start, end, 0, maturity, coupon, coupon, coupon,
                               float(tenor_years), duration, 0.0, 0.0, 0.0, 0.0,
                               100.0, 0.0, 0.0)
    remaining = years_between(end, maturity)
    rolled = start_curve.yield_at(remaining)
    final = end_curve.yield_at(remaining)
    cash = coupons_paid(start, end, maturity, coupon, frequency)
    at_purchase_yield = price(end, maturity, coupon, coupon, frequency)
    at_rolled_yield = price(end, maturity, coupon, rolled, frequency)
    at_end_yield = price(end, maturity, coupon, final, frequency)
    carry = at_purchase_yield.dirty + cash - 100
    roll_down = at_rolled_yield.dirty - at_purchase_yield.dirty
    curve_change = at_end_yield.dirty - at_rolled_yield.dirty
    return NoteAttribution(
        start, end, (end - start).days, maturity, coupon, rolled, final,
        remaining, duration, carry, roll_down, curve_change,
        carry + roll_down + curve_change,
        at_end_yield.clean, at_end_yield.accrued, cash)


def rolling_bill_return(curves: dict, start: date, end: date,
                        tenor_label: str = "3M", term_days: int = 91) -> float:
    """Percent return from holding ``term_days`` bills and rolling at maturity.

    A bill is bought at the published yield for ``tenor_label``. When it
    matures the proceeds buy a new bill on the first date with a curve on or
    after the maturity date (no interest is earned in between). The bill held
    on ``end`` is valued at the end-date curve's yield for its remaining
    life, holding the shortest yield flat below the shortest maturity.
    """
    if end < start:
        raise ValueError("end is before start")
    if start not in curves or end not in curves:
        raise KeyError("no curve for the start or end date")
    days = sorted(curves)
    value = 100.0
    bought = start
    while bought < end:
        cost = bill_price(curves[bought].tenor(tenor_label), term_days)
        matures = bought + timedelta(days=term_days)
        if matures > end:
            left = (matures - end).days
            mark = bill_price(curves[end].yield_at(left / 365.25, flat_short_end=True), left)
            return (value * mark / cost) - 100.0
        value *= 100.0 / cost
        bought = next(d for d in days if matures <= d <= end)
    return value - 100.0
