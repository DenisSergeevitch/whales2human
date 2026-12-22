# Reproducing the closing-gap check

[T-998](../../theories/current/closing-support.md) · [initial plan](plan.md)
· [added checks](extra.md) · [dependence](dependence.md)
· [fresh simulation streams](validation.md).

## Inputs and replay

Use external files from [Sharma et al. 2024, DSWP and Project CETI,
S01](../../SOURCES.md#s01-dominica-dialogues), revision
7228c8eed2cc27ddd23b74c51aeccec9d762389e, and [Assayag et al.,
S19A](../../SOURCES.md#s19a-retagged-deployment), revision
aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. See the ledger for
attribution and terms. Link only. [pairs.py](pairs.py) checks both
SHA-256 digests. Set D to a directory containing
`S01/sperm-whale-dialogues.csv` and
`S19A/dswp-2014-2016-retagged-maor-2025.csv`. No pressure download.
[guards.py](guards.py) reuses [S06](../../SOURCES.md#s06-depth-and-posture)
suspected release flags from [W02](../dive.py) on the represented
tags. Leave 090a unflagged, with no assumption that its clock is safe.

From the repository root with Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.
The first two commands after setup suffice for the matching claims.
Use an empty output directory outside the checkout.

```sh
set -eu
P=experiments/closing-support
O=$(mktemp -d)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
python3 -IB "$P/matching.py" "$D" "$O"
python3 -IB "$P/guards.py" "$D" "$O"
for mode in primary verify flip stress bounded validation missing
do
  python3 -IB "$P/field.py" "$mode" "$O" --workers 3
done
python3 -IB "$P/summary.py" "$O"
for file in dates ranges witnesses variance guard-ranges design crossover stress-checks
do
  diff -u "$P/$file.csv" "$O/$file.csv"
done
```

Expect 129 edges, 15 initial matches and zero first-switch
discrepancies between the two clocks. Within-REC counts are 2,704
at the support floor or higher and 288 at maximum size. The last
script checks group moments and prints first passing grid budgets.
Each RNG key includes stream, law, regime, budget, duration and
effect. Worker count can change. Different numerical libraries may
change final digits. There is no manual matching or annotation.

## Matching proof

Use header-inclusive source lines. Count intervals in 100 ns ticks.
Compute the W01 opening pace through click nine. Apply the parent's
pace definition and first-two-interval check, count and gap agreement,
cross-view exclusions and blank focal veto. This is retrospective
selection. Build the complete list of feasible alarm and peer
comparisons first. Check a later mark through two seconds, no
opposite call underway and the first opposite start if present. A
separate check verifies first-successor eligibility on every retained
edge. A peer can later sound its own alarm, so treating left and
right rows as distinct resources can overcount.

In each date pick a pivot row. Every matching either leaves it
unused or uses exactly one incident edge. Delete all occupied rows,
cache the remaining graph and add counts for identical sizes, tick
sums and switch differences. These branches are disjoint and cover
every matching. Combine date summaries with exact fractional weights.
For the order check pick any still usable alarm next but always take
its cheapest remaining peer. Unavailable alarms cannot recover a
peer as rows disappear. Paths can give the same matching so no path
counts are interpreted as unique matches. Witnesses in this check
list alarm order as well as the peer. Append remaining alarms in any
order. No tied peer costs occurred.

[dates.csv](dates.csv) counts edges. Its greedy column is the
original #501 quota in every row, including when a new policy
cannot reach it. [ranges.csv](ranges.csv) reports
quota, maximum and supported sizes. [witnesses.csv](witnesses.csv)
gives one solution per extremum including minimum cost. `all` allows
cross-REC pairing within a tag, `local` requires the identical REC
string, `priority` changes only alarm order. The output also includes
`edges.csv` (100 ns ticks) and `guard-*.csv` for post hoc controls.
[guard-ranges.csv](guard-ranges.csv) excludes affected edges.
[variance.csv](variance.csv) uses one-way moments with
`n0=(N−sum(n_j²)/N)/(J−1)`. Between variance is
`(MS_between−MS_within)/n0`. Only the reported SD truncates at zero.

## Synthetic trials

The group rate multiplier is exponential with mean one. For m=1
or 2 visits draw independent whole survival with probability q.
Conditional on survival and multiplier R, the pair count is Poisson
with mean R times λ, where λ is live hours times potential rate times
retention. Given non-tie chance u, use + with probability
`(1+δ/(.75u))/2` on non-ties. Each sign independently follows a
common group sign with probability c and otherwise draws afresh.
Both have the same marginal law. Durations .5 and 1 second are
equiprobable and independent. These are signed differences of capped
waits. No new calls were generated. Zero-pair visits are absent
from the score. Average nonempty visits equally within each group,
then weight contributing groups equally. A new study needs ten pairs
and five contributing groups. Losing support counts as inconclusive.
This design does not impute unmarked calls as silence.

For the primary law, active probability is
`1−E[1/(1+Jλ)]` with J binomial(m,q). Pair variance is
`.625u−δ²`, same-group covariance `c²[(.75u)²−δ²]`.
Conditional on counts the group variance is covariance plus the
remaining variance times the sum of inverse positive visit counts
divided by squared number of nonempty visits. Integrating gives
[summary.py](summary.py)'s A and B using
`sum(z^n/n)=−log(1−z)` for n≥1. The coefficient for large total
hours is group variance times m times duration divided by active
probability. Equalizing coefficients gives [crossovers](crossover.csv).
They describe precision, not exact decision power.

[design.csv](design.csv) compares separate one-sided tests. Direction
is detection at δ=.10 and exclusion rules out .10 at δ=0. False
direction is measured at zero and false exclusion at .10. Reported
rates count unsupported studies as misses. The pass screen uses the
smaller unconditional lower and larger **conditional** upper 95%
Wilson limits. These intervals quantify Monte Carlo noise only. No
joint confidence or multiple-look guarantee. `primary` and `verify`
use Student cutoffs with contributing groups minus one degrees of
freedom. Undefined SE gives no decision. `bounded` and `validation`
use the two separate products in [dependence.md](dependence.md).
At threshold 20 each has size at most .05 for its own null with
independent, identically distributed contributing groups. Each factor
is nonnegative with expectation at most one, so Markov's inequality
applies to the product. This is not a conditional guarantee after
filtering for support. Selective recording can change that population.

[stress-checks.csv](stress-checks.csv) contains 384 h primary rows,
whole-group random sign checks (999 draws plus one), half yield,
30-minute setup, archive absolute differences, asymmetric null
(+1 vs −.5 with probabilities 1/3 vs 2/3 on non-ties), selective
loss and its reverse. `detect`, `exclude`, `point`, `certify` and
`naive` refer to the two Student tests, point estimate >.10, lower
limit >.10 and treating pairs as independent. `positive` and `small`
use the products. `imputed_error` imputes adverse ±2 s only for
additional losses of **known** pairs, keeping scheduled groups and
the original visit denominators. It cannot correct unknown eligibility
or entire missed visits. Infeasible archive effects are marked
unreachable. Full CSVs include the seeds and simulation counts.

## If the groups with no pairs differ

[Post hoc plan and chronology](yield.md) · [code](selection.py)
· [group mix and error](selection.csv) · [crossings](selection-cuts.csv)

From the root, with the same dependencies and an empty temporary O.

```sh
P=experiments/closing-support
O=$(mktemp -d)
python3 -IB "$P/selection.py" "$O"
diff -u "$P/selection.csv" "$O/selection.csv"
diff -u "$P/selection-cuts.csv" "$O/selection-cuts.csv"
```

The target here is each group's expected signed difference if sampled
repeatedly, averaged over the **population** before conditioning on
any usable pairs. This fixed target is zero for the symmetric split.
The realized mean of a finite set of scheduled groups can differ
from zero and is outside this calculation. The estimator remains the
unadjusted average over groups contributing at least one pair. Hold
fixed the recording, count, loss and sign model above. Vary only
the conditional mean with the group rate R, exponential with mean one.
At a fixed rate, the chance of at least one pair in m attempts is

`1 − (1 − q + q exp(−λR))^m`,

where q is visit survival and λ is live time times pair retention.
The joint probability of contributing with R above t is
`exp(−t) − E[exp(−(1+Jλ)t)/(1+Jλ)]` for J binomial(m,q).
Call the value at t=0 p. Dividing the value at t=log(2) by p gives
the high-yield share b among contributors. Numerical integration
checks both terms. In the CSV, zero_high and zero_low use +100
and −100 ms with the larger mean respectively above or below the
median. hundred_high and hundred_low use +150 and +50 ms.

For the ±d split with d in seconds, let v=.625u−d² be pair variance,
w=s²((.75u)²−d²) the conditional group covariance, u the unequal
fraction and s the shared-sign probability. Here v and w are the
same on either side of the split. Given active visit sizes N₁,…,Nⱼ,
a group average has variance w+(v−w) sum(1/Nᵢ)/j². The expectation
of this term for contributors is V, evaluated by the integrated
Poisson moments in [summary.py](summary.py). With G scheduled groups
and K binomial(G,p), the sampling variance given nonempty data is

`E[1/K | K>0] × (V + d² − bias²)`, with `bias=(2b−1)d`.

Adding bias² gives mean squared error around the population zero.
No test or minimum-support filter is applied. Squared error is affine
in d², so intersecting the three lines gives all pairwise crossings.
The 1 vs 4 hour crossing never minimizes error because 2 hours is
better there. In the last two columns of selection.csv, use d in
milliseconds to get squared milliseconds. A separate 10,000-study
check at d=100 ms draws every pair explicitly. It reproduces the
six analytic root mean squared errors within 0.4 ms.

These crossings depend on the imposed split, estimator, error measure
and effort. They do not measure how different any actual social groups
are. Latent long-run contrast is not identified for a group with no
observations. A test about contributors can correctly reject its own
zero even while the all-group mean is zero.

An independent sum over geometric total pair counts, with binomial
allocation to surviving visits, reproduced all six crossings by
bisection. The resulting switch points concern the fixed population
mean. Here d is half the high–low contrast in milliseconds.

## Strict benefit above 100 ms

[Separate local plan](strict-plan.md) · [code](strict.py) · [all 99 cells](strict.csv).
Exploratory follow-up after the main and selection checks. The plan
was frozen in a separate local scratch commit before simulation and
copied here after scoring. It concerns the same contributor model.
No new data or retuning of the previous tests.

```sh
P=experiments/closing-support
O=$(mktemp -d)
python3 -IB "$P/strict.py" "$O"
diff -u "$P/strict.csv" "$O/strict.csv"
```

For group averages X in seconds, reject mean ≤.10 if the product
of 1+.45(X−.10) across independent contributing groups reaches 20
and support is adequate. The same nonnegative-product argument
applies. This is a third separate decision. The first grid points
with 95% Wilson lower probability ≥.80 at .15 and conditional upper
error ≤.06 at .10 are below. G and pairs are medians at .15.

| Regime | Hours per visit | Budget | G | Pairs | Above .10 when true .15 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Optimistic | 1 | 3072 | 1136 | 1860 | 93.25% |
| Optimistic | 2 | 3072 | 872 | 2170 | 96.56% |
| Optimistic | 4 | 3072 | 555 | 2324 | 96.51% |
| Conservative | 1 | 1536 | 309 | 552 | 82.63% |
| Conservative | 2 | 3072 | 459 | 1290 | 98.94% |
| Conservative | 4 | 3072 | 286 | 1380 | 94.01% |
| Concentrated | 1 | 3072 | 618 | 1105 | 98.43% |
| Concentrated | 2 | 3072 | 459 | 1289 | 95.78% |
| Concentrated | 4 | 3072 | 286 | 1383 | 81.41% |

These are coarse comparisons, not minimum required hours. At 768 h
and .15 in the ordinary conservative model the three rates are
33.23%, 16.73% and 1.55%. With .125 the same rates are 5.40%, 2.19%
and 0.13%. A separate check drawing individual proposed pairs before
thinning and multiplying only active terms gave 33.52%, 16.47% and
1.60% at .15 in 30,000 studies per cell. The highest conditional
Wilson upper error across .10 cells on the main strict grid is below
.87%. The .15 model is deliberately favorable. With 20% non-ties
averaging .75 s in magnitude it requires every unequal difference
to be positive. In the optimistic law the same mean allows losses,
so power need not be ordered by retention. Even identical .15 means
would need 135 groups for this particular product. Higher precision
for other tests and a different outcome distribution remain possible.
