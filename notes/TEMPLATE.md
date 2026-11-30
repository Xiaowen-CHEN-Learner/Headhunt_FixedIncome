# Rates and credit note: MONTH YEAR

Written DD Mon YYYY, with data through DD Mon YYYY. One page.

## What changed

Three to five lines, each with a number and its source. For example: the 2-year par yield moved from X% to Y% (Treasury); the FOMC did Z (Federal Reserve statement of DD Mon).

## Last month's calls, graded

| Call | Made | What it said | What happened | Grade |
|---|---|---|---|---|
| | | | | |

Take the grades from [TRACK_RECORD.md](../TRACK_RECORD.md). Do not restate a number by hand.

## This month's calls

### Rates

- **Claim.** One sentence that can turn out wrong.
- **Probability or levels.** Either a probability for each outcome, covering every case, or an entry level with stop and target.
- **Baseline.** What the market, or a simple rule, implies today, with the source.
- **Resolves on.** A date, and the public data series that decide it.
- **Proved wrong if.** A level or an event.

### Credit

The same five lines.

## The strongest case against

Run [`skills/Fixed_Income_Risk.md`](../skills/Fixed_Income_Risk.md) on each call before publishing. Give its strongest objection in two or three lines, then say why the call stands or how it changed.

## Log it

Add both calls to [`calls/calls.json`](../calls/calls.json) and commit them with this note, before the first resolution date. The commit is the time stamp.

---

Educational research. Not investment advice.
