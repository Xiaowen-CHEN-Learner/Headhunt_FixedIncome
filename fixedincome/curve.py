"""Treasury par yield curves read from a CSV of published daily rates."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import date
from pathlib import Path

TENOR_YEARS = {
    "1M": 1 / 12, "1.5M": 1.5 / 12, "2M": 2 / 12, "3M": 3 / 12, "4M": 4 / 12,
    "6M": 6 / 12, "1Y": 1.0, "2Y": 2.0, "3Y": 3.0, "5Y": 5.0, "7Y": 7.0,
    "10Y": 10.0, "20Y": 20.0, "30Y": 30.0,
}


@dataclass(frozen=True)
class ParCurve:
    """One day's par yields: (maturity in years, yield as a decimal)."""
    as_of: date
    points: tuple

    def yield_at(self, years: float, flat_short_end: bool = False) -> float:
        """Straight-line interpolation between the two neighbouring points.

        No extrapolation: a maturity outside the curve raises ``ValueError``,
        unless ``flat_short_end`` is set, which holds the shortest yield
        constant below the shortest maturity.
        """
        first, last = self.points[0], self.points[-1]
        if years < first[0]:
            if flat_short_end and years > 0:
                return first[1]
            raise ValueError(f"{years:.3f} years is shorter than the curve")
        if years > last[0]:
            raise ValueError(f"{years:.3f} years is longer than the curve")
        for (t0, y0), (t1, y1) in zip(self.points, self.points[1:]):
            if t0 <= years <= t1:
                return y0 + (y1 - y0) * (years - t0) / (t1 - t0)
        return last[1]

    def tenor(self, label: str) -> float:
        """The published yield at a named maturity, e.g. ``"2Y"``."""
        target = TENOR_YEARS[label]
        for years, value in self.points:
            if abs(years - target) < 1e-9:
                return value
        raise KeyError(label)


def load_par_curves(path) -> dict:
    """Read ``date,<tenor>,...`` rows (yields in percent) into ParCurve objects."""
    curves = {}
    with Path(path).open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        tenors = [name for name in reader.fieldnames if name != "date"]
        unknown = [name for name in tenors if name not in TENOR_YEARS]
        if unknown:
            raise ValueError(f"unknown maturity columns: {unknown}")
        for row in reader:
            day = date.fromisoformat(row["date"])
            points = tuple(sorted(
                (TENOR_YEARS[name], float(row[name]) / 100)
                for name in tenors if row[name] not in ("", None)))
            if day in curves:
                raise ValueError(f"duplicate date {day}")
            curves[day] = ParCurve(day, points)
    if not curves:
        raise ValueError("no rows in curve file")
    return dict(sorted(curves.items()))


def years_between(start: date, end: date) -> float:
    return (end - start).days / 365.25
