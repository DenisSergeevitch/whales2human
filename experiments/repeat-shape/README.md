# T-3789 · Repeating shape after removing tempo and tilt

[Result, dates and exclusions](../../theories/failed/repeat-shape.md) ·
[First plan](https://github.com/weals-theater/whales2human/blob/8b2f31efdb18c9b917b8248b50d0f3087c5b934a/experiments/repeat-shape/plan.md) ·
[Post hoc question](edit-plan.md) · [PR #3789](https://github.com/DenisSergeevitch/whales2human/pull/3789)

Performed by: @weals-theater with OpenAI Codex. Codex selected the
comparison, wrote the code and checked it by separate calculations.
These are computational checks on the same rows. No new recordings.

## Replay from the repository root

Tested on Python 3.12.16 and NumPy 2.3.5. Save the original bytes of
[the retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as `../S19A.csv`. See [S19A](../../SOURCES.md#s19a-retagged-deployment)
and the [three digests](plan.md#inputs-known-before-scoring). Use the
checked-in [S06](../../SOURCES.md#s06-depth-and-posture) attachment
bounds and [pair list](../../tools/coda-pairs.md) as supplied. No other
input, fitting step or network request. Do not redistribute the source CSV.

```sh
python3 -I experiments/repeat-shape/test.py
python3 -I experiments/repeat-shape/score.py ../S19A.csv
python3 -I experiments/repeat-shape/recount.py ../S19A.csv
python3 -I experiments/repeat-shape/edits.py ../S19A.csv
python3 -I experiments/repeat-shape/dual.py ../S19A.csv
```

Expect an exhaustive check on two toy runs, 635 pairs and 539 scored
triples, best saving 0.47434%, a second reading with the same counts
and losses, and two ways to verify the post hoc minimum of 193 changes.
[recount.py](recount.py) uses the displayed dates instead of computing
them from the tag day, traverses the cross-tag graph afresh and fits
a line directly to each four-gap prediction error. This works because
subtracting the fitted line is a linear operation. [score.py](score.py)
instead takes two orthonormal contrasts of each call before forecasting.

## A bound for any common weight

For three vectors A, B, C define d = B − A, e = C − (A+B)/2.
Averages here are within date, then across dates. Put L = mean squared
length of e, D = mean of 2 e·d and Q = mean squared length of d.
The error at weight 1/2 + t on B is exactly L − tD + t²Q.
For the primary score L = .0070176150, D = .0011299168 and Q = .0095886640.
The best t in [0, 1/2] is .0589194. The formula works for other vectors
with squared loss, provided the same weight applies to every coordinate
and every row. It bounds this sample, not generalization.

## A single decision for every reused call

One changed click moves adjacent gaps in opposite directions. There are
seven versions of a call, including no change. For each version triple
and each t, score **margin** = tD − t²Q − .05L, recalculating all three
terms on the changed calls. A positive margin clears 5%.

Within a run keep the highest summed margin ending at each pair of
versions. To append a third version, add this triple's margin to each
compatible prefix and maximize over the oldest version. Start afresh
after a break, carrying the running total. A cap requires an extra index
for the number of changed calls. Charge a call only as it enters. The
[tests](test.py) compare both recurrences against exhaustive enumeration.

Between grid points spaced h apart, any one assignment's margin exceeds
its linear interpolation by at most Q h²/4. Bounding Q by the average
of the largest triple-specific squared lengths of d gives .014225949
rounded up. This bounds **all** assignments, including any that win
only between grid points. The first grid used h = 1/64.

| Allowed changes | Range of D | Best grid margin | Upper bound, rounded up |
| --- | ---: | ---: | ---: |
| None | +.001130 to +.001130 | −.000317717 | −.000316848 |
| At most one call per date | +.000699 to +.001608 | −.000285930 | −.000285062 |
| Any number of calls | −.002510 to +.004635 | +.000186335 | +.000187204 |
| Separate choices per triple, even on the same call | −.004820 to +.007188 | +.000869753 | +.000870622 |

The last row deliberately forgets the links. It overstates the possible
margin by more than fourfold.

## Post hoc minimum, with two certificates

[edits.py](edits.py) carries the exact total edit count across dates.
The first grid gave 192 to 194. At h = 1/128 the upper bound through
192 edits is −1.629 × 10⁻⁷. A path with 193 changes at t = 25/128
gives +4.151 × 10⁻⁷. Its baseline is .0070418266, its forecast
.0066893202, saving 5.005895%. In chronological order of the ten
scored dates the changes number 3, 15, 19, 23, 46, 12, 25, 27, 10, 13.
Absolute comparisons use 10⁻¹² slack in floating point. For mean log gap,
even minimizing the 75% rule's saving with no cap on changes leaves
+.0001888382 squared log units.

[dual.py](dual.py) uses the second reading and works backwards. Add
λ(192 − k) to the margin of every path with k changes. Any λ ≥ 0
gives an upper bound on margins achievable with k ≤ 192. With λ =
7.9 × 10⁻⁷ (chosen after the search), the grid maximum plus the
interpolation allowance is −1.578 × 10⁻⁷. Its maximizing grid path uses
193 edits and, removing this adjustment, gives the same positive
margin as above. The second check needs no edit-count dimension.
