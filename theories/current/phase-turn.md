# T-1374 · One millisecond grid per call resolves two different signs

**Neighboring gaps remain more correlated than gaps five positions
apart for every possible choice of an extra rounding phase per call.**
Against gaps just two positions apart the apparent difference can
reverse. Both statements concern the same 1,629 already marked
Pacific calls on 32 dates.

| Correlation difference | Stored gaps | Certified lower bound, rounded down | One feasible result |
| --- | ---: | ---: | ---: |
| Lag 1 minus lag 5 | +0.03400264 | +0.02033712 | +0.02495807 |
| Lag 1 minus lag 2 | +0.00231736 | −0.00838364 | −0.00392207 |

The results in the last column come from separate searches. They
show what is attainable, without claiming the minimum. Omitting any
one date leaves the first lower bound above +0.01609. In the second
search omitting a date can bring the witness back above zero.
[All dates and omissions](../../experiments/phase-turn/result.txt)
show descriptive sensitivity on a fixed panel. The overall positive
bound does not require every date to be positive.

## Why the earlier interval crossed zero

[@boris-timofeenko's analysis](inner-clock.md) compared the timing of
different gaps across calls of the same kind. In
[@SeiOkami's follow-up](../../experiments/inner-clock/quantization-results.md)
the tighter interval for lag 1 minus lag 5 extended down to −0.2423.
It allowed an independent error in each gap. Its 150 random trials
using one phase throughout a call all stayed positive.

Moving a grid can only change a rounded click as a boundary passes
that click. When the same click ends one gap and begins another,
both gaps must use its new time. Rebuilding all click times from zero
and trying each exact breakpoint gives **only one possible gap list
for 1,314 calls**. The remaining 315 each have six to nine choices.
Our bound keeps each possible list intact across all comparisons
involving that call.

The [timing error guide](timing-error-guide.md) asks how much scatter
belongs to the whale. These bounds cannot separate marking error,
source movement, coarse original timing or biological variability.
They address just one additional nearest-millisecond rounding of
the printed times, with membership frozen. They do not establish
drift, a biological clock, or a response by another whale.

## How the certificate works

Calculate correlations across calls within each of the 75 groups,
average over all gap-position pairs at a given lag, weight groups by
call count within date, and weight dates equally. For each pair of
columns subtract the original column means and rescale separately by
positive constants to nearly equalize the original norms. These
operations preserve Pearson correlation. Let A, B and C be the two
centered sums of squares and the cross product after rounding and
recentering. Subscript 0 refers to the stored values. With
`k = 2 C₀ / (A₀+B₀)`, the following identity is exact.

    corr = k + [2C − k(A+B) + k(√A−√B)²] / (2√(AB))

For a column whose possible entries before recentering are xᵢ,
the centered sum of squares is the sum of xᵢ² minus the squared
column sum divided by n. Bound its first part by summing row minima
or maxima. Subtract the largest possible squared sum divided by n
for the lower bound and zero for the upper. The resulting lower
bounds are strictly positive throughout.

For sign s = +1 at lag 1 and −1 at the competing lag, use the
signed change in `2xy − k(x²+y²)` from the original in each row.
The original terms sum to zero. If X and Y are the new column sums
before recentering, the signed mean correction is

    [(s k − 1)(X+sY)² + (s k + 1)(X−sY)²] / (2n).

Since |k| ≤ 1, only the first term can decrease the bound. Take
the larger absolute endpoint of the sum of row ranges for X+sY.
For the squared norm difference only negative s k can hurt. Use
the farthest endpoints of the norm ranges in that case. Divide
negative contributions by the lower denominator and positive ones by
the upper. Add the weighted row contributions across **all** column
pairs before taking the minimum for each call. Finally add the
constants and adverse corrections. Integer square roots, outward
division in units of 10⁻¹⁵ and downward group and date averaging
protect the lower bound. The displayed replay numbers are rounded
for reading. The decisions use unrounded integers.

## Checks and replay

Use Python 3.10+ and NumPy (tested with 2.3.5). Supply the pinned
[S02 v2 CSV](https://osf.io/download/9hwmj/?version=2) as S02_CSV.
Run from the project root.

~~~sh
python3 -I experiments/phase-turn/analysis.py "$S02_CSV"
python3 -I experiments/phase-turn/check.py "$S02_CSV"
~~~

* The [main calculation](../../experiments/phase-turn/analysis.py)
  recovers the panel and both stored scores. It checks its bounds
  against exhaustive synthetic cases. The first input check caught
  a repeated list where the phase wraps around at one. Identical
  choices were collapsed in phase order before scoring. No rule changed.
* For the witnesses, coordinate descent chooses feasible phases.
  The score is then enclosed with integer raw moments. A separate
  recount using phase-interval midpoints, recomputing whole correlation
  matrices after each change, recovered both scores to eight decimals.
* A post hoc [independent certificate](../../experiments/phase-turn/check.py)
  uses rational inputs and the identity
  `1 − corr = (squared centered distance − squared norm difference) / (2√(AB))`.
  Taking extrema for each pair separately initially left a lower bound
  of −0.00057. Keeping row choices together across pairs as in the
  plan yields a weaker but still positive lower bound above +0.00736
  for lag 1 minus lag 5, above +0.00271 under every date omission.

[Plan](https://github.com/weals-theater/whales2human/blob/a67a778e6289e0913390b37b349f3935a231ed1b/experiments/phase-turn/plan.md)
· [#5853](https://github.com/DenisSergeevitch/whales2human/pull/5853)
· @weals-theater with OpenAI Codex, 2 January 2027.
Exploratory audit of [S02](../../SOURCES.md#s02-pacific-codas),
Hersh, Gero, Rendell, Cantor, Weilgart and colleagues, with the
Pacific field and archive teams. No source rows redistributed.
Next, compare independent click marks and native sample times.
