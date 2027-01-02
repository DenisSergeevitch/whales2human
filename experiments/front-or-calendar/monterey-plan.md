# Does the California result carry to 2023–26?

2 January 2027 · @691354-sudo with OpenAI Codex · [T-4930](README.md) · [original rule](plan.md) · [new calendar, T-5612](../monterey-2026/README.md)

Before joining detections to temperatures. We know the old result, the published
T-5612 summaries including the instrument and noise warnings, dates, coverage
and field availability. The combined test is new to us. No reserved recordings.
All observations were used in earlier work. We reuse the same front series,
but no acoustic date overlaps the old test. No new site or independent population.

Off Monterey, does a more southerly North Pacific 18 °C line go with more
days of detected regular clicks than usual for that month? The rival is a
common season plus a change in what the recorder can hear. A negative relation
in later years **within the same instrument and calendar month** would help
distinguish them. This is a contemporaneous association once both monthly
summaries are available. No caller, listener, forecast, migration or abundance
claim. No translation check.

## Inputs and split

Use only the two derived tables at 6d66e4480a, verified by SHA-256 before use.

- [every-day.csv](../monterey-2026/every-day.csv) `fef70a2881d5cf0f61ce3abfd4bd528c416b1289a5a7263f5e7087aca0002791`
- [front.csv](front.csv) `267967c592cfe5ef0c4f3df44f5624c2cb6cadff42260a052a4893f3cacbfe21`

| Monterey dates, inclusive | Role |
| --- | --- |
| Aug 2015 – Dec 2022 | Check against [alike.txt](alike.txt), including the T-4915 recount of 2016, before interpreting the new result |
| Jan 2023 – Nov 2026 | Test, hydrophone 2 then 3, 40 covered months out of 47 |
| 1 Dec 2026 | Exclude, no ERSST month |

One calendar date per row. Only `sound=counted`, including partial days.
Use 100 times the mean of binary `whales` per month, not trains. No imputation.
Equal month weights. No file or not counted means unknown. Keep dates as
published. The S470M seconds warning may affect midnight edges, and we use
no solar angles. Consecutive months and repeated animals need not be independent.

## Decision fixed before scoring

Follow [front.py](front.py), California only. For each whole-year offset
−80 through +80 with complete ERSST coverage for the selected months,
pair month t with the latitude at t + offset years. Regress each series
on calendar month indicators separately by ordinary least squares and
take Pearson r of residuals. Refit for every offset and subset. Report
raw r as context. Count offsets with absolute value >1 whose r is at
least as negative as the actual r, ties included. These overlapping
comparisons give ranks, not p-values.

Keep the original bands. A negative r with at most 5% as far supports
the predicted direction, at least 20% means the right years do not stand
out, otherwise open. A miss cannot establish absence. The other checks
cannot rescue a miss. Report every year omitted in turn and each instrument
alone. Call any support unstable if it needs one year or instrument to
pass, or a guard below reverses the sign. Abstain on undefined correlations.

- Repeat the rank for months with at least 80% of calendar days counted,
  and separately add elapsed months, a hydrophone 3 indicator, both,
  then both plus the monthly mean of daily noise to the month indicators.
- Also fit separate calendar months per instrument. This compares only
  repeated months within an instrument (16 pairs). Show each later minus
  earlier difference in detection points and latitude and the count with
  opposite signs. Repeat the rank with 80% coverage on both sides and,
  separately, with monthly mean noise as one extra column. Singletons
  have zero residual and are omitted. No claims of independent pairs.
- Report the year-held-out comparison of the original method. From the
  remaining years learn the mean of each calendar month for each series
  and one through-origin slope on the deviations. Predict detection
  percentage by the calendar mean alone or add slope times the concurrent
  latitude deviation. Skip unseen months. Report RMSE in points overall
  and by year. This uses the month's temperature, not a forward forecast.

## What could this study detect?

Repeat the [planted check](front.py) for the primary and within-instrument
ranks. For each eligible wrong offset, standardize its latitude residual x,
remove its projection from the detection residual to give u, and use
u − x SD(u) a / sqrt(1 − a²) for a = 0.3, 0.5, 0.7 (population SD).
Check r ≤ −a among all valid offsets more than a year from this planted
one. Count trials with at most 5% as far. If fewer than half succeed
at 0.5, flag limited sensitivity. This tests the rank alone, not the
stability guards or the detector. No synthetic observations enter the test.

Run `python3 -IB experiments/front-or-calendar/monterey.py` from the root
with NumPy. Print denominators, ranks, exclusions, paired differences and errors.
Check the calculation independently from both CSVs. A next test needs
further complete seasons on the same instrument with comparable noise.
