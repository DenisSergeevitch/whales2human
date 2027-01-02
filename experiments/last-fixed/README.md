# T-4279 · A fixed latest call and an exact shuffle comparison

28 December 2026 · Performed by: @weals-theater with OpenAI Codex ·
[PR](https://github.com/DenisSergeevitch/whales2human/pull/4279) ·
[Interpretation](../../theories/current/last-fixed.md)

**[Follow-up to #4389](after.md).** Choosing the largest view
again after ending one S19A record changes a first-position sign.
The primary prediction still fails under exact day resampling.

**The planned joint forecast gain failed.** In an exploratory
one-position check the same forecast can even beat shuffling and
lose to ignoring the order. The distinction matters for comparisons
such as [#4271](https://github.com/DenisSergeevitch/whales2human/issues/4271).
This exercise uses count bands, two separate archives and one
fixed predictor. It makes no claim to evaluate WhaleLM or the
retrained models in that issue.

## Replay

From the repository root with Python 3.12.14 and NumPy 2.3.5,
substituting local paths for the two filenames.

```sh
python -I experiments/last-fixed/last.py S02.csv S19A.csv
python -I experiments/last-fixed/positions.py S02.csv S19A.csv
```

[windows.py](windows.py) verifies the two SHA-256 values in the
[plan](plan.md#two-preselected-panels). Use the exact source bytes.

- [S02](../../SOURCES.md#s02-pacific-codas), Hersh, Gero, Rendell,
  Cantor, Weilgart and colleagues. [Pacific table v2](https://osf.io/download/9hwmj/?version=2).
  Uses click numbers and counts only with date and grouping fields.
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Dominica Sperm
  Whale Project via Assayag, Gero, Paradise and Diamant.
  [Retagged table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Uses counts, starts, durations and grouping fields. Local Whale
  labels enter only the follow-up error breakdown. [T-3074](../../tools/coda-pairs.md)
  [register](../../tools/coda-pairs.csv) SHA-256 after LF normalization
  `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b`.

Both datasets have unclear separate terms. Link only. These dates
are reused and related Dominica S01 material can overlap.
Leave out all records of one calendar date at a time, including
all its locations. Folds use overlapping training sets. A training
date may follow a test date. No prospective interpretation.

## Forecast

[First plan](https://github.com/weals-theater/whales2human/blob/0ea579e69d9cc1bed5a445adf2b25a5fdd5341a1/experiments/last-fixed/plan.md) at 02:14:58 UTC, before computing scores.
Use bands ≤4, 5, 6, ≥7 clicks. For each nine-call window predict
the ninth band. Take training windows with the same band at position
8 and the same histogram over positions 1–7. Require at least two
training dates and two distinct training orders. Give each matching
date total weight one divided equally over its matching windows.
For each target band y define

    D = number of matching training dates
    N_y = sum of weights for target y
    s_i = fraction of older positions agreeing with training window i
    m = sum_i w_i s_i / D
    B_y = (N_y + 1/2) / (D + 2)
    O_y = (N_y + 1/2 + sum_{i with target y} w_i (s_i − m)) / (D + 2).

B ignores older order. O changes each weight by the factor
1 + s_i − m, nonnegative and preserving total mass. Evaluate
G = log₂(O_y/B_y) at the observed target y. Of all possible
reorderings of the query, give each distinct one equal probability.
No reordered row enters the training table.

## Why the extra control

Let P be the mean of O over all those reorderings. With counts h_b
in a bag of size k, the chance of matching training band b at any
position is h_b/k. Each training history has the same histogram.
Its expected fraction of matches is therefore Σ_b (h_b/k)².
The expectation of s_i − m is zero, giving **P = B**.

The mean log score can still fall. At the observed y, write

    T = log₂(P_y / B_y)
    J = log₂(P_y) − mean over shuffles of log₂(O_y)
    gain against individual shuffles = G − T + J.

J is nonnegative by concavity of log. For our primary rule T = 0.
A positive gain against shuffling need not imply G > 0.

For an artificial example, take two matching training dates each
with one window of each of two orders. The older bag has a single
exceptional band, in the first position for one order and the last
for the other. The target differs by order. The aligned target gains
.131245 bits, reversing it loses .144390. Balancing both targets
within each order gives no gain. With the original training and the
exceptional band in a third position both histories match equally.
Combine 100 such ties with one reversal. G = −.001430, J = .001878,
gain against shuffling = +.000448. [last.py](last.py) checks these.

**Implementation correction.** On the first attempt at 02:43:50
the primary identity passed in S02. Applying it also to a control
based on one position failed before printing any field gain.
[Correction recorded at 02:47:11](https://github.com/weals-theater/whales2human/blob/5b654994e95b3e3ab32d6640e49db0c007e78978/experiments/last-fixed/control-note.md), scores at 02:47:44.
A single training position with value b matches at rate h_b/k,
which varies across training records. P can then differ from B.
The control now checks P against the forecast computed from those
expected matches. The forecast, support rules and primary test
are unchanged. For all main conditions direct reweighting of the
matching histories and aggregation by position agreed on observed
probabilities within 10⁻¹¹. The enumerated P passed that tolerance.

## Coverage

**S02.** Of 24,237 calls, 36 lack a full date, one has a year
mismatch. All 24,200 remaining numbers parse, including 3,077 with
a text prefix. No numerical ties within the date, location and
prefix groups. This gives 256 runs on 255 dates, 22,286 windows on
223 dates, with no invalid counts. Number order is catalogue order.
The table cannot establish true time across missing entries.
Ten windows lack two training dates for the primary key, then
5,910 lack two training orders.

**S19A.** Of 3,933 calls, 748 secondary tag views are removed,
none for blank bout. No pair among the 461 registered links survives
on both views. The 3,185 retained calls make 193 groups on 14 dates.
Of 1,952 windows none has an invalid count or nonpositive duration.
Exclude 46 with starts failing strict order, none for adjacent starts
over 30 s apart, 554 where at least one history call has not ended
strictly before the target starts. Of 1,352 eligible windows, 303
lack two training dates, then 606 lack two training orders.

## Primary results

First average by test date, then over dates with scores.
Gains and intervals in bits. The interval uses 20,000 bootstrap
draws of fixed date scores. It cannot account for shared training,
repeated social groups or selection into the catalogue.

| Measure | S02 | S19A |
| --- | ---: | ---: |
| Supported windows | 16,366 | 443 |
| Supported dates / with ≥5 scores | 214 / 207 | 14 / 12 |
| Positive / negative dates | 137 / 77 | 7 / 7 |
| G | +.002973 | +.006717 |
| J | .001651 | .001061 |
| G + J | +.004624 | +.007779 |
| G with unsupported queries scored zero | +.002007 | +.001618 |
| Date range | −.141913 to +.059790 | −.015608 to +.058447 |
| Omit one test date | +.002706 to +.003653 | +.002738 to +.008435 |
| 95% resampling interval | +.000650 to +.005128 | −.002407 to +.017702 |
| Largest share of eligible / supported queries | 8.77% / 3.48% | 45.49% / 50.56% |

Support suffices. S02 misses .005 bits and the S19A interval crosses
zero. **Retire the joint prediction.** On one Pacific date a single
supported query gives the largest loss. On the largest Dominica
date, 224 supported queries average −.000848. All dates in
chronological order print in the replay.

### Stress tests

Fully rebuild training and evaluation. The strict condition requires
consecutive catalogue numbers in S02 and strictly positive gaps
throughout in S19A. The flagged periods are June 1992 through
April 1993 in S02 and the three planned tag suffixes in S19A.
For the latter only the largest date drops.

| Refit | S02 supported, G | S19A supported, G |
| --- | ---: | ---: |
| Omit largest eligible date | 15,797, +.002991 | 172, +.014571 |
| Strict | 15,536, +.003329 | 20, +.001747 |
| Omit flagged | 14,743, +.002617 | 172, +.014571 |
| Nonoverlapping blocks at nine offsets | 1,463–1,633, −.005891 to +.006992 | 7–42, −.029422 to +.012805 |

The last comparison loses most support and changes sign across
offsets. The measurements can depend on overlapping windows.

### Moving the last position too

Use a histogram over all eight calls and weight agreement only
at position 8. Require two training dates and two distinct training
values at that position. The losses for those two requirements are
0 and 5,303 in S02, 213 and 582 in S19A. This gives G = +.031896
on 16,983 Pacific queries, +.000451 on 557 Dominica queries.
On the 16,366 Pacific queries common to both rules, G for latest
agreement is +.034611 vs +.002973 for older order. On the 432
common Dominica queries the corresponding gains are −.004742 and
+.006817. Each comparison uses its own blind forecast.

## Position checks after seeing the main scores

[Follow-up plan](https://github.com/weals-theater/whales2human/blob/17214d447a967bce940985cdb09bf5921fe376b5/experiments/last-fixed/positions-plan.md) at 02:51:04 UTC, scoring at 02:52:12.
The position-seven control and the primary results were already
known. Keep the latest fixed. Weight agreement at each older
position separately. Each column gives gain against the named
comparison. P averages the shuffled **probabilities**. Shuffle
averages their **log scores**. Their difference in these columns
is J.

| Position | S02 B | S02 P | S02 shuffle | S19A B | S19A P | S19A shuffle |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | -0.01555 | -0.00545 | 0.00576 | -0.00361 | -0.00130 | 0.00580 |
| 2 | -0.00873 | -0.00426 | 0.00635 | 0.00602 | 0.01625 | 0.02384 |
| 3 | -0.01267 | -0.00992 | -0.00051 | -0.02349 | -0.01791 | -0.01279 |
| 4 | -0.00509 | -0.00511 | 0.00372 | -0.00592 | -0.01111 | -0.00579 |
| 5 | -0.00822 | -0.00736 | 0.00267 | -0.01494 | -0.00819 | -0.00236 |
| 6 | -0.00401 | -0.00643 | 0.00412 | 0.00523 | 0.00337 | 0.00859 |
| 7 | 0.00271 | -0.00031 | 0.01161 | 0.04071 | 0.03022 | 0.04028 |

For the oldest position in S02, the observed forecast beats
shuffling by .00576 bits yet loses to B by .01555. The seven
probability forecasts average to O because centered similarities
add linearly. [positions.py](positions.py) verifies this on every
supported query. The corresponding individual gains average
−.007368 and +.000571. Pooling probabilities improves those log
scores by .010341 and .006146 respectively.

### What drove the position-seven gain in Dominica?

Eleven positive and three negative dates. Omitting one date leaves
+.03335 to +.04565. The following **retrospective** partitions
keep all forecasts fixed. Labels at positions 7–9 enter only after
prediction. Contribution divides each subset's sum by all supported
queries on that date and averages over all dates. The last column
averages the within-subset means over dates where it occurs.

| Role labels at 7–9 | Windows | Dates | Contribution to G | Within subset |
| --- | ---: | ---: | ---: | ---: |
| 7 and 9 same, 8 differs | 194 | 14 | +.02377 | +.04210 |
| All same | 73 | 12 | +.01444 | +.05741 |
| Only 8 and 9 same | 87 | 11 | −.00169 | +.00994 |
| Only 7 and 8 same | 35 | 9 | +.00304 | +.03246 |
| All different | 54 | 5 | +.00114 | +.02727 |
| Blank | 0 | 0 | 0 | undefined |

Both final gaps are positive on 252 windows over 13 dates.
They contribute +.03593, with +.06925 within the subset.
The other 191 windows span 14 dates and contribute +.00478
with +.00583 within. The program prints intersected groups too.
An apparent return of a role could reflect misassignment or a
missed intervening call. These are local labels, with no test of
a particular listener or causal effect.

### Fixing two positions

Hold positions 7 and 8 fixed with a common histogram of 1–6.
S02 loses 438 for date support then 6,658 for variation, leaving
15,190 queries on 214 dates. G is +.000900 vs +.003889 for the
seven-position method on those queries. S19A loses 428 then 636,
leaving 288 queries on 14 dates. G is +.004838 vs +.004163 on
these common queries. This refit changes which histories qualify.
No follow-up comparison rescues the joint prediction.

The next test needs new timed encounters, checked sources and
independent coverage. These two archives alone cannot separate
older-order information from changes in who calls, timing errors
or a catalogue's conventions.
