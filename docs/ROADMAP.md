# Roadmap

What exists, what comes next, and what would count as done. Dates are targets.

## In place (30 Nov 2026)

- A call registry with two back-filled calls and a generated track record page.
- Settlement-date pricing for notes and bills, a par curve, and a carry / roll-down / curve-change split, with 69 tests.
- Public-source data only in the current version.

## Next

| # | Step | Done when | Target |
|---|---|---|---|
| 1 | **Replace the Treasury file with the official download** and widen it to every published maturity | The file comes from the Treasury's own CSV, and the existing columns are unchanged | Dec 2026 |
| 2 | **Update the track record** after the 8 to 9 Dec FOMC and the 10 Dec CPI release | New rows in `data/`, triggers re-read, page regenerated | Dec 2026 |
| 3 | **Zero curve and key-rate durations.** Bootstrap zero rates from the par curve and measure a note's sensitivity to each maturity point | A par note reprices to 100 off its own bootstrapped curve; key-rate durations add up to modified duration; both written test-first | Jan 2027 |
| 4 | **Price real securities.** Value named Treasury notes from their terms and compare with published end-of-day prices | Differences from published prices are reported and explained | Jan 2027 |
| 5 | **First new calls, logged before the outcome.** One on rates and one on credit, following [`calls/README.md`](../calls/README.md) and the [note template](../notes/TEMPLATE.md) | Two entries committed ahead of their resolution dates | Jan 2027 |
| 6 | **Credit study: the debt behind the AI build-out.** Maturity profiles, leverage and free cash flow after capital spending for Oracle, Meta, Alphabet, Microsoft and Nvidia, rebuilt from 10-K and 10-Q debt footnotes | A dated note that ranks the issuers and states what would change the ranking | Mar 2027 |
| 7 | **A monthly note**, each with dated calls that are graded the following month | Six graded notes | Jun 2027 |

## Not planned

Live dashboards, trading signals, or anything that depends on licensed data being stored here.
