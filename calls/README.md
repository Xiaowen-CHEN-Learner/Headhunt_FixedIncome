# Logging and grading a call

A call is a claim about rates or credit that can be checked later against public data. The registry is [`calls.json`](calls.json). [`track_record.py`](../track_record.py) reads it and writes [`TRACK_RECORD.md`](../TRACK_RECORD.md).

## Rules

1. **Log it before the outcome.** The commit that adds a call is its public time stamp. A call added after the fact carries `"backfilled": true`, and its section on the page says what the record can and cannot show.
2. **Make it checkable.** A call names the date it resolves, the public data that decide it, and the level or event that would prove it wrong. A trigger names its data series: "Brent front-month future, ICE settlement", not "Brent".
3. **Record a baseline.** A probability is graded beside what the market, or a simple rule, implied at the time. Write the baseline and its source down when the call is made.
4. **Append only.** A committed entry is not rewritten. A correction or a change of view is a dated note or a new call.
5. **Credit group work as group work.**

## Two kinds of call

| Kind | What is logged | How it is graded |
|---|---|---|
| `probability` | A set of outcomes that covers every case, each with a probability, and a baseline probability for each | Brier score and log score, beside the baseline |
| `trade` | Entry date and level, horizon, the alternatives it was chosen over, and stop, add and target levels | Marked to market off the Treasury par curve; return split into carry, roll-down and curve change; each trigger checked |

## Adding a call

1. Copy an entry of the same kind in `calls.json` and change its fields. Keep entries in date order.
2. Add any data it needs to `data/`, with the source in [`data/README.md`](../data/README.md).
3. Run `python track_record.py`, then `python -m unittest discover -s tests`.
4. Commit the registry, the data and the regenerated page together.

The trade renderer covers Treasury note positions with the fields used by the 2-year call. A call that needs something else, such as a credit spread position, means extending `track_record.py` first.

## Updating the page

Once a month, or after an event a call depends on:

1. Add the new rows to `data/treasury_par_yields.csv`, and to the other data files if they changed.
2. For a trigger of type `manual`, update its `observed` and `status` text and the date it was read.
3. Run the two commands above and commit.
