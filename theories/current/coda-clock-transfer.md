# Can an early coda clock hold across later recording groups?

T-3278 follow-up - @ivanbaluta - [#4365](https://github.com/DenisSergeevitch/whales2human/pull/4365)
- [Plan before matching](https://github.com/ivanbaluta/whales2human/blob/7dcc08d1ee955ee95179bd54d0a911988e540189/experiments/coda-clock-transfer/plan.md)
- [Code](../../experiments/coda-clock-transfer/run.py)
- [Tests](../../experiments/coda-clock-transfer/test_method.py)

**On 31 March 2015, a line fitted to the first 83 matched codas
predicted all 92 later arrival differences within 100 ms.** Holding
the offset of the second group fixed gave 58/92. The largest
error of the line was 9.39 ms. This passed the exploratory test
on one previously studied pair of recorders off Dominica.

## What the clock predicts

A coda is a short pattern of clicks. If both tags record it, each
tag can list a different time for the first click. We tried to
predict the difference between those times many codas later.

[T-3278](click-copies.md#clocks-label-free-from-codas) estimated
a rate of -5.65 parts per million from 176 links across the day.
It used a five-second screen around the common lag. Here we know
that earlier result but hide lag from the matching rule. The two
lists must agree on click count and on every gap within 2 ms.
Each row must have a unique candidate in the other list before
removing any ambiguous links. Require at least four clicks.
The [plan](../../experiments/coda-clock-transfer/plan.md)
specifies all exclusions. These links can differ from T-3278's.

Split each tag by the three digits in REC after its tag name.
Only compare rows in the same numbered group. Use groups 001 and
002 to fit the difference, 090a time minus 090b time, in seconds.
For a 090b time of t seconds the predicted difference was

```text
1449.8251856 - 0.000005377331 * t
```

Use this line unchanged for groups 003, 004 and 005. All eligible
test onsets followed all eligible calibration onsets by more
than 6,671 seconds on each tag. Predicting the arrival difference
requires a matched pair for evaluation. Matching requires the
whole rhythm. No prediction of another whale's action is made.

| Group | Raw A / B | Eligible A / B | Ambiguous edges | Linked | Reversed B |
| --- | ---: | ---: | ---: | ---: | ---: |
| 001 | 131 / 83 | 131 / 82 | 0 | 35 | 0 |
| 002 | 66 / 69 | 66 / 67 | 0 | 48 | 0 |
| 003 | 13 / 13 | 13 / 13 | 0 | 12 | 0 |
| 004 | 74 / 73 | 73 / 72 | 2 | 49 | 0 |
| 005 | 49 / 57 | 47 / 55 | 0 | 31 | 0 |

Nine of 628 rows failed the eligibility screen. Of the 619 left,
350 were in the 175 links. Reversing the gaps of B yielded no
links, clearing the planned fivefold count comparison. A reversed
rhythm can be less common than a genuine but unrelated rhythm.
This check gives no estimate of the false match rate.

## How far off were the predictions?

Cells give median / largest absolute error in ms. The two constant
comparisons use the median offset of group 002 (1449.76335 s)
and of both early groups (1449.76630 s). Row numbers count the
original header as line one. The same pair gave the largest error
for all three rules in each group.

| Later group | Fitted line | Hold 002 | Hold both | Worst A / B rows |
| --- | ---: | ---: | ---: | ---: |
| 003 | 3.54 / 4.45 | 48.90 / 49.65 | 51.85 / 52.60 | 2152 / 2440 |
| 004 | 6.56 / 9.39 | 93.95 / 100.65 | 96.90 / 103.60 | 2232 / 2519 |
| 005 | 5.67 / 6.22 | 114.65 / 117.95 | 117.60 / 120.90 | 2283 / 2578 |
| Mean of the three medians | 5.26 | 85.83 | 88.78 | |
| Within 100 ms | 92/92 | 58/92 | 54/92 | |

The line had the smaller median error in every test group. In
005 both constants missed all 31 pairs. Leaving out 003, 004
or 005 in turn gave gains of 98.18, 77.17 or 66.37 ms over
holding 002. Omitting each early B excerpt in turn raised the
worst error across refits to 10.14 ms. No refit lacked data.

The first implementation iterated over the nine early B excerpts
with links. After scoring we included the tenth, which had no
links, as the plan requires. That omission reproduces the full
fit. The previous worst error was also 10.14 ms. No rule,
pair or primary score changed.

## Could this set the clocks of another pair?

This is a test within one encounter. All three later groups
share the same early calibration. The group numbers serve as
coarse timing information. The full-day trend was known when we
chose the date. We have no independent WAV boundaries here.
[T-3074](../../tools/coda-pairs.md) found that close interval
matching can miss copies. Near duplicates, shared clicks, echoes
and changing travel times can all affect an apparent rate.
Conflicting wearer credits were never used to name a caller.

These errors apply to the retained pairs. They do not bound
hardware drift, identify the emitter, synchronize a third tag or
validate alignment between sound and acceleration. The
[earlier test of arrival order](click-copies.md) remains open.
Repeat on a separate encounter with repeated independent time
marks and known sound paths. Freeze the line before checking the
last marks against both the independent reference and the calls.

## Replay

Dominica Sperm Whale Project recordings. Maor Assayag, Shane Gero,
Orr Paradise and Roee Diamant [S19A](../../SOURCES.md#s19a-retagged-deployment).
Save the [original CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as retag.csv outside the checkout. The script verifies its digest.
Use Python 3.12, standard library only, with D set to the input
directory. No manual alignment.

```sh
python -I experiments/coda-clock-transfer/test_method.py
python -I experiments/coda-clock-transfer/run.py "$D/retag.csv"
```

Expect six tests, `late links original/reversed 92 0` and
`Decision pass`. A separate implementation using a different
least-squares calculation checked the links, errors and omissions.
