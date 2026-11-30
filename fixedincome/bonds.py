"""Fixed-coupon bond and Treasury bill pricing on any settlement date.

Conventions (US Treasury notes and bonds):

* level coupons paid ``frequency`` times a year, on dates stepped back from
  the maturity date;
* accrued interest on an actual/actual basis within the coupon period;
* yield compounded at the coupon frequency, with a fractional first period
  (the "street" convention);
* in the final coupon period the yield is applied as simple interest, which
  is how the Treasury market quotes it.

Rates are decimals (0.0474 means 4.74%). Prices are per 100 of face value.
No settlement lag, tax, fee, call feature or default is modelled.
"""
from __future__ import annotations

import calendar
import math
from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class BondPrice:
    dirty: float            # price including accrued interest
    accrued: float          # accrued interest
    clean: float            # quoted price = dirty - accrued
    periods_to_next: float  # fraction of a coupon period until the next coupon
    coupons_left: int       # coupons still to be paid, including the last


def _is_month_end(d: date) -> bool:
    return d.day == calendar.monthrange(d.year, d.month)[1]


def shift_months(anchor: date, months: int, month_end: bool = False) -> date:
    """Move ``anchor`` by whole months, keeping the day where the month allows.

    With ``month_end`` the result is always the last day of its month, which
    is the rule for notes that mature on a month end (31 Aug -> 28/29 Feb).
    """
    index = anchor.year * 12 + (anchor.month - 1) + months
    year, month = divmod(index, 12)
    month += 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, last if month_end else min(anchor.day, last))


def add_years(start: date, years: int) -> date:
    return shift_months(start, 12 * years, _is_month_end(start))


def coupon_dates(settlement: date, maturity: date, frequency: int = 2):
    """Return (previous coupon date, next coupon date, coupons left).

    The previous date is the last coupon date on or before settlement (or the
    date it would have been, for a newly issued bond). A coupon that falls on
    the settlement date belongs to the seller and is not counted.
    """
    if frequency not in (1, 2, 4, 12):
        raise ValueError("frequency must be 1, 2, 4 or 12")
    if settlement >= maturity:
        raise ValueError("settlement must be before maturity")
    step = 12 // frequency
    month_end = _is_month_end(maturity)
    k = 0
    nxt = maturity
    while True:
        k += 1
        prev = shift_months(maturity, -k * step, month_end)
        if prev <= settlement:
            return prev, nxt, k
        nxt = prev


def coupons_paid(start: date, end: date, maturity: date, coupon: float,
                 frequency: int = 2, face: float = 100.0) -> float:
    """Coupon cash paid after ``start`` and on or before ``end``."""
    if end <= start:
        return 0.0
    step = 12 // frequency
    month_end = _is_month_end(maturity)
    total, k = 0.0, 0
    while True:
        d = shift_months(maturity, -k * step, month_end)
        if d <= start:
            return total
        if d <= end:
            total += face * coupon / frequency
        k += 1


def price(settlement: date, maturity: date, coupon: float, ytm: float,
          frequency: int = 2, face: float = 100.0) -> BondPrice:
    """Price a fixed-coupon bond from its yield on a settlement date."""
    if not all(math.isfinite(x) for x in (coupon, ytm, face)):
        raise ValueError("inputs must be finite")
    if face <= 0 or coupon < 0 or 1 + ytm / frequency <= 0:
        raise ValueError("invalid face value, coupon or yield")
    prev, nxt, n = coupon_dates(settlement, maturity, frequency)
    period_days = (nxt - prev).days
    w = (nxt - settlement).days / period_days
    cash = face * coupon / frequency
    base = 1 + ytm / frequency
    if n == 1:  # final period: simple interest
        dirty = (face + cash) / (1 + w * ytm / frequency)
    else:
        dirty = math.fsum(cash / base ** (w + k) for k in range(n))
        dirty += face / base ** (w + n - 1)
    accrued = cash * (settlement - prev).days / period_days
    return BondPrice(dirty, accrued, dirty - accrued, w, n)


def modified_duration(settlement: date, maturity: date, coupon: float,
                      ytm: float, frequency: int = 2, bump: float = 1e-5) -> float:
    """Price sensitivity to yield, in years, by central difference."""
    up = price(settlement, maturity, coupon, ytm + bump, frequency).dirty
    down = price(settlement, maturity, coupon, ytm - bump, frequency).dirty
    mid = price(settlement, maturity, coupon, ytm, frequency).dirty
    return -(up - down) / (2 * bump * mid)


def yield_from_price(settlement: date, maturity: date, coupon: float,
                     clean_price: float, frequency: int = 2,
                     face: float = 100.0) -> float:
    """Solve for the yield that gives ``clean_price`` (bisection)."""
    if clean_price <= 0:
        raise ValueError("price must be positive")
    low, high = -0.5, 2.0

    def gap(y: float) -> float:
        return price(settlement, maturity, coupon, y, frequency, face).clean - clean_price

    if gap(low) < 0 or gap(high) > 0:
        raise ValueError("no yield between -50% and 200% matches that price")
    for _ in range(200):
        mid = (low + high) / 2
        if gap(mid) > 0:
            low = mid
        else:
            high = mid
    return (low + high) / 2


def bill_price(bond_equivalent_yield: float, days: int, face: float = 100.0) -> float:
    """Price a Treasury bill with at most half a year to run.

    Uses the simple-interest bond-equivalent yield on a 365-day year, the
    basis on which the Treasury's short par yields are quoted.
    """
    if not 0 < days <= 182:
        raise ValueError("days must be between 1 and 182")
    if 1 + bond_equivalent_yield * days / 365 <= 0:
        raise ValueError("invalid yield")
    return face / (1 + bond_equivalent_yield * days / 365)
