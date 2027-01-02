# What precision would separate two overlapping movement responses?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Question before scoring

For the same six anonymous tag schedules as
[#3973](https://github.com/DenisSergeevitch/whales2human/pull/3973),
can we separate a belly-down projection difference of +.012 from
−.012 when responses vary around class curves and the measured sum
has bounded error? The unit is a fraction of gravity. The target is
each scored call's **own** mean contribution in seconds .2 to 5.2
after its last mark, compared across two types. No forecast of a
listener, no observed movement values and no inference about absence,
hearing or a sender. This exploratory measurement check can tell us
what a new calibration would have to resolve. No progress check.

The earlier separate-curve limit (.018447 on the 10 Hz grid) is known.
[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3973#issuecomment-8123308306)
showed that exact repeatability within three classes instead gives
full column rank without noise. We also know the recount of those
ranks and the [previous angle study](https://github.com/DenisSergeevitch/whales2human/pull/4008).
The question here is the boundary with both variation and error.
The optimization argument was developed before numerical scoring.

**Prediction.** With a per-call cap B = .024, allowing individual
deviations and a trace error each up to .0024 will still exclude
hiding that pair of contrasts. One tenth of B is a design point,
not measured precision. Use the .012 resolution from
[#2997](../recheck-belly-projection/plan.md) and B from
[#2251](../../theories/current/date-weights.md). Require the sharp
worst-case error strictly below .012 for the equal-date mean,
at least four of six dates, each leave-one-date-out mean, the mean
without 078a, 085a and 090b (repeat set), and without 061b and 090b
(suspect posture). An attainable .012 defeats that comparison.
Report an unresolved numerical bracket as inconclusive.
Estimate the entire pooled boundary even if the prediction fails.

## Same opportunities

Reconstruct the [S19A](../../SOURCES.md#s19a-retagged-deployment)
schedule from the [pinned CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
Assayag, Gero, Paradise and Diamant using Dominica Sperm Whale Project
recordings. SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
Link only, no row redistribution. Use the existing
[attachment seconds](../behaviour-labels/deployments.csv) associated
with [S06](../../SOURCES.md#s06-depth-and-posture). All dates spent.
No training or holdout. Bind all alternate views and reannotations
to their original date. The intervals below are left closed, right open.

| Date | Tag | Attachment |
| --- | --- | --- |
| 2014-04-16 | sw106a | 9925–30598 |
| 2015-03-02 | sw061b | 0–26738 |
| 2015-03-19 | sw078a | 0–35538 |
| 2015-03-26 | sw085a | 0–34153 |
| 2015-03-31 | sw090b | 0–32423 |
| 2015-04-10 | sw100b | 0–33917 |

Copy the [selection from #3973](https://github.com/weals-theater/whales2human/blob/7b009ef60dc7b0dc709ef020b138540c5793eb33/experiments/roll-separation/plan.md).
Read TsTo as start s, requiring nonnegative finite values. For integer
nClicks from 2 through 41 require positive finite ICI1 through
ICI(nClicks−1) and set end e to s plus their sum. On invalid rows use
positive finite Duration or zero for length and keep only as neighbours.
Trim guy_coda_type. Typed means neither empty nor unknown, na, nan or
unclassified, ignoring case. Score valid typed five-click codas only,
Focal 0, integer Whale ≥ 2 and integer Bout ≥ 0. Drop a scored candidate
if any other row touches [s−.01,e+.01] on that tag. At 10 Hz set
r = ceil(10(e+.2)), b = ceil(10(s−.2))−50. Require sample indices
2b−r through r+49 within attachment. Compare 1+1+3 with other types
in each Tag, Bout, Whale cell containing both. Weight cells per date
by their smaller arm size normalized to sum to one, divide equally
within arms and negate controls. Call these weights c, zero on all
unscored rows. Stop unless 2,452 rows, 84 targets and 34 controls in
20 cells and 17 bouts agree. Keep all 2,452 for possible movement.

Use the review's three classes for every row, in priority order.
Class 0 has label 1+1+3, class 1 is any other typed five-click row,
class 2 is all remaining rows. No inferred identities or cross-tag
clock matching. Last listed arrival stands in for a potential cue.
The .2 s guard is inherited. [Known faults](../../tools/known-faults.md)
include missed surface calls, duplicated clicks, echoes, wrong counts,
attachment errors and changing frames. No interpolation across tags.
Use the dates above instead of parsing months. The 078c and 091a
clock breaks in [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
are outside the panel. Report loss of 061b separately. The model grants
complete coverage of the scheduled response windows including neighbours.
Neither the schedule nor the posture proxy establishes that coverage.

## Two allocations and an estimator

At r through r+49 inclusive each row contributes 50 arbitrary signed
values f. Index a contribution by i, its date and time by t(i) and
its date, class and lag by j(i). For D included dates put
l_i = c_i / (50 D), repeating the call weight across all 50 lags.
Target T = Σ l_i f_i. Observe y_t = Σ_{i at t} f_i + noise_t on the
entire schedule after background subtraction. Allow |noise_t| ≤ ε
independently as a bound, with arbitrary correlations in realized errors.

Require |f_i| ≤ B and range at most 2δ_j within each j. Equivalently
f_i = β_j + e_i, |β_j| ≤ B−δ_j, |e_i| ≤ δ_j. This algebraic center
need not be a class mean. Use the same δ from 0 through B except in
the two class controls below. No slope or distribution restriction.
Compare two allowed allocations producing identical measurements.
Use maximum T at y = 0 as half their largest possible separation,
by taking the half difference in one direction and opposite allocations
in the other. Also seek the best linear estimate Σ w_t y_t. For
q_i = l_i−w_{t(i)} its worst possible error is

    Σ_j (B−δ_j) |Σ_{i in j} q_i| + Σ_i δ_{j(i)} |q_i| + ε Σ_t |w_t|.

Prove equality between the minimum of this expression and the largest
hidden T. Report the estimator as well as the obstruction.

## Calculation and challenges

Use sparse linear programming. For each t enforce
|Σ β_{j(i)}| ≤ ε + Σ δ_{j(i)} over its active contributions.
Bound the attainable local score above for every u in {0} joined
with the distinct active l_i by

    Σ (l_i−u) β_{j(i)} + Σ δ_{j(i)} |l_i−u| + ε |u|.

Prove sufficiency. Identical rows may share constraints. Certify each
upper bound by explicit estimator weights and each lower bound by a
feasible allocation, using rational arithmetic after the floating
point search. A local greedy calculation can start all e_i at their
lower limit and fill in decreasing l_i order until either the required
sum is reached or further gain is impossible. Verify absolute caps and
summed residuals at every time. Require width ≤ .00001 on primary
contrasts, withhold unresolved scores. Compare to a direct independent
implementation or independent certificate verification.

For the six-date mean, minimize ε needed to attain .012 at fixed δ.
Also minimize δ with ε = 0 and the common value when δ = ε. Bracket
the axes and diagonal to .00001 or better. A feasible pair of budgets
permits every larger pair. Mix allocations to bound the boundary above
between solved points. Each set of estimator weights gives an affine
lower bound on required ε. Refine at the largest remaining discrepancy
until the vertical bracket is ≤ .0001 everywhere on [0,B], or report
the outstanding gap. No cutoff tuning using the results.

Controls with ε = 0 are common curves (δ = 0), separate curves (δ = B),
only class 2 free (δ₂ = B, δ₀ = δ₁ = 0), and only the five-click
classes free (the opposite). Expect the first two to reproduce zero
and .018447 to within .000001. Ask whether either restricted freedom
alone suffices to hide .012. Also check an isolated schedule obtained
by moving each row to its own time slots, without changing any labels
or weights. Its bound should be 2 min(B, ε). For small artificial
schedules compare the compact formulation to a direct program with
one variable per contribution. Preserve disagreements.

Run `python3 -I experiments/response-range/score.py S19A.csv` from
the repository root with Python 3.12, NumPy and SciPy. Report the
counts, dates, errors, endpoint controls and boundary. No recording
values or fitted biological claims. On fresh dates one would need
independent bounds on both within-class variation and the uncertainty
of background subtraction, with verified calls and body axes.
