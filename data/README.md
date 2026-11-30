# Data

Everything in this folder is public and comes from an official source.

| File | Contents | Official source |
|---|---|---|
| `treasury_par_yields.csv` | Daily Treasury par yield curve rates, 16 Sep to 27 Nov 2026, at six maturities (1 month, 3 months, 1, 2, 7 and 10 years), in percent | U.S. Department of the Treasury, [Daily Treasury Par Yield Curve Rates](https://home.treasury.gov/resource-center/data-chart-center/interest-rates/TextView?type=daily_treasury_yield_curve&field_tdr_date_value=2026) |
| `fomc_decisions.csv` | FOMC decisions of 16 Sep and 28 Oct 2026: action, target range, vote | Federal Reserve press releases, linked in the file |
| `core_cpi_mom.csv` | Core CPI, seasonally adjusted change on the month, for September and October 2026, with release dates | U.S. Bureau of Labor Statistics, [Consumer Price Index news release](https://www.bls.gov/news.release/cpi.nr0.htm) for October 2026 (USDL-26-1685, 10 Nov 2026). The link always shows the latest release |

## How the Treasury file was read, and how far it has been checked

The rates were read on 30 Nov 2026 from YCharts indicator pages, which republish the Treasury series one maturity at a time. The Treasury's own site could not be reached from the environment the file was built in.

Checks, all automated in [`tests/test_curve_data.py`](../tests/test_curve_data.py):

- The October 2026 averages of the 2-year and 10-year columns equal the Federal Reserve's published monthly figures, 4.74 and 5.13 (FRED series [GS2](https://fred.stlouisfed.org/series/GS2) and [GS10](https://fred.stlouisfed.org/series/GS10)).
- Seven daily values in those two columns equal figures published elsewhere (FRED's daily series and press reports).
- Dates are trading days in order, and the three bond-market holidays in the period are absent.

Not yet checked: the 1-month, 3-month, 1-year and 7-year columns have no independent comparison. The next step is to download the Treasury's own CSV and confirm the file is unchanged.

## Data that is not stored here

**Licensed series.** Credit spreads from the ICE BofA indices are read from FRED when a trigger needs them and are cited with a link. The series is not copied into the repository.

**The 1 October 2026 snapshot.** Until 30 Nov 2026 this repository held a folder of Bloomberg Terminal exports and screenshots collected on 1 Oct 2026. University terminal licences generally bar sharing such material outside the institution, so the folder was removed from the current version.

What the snapshot covered, and where the same ground can be covered from public sources:

| Area | What was there | Public route |
|---|---|---|
| Government bonds | US, Japan and China curve charts; a year of US 10-year yields; a world bond, curve and spread monitor | Treasury par yield curve rates; national debt offices and central banks |
| Corporate credit | Debt maturity profiles for Oracle, Nvidia, Meta, Microsoft, Alphabet, Blackstone, BlackRock and Blue Owl; two credit-spread screens | Debt footnotes in 10-K and 10-Q filings on [SEC EDGAR](https://www.sec.gov/edgar/search/) |
| Macroeconomics | Activity, inflation and labour-market tables for the US, Japan and China | BLS, BEA and FRED for the US; national statistics offices elsewhere |

**Private working files.** `data/private/` is ignored by git. Licensed files belong there.
