# Track record

Data through **27 Nov 2026**. 2 calls logged: 1 resolved, 1 open.

This page is written by [`track_record.py`](track_record.py) from [`calls/calls.json`](calls/calls.json) and the public data in [`data/`](data/). It is not edited by hand. The method and its limits are in [docs/METHODOLOGY.md](docs/METHODOLOGY.md); the rules for logging a call are in [calls/README.md](calls/README.md).

| # | Call | Made | Status | Result |
|---|---|---|---|---|
| 1 | Fed funds range after the 28 Oct FOMC | 5 Sep 2026 | Resolved 28 Oct 2026 | The path given the highest probability (47%, against 32% for the market as recorded in the deck) is the one that happened |
| 2 | Buy the 2-year Treasury note at 4.74% | 16 Oct 2026 | Open, day 42 of 365 | +0.65% so far; bills +0.48%, 10-year note +1.78% |

Both calls come from Fordham group projects and were logged here on 30 Nov 2026, after they were made. Each section says what the public record can and cannot show.

## 1. Fed funds target range after the 28 October 2026 FOMC

**The call.** [Deck](https://github.com/Xiaowen-CHEN-Learner/Fordham-research-project-2026-2027/blob/main/Financial%20Market/Week%202%20Projecting%20the%20US%20Federal%20Funds%20Rate%20to%20Late%20October.pdf), PDF pages 23 to 29, using information up to 5 Sep 2026. Which path does the FOMC take at its 16 September and 28 October 2026 meetings, starting from a 3.50%-3.75% target range? The deck gave each of four paths a probability and set it beside the market's.

| Path (Sep, Oct) | Range after 28 Oct | Market, as recorded in the deck | Team |  |
|---|---|---|---|---|
| Hold, then hold | 3.50%-3.75% | 30% | 20% |  |
| Hold, then hike | 3.75%-4.00% | 22% | 27% |  |
| Hike, then hold | 3.75%-4.00% | 32% | 47% | **happened** |
| Hike, then hike | 4.00%-4.25% | 16% | 6% |  |

**What happened.** On 16 Sep 2026 the FOMC raised the range by 25 bp to 3.75%-4.00% (vote 12-0). On 28 Oct 2026 it held the range at 3.75%-4.00% (vote 10-2; Cook and Hammack preferred a 25 bp increase). Sources: [statement of 16 Sep 2026](https://www.federalreserve.gov/newsevents/pressreleases/monetary20260916a.htm), [statement of 28 Oct 2026](https://www.federalreserve.gov/newsevents/pressreleases/monetary20261028a.htm).

**Score.**

| Forecast | Probability on what happened | Probability on the right range | Brier score | Log score |
|---|---|---|---|---|
| Team | 47% | 74% | 0.397 | −0.755 |
| Market, as recorded | 32% | 54% | 0.626 | −1.139 |
| Equal odds | 25% | 50% | 0.750 | −1.386 |

A lower Brier score is better (0 is perfect, 2 is the worst). A log score nearer zero is better. The team's Brier score is 37% lower than the market's.

**How much this shows.**

- One forecast is one observation. A track record needs many.
- Time stamp. The deck states its information date as 5 Sep 2026, but it was first published on [GitHub on 3 Oct 2026](https://github.com/Xiaowen-CHEN-Learner/Fordham-research-project-2026-2027/commit/1435d7aedf9dd389e979587e66aeb53953dccfc7), after the September decision. Only the October leg came after the public time stamp. Taking the September decision as known, the deck's table still put 89% on what happened in October, against 67% in its market column. The market's view on 3 Oct 2026 itself was not recorded.
- The market column is the one printed on the deck's conclusion slide, which the deck attributes to CME FedWatch. It has not been re-checked against an independent record.
- Authorship: Fordham group project, five authors credited on the deck cover.

## 2. Buy the 2-year Treasury note at 4.74%

**The call.** [Deck](https://github.com/Xiaowen-CHEN-Learner/Fordham-research-project-2026-2027/blob/main/Financial%20Market/Week%207%20Final%20Project_Conservative_Fixed_Income_Solution_2Y_Treasury_Note.pdf), PDF pages 29 to 43, published on [GitHub on 17 Oct 2026](https://github.com/Xiaowen-CHEN-Learner/Fordham-research-project-2026-2027/commit/2dbc5a904a07a6e2239e0fe31f896b0240c8f811). Buy the 2-year note at 4.74%, the Treasury's 2-year par yield at the close on 16 Oct 2026, and hold it for 12 months. The deck put fair value at 3.98% and the expected 12-month return at about 5.5%, against 4.3% on bills. It chose the 2-year over bills and over the long end of the curve, and set a stop, a level to add at and a target.

**Mark to market: 16 Oct 2026 to 27 Nov 2026, 42 days.** Each note is bought at par on the entry date and valued off the Treasury's published par curve. Returns are in percent of the amount invested.

| Position | Yield at entry | Yield now | Carry | Roll-down | Curve change | Total |
|---|---|---|---|---|---|---|
| 2-year note (the call) | 4.74% | 4.68% | +0.54 | +0.06 | +0.05 | **+0.65** |
| 10-year note (avoided) | 5.09% | 4.94% | +0.58 | +0.03 | +1.17 | **+1.78** |
| 3-month bills, rolled (the alternative) | 4.26% |  |  |  |  | **+0.48** |

"Yield now" is the par yield interpolated at the note's remaining maturity.

- The call is ahead of bills by 0.16 points and behind the 10-year note by 1.13 points.
- Carry is 84% of the 2-year's return.
- Since entry the 10-year position's yield has moved −15 bp and the 2-year's −6 bp.
- Entering at the next close after publication (19 Oct 2026, 4.77%) gives +0.66% over 39 days.

**Path since entry.** Last close of each week.

| Date | 2-year par yield | 2-year note | Bills | 10-year note |
|---|---|---|---|---|
| 23 Oct 2026 | 4.69% | +0.19 | +0.09 | +0.80 |
| 30 Oct 2026 | 4.56% | +0.53 | +0.19 | +1.38 |
| 6 Nov 2026 | 4.51% | +0.71 | +0.27 | +2.10 |
| 13 Nov 2026 | 4.88% | +0.14 | +0.33 | −0.06 |
| 20 Nov 2026 | 4.63% | +0.67 | +0.41 | +1.83 |
| 27 Nov 2026 | 4.69% | +0.65 | +0.48 | +1.78 |

The trade's lowest daily mark was −0.06% on 21 Oct 2026 and its highest +0.79% on 5 Nov 2026.

**Triggers.**

|  | Trigger in the deck | Observed | Status |
|---|---|---|---|
| Stop | 2-year yield closes above 5.20% | Highest close 4.88% (13 Nov 2026) | Not hit |
| Stop | Core CPI at or above 0.4% m/m, twice | Since entry: +0.3% for Oct 2026 (released 10 Nov 2026) | Not hit (0 of 2) |
| Add | 2-year yield above 5.00% | Highest close 4.88% (13 Nov 2026) | Not hit |
| Target | 2-year yield reaches 3.35% | Lowest close 4.46% (5 Nov 2026) | Not hit |
| Target | Investment-grade spread (OAS) above 110 bp | 99 bp on 26 Nov 2026, the widest of the 10 dates checked since entry ([source](https://fred.stlouisfed.org/series/BAMLC0A0CM)) | Not hit on any date checked |
| Hold while | December hike delivered | FOMC meets 8 to 9 Dec 2026 ([source](https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm)) | Pending |
| Hold while | Core CPI between 0.2% and 0.3% m/m | Since entry: +0.3% for Oct 2026 (released 10 Nov 2026) | Met |
| Hold while | Brent below $115 | The deck does not say which Brent price. The EIA spot price was above $115 on the entry date and has been below it since 2 Nov; futures were not checked ([source](https://fred.stlouisfed.org/series/DCOILBRENTEU)) | Not graded |

**Scenarios for 16 Oct 2027.** The 2-year par yield is now 4.69%.

| Scenario | Probability | 2-year yield in 12 months | Deck's 12-month return | Re-priced |
|---|---|---|---|---|
| Bull | 20% | 3.35% | +6.1% | +6.10% |
| Base | 45% | 4.05% | +5.4% | +5.41% |
| AI bust | 15% | 3.00% | +6.4% | +6.44% |
| Stagflation | 20% | 5.20% | +4.3% | +4.30% |

Probability-weighted yield 3.98% (deck 3.98%); probability-weighted return +5.48% (deck about 5.5%). With 42 of 365 days gone, no scenario can be graded yet.

**The deck's arithmetic, re-priced.**

| Claim | Deck | Re-priced with `fixedincome.bonds` |
|---|---|---|
| 2-year duration | 1.9 | 1.89 |
| Price loss at the stop (yield up 46 bp at once) | −0.9% | −0.86% |
| 10-year loss for the same 46 bp | about −4% | −3.49% (duration 7.76) |
| Yield rise that wipes out a year of carry | 250 bp | 509 bp at the 12-month horizon |

The deck's 250 bp divides a year of carry by today's duration. After the 12 months the note has one year left and a duration near 1, so the yield would have to end 509 bp higher to wipe out the carry. The deck's figure is the cautious one.

**Next dates.** 9 Dec 2026: FOMC decision (meeting of 8 to 9 Dec). 10 Dec 2026: CPI for November.

**How much this shows.** The position is hypothetical: a note bought at par and valued off the par curve, with costs, taxes and the bid-ask spread ignored. The deck was published before the next trading day, so the entry level is time-stamped. Authorship: Fordham group project, five authors credited on the deck cover.

---

Educational research. Not investment advice. Prepared with AI assistance; see the README for attribution.
