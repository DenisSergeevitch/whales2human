# Could the strict wait test reach its target?

[Result](../../theories/current/sign-ceiling.md) · [Plan](plan.md)
· [Examples added after the roots](followup.md) · [Additional question](uniform-plan.md)
· [Proof for all fixed budgets](terminal.md)

## Reproduce

Run from this revision's repository root. Python 3.12.16, standard
library except NumPy 2.3.5 for the simulation. No network or raw data.
Keep assertions enabled. The folder under O is disposable.

```sh
set -eu
P=experiments/sign-ceiling
O=$(mktemp -d)
python3 -IB "$P/bounds.py" "$O"
python3 -IB "$P/precision.py" "$O"
python3 -IB "$P/check.py" "$O"
python3 -IB "$P/simulate.py" "$O"
python3 -IB "$P/pilot.py" < "$O/example.csv"
for name in bounds growth stresses examples simulation precision
do
  diff -u "$P/$name.csv" "$O/$name.csv"
done
```

Expect six drift brackets, twelve probability bounds, eighteen
sensitivity rows, eighteen [pilot precision checks](precision.md),
two examples and six simulations of 50,000 studies.
The example has 155 contributing groups, 280 pairs, 56 unequal,
log maximum 9.597098844 for the strict test. The files store decimal
roundings. Seed arrays are [21359, model index starting at zero, h].
Use the same NumPy version and batch size for identical draws.

## Inputs and decisions

The source is the [#998 report](https://github.com/weals-theater/whales2human/blob/7e79c5bcea97039769b9bf6b9cee09488d02a5ad/theories/current/closing-support.md)
and its [strict results](https://github.com/weals-theater/whales2human/blob/7e79c5bcea97039769b9bf6b9cee09488d02a5ad/experiments/closing-support/strict.csv).
The two nonzero magnitudes in seconds, .5 and 1, are design choices.
The alternative uses three previously reported absolute differences,
.129275, .546325 and .9904833, as given to that precision. Those
three come from two dates in [S01](../../SOURCES.md#s01-dominica-dialogues)
with [S19A](../../SOURCES.md#s19a-retagged-deployment) agreement.
They are **not** estimates of the distribution in a new population.

For each matched pair subtract the alarm wait from the peer wait,
both capped at two seconds. Average all signed differences in a visit,
including ties. Average nonempty visits equally within a group to
get X. Use one factor 1 + .45(X − t) per active group. An inactive
group contributes one. Require at least five contributing groups,
ten retained pairs and a product ≥20. The decisions t = 0 (positive)
and t = .10 (strict) test different claims. Each factor is positive
even at X = −2. Under independent groups with mean X ≤ t given
activity, each expected factor is ≤1, so Markov bounds the
unconditional rejection probability by 1/20 for that decision.
There is no 5% guarantee for selecting a test after seeing results.

Replace each difference by its absolute value before either average.
Call this group mean M. Even the most favorable signs cannot give a
larger product. The bound is exact for freely chosen signs and fixed
weights. It remains an upper bound if signs are constrained. Do not
change eligibility, grouping or assignment with the signs.

## Synthetic law

Use the ordinary conservative counts of #998. Each independent group
gets two attempted visits of h = 1, 2 or 4 hours, each losing .25 h
to setup. At 768 h the number of scheduled groups is G = 384/h.
Share one rate R drawn from Exp(1) between visits. Given R, visits
survive independently with probability .8. Each surviving visit has
Poisson((h − .25)R) potential pairs independently, thinned at .6.
For each retained pair independently use zero with probability 1 − u
and otherwise draw uniformly from the listed magnitudes. Start with
u = .20. This specifies the magnitudes only. A shared sign shock
cannot beat the all-favorable case. A shared **magnitude** shock
would change these calculations.

Let J be the number of surviving visits, Binomial(2,.8). Integrating
over R gives total retained count T with conditional mass

    P(T = n | J = j) = (jλ)^n / (1 + jλ)^(n+1),   λ = .6(h − .25).

For j = 0 put all mass at zero. For j = 2 split T between visits by a
Binomial(T,.5) draw. A zero count after survival is still empty.

## Probability at 768 hours

[bounds.py](bounds.py) uses exact fractions for [bounds.csv](bounds.csv).
Let p = P(T > 0), m = mean nonzero magnitude, b = u P(T = 1).
Flag a group with exactly one retained pair and an unequal wait.
The unconditional mean upper factor H, its mean A given that flag,
and its mean C otherwise are

    H = 1 + .45 p (u m − t)
    A = 1 + .45 (m − t)
    C = (H − b A)/(1 − b).

The expected M given any nonempty count configuration is u m. Given
k flags the expected product is A^k C^(G−k) by group independence
and symmetry. Apply Markov separately given k. Sum the following
against the Binomial(G,b) mass for k = 0 to G.

    min(1, A^k C^(G−k) / 20)

This cannot exceed min(1,H^G/20). Dropping the count floor only
weakens the bound. Upper bounds round up to ten decimal places.
[simulate.py](simulate.py) instead generates counts visit by visit,
applies the floor and counts successful all-positive terminal panels.
[simulation.csv](simulation.csv) includes mean logs per scheduled
group and their Monte Carlo standard errors. For probabilities use
the success counts over 50,000. Standard errors are at most .00224.
They describe the random simulation alone.

## Expected log per scheduled group

At t = .10 with these magnitudes, M is in [0,1]. The best factor
on active groups is .955 + .45 M = 1.405 [1 − (90/281)(1 − M)].
For fixed nonempty counts its expected natural log is

    Σ over k ≥ 1 of [(81/281)^k − (90/281)^k E[(1 − M)^k]] / k.

Inactive groups contribute zero. Compute moments of Z = 1 − |difference|,
then of its n-pair average by expanding ((n−1) previous_mean + Z)^k / n^k.
For two nonempty visits expand the kth power of their half-sum.
Integrate the count probabilities above. [growth.csv](growth.csv)
encloses the answer with a fixed-point calculation. It also brackets
the zero of the expectation in u. Using common uniforms to change
zeros into positive magnitudes shows monotonicity, strict with
positive singleton probability. The code asserts opposite signs
even after accounting for computational error. The intermediate
fractions .19 and .195 in [stresses.csv](stresses.csv) are post hoc.

Error accounting for the stated magnitudes:

- Truncate counts at N = 96 and powers at K = 13. Bound the count
  tail by P(T > N) since |log factor| < 1. Bound both series tails
  together by 2 r^(K+1) / ((K+1)(1−r)), r = 90/281.
- Scale by S = 10^16 with integer arithmetic. A floored single-pair
  moment errs by ≤1/S. Each recursion is a convex combination of
  products of moments in [0,1]. Product errors add, then one more
  floor, giving error ≤(2n−1)/S by induction. Combining two visits
  costs at most 2N/S before summing. The positive weights r^k/k sum
  to less than one. Each of 2K series coefficients loses <1/S
  and the final cost loses <1/S. Allow (4N + 4K + 10)/S overall.
- Flooring the probability of each unordered count pair adds at most
  one unit of 1/S per state since the log has magnitude below one.
  Add all errors as fractions before rounding interval endpoints
  outwards. The separate single-pair and constant controls use
  ordinary logarithms for illustration.

Independent checks used a Laplace integral for log with Gauss–Laguerre
quadrature on visit transforms and a separate 80-digit coefficient
recursion for the finite bounds. All six growth intervals and root
brackets and all twelve pairs of bounds agreed. These checks corroborate
the arithmetic. The proof uses the bounds above.

## A pilot without signs

Pass a local comma-separated file to [pilot.py](pilot.py) using the exact
header below. Use opaque group keys shared across repeat visits, one
unique visit key within group, seconds of scheduled, usable and
annotated effort, number of matched pairs including ties, number unequal,
then **sum of absolute differences in milliseconds** over retained pairs.
Use decimal points. Keep full precision, zero-yield attempts and
failed visits. Verify both two-second horizons and all exclusions
separately. The file cannot reconstruct unreported failures or detect
a mistaken social-unit assignment.

```csv
group,visit,scheduled_s,usable_s,annotated_s,pairs,unequal,abs_sum_ms
A,1,3600,3300,2700,2,1,500
A,2,3600,3300,2700,1,1,1000
B,1,3600,0,0,0,0,0
```

The script compares exact rational products with 20. Logs are for
display. False excludes success on **this panel**. True leaves the
actual direction unresolved. The two [examples](examples.csv)
share all totals but disagree about feasibility. [check.py](check.py)
also checks invalid rows, empty groups, unequal repeat visits and
all 2,048 sign choices on an eleven-pair toy panel. A pilot used to
choose a design must stay separate from subsequent confirmation.
