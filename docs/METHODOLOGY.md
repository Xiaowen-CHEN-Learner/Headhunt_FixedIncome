# Methodology

How the numbers in [TRACK_RECORD.md](../TRACK_RECORD.md) are computed, and where the method is approximate. Code: [`fixedincome/`](../fixedincome/). Rates are decimals in the formulas below; prices are per 100 of face value.

## 1. Pricing a note on any date

For a note with annual coupon rate `c`, paid twice a year, and yield `y`:

- `E` is the number of days in the current coupon period and `A` the days since the last coupon date.
- `w = (E - A) / E` is the fraction of a period left until the next coupon.
- `n` is the number of coupons still to come.

```
dirty price = sum over k = 0 .. n-1 of (100 c / 2) / (1 + y/2)^(w + k)
              + 100 / (1 + y/2)^(w + n - 1)
accrued     = (100 c / 2) x A / E
clean price = dirty price - accrued
```

Coupon dates are stepped back from the maturity date in six-month steps. A note that matures on a month end pays on month ends. In the final coupon period the yield is applied as simple interest, `(100 + 100 c / 2) / (1 + w y / 2)`, as the Treasury market quotes it.

Check against a published figure: with settlement half-way through a coupon period, 20 coupons left, a 5.75% coupon and a 6.50% yield, the clean price is 94.63436. That is the answer given for the same cash-flow timing in Microsoft's documentation of the `PRICE` function, and [`tests/test_bonds.py`](../tests/test_bonds.py) reproduces it.

Modified duration is measured by repricing 0.1 basis point either side of the yield.

## 2. Bills

A bill with `d` days to run (182 at most) is priced from its bond-equivalent yield on simple interest: `100 / (1 + y d / 365)`. The Treasury's short par yields are quoted on this basis.

## 3. The curve

`data/treasury_par_yields.csv` holds the Treasury's daily par yields at six maturities. A yield between two published maturities is a straight line between them. Nothing is extrapolated beyond the 10-year point. Below one month the one-month yield is held flat, and only for the bill comparator.

## 4. Marking a trade to market

The position is a note bought at par on the entry date, with a coupon equal to that day's par yield at its maturity. On a later date its return, in percent of the amount invested, is split in three:

| Component | The note is repriced on the later date at | Meaning |
|---|---|---|
| Carry | its purchase yield | income from time passing |
| Roll-down | the entry-date curve's yield at its now shorter maturity | the gain from sliding down an unchanged curve |
| Curve change | the later date's curve at that maturity | the effect of the curve moving |

Each component is the change in dirty price between one step and the next, so the three add up to the total exactly. A coupon paid during the period is added as cash and earns nothing afterwards.

The bill comparator buys a 91-day bill at the 3-month par yield, values it at the curve's yield for its remaining life, and at maturity reinvests in a new 91-day bill on the first date with data.

## 5. Scoring a probability call

For probabilities `p_i` over outcomes `i`, with the outcome that happened marked 1 and the others 0:

```
Brier score = sum of (p_i - outcome_i)^2      0 is perfect, 2 is the worst
log score   = ln(p of what happened)          0 is perfect
```

The page also shows the same scores for the baseline recorded with the call and for equal odds.

## 6. Limits

- **Par yields are not the note's own yield.** A par yield is the yield of a par bond of exactly that maturity. The aged note is valued at the par yield for its remaining maturity. The error is small while its coupon is close to that yield, and grows if yields move far from the entry level.
- **Straight-line interpolation.** The Treasury fits a smoother curve, so a straight line between two published points can sit a little off the true par yield. Only six maturities are stored.
- **Close-to-close marks.** Entry and valuation use the Treasury's end-of-day rates, with settlement on the same day.
- **No frictions.** No bid-ask spread, fees, tax or financing.
- **Reinvestment.** Coupons are held as cash.
- **One hypothetical position per call.** The marks describe a par note bought on the entry date. They are not the returns of an actual account.
