"""Scoring rules for probability forecasts over a fixed set of outcomes."""
from __future__ import annotations

import math


def _check(probabilities: dict, outcome: str) -> None:
    if outcome not in probabilities:
        raise KeyError(f"outcome {outcome!r} is not one of the forecast outcomes")
    if any(p < 0 or p > 1 for p in probabilities.values()):
        raise ValueError("probabilities must be between 0 and 1")
    if abs(sum(probabilities.values()) - 1) > 1e-6:
        raise ValueError("probabilities must add up to 1")


def brier_score(probabilities: dict, outcome: str) -> float:
    """Sum of squared errors across outcomes. 0 is perfect, 2 is the worst."""
    _check(probabilities, outcome)
    return math.fsum((p - (1.0 if key == outcome else 0.0)) ** 2
                     for key, p in probabilities.items())


def log_score(probabilities: dict, outcome: str) -> float:
    """Natural log of the probability given to what happened. 0 is perfect."""
    _check(probabilities, outcome)
    p = probabilities[outcome]
    return float("-inf") if p == 0 else math.log(p)


def skill(score: float, reference: float) -> float:
    """Share of the reference forecast's Brier score that was removed."""
    if reference == 0:
        raise ValueError("reference score is zero")
    return 1 - score / reference
