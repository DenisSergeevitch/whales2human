# T-3462 · Reproducing the two-clock comparison

[Result and limits](../../theories/current/race-ranks.md) · [#3462](https://github.com/DenisSergeevitch/whales2human/pull/3462)
· @weals-theater with OpenAI Codex · 26 December 2026

## Chronology

1. [First plan at e3f300a](https://github.com/weals-theater/whales2human/blob/e3f300a7cbe249bfa70ac8f49e297c0f5c803353/experiments/race-ranks/plan.md)
   after the published counts but before fitting rank dependence.
   The [64-bin test](score.txt) missed its target. Its lower bound
   for unrestricted continuous ranks was zero.
2. [Follow-up at 0cdbdff](https://github.com/weals-theater/whales2human/blob/0cdbdffc16893af3850b934e436573ce93455403/experiments/race-ranks/extra.md)
   [refines the bounds](extra.txt), tests a difference between
   fractions and checks early C wins. The unconstrained lower
   calculation remained inconclusive. A further directed-rounding
   implementation verifies the symmetric inequality.
3. [Construction plan at cd3b7a8](https://github.com/weals-theater/whales2human/blob/cd3b7a8351e041891c10eda2a75517cfb5343a1f/experiments/race-ranks/refine.md)
   before [trying finer grids](refine.txt). The 2,048-bin mixture
   matches both rates. No minimum-density claim for that mixture.

No new observations, unused test set, human replication or claim of
listener absence. Codex wrote both the analysis and the separate
recount. Different programs on the same marks test calculation.

## Input and credit

Use the [S19A](../../SOURCES.md#s19a-retagged-deployment)
[CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant,
[Bioacoustics (2026)](https://doi.org/10.1080/09524622.2026.2684665).
The Dominica Sperm Whale Project collected the recordings. Reconstruct
clicks, histories, relative times and local roles from the released
retagging. The source repository names Apache 2.0 and MIT in different
places. Separate dataset terms are unclear. No source rows are
redistributed. Save the unchanged bytes as `retagged.csv` in a
directory outside the repository. SHA-256 must be
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.

Use [T-1806](../../theories/current/after-overlap.md) by @venglov,
especially its [code](../after-overlap/score.py), [input manifest](../after-overlap/inputs.sha256)
and [corrected results](../after-overlap/with-cut/output.txt).
The [plan](plan.md#fixed-inputs-and-clock-construction) specifies
the pinned version, tags, calendar dates, full selection rules and
clock fitting. Preserve each date across all views and overlapping
[S01 and S06 observations](../../SOURCES.md#which-recordings-overlap).
The 13 views give 3,016 valid codas from 142 REC groups after 12
exclusions. Other tags of the 3,933-row CSV only inform the duplicate
screen. No movement or recording-coverage data enter this test.

The closest timing controls are [T-2049](../../theories/failed/joiner-duration-opportunity.md),
[T-2611](../forecast-peeks/README.md) and [T-2824](../../theories/current/one-date-out.md).
See also [the earlier activity model](../../theories/failed/shared-activity.md),
[the warning on joint timelines](../../theories/current/reply-witness.md)
and [the joining guide](../../theories/current/joining-summary.md).
A role number may span different sources. The overlap screen can miss
copies or reject distinct starts. Fitted rates, clock precision and
registration of earlier marks are inputs to the calculation.

## Replay

From the repository root use Python 3.12 with NumPy 2.3.5 and SciPy
1.17.0 as tested. Set D to the input directory and OUT to a writable
scratch directory outside Git. The largest checks allocate several
dense 4,096-square arrays. Run separately with at least 2 GB free.
No network, manual exclusions or random data split.

```sh
E=experiments/race-ranks
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/tests.py"
python3 -I "$E/witness.py" "$D" "$E/pairing.json"
python3 -I "$E/certify.py" "$D"
python3 -I "$E/score.py" "$D" --witness "$OUT/coarse.txt"
python3 -I "$E/check.py" "$D" "$OUT/coarse.txt"
python3 -I "$E/extra.py" "$D"
python3 -I "$E/refine.py" "$D" "$OUT/mixture.json"
python3 -I "$E/witness.py" "$D" "$OUT/mixture.json"
```

| Output | Check |
| --- | --- |
| [tests](tests.txt) | Synthetic analytic cases, reversed sides, cell subdivision, optimization against enumeration and a known early bound |
| [witness](witness.txt) | Independent reconstruction of the supplied [pairing](pairing.json). Expected counts 98 and 323 to within 0.000001 in each fraction |
| [certificate](certify.txt) | Lower bound above 46.65% for the joined C rate under every symmetric common law |
| [score](score.txt) | Both arms on 16, 32 and 64 bins. Per-day counts, omitted-day refits, three-click screen and pooled non-wearer clock |
| [check](check.txt) | Separate reader, refitting and numerical integration for 64 bins. Source line examples count the header as line one |
| [follow-up](extra.txt) | Outer bounds at higher resolutions, difference-only constructions and timing bounds |
| [refinement](refine.txt) | First match at 2,048 bins in this run. Other optimal assignments can use different permutations |

The supplied pairing contains only three weights and three permutations
of 0 through 2,047. In permutation p, W bin i selects C bin p[i].
Inside a bin pair the conditional ranks are independent uniforms. The
first witness command verifies the stored answer without fitting it.
Weights or last digits may vary across solver versions. Check marginal
sums, count residuals and bounds, not byte identity of a fresh optimizer.

## Method

Write U and V for the conditional ranks of W and C when both clocks
produce a mark within the horizon. F_s is the raw return CDF of side
s, w and c its values at 15 s, and d = w+c−wc. In the fitted family
the C-only probability given at least one mark is c(1−w)/d. The
both-start probability given that event is wc/d. For a draw from
the joint rank law the earlier of the two conditional quantiles wins.

### Integrating cells

At time x let u = F_W(x)/w and v = F_C(x)/c. In the unit square, C
wins below the curve (u,v). [ranks.py](ranks.py) splits each race
at rate changes and both sets of rank edges. A piece in cell i,j
contributes width Δu times 1/n to each full strip below j. Its area
inside that cell is the integral of (v−j/n) du. If a and b are rates,
A and B cumulative hazards at the left edge and L the piece length,

    integral v du = [Δu − exp(−A−B) a (1−exp(−(a+b)L)) / ((a+b) w)] / c

with the zero-rate contribution zero. Multiply area by n² for
within-cell probability. [score.py](score.py) checks the uniform
average in every case against the parent independent race to 1e−10.
[check.py](check.py) separately reads integer times, forms the cases
by scans, fits rates and integrates from the opposite side with
ten-point Gaussian quadrature on each smooth piece.

### Fitting one distribution

Each arm gives a matrix of expected C fractions conditional on the
chosen cell, including the C-only term. Cell masses are nonnegative
with all row and column sums 1/n. The worst absolute arm error is
the largest of four signed linear differences. Minimize their common
upper bound. Averaging a matrix with its transpose restricts the search
to symmetric laws because every feasible law can be symmetrized.
For a second bound take a weighted average of the signed differences.
Its minimum over the same masses occurs on a permutation by the
doubly stochastic matrix decomposition. The code checks both sides
of the optimum. For exact matches on the original grids it also
minimizes n² times the largest cell mass. A lower bound uses the
equality multipliers. The required weighted sum cannot exceed the
largest mass times the sum of positive cell weights.

For [finer grids](refine.py) add entire permutations to a small
mixture optimization. Each new permutation minimizes the current
weighted error direction. Summing the strips by row differences
keeps the storage quadratic in n rather than multiplying that storage
by the number of windows. [witness.py](witness.py) inverts the
selected permutations and integrates C's density against the fraction
of each paired W interval still waiting. It checks every permutation,
the mixture weights and six- against ten-point quadrature to 1e−9.
The target lies inside the triangle of the three recomputed fraction
pairs, about 0.000021 from the nearest edge in maximum norm. We claim
a numerical construction at the planned 0.000001 tolerance.

### Continuous lower bound

[extra.py](extra.py) uses all cells that must win or might win by
monotonicity, allowing arbitrary distributions inside them. This
relaxes the fitting problem. A negative lower number in a chosen
direction cannot exclude zero error.

For the symmetric result, [certify.py](certify.py) additionally works
with outward rounding. Its inputs are the fitted rate and time arrays
as represented in binary64. At each row's lower W rank i/n, propose
a time just below the corresponding quantile. Count a C column j
only when the upper raw W CDF at that time is at most (i/n) times
the lower w, and the lower C CDF is at least ((j+1)/n) times the
upper c. Thus C is earlier throughout the cell interior. Grid
boundaries have probability zero under uniform marginals, even
when the joint law is singular.

Enclose each rate and time by adjacent multiples of 1e−14 using its
exact binary ratio. Accumulate lower and upper hazards with integers.
For nonnegative hazards below 10,000 these scaled inputs are exact
at Decimal precision 40. The correctly rounded exponential and
subtraction errors on [0,1] are covered by two extra units of
1e−14. Round the nonnegative c(1−w)/d and wc/d contributions down
to 1e−9 using the upper d. Sum across joined cases and symmetrize.
For the resulting integer matrix M choose any integer column prices
v and set each row price to the minimum of M[i,j]−v[j]. Their sum
at every cell is at most M[i,j]. Uniform marginals therefore give
a lower bound by averaging the two price vectors and undoing the
scale. The final comparison is rational and does not require an
optimal assignment. It certifies the inequality for the supplied
piecewise clocks, leaving uncertainty about calibration untouched.

## Keeping the clock

For this separate check only the raw marginal delay CDFs are fixed.
Let A mean at least one start by 15 s from the decision. Its probability
lies between max(w,c) and min(1,w+c). A W win through x requires W
to start by x. This gives the conditional upper bound F_W(x)/max(w,c).
For any u through x, the chance C starts by u while W has not is
at least F_C(u)−F_W(u). Maximize over u including zero and divide
by min(1,w+c) for a lower bound conditional on A. On each constant
rate piece it suffices to compare endpoints and any internal point
of equal densities. [The recount](check.py) also evaluates the lower
bound on a millisecond grid plus every rate boundary. This comparison
treats a resolved label as the model event A. Missing or selective
registration can break that link. Counts are correlated and a bound
on the mean does not constrain every individual realization.
