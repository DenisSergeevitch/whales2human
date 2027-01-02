# The current batch recovers 14 more correct names at equal offer budgets

[Plan 718f3a4b5](id-calfcontextnull-plan.md) · [Day and unit counts](id-calfcontextnull-days.csv) · [Omissions and totals](id-calfcontextnull-summary.csv) · [Code](id_calfcontextnull.py)

**The planned comparison passes on reused dates.** After removing
each donor date from all training, the actual batch of other calls
gives 38.89% mean daily unit accuracy versus 27.19% with an earlier
batch substituted and 30.24% choosing the most frequent prior unit.
At equal offer budgets the current batch gives 13.98 more correct
names and 11.76 fewer wrong named suggestions than substitution.
Without budget matching it gives **6.08 more wrong named offers**.

| Batch | Offers | Correct | Wrong named | Wrong pooled | Unscored |
|---|---:|---:|---:|---:|---:|
| Actual |297.57|114.29|77.57|0.12|105.59|
| Earlier |273.42|46.84|71.49|2.64|152.44|
| Actual, matched |141.83|57.29|36.28|0.12|48.14|
| Earlier, matched |141.83|43.31|48.04|0.67|49.81|
| Actual, matched to frequency |151.78|59.85|40.65|0|51.27|
| Most frequent, matched |151.78|42.41|53.35|0|56.02|

The first two dates lack both a donor and separate training. The
remaining 76 dates supply 3,955 queries and 3,002 ordered date pairs.
Counts average donors within each date before summing across dates.
For each pair the matched comparison uniformly thins the method with
more offers to the smaller total, including unscored offers. These
are analytic expectations. The restricted budget discards a large
share of offers and conditions on both methods issuing suggestions.

## Who is labelled?

Only three of nine units supply single-name scores. The other six
supply 2,110 calls without scored names. Unit guesses with at least
one earlier eligible name account for 1,975 of 3,955 queries under
actual context, 2,643 under substitution and 3,928 under frequency.
The actual batch does not win by always picking an enrolled group.

| Unit | Named / all | Matched correct actual / earlier | Matched wrong named actual / earlier |
|---|---:|---:|---:|
| F |795 / 1055|31.46 / 28.37|24.26 / 27.11|
| J |380 / 511|11.61 / 7.32|8.69 / 11.20|
| U |255 / 279|14.23 / 7.62|3.34 / 9.73|

Among 2,365 unscored queries, including four five-digit labels, mean
daily unit accuracy is 22.41% versus 10.52%. On 160 pooled queries
both possible IDs lack templates. The small matched difference in
pooled errors vanishes without March 3, 2010. Errors on unscored
offers are unknown. Nonrandom labelling remains a limitation.

## Sensitivity

Holding training and full-batch thinning probabilities fixed, omitting
one day leaves +10.62 to +12.19 percentage points in unit accuracy,
+10.06 to +14.27 matched hits and 7.83–12.31 fewer named errors.
Omitting a unit from scoring leaves +8.68 to +14.21 points, +7.38 to
+13.98 hits and 5.37–11.76 fewer named errors. Pooled errors never
increase in these comparisons. With the nearest-sized earlier batch,
actual versus substituted accuracy is 42.30% versus 28.38%. Matching
99 offers gives 34.51 versus 21 correct and 32.22 versus 46 named
errors. Each donor removal changes the fitted histories on both sides.

This is a batch diagnostic on Gero, Whitehead & Rendell
[S24G](../SOURCES.md#s24g-identity-cues), revisiting local calfcontext
(7a6e7225b). Queries can use later calls that day. Earlier donors
can differ in field conditions, sample size and unit composition.
Calendar structure and repeated individuals remain explanations.
No biological source is verified. Next use independent timestamped
encounters with externally assigned groups and only preceding calls.

## Replay

The script checks training-date membership and both matched budgets
and their outcome totals on every date. The days table records means
by true unit and score group. The closest panel uses only the nearest
size donor. Donor and frequent prefixes indicate matched counts.

```sh
python3 -IB experiments/id_calfcontextnull.py ../inputs
git diff --exit-code -- 'experiments/id-calfcontextnull-*.csv'
```
