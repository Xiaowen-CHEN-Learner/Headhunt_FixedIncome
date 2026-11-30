#!/usr/bin/env python3
"""Build TRACK_RECORD.md from the call registry and the public data in data/.

    python track_record.py            # rewrite TRACK_RECORD.md
    python track_record.py --check    # fail if TRACK_RECORD.md is out of date

Nothing here reads the clock or the network: the page is a pure function of
calls/calls.json and the CSV files in data/, so anyone can reproduce it.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

from fixedincome.attribution import par_note_attribution, rolling_bill_return
from fixedincome.bonds import add_years, modified_duration, price, yield_from_price
from fixedincome.curve import load_par_curves
from fixedincome.scoring import brier_score, log_score, skill

ROOT = Path(__file__).resolve().parent
MINUS = "−"


# ---------------------------------------------------------------- formatting

def day(d: date) -> str:
    return f"{d.day} {d.strftime('%b %Y')}"


def signed(value: float, places: int = 2) -> str:
    text = f"{abs(value):.{places}f}"
    if float(text) == 0:
        return text
    return ("+" if value > 0 else MINUS) + text


def level(value_pct: float, places: int = 2) -> str:
    return f"{value_pct:.{places}f}%"


def share(probability: float) -> str:
    return f"{probability * 100:.0f}%"


def table(header: list, rows: list) -> list:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(row) + " |" for row in rows]
    return lines


# ------------------------------------------------------------------- inputs

def load_registry(path: Path) -> dict:
    registry = json.loads(path.read_text(encoding="utf-8"))
    seen = set()
    for call in registry["calls"]:
        if call["id"] in seen:
            raise ValueError(f"duplicate call id {call['id']}")
        seen.add(call["id"])
        for key in ("information_date", "logged_here"):
            date.fromisoformat(call[key])
        if call["kind"] == "probability":
            for column in ("team", "market"):
                total = sum(o[column] for o in call["outcomes"])
                if abs(total - 1) > 1e-9:
                    raise ValueError(f"{call['id']}: {column} probabilities sum to {total}")
        elif call["kind"] == "trade":
            total = sum(s["probability"] for s in call["scenarios"])
            if abs(total - 1) > 1e-9:
                raise ValueError(f"{call['id']}: scenario probabilities sum to {total}")
        else:
            raise ValueError(f"{call['id']}: unknown kind {call['kind']}")
    return registry


def load_rows(path: Path) -> list:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


# ------------------------------------------------------- probability calls

def probability_summary(call: dict) -> dict:
    outcome = call["resolution"]["outcome"]
    team = {o["key"]: o["team"] for o in call["outcomes"]}
    market = {o["key"]: o["market"] for o in call["outcomes"]}
    even = {o["key"]: 1 / len(call["outcomes"]) for o in call["outcomes"]}
    right_range = next(o["end_range"] for o in call["outcomes"] if o["key"] == outcome)
    same_range = [o["key"] for o in call["outcomes"] if o["end_range"] == right_range]
    rows = {}
    for name, probs in (("Team", team), ("Market, as recorded", market), ("Equal odds", even)):
        rows[name] = {
            "on_outcome": probs[outcome],
            "on_range": sum(probs[k] for k in same_range),
            "brier": brier_score(probs, outcome),
            "log": log_score(probs, outcome),
        }
    first_leg = outcome.split("_")[0]
    live = [o["key"] for o in call["outcomes"] if o["key"].startswith(first_leg + "_")]
    conditional = {name: probs[outcome] / sum(probs[k] for k in live)
                   for name, probs in (("team", team), ("market", market))}
    return {"outcome": outcome, "rows": rows, "conditional": conditional,
            "skill": skill(rows["Team"]["brier"], rows["Market, as recorded"]["brier"])}


def render_probability(number: int, call: dict, fomc: list) -> list:
    info = date.fromisoformat(call["information_date"])
    resolved = date.fromisoformat(call["resolution"]["date"])
    published = date.fromisoformat(call["published"]["date"])
    meetings = [m for m in fomc if info < date.fromisoformat(m["date"]) <= resolved]
    path_key = "_".join(m["action"] for m in meetings)
    if path_key != call["resolution"]["outcome"]:
        raise ValueError(f"{call['id']}: registry says {call['resolution']['outcome']}, "
                         f"data/fomc_decisions.csv says {path_key}")
    summary = probability_summary(call)
    out = [f"## {number}. {call['title']}", ""]
    out += [f"**The call.** [Deck]({call['source']['url']}), {call['source']['pages']}, "
            f"using information up to {day(info)}. {call['question']} The deck gave each of "
            "four paths a probability and set it beside the market's.", ""]
    rows = []
    for o in call["outcomes"]:
        mark = "**happened**" if o["key"] == summary["outcome"] else ""
        rows.append([o["label"], o["end_range"], share(o["market"]), share(o["team"]), mark])
    out += table(["Path (Sep, Oct)", "Range after 28 Oct", "Market, as recorded in the deck",
                  "Team", ""], rows)
    out.append("")
    sentences = []
    for m in meetings:
        when = day(date.fromisoformat(m["date"]))
        rng = f"{float(m['range_low_pct']):.2f}%-{float(m['range_high_pct']):.2f}%"
        if m["action"] == "hike":
            text = f"On {when} the FOMC raised the range by {m['change_bp']} bp to {rng} (vote {m['vote']})"
        elif m["action"] == "hold":
            text = f"On {when} it held the range at {rng} (vote {m['vote']}"
            text += f"; {m['dissent']})" if m["dissent"] else ")"
        else:
            text = f"On {when} the FOMC cut the range by {abs(int(m['change_bp']))} bp to {rng} (vote {m['vote']})"
        sentences.append(text + ".")
    links = ", ".join(f"[statement of {day(date.fromisoformat(m['date']))}]({m['source_url']})"
                      for m in meetings)
    out += ["**What happened.** " + " ".join(sentences) + f" Sources: {links}.", ""]
    out += ["**Score.**", ""]
    rows = [[name, share(r["on_outcome"]), share(r["on_range"]), f"{r['brier']:.3f}",
             signed(r["log"], 3)] for name, r in summary["rows"].items()]
    out += table(["Forecast", "Probability on what happened", "Probability on the right range",
                  "Brier score", "Log score"], rows)
    out += ["", "A lower Brier score is better (0 is perfect, 2 is the worst). A log score nearer "
            f"zero is better. The team's Brier score is {summary['skill'] * 100:.0f}% lower than "
            "the market's.", ""]
    out += ["**How much this shows.**", "",
            "- One forecast is one observation. A track record needs many.",
            f"- Time stamp. The deck states its information date as {day(info)}, but it was first "
            f"published on [GitHub on {day(published)}]({call['published']['url']}), after the "
            "September decision. Only the October leg came after the public time stamp. Taking "
            f"the September decision as known, the deck's table still put "
            f"{share(summary['conditional']['team'])} on what happened in October, against "
            f"{share(summary['conditional']['market'])} in its market column. The market's view "
            f"on {day(published)} itself was not recorded.",
            f"- {call['baseline_note']}",
            f"- Authorship: {call['authorship']}.", ""]
    return out


def probability_result(call: dict) -> str:
    summary = probability_summary(call)
    team = summary["rows"]["Team"]["on_outcome"]
    market = summary["rows"]["Market, as recorded"]["on_outcome"]
    return (f"The path given the highest probability ({share(team)}, against {share(market)} "
            "for the market as recorded in the deck) is the one that happened")


# ----------------------------------------------------------------- trades

def trade_numbers(call: dict, curves: dict) -> dict:
    entry = date.fromisoformat(call["entry"]["date"])
    as_of = max(curves)
    tenor = call["entry"]["tenor_years"]
    avoided = call["comparators"]["avoided_tenor_years"]
    bill = call["comparators"]["bill_tenor"]
    published_yield = call["entry"]["stated_yield_pct"]
    curve_yield = curves[entry].yield_at(float(tenor)) * 100
    if abs(curve_yield - published_yield) > 0.005:
        raise ValueError(f"{call['id']}: deck says {published_yield}%, curve says {curve_yield:.2f}%")
    main = par_note_attribution(curves, entry, as_of, tenor)
    other = par_note_attribution(curves, entry, as_of, avoided)
    bills = rolling_bill_return(curves, entry, as_of, bill)
    later = date.fromisoformat(call["entry"]["next_close_after_publication"])
    delayed = par_note_attribution(curves, later, as_of, tenor)
    dates = [d for d in curves if entry < d <= as_of]
    marks = {d: par_note_attribution(curves, entry, d, tenor).total for d in dates}
    weekly = {}
    for d in dates:
        weekly[d.isocalendar()[:2]] = d
    weekly_rows = [(d, curves[d].tenor(f"{tenor}Y") * 100, marks[d],
                    rolling_bill_return(curves, entry, d, bill),
                    par_note_attribution(curves, entry, d, avoided).total)
                   for d in weekly.values() if d.isocalendar()[:2] != entry.isocalendar()[:2]]
    closes = {d: curves[d].tenor(f"{tenor}Y") * 100 for d in [entry] + dates}
    return {
        "entry": entry, "as_of": as_of, "main": main, "other": other, "bills": bills,
        "bill_entry_yield": curves[entry].tenor(bill) * 100,
        "delayed": delayed, "weekly": weekly_rows,
        "high": max(closes.items(), key=lambda kv: kv[1]),
        "low": min(closes.items(), key=lambda kv: kv[1]),
        "worst": min(marks.items(), key=lambda kv: kv[1]),
        "best": max(marks.items(), key=lambda kv: kv[1]),
        "latest_close": closes[as_of], "closes": closes,
    }


def trigger_rows(call: dict, numbers: dict, cpi: list) -> list:
    entry = numbers["entry"]
    since = [row for row in cpi if date.fromisoformat(row["released"]) > entry]
    prints = ", ".join(
        f"{signed(float(r['core_cpi_mom_pct']), 1)}% for "
        f"{date.fromisoformat(r['period'] + '-01').strftime('%b %Y')} "
        f"(released {day(date.fromisoformat(r['released']))})" for r in since)
    rows = []
    for t in call["triggers"]:
        if t["type"] == "yield_above":
            high_day, high = numbers["high"]
            observed = f"Highest close {level(high)} ({day(high_day)})"
            status = "Hit" if high > t["level_pct"] else "Not hit"
        elif t["type"] == "yield_below":
            low_day, low = numbers["low"]
            observed = f"Lowest close {level(low)} ({day(low_day)})"
            status = "Hit" if low <= t["level_pct"] else "Not hit"
        elif t["type"] == "cpi_at_least":
            count = sum(float(r["core_cpi_mom_pct"]) >= t["level_pct"] for r in since)
            observed = f"Since entry: {prints}" if since else "No release since entry"
            status = "Hit" if count >= t["times"] else f"Not hit ({count} of {t['times']})"
        elif t["type"] == "cpi_between":
            inside = [t["low_pct"] <= float(r["core_cpi_mom_pct"]) <= t["high_pct"] for r in since]
            observed = f"Since entry: {prints}" if since else "No release since entry"
            status = "Pending" if not since else ("Met" if all(inside) else "Not met")
        elif t["type"] == "manual":
            observed = f"{t['observed']} ([source]({t['url']}))"
            status = t["status"]
        else:
            raise ValueError(f"unknown trigger type {t['type']}")
        rows.append([t["role"], t["label"], observed, status])
    return rows


def scenario_rows(call: dict, numbers: dict) -> tuple:
    entry = numbers["entry"]
    coupon = numbers["main"].coupon
    maturity = numbers["main"].maturity
    horizon = add_years(entry, call["horizon_years"])
    income = coupon * 100 * call["horizon_years"]
    rows, weighted_yield, weighted_return, deck_return = [], 0.0, 0.0, 0.0
    for s in call["scenarios"]:
        end_price = price(horizon, maturity, coupon, s["yield_pct"] / 100).dirty
        total = end_price + income - 100
        weighted_yield += s["probability"] * s["yield_pct"]
        weighted_return += s["probability"] * total
        deck_return += s["probability"] * s["deck_return_pct"]
        rows.append([s["name"], share(s["probability"]), level(s["yield_pct"]),
                     signed(s["deck_return_pct"], 1) + "%", signed(total) + "%"])
    return rows, weighted_yield, weighted_return, deck_return


def arithmetic_rows(call: dict, numbers: dict, curves: dict) -> tuple:
    entry = numbers["entry"]
    deck = call["deck_valuation"]
    main, other = numbers["main"], numbers["other"]
    shock = deck["stop_shock_bp"] / 1e4
    loss = price(entry, main.maturity, main.coupon, main.coupon + shock).dirty - 100
    long_loss = price(entry, other.maturity, other.coupon, other.coupon + shock).dirty - 100
    horizon = add_years(entry, call["horizon_years"])
    income = main.coupon * 100 * call["horizon_years"]
    breakeven = yield_from_price(horizon, main.maturity, main.coupon, 100 - income)
    breakeven_bp = (breakeven - main.coupon) * 1e4
    rows = [
        ["2-year duration", f"{deck['duration_used']:.1f}", f"{main.entry_duration:.2f}"],
        [f"Price loss at the stop (yield up {deck['stop_shock_bp']} bp at once)",
         signed(deck["stop_exit_price_pct"], 1) + "%", signed(loss) + "%"],
        [f"10-year loss for the same {deck['stop_shock_bp']} bp",
         "about " + signed(deck["long_end_loss_for_same_shock_pct"], 0) + "%",
         f"{signed(long_loss)}% (duration {other.entry_duration:.2f})"],
        ["Yield rise that wipes out a year of carry", f"{deck['breakeven_bp']} bp",
         f"{breakeven_bp:.0f} bp at the 12-month horizon"],
    ]
    return rows, breakeven_bp


def trade_result(call: dict, numbers: dict) -> str:
    return (f"{signed(numbers['main'].total)}% so far; bills {signed(numbers['bills'])}%, "
            f"10-year note {signed(numbers['other'].total)}%")


def render_trade(number: int, call: dict, curves: dict, cpi: list) -> list:
    n = trade_numbers(call, curves)
    main, other, entry, as_of = n["main"], n["other"], n["entry"], n["as_of"]
    deck = call["deck_valuation"]
    published = date.fromisoformat(call["published"]["date"])
    horizon = add_years(entry, call["horizon_years"])
    out = [f"## {number}. {call['title']}", ""]
    out += [f"**The call.** [Deck]({call['source']['url']}), {call['source']['pages']}, "
            f"published on [GitHub on {day(published)}]({call['published']['url']}). Buy the "
            f"2-year note at {level(call['entry']['stated_yield_pct'])}, the Treasury's 2-year "
            f"par yield at the close on {day(entry)}, and hold it for 12 months. The deck put "
            f"fair value at {level(deck['fair_value_yield_pct'])} and the expected 12-month "
            f"return at about {deck['expected_return_pct']}%, against "
            f"{call['comparators']['deck_bill_yield_pct']}% on bills. It chose the 2-year over "
            "bills and over the long end of the curve, and set a stop, a level to add at and "
            "a target.", ""]
    out += [f"**Mark to market: {day(entry)} to {day(as_of)}, {main.days} days.** Each note is "
            "bought at par on the entry date and valued off the Treasury's published par "
            "curve. Returns are in percent of the amount invested.", ""]
    rows = [
        ["2-year note (the call)", level(main.coupon * 100), level(main.end_yield * 100),
         signed(main.carry), signed(main.roll_down), signed(main.curve_change),
         f"**{signed(main.total)}**"],
        ["10-year note (avoided)", level(other.coupon * 100), level(other.end_yield * 100),
         signed(other.carry), signed(other.roll_down), signed(other.curve_change),
         f"**{signed(other.total)}**"],
        ["3-month bills, rolled (the alternative)", level(n["bill_entry_yield"]), "", "", "", "",
         f"**{signed(n['bills'])}**"],
    ]
    out += table(["Position", "Yield at entry", "Yield now", "Carry", "Roll-down",
                  "Curve change", "Total"], rows)
    versus_bills = main.total - n["bills"]
    versus_long = main.total - other.total
    move_main = (main.end_yield - main.coupon) * 1e4
    move_other = (other.end_yield - other.coupon) * 1e4
    lead = "ahead of" if versus_bills >= 0 else "behind"
    gap = "ahead of" if versus_long >= 0 else "behind"
    out += ["", '"Yield now" is the par yield interpolated at the note\'s remaining maturity.', "",
            f"- The call is {lead} bills by {abs(versus_bills):.2f} points and {gap} the "
            f"10-year note by {abs(versus_long):.2f} points.",
            f"- Carry is {main.carry / main.total * 100:.0f}% of the 2-year's return."
            if main.total > 0 else
            f"- Carry of {signed(main.carry)} has been more than offset by the move in yields.",
            f"- Since entry the 10-year position's yield has moved {signed(move_other, 0)} bp "
            f"and the 2-year's {signed(move_main, 0)} bp.",
            f"- Entering at the next close after publication ({day(n['delayed'].start)}, "
            f"{level(n['delayed'].coupon * 100)}) gives {signed(n['delayed'].total)}% over "
            f"{n['delayed'].days} days.", ""]
    out += ["**Path since entry.** Last close of each week.", ""]
    rows = [[day(d), level(y), signed(m), signed(b), signed(o)] for d, y, m, b, o in n["weekly"]]
    out += table(["Date", "2-year par yield", "2-year note", "Bills", "10-year note"], rows)
    out += ["", f"The trade's lowest daily mark was {signed(n['worst'][1])}% on "
            f"{day(n['worst'][0])} and its highest {signed(n['best'][1])}% on "
            f"{day(n['best'][0])}.", ""]
    out += ["**Triggers.**", ""]
    out += table(["", "Trigger in the deck", "Observed", "Status"], trigger_rows(call, n, cpi))
    out.append("")
    rows, w_yield, w_return, deck_return = scenario_rows(call, n)
    out += [f"**Scenarios for {day(horizon)}.** The 2-year par yield is now "
            f"{level(n['latest_close'])}.", ""]
    out += table(["Scenario", "Probability", "2-year yield in 12 months",
                  "Deck's 12-month return", "Re-priced"], rows)
    out += ["", f"Probability-weighted yield {level(w_yield)} (deck "
            f"{level(deck['fair_value_yield_pct'])}); probability-weighted return "
            f"{signed(w_return)}% (deck about {deck['expected_return_pct']}%). With "
            f"{main.days} of {(horizon - entry).days} days gone, no scenario can be graded yet.", ""]
    rows, breakeven_bp = arithmetic_rows(call, n, curves)
    out += ["**The deck's arithmetic, re-priced.**", ""]
    out += table(["Claim", "Deck", "Re-priced with `fixedincome.bonds`"], rows)
    out += ["", f"The deck's {deck['breakeven_bp']} bp divides a year of carry by today's "
            "duration. After the 12 months the note has one year left and a duration near 1, "
            f"so the yield would have to end {breakeven_bp:.0f} bp higher to wipe out the "
            "carry. The deck's figure is the cautious one.", ""]
    out += ["**Next dates.** " + " ".join(
        f"{day(date.fromisoformat(x['date']))}: {x['event']}." for x in call["next_dates"]), "",
        "**How much this shows.** The position is hypothetical: a note bought at par and "
        "valued off the par curve, with costs, taxes and the bid-ask spread ignored. The deck "
        "was published before the next trading day, so the entry level is time-stamped. "
        f"Authorship: {call['authorship']}.",
        ""]
    return out


# -------------------------------------------------------------------- page

def build(root: Path = ROOT) -> str:
    registry = load_registry(root / "calls" / "calls.json")
    curves = load_par_curves(root / "data" / "treasury_par_yields.csv")
    fomc = load_rows(root / "data" / "fomc_decisions.csv")
    cpi = load_rows(root / "data" / "core_cpi_mom.csv")
    as_of = max(curves)
    calls = registry["calls"]
    resolved = sum(c["status"] == "resolved" for c in calls)
    summary_rows, sections = [], []
    for number, call in enumerate(calls, start=1):
        made = day(date.fromisoformat(call["information_date"]))
        if call["kind"] == "probability":
            status = "Resolved " + day(date.fromisoformat(call["resolution"]["date"]))
            result = probability_result(call)
            sections += render_probability(number, call, fomc)
        else:
            numbers = trade_numbers(call, curves)
            horizon = add_years(numbers["entry"], call["horizon_years"])
            status = f"Open, day {numbers['main'].days} of {(horizon - numbers['entry']).days}"
            result = trade_result(call, numbers)
            sections += render_trade(number, call, curves, cpi)
        summary_rows.append([str(number), call["short_title"], made, status, result])
    logged = sorted({c["logged_here"] for c in calls if c.get("backfilled")})
    out = ["# Track record", "",
           f"Data through **{day(as_of)}**. {len(calls)} calls logged: {resolved} resolved, "
           f"{len(calls) - resolved} open.", "",
           "This page is written by [`track_record.py`](track_record.py) from "
           "[`calls/calls.json`](calls/calls.json) and the public data in [`data/`](data/). "
           "It is not edited by hand. The method and its limits are in "
           "[docs/METHODOLOGY.md](docs/METHODOLOGY.md); the rules for logging a call are in "
           "[calls/README.md](calls/README.md).", ""]
    out += table(["#", "Call", "Made", "Status", "Result"], summary_rows)
    if logged:
        out += ["", "Both calls come from Fordham group projects and were logged here on "
                f"{day(date.fromisoformat(logged[-1]))}, after they were made. Each section "
                "says what the public record can and cannot show.", ""]
    out += sections
    out += ["---", "",
            "Educational research. Not investment advice. Prepared with AI assistance; "
            "see the README for attribution.", ""]
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--check", action="store_true",
                        help="exit with an error if TRACK_RECORD.md is out of date")
    args = parser.parse_args()
    target = ROOT / "TRACK_RECORD.md"
    page = build()
    if args.check:
        current = target.read_text(encoding="utf-8") if target.exists() else ""
        if current != page:
            print("TRACK_RECORD.md is out of date. Run: python track_record.py", file=sys.stderr)
            return 1
        print("TRACK_RECORD.md is up to date.")
        return 0
    target.write_text(page, encoding="utf-8", newline="\n")
    print(f"Wrote {target.name} ({len(page.splitlines())} lines).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
