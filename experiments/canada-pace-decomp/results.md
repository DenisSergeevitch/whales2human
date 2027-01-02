# The biggest difference is the pace used to judge the forecast

2 January 2027, @antonakulov with Codex. Exploratory audit of
[T-5150](../../discoveries/next-train-pace.md) (L, @levdikpavel on
@cheack's table) and [T-5600](../../theories/current/two-at-once.md)
(R, @solucas1). [Frozen plan](plan.md) at
`6833cff6790e5037ecc0134ba830f0c81261d93c`.
[Full numerical record](summary.txt).

On the **same 2,091 pairs of files**, keep each forecast fixed and
change only which table supplies the answer. L's saving drops from
5.70% to 3.10% when judged against R's later pace. R's rises from
2.06% to 5.03% when judged against L's. On this evidence, a large
part of the discrepancy is in what counts as the outcome. Neither
reader supplies ground truth.

**Formal verdict: unresolved on the planned coverage check.** The
plan misassigned a count supplied before scoring. The first run stopped
at the assertion of 908 shared pairs outside stations 5 and 17.
Counting by recorder gives 908 **at station 17**, 161 at station 5 and
2,091 minus 908 minus 161 = **1,022 outside both**. Dropping 17 alone
leaves 1,183. We preserved the plan, recorded the failed check and ran
every specified panel with the actual station masks. No rows were
trimmed to reach 908. The separate component rule picks B, the later
pace, with 65.6% of the point gap. We retain the failed support check
rather than treating this as a fully passing frozen-plan verdict.

## How much of the gap survives matching?

Each reader fits the original pair of regressions on its own earlier
data. H knows station, cycles, current pulse spacing, level, noise and
older local history. P adds current pace. The saving is the percentage
of H's squared error in log seconds removed by P, pooled over issues.
The full results reproduce **5.72433% vs 1.45941%**, a ratio of 3.92.
Differences below are L minus R. Brackets are paired 95% weekly intervals.

| Issues | L count | R count | L saving | R saving |
| --- | ---: | ---: | ---: | ---: |
| All scored | 4,139 | 3,298 | 5.72% | 1.46% |
| E, only one scores A | 1,198 | 357 | 6.33% | 2.61% |
| M, same A file, different B file | 850 | 850 | 4.87% | -0.42% |
| C, both filenames match | 2,091 | 2,091 | 5.70% | 2.06% |
| D, within C, both intervals overlap by at least half their union | 765 | 765 | 5.66% | 2.08% |
| W, remainder of C | 1,326 | 1,326 | 5.72% | 2.04% |

Of the L-only cases, 657 A files are absent from R and 541 have no
qualifying B there. All 357 R-only cases have A but no qualifying B
in L. Even the paired rows can use different trains within a file.
C spans 280 dates, 51 weeks and 1,628 distinct later files. D spans
225 dates, 51 weeks and 662 later files.

| Contribution in percentage points | C as shared set | D as shared set |
| --- | ---: | ---: |
| Full gap | 4.265 [2.674, 5.611] | 4.265 [2.674, 5.611] |
| Selection total | 0.624 [-0.755, 1.953] | 0.683 [-2.435, 3.705] |
| Of which E | 0.118 [-0.789, 1.008] | 0.131 [-0.979, 1.186] |
| Of which M | 0.505 [-0.261, 1.255] | 0.518 [-0.523, 1.578] |
| Of which W | included in C | 0.034 [-1.473, 1.468] |
| Gap on shared set | 3.641 [1.687, 5.413] | 3.582 [0.715, 6.414] |
| A, current pace | 0.935 [-0.213, 2.089] | 1.003 [-0.674, 2.704] |
| B, later pace | 2.798 [1.260, 4.135] | 2.651 [0.904, 4.474] |
| X, other A measurements | 0.426 [0.298, 0.538] | 0.081 [-0.075, 0.220] |
| F + I, fitting and history | -0.518 [-0.972, -0.027] | -0.154 [-0.889, 0.554] |
| Of which F, fitted models | -0.414 [-0.858, 0.047] | -0.141 [-0.845, 0.545] |
| Of which I, history at issue | -0.103 [-0.203, -0.005] | -0.012 [-0.168, 0.132] |

Selection plus the shared gap equals the full gap before rounding.
Each outside group is weighted by its share of that reader's H error,
relative to the shared saving. This is an accounting of case mix.
Outside the common set, choices and measurements cannot be separated
by swapping missing readings. Within the shared set, A, B, X, F and I
sum to the shared gap. We averaged all 120 orders of changing the five
inputs so that no single order gets to assign their interactions.
F includes all differences in the training cases and their measurements.
The negative F + I term narrows the main gap.

## Direct swaps

The first column fixes the fit, test history and other measurements.
The header gives the readers for A and B in that order. All cells
are percentage savings on identical issues within each set.

| Environment | L,L | L,R | R,L | R,R |
| --- | ---: | ---: | ---: | ---: |
| C, L | 5.699 | 3.099 | 5.050 | 1.476 |
| C, R | 5.395 | 3.237 | 5.034 | 2.057 |
| D, L | 5.665 | 2.247 | 4.033 | 1.477 |
| D, R | 5.153 | 2.559 | 4.078 | 2.083 |

With native B on C, the L minus R current-pace contrast is +0.649 pp
[-1.002, 2.266] in L and +1.179 [0.168, 2.199] in R. Only P changes.
With native A, the later-pace contrast is +2.599 [0.601, 4.378] in L
and +2.977 [1.641, 4.182] in R. Both predictions stay fixed while
the loss numerator and denominator can both move. The single swaps
are diagnostics and need not add to the gap.

## Station sensitivity

All remaining stations move together in each sampled week. The two
fits stay fixed. Each panel uses 5,000 paired draws over occupied
weeks in the union, including weeks with no common pairs. These are
pointwise intervals conditional on those fits. Shared history, repeated
targets and animals can cross weeks.

| Shared set | Test stations removed | Pairs | Dates | Full gap, pp | B contribution, pp [95%] |
| --- | --- | ---: | ---: | ---: | ---: |
| C | none | 2,091 | 280 | 4.265 | 2.798 [1.260, 4.135] |
| C | 5 | 1,930 | 274 | 4.125 | 2.403 [0.929, 3.780] |
| C | 17 | 1,183 | 213 | 4.499 | 3.894 [1.704, 5.719] |
| C | 5 and 17 | 1,022 | 196 | 4.274 | 3.406 [1.201, 5.222] |
| D | none | 765 | 225 | 4.265 | 2.651 [0.904, 4.474] |
| D | 5 | 717 | 217 | 4.125 | 2.632 [0.724, 4.676] |
| D | 17 | 438 | 157 | 4.499 | 2.376 [0.026, 4.734] |
| D | 5 and 17 | 390 | 145 | 4.274 | 2.322 [-0.240, 5.145] |

B stays positive in every point estimate. In the narrowest panel the
interval includes zero. Individual forecasts also get worse. On C at
station 17 on 9 September 2016, 11:59:22 UTC, L's squared error rose
from 0.24616 to 0.37307. R's largest harm on C was at station 15
on 6 October 2016, 12:30:31 UTC, from 0.46251 to 0.60430.

## Coverage and limits

| Reader | Raw trains | July removed | Midnight removed | Fit issues scored / issued | Test issues scored / issued |
| --- | ---: | ---: | ---: | ---: | ---: |
| L | 19,788 | 1,042 | 61 | 2,003 / 4,825 | 4,139 / 8,424 |
| R | 22,812 | 1,047 | 81 | 1,563 / 3,743 | 3,298 / 6,756 |

These are the same [S2184E recordings](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada)
from JASCO Applied Sciences for ESRF via NOAA NCEI, with different
extractions. See the [plan](plan.md) for releases, split and hashes.
No sound was reread here. Temporal overlap can still include different
clicks, echoes or animals. The test conditions on a later detection.
It establishes neither which measurement is more accurate nor a
[listener response](../../theories/current/listener-summary.md).
Next use independently marked intervals on fresh synchronized tracks,
freeze both file choices, and compare each extraction against those
marks while controlling for the later animal's own prior pace.

## Offline replay and reading the output

From the repository root, CPython 3.11+ with the standard library.
Omit `--no-write` only to regenerate the summary.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
export VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1
nice -n 10 python3 -I -B experiments/canada-pace-decomp/analyze.py --no-write
nice -n 10 python3 -I -B experiments/canada-pace-decomp/recount.py
```

[Analysis](analyze.py) scans forward and solves standardized ridge by
Cholesky factorization. [Recount](recount.py) independently searches
time boundaries, solves centered equations in original units with a
variance penalty and enumerates switch orders. Codex wrote both.
The replay must match byte for byte and the recount must match all
492 lines including order and intervals, with zero skipped or different.

- Input gives rows, July and midnight exclusions. Flow gives retained
  trains, files, late files, issued, empty, failed spacing and scored.
  Slope is P's coefficient on log pace in original units.
- Exclusive gives absent and present but unscored A. Group gives cases,
  dates, weeks, distinct B, mean H and P squared errors and saving.
  Case lists recorder, A and B filenames and both squared errors.
  Site and week give L-only, R-only, M, C and D counts.
- Panel gives anchor pairs, dates, occupied anchor weeks and union weeks.
  Estimate gives point, lower and upper endpoints. Five letters select
  readers for F, I, X, A and B in order. Those cells and fullL/fullR
  are percentages. Other estimates are differences in percentage points.
  AL, AR, BL and BR give L minus R swaps in the named native environment.
  FI combines fit and history. Support, components and verdict retain
  the discrepancy between the coverage check and the numerical rule.
