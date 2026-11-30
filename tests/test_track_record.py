"""Checks for scoring, the call registry and the generated track record page."""
import json
import math
import unittest
from datetime import date
from pathlib import Path

import track_record
from fixedincome.attribution import par_note_attribution, rolling_bill_return
from fixedincome.curve import load_par_curves
from fixedincome.scoring import brier_score, log_score, skill

ROOT = Path(__file__).resolve().parents[1]


class ScoringTests(unittest.TestCase):
    def test_perfect_and_worst_forecasts(self):
        self.assertEqual(brier_score({"a": 1.0, "b": 0.0}, "a"), 0)
        self.assertEqual(brier_score({"a": 0.0, "b": 1.0}, "a"), 2)
        self.assertEqual(log_score({"a": 1.0, "b": 0.0}, "a"), 0)
        self.assertEqual(log_score({"a": 0.0, "b": 1.0}, "a"), -math.inf)

    def test_equal_odds_over_four_outcomes(self):
        even = dict.fromkeys("abcd", 0.25)
        self.assertAlmostEqual(brier_score(even, "c"), 0.75)
        self.assertAlmostEqual(log_score(even, "c"), math.log(0.25))

    def test_skill_against_a_reference(self):
        self.assertAlmostEqual(skill(0.3, 0.6), 0.5)

    def test_rejects_bad_forecasts(self):
        with self.assertRaises(ValueError):
            brier_score({"a": 0.7, "b": 0.7}, "a")
        with self.assertRaises(KeyError):
            brier_score({"a": 0.5, "b": 0.5}, "c")


class RegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.registry = track_record.load_registry(ROOT / "calls" / "calls.json")
        cls.text = (ROOT / "calls" / "calls.json").read_text(encoding="utf-8")

    def test_calls_are_time_ordered_and_sourced(self):
        calls = self.registry["calls"]
        made = [c["information_date"] for c in calls]
        self.assertEqual(made, sorted(made))
        for call in calls:
            self.assertTrue(call["source"]["url"].startswith("https://"))
            self.assertTrue(call["published"]["url"].startswith("https://"))
            self.assertLessEqual(call["information_date"], call["published"]["date"])

    def test_every_link_is_https(self):
        links = [w.strip('",') for w in self.text.split() if "://" in w]
        self.assertTrue(links)
        self.assertTrue(all(link.startswith("https://") for link in links))

    def test_fed_call_scores(self):
        call = self.registry["calls"][0]
        summary = track_record.probability_summary(call)
        self.assertAlmostEqual(summary["rows"]["Team"]["brier"], 0.3974)
        self.assertAlmostEqual(summary["rows"]["Market, as recorded"]["brier"], 0.6264)
        self.assertAlmostEqual(summary["rows"]["Team"]["on_range"], 0.74)
        self.assertAlmostEqual(summary["conditional"]["team"], 0.47 / 0.53)


class TradeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.curves = load_par_curves(ROOT / "data" / "treasury_par_yields.csv")

    def test_entry_yield_is_the_one_in_the_deck(self):
        self.assertAlmostEqual(self.curves[date(2026, 10, 16)].tenor("2Y"), 0.0474)

    def test_mark_on_27_november(self):
        """Pinned to fixed dates, so adding later data does not change it."""
        start, end = date(2026, 10, 16), date(2026, 11, 27)
        note = par_note_attribution(self.curves, start, end, 2)
        self.assertAlmostEqual(note.carry, 0.5420, places=4)
        self.assertAlmostEqual(note.roll_down, 0.0568, places=4)
        self.assertAlmostEqual(note.curve_change, 0.0487, places=4)
        self.assertAlmostEqual(note.total, 0.6475, places=4)
        self.assertAlmostEqual(par_note_attribution(self.curves, start, end, 10).total,
                               1.7793, places=4)
        self.assertAlmostEqual(rolling_bill_return(self.curves, start, end), 0.4828, places=4)

    def test_duration_times_yield_change_explains_the_price_move(self):
        start, end = date(2026, 10, 16), date(2026, 11, 27)
        note = par_note_attribution(self.curves, start, end, 10)
        yield_move = (note.end_yield - note.coupon) * 100   # in percentage points
        estimate = -note.entry_duration * yield_move
        self.assertAlmostEqual(note.roll_down + note.curve_change, estimate, delta=0.03)


class PageTests(unittest.TestCase):
    def test_page_is_up_to_date(self):
        committed = (ROOT / "TRACK_RECORD.md").read_text(encoding="utf-8")
        self.assertEqual(track_record.build(ROOT), committed,
                         "run `python track_record.py` and commit the result")

    def test_registry_is_valid_json_with_two_kinds(self):
        data = json.loads((ROOT / "calls" / "calls.json").read_text(encoding="utf-8"))
        self.assertEqual({c["kind"] for c in data["calls"]}, {"probability", "trade"})


if __name__ == "__main__":
    unittest.main()
