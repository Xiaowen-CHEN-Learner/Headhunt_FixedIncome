# Fixed-income research lab

At Fordham, my groups took a view on the Fed’s next two meetings and weighed a two-year Treasury against rolling bills or buying a ten-year note. I put both calls here with the original decks, the dates we made them and the code I use to score them.

Xavier Chen · Fordham MS Finance

## Track record

| # | Call | Made | Status |
|---|---|---|---|
| 1 | Fed funds target range after the 28 Oct 2026 FOMC | 5 Sep 2026 | Resolved. The path given the highest probability (47%, against 32% for the market as recorded in the deck) is the one that happened |
| 2 | Buy the 2-year Treasury note at 4.74% | 16 Oct 2026 | Open. Marked to market against bills and the 10-year note it was chosen over |

**[Read the full track record](TRACK_RECORD.md)**, with the scores, the return split, every trigger and the caveats.

I added both calls on 30 Nov 2026. The original decks show what was public at each decision date. Two calls are too few to judge forecasting skill. For new calls, I use the Git commit date to show when I published the view.

## How a call is graded

- **Probability calls** get a Brier score and a log score, shown beside the market's probabilities as recorded when the call was made.
- **Trades** are marked to market as a note bought at par and valued off the Treasury's published par curve. The return is split into carry, roll-down and curve change, set against the alternatives the call rejected, and each stop, add and target level is checked.
- **Reproducing the results.** [`track_record.py`](track_record.py) builds it from the registry in [`calls/`](calls/) and the files in [`data/`](data/), and a test fails if the page and its inputs disagree. A trigger reading that depends on a licensed series is entered in the registry by hand, with its source.

Rules for logging a call: [calls/README.md](calls/README.md). Formulas and limits: [docs/METHODOLOGY.md](docs/METHODOLOGY.md).

## Run it

Python standard library only, nothing to install. Tested with Python 3.11, 3.12 and 3.13.

```bash
git clone https://github.com/Xiaowen-CHEN-Learner/Headhunt_FixedIncome.git
cd Headhunt_FixedIncome
python -m unittest discover -s tests    # 69 checks
python track_record.py                  # rebuild TRACK_RECORD.md
python track_record.py --check          # confirm the page matches its inputs
```

## What is here

| Path | Contents |
|---|---|
| [`TRACK_RECORD.md`](TRACK_RECORD.md) | The graded calls. Generated |
| [`calls/`](calls/) | The call registry and the rules for adding to it |
| [`data/`](data/) | Treasury par yields, FOMC decisions and core CPI, each with its source |
| [`fixedincome/`](fixedincome/) | Note and bill pricing on any settlement date, the par curve, the return split, forecast scoring |
| [`track_record.py`](track_record.py) | Builds the page |
| [`tests/`](tests/) | 69 checks on the pricing, the split, the scores, the data and the page |
| [`notes/`](notes/) | Template for a monthly rates and credit note |
| [`skills/`](skills/) | Two AI prompt files used to gather news and to stress-test an idea |
| [`docs/`](docs/) | [Methodology](docs/METHODOLOGY.md), [roadmap](docs/ROADMAP.md), [validation record](docs/VALIDATION.md) |
| [`bond_demo.py`](bond_demo.py) | The first example in this repository: price, duration and convexity of a bond on a coupon date |

### The coupon-date example

```bash
python bond_demo.py --coupon 0.05 --yield-rate 0.05 --years 5 --frequency 2
```

| Yield shock | Yield | Price per 100 | Exact price change |
| ---: | ---: | ---: | ---: |
| -100 basis points | 4.00% | 104.491293 | +4.491293% |
| -50 basis points | 4.50% | 102.216554 | +2.216554% |
| 0 | 5.00% | 100.000000 | 0.000000% |
| +50 basis points | 5.50% | 97.839981 | -2.160019% |
| +100 basis points | 6.00% | 95.734899 | -4.265101% |

Synthetic inputs: a five-year, 5% coupon bond. [`fixedincome/bonds.py`](fixedincome/bonds.py) extends the same pricing to any settlement date, and a test confirms the two agree on a coupon date.

## Data

Public sources only: the U.S. Treasury, the Federal Reserve and the Bureau of Labor Statistics. Sources, the way each file was read and how far it has been checked are in [data/README.md](data/README.md).

A folder of terminal exports and screenshots collected on 1 Oct 2026 was removed from the current version on 30 Nov 2026, because terminal licences generally do not allow such material to be shared. [data/README.md](data/README.md) lists what it covered and the public route to each part.

## Limits

- Two calls, both from group work and both logged after the fact.
- Positions are hypothetical par notes. No costs, tax or financing.
- The Treasury file holds six maturities, and four of its columns have no independent check yet.
- Notes are valued off par yields with straight-line interpolation, which is an approximation.

## Roadmap

Next: the official Treasury download, a zero curve and key-rate durations, pricing named Treasury notes against published prices, the first calls logged ahead of their outcomes, and a credit study of the debt behind the AI build-out. Details and targets: [docs/ROADMAP.md](docs/ROADMAP.md).

## Attribution and contact

The two calls are from Fordham group projects; co-authors are credited on the cover of each deck, linked from the track record.

I used AI assistance to write the code, tests and pages. The coupon-date example dates to October 2026. I added the pricing, return attribution, track record and documentation on 30 November as coursework and independent study.

Open an issue with a reproducible problem or a suggested improvement. Do not attach confidential information or restricted datasets.

[Xavier Chen on LinkedIn](https://www.linkedin.com/in/xiaowen-chen/) · [GitHub portfolio](https://github.com/Xiaowen-CHEN-Learner)

## License

No project-wide license has been added. Third-party data keep their own rights and restrictions.

---

Educational research only. Not investment advice.
