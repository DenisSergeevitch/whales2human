# Why looking between the tested deadlines cannot help

[Result](../../theories/failed/return-horizon.md) · [Plan](plan.md) ·
[Replay](README.md) · [Numerical witnesses](witnesses.json)

## A finite question about a continuous clock

In a row issued at u let f be the wait for the first **W** start
strictly after u (infinity if absent), and c the time remaining
to the last listed start. At horizon h the label is `f ≤ h` and
the complete-window rule is `h ≤ c`. These can both hold at equality.
Between consecutive values of f or c across *training and evaluation*
the whole problem stays fixed, including feature standardization and
fitting. Include 0, 2 and 15 s. Score every boundary and the open
interval immediately to its right, except beyond 15. In the pinned
sample this gives 968 points and 967 intervals. The even indices in
the witness file are points, the odd ones are open intervals.

There are two different averages. At one horizon we mix probabilities
of the **same event**. Across horizons we average **loss improvements**
for different events. A distribution over times reduces to its mass on
these states. In particular we do not treat separately fitted binary
probabilities as a monotone time-to-event distribution.

## Five forecasts

Use Brier loss, mean squared error of a probability
([S3263B](../../SOURCES.md#s3263b-probability-scoring)). At a fixed
state and in one group let L be the vector of five mean losses. Let
D(i,j) be the mean squared distance between two forecasts on **those
same rows**. Write g(i) = L(reference) − L(i). With nonnegative
weights z summing to one the improvement of the blend is

~~~text
G(z) = sum_i z(i) g(i) + sum_{i<j} z(i) z(j) D(i,j).
~~~

Expand the square of the blended probability to check the identity.
For an arbitrary proposed action distribution π (one action specifies
both a state and a blend) its worst improvement is the smallest of
four group means. For any distribution λ on groups this minimum is no
larger than the λ-weighted mean, hence no larger than the largest
λ-weighted improvement at any state and any blend. Even choosing π
after seeing all labels cannot beat this bound.

For each state take λ-weighted g and D. At a proposed blend t the
tangent plane to the resulting quadratic has these five vertex values

~~~text
A(i) = g(i) + sum_j t(j) D(i,j) − sum_{j<k} t(j) t(k) D(j,k).
~~~

For every blend z, `sum z(i) A(i) − G(z)` is the weighted mean squared
difference between the t and z forecasts. It is nonnegative. Thus the
largest of the five numbers is a safe upper bound. Take the maximum
over all states. Conversely, any explicit distribution of actions
gives an achievable lower bound by taking the least of its four
improvements.

### How to check both ends

[ceiling.py](ceiling.py) checks the weights, all five vertices at
every state, and a feasible mixture. The squared distances come from
integer probability differences. The code also verifies by exact Schur
complements that D(0,i) + D(0,j) − D(i,j) is positive semidefinite,
including singular faces. This matrix is twice the Gram matrix relative
to the first forecast. The arithmetic uses probabilities rounded to
multiples of 1/100,000,000. This final rounding can change one Brier
difference by at most 0.00000002 since each squared loss changes by
at most twice the probability error. This bound does not address fit
or sampling uncertainty.

The [witnesses](witnesses.json) are *choices*, not inputs to fitting.
Locally we started with individual forecasts. A finite linear program
minimized the largest weighted gain over λ. At the proposed λ we
searched each simplex face for its stationary blend, added promising
actions and repeated. The finite program's dual supplies masses on
actions. We rounded the masses and retained a feasible witness and
group weights. The replay needs no numerical optimizer for this outer
problem. It recomputes the five forecasts and proposes t at each state
by face search, rounding t to billionths. Missing a better t can loosen
the upper certificate but cannot invalidate it. The replay rejects a
bracket wider than or equal to 0.0000001. The reported base bracket
against Self is narrower than 0.000000010. Only Activity and Timing
have positive prediction weights in that lower witness. A zero weight
in one witness does not establish uniqueness.

## Score deletions

[Review by @crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3814#issuecomment-8123614007)
prompted a separate four-group check. [omissions.py](omissions.py)
subtracts a set of decisions' integer loss sums, distance sums **and
covered counts** before dividing. No date is removed from training.
In particular this differs from refitting the three-second model.
All 1,935 original states are retained. Deleting a score row can
make two states identical, but cannot introduce a boundary.

The [witness file](omission-witnesses.json) uses the same proposals
and [exact checks](#how-to-check-both-ends) as above. For each
omission we reoptimize the common mixture. We verify its lower
witness again by averaging squared errors directly on the retained
rows. The 2016 indices start at 1 among eligible 2016 rows in
[calendar order](forecast.py), before the coverage screen. The
control with clip 7 restored reuses the **deletion** weights.

| One omission from scoring | Checked | Self gain reaches 0.005 | Upper bound on all remaining cases |
| --- | ---: | --- | ---: |
| Earlier evaluation date | 10 | sw115b, sw134a | 0.004500 |
| Contributing May clip | 13 | sw143a_Coda_7 | 0.004635 |
| 2016 decision | 52 | 31, 39 | 0.004989 |

These are overlapping sensitivity checks. For example, each of the 52
decisions belongs to one of the earlier dates. Four other May files
have no eligible decisions to remove. Do not count the tests as
independent encounters. All bounds concern the comparison with Self
unless explicitly labelled Activity.

For the clip 7 deletion against Self, one feasible rule assigns about
97.09% of the score to state 701, the interval (2.959, 2.9609) s, using
83.62% Timing and 16.38% Shape. The rest uses state 613, the interval
(2.845, 2.8456) s, with 55.98% Activity and 44.02% Timing. The
[exact fractions](omission-witnesses.json) govern the computation.
The quoted left endpoints are **excluded**.

To separate the two restrictions in the reviewer's search, we also
checked all 151 multiples of 0.1 s from 0 to 15 while allowing arbitrary
probability blends. For the full data and each of the five exact
crossings the `-grid` witness indices refer to these 151 deadlines
instead of the full calendar. On this grid the full-sample optimum is
below 0.004155 and the clip 7 omission reaches 0.007398. The other
four have upper bounds below 0.004690. Restricting time alone cannot
improve any of the 70 already subthreshold optima. This explains why
a grid can miss a crossing even with unlimited weight resolution.

## Strength of a single adjustment

For a step from p toward q by a fraction a in [0,1], with outcome y,
let g = (p−y)² − (q−y)² and d = (p−q)². The gain is
`a g + a(1−a) d`. This identity holds also for group means. Under fixed
probabilities the two possible binary gains differ by 2(q−p).
For incomplete windows keep known W events. Whenever the label is
unknown, choose the larger gain. This can assign incompatible answers
at two times, which only enlarges the optimistic class. The code
retains the original fit and uses the entire eligible roster for that
comparison. Its lower witness is for that relaxed problem only.

For the two May days, [ceiling.py](ceiling.py) maximizes the weighted
quadratic on the closed unit interval, checking both endpoints and
the interior vertex. The same dual weights as for a full step still
certify 0.003862 on covered windows and 0.004294 for optimistic tails.
Neither number applies to the five-model comparison above.

## Missing calls

Now change rows, features, denominators and answers in May, leaving the
earlier training dates alone. Let k(r,v) be the sum of a quantity on
clip r under local repair v, and n(r,v) its sample size. For positive
total size and B positive,

~~~text
max over repairs  sum k / sum n  ≤ A/B
    exactly when  sum_r max_v [ B k(r,v) − A n(r,v) ] ≤ 0.
~~~

All assignments within a clip are kept together. Only the choices
between clips can be made separately. This is a finite use of the
[fractional programming principle](../../SOURCES.md#s3814f-ratios-of-sums).
The sign check uses integers. Starting at a feasible ratio, a positive
residual gives a better ratio. After a change, the residual-maximizing
total count cannot increase as the ratio rises. For a fixed count only
its largest numerator can win. Zero residual proves optimality.

For each day maximize g, d and 4g+d separately this way. Let the
subscripts 1 and 2 refer to proposed assignments on the two days.
For the same step size a on each day, the mean gain is at most U if

~~~text
d₁ + d₂ ≤ 8U
4(g₁ + g₂) + d₁ + d₂ ≤ 8U.
~~~

Multiply the first inequality by 1−a and the second by a. Use
4a(1−a) ≤ 1 and d₁ + d₂ ≥ 0. The worse day cannot beat the mean
after any common weighting of the horizons. [Horizon.lean](Horizon.lean)
proves this implication for a finite rational mixture. The same
algebra holds for real weights. The lists of maxima and data handling
are computational checks, outside Lean.

The two inequalities permit **different** maximizing repairs by day,
coefficient and horizon. This can make U too large. It still covers
each single consistent assignment. We exercised 7 choices at each of
16 sites by enumerating variants per recording and testing 2,023
time states including new boundaries. This covers 33,232,930,569,601
joint assignments without treating them as independent observations.
As a second check before publication, we kept the best numerator for
each attainable count and combined counts by addition. All 72,828
daily maxima agreed (three families, two coverage rules, two days,
three quantities and 2,023 states). The [tests](test_return_horizon.py)
also compare the residual method with direct enumeration on small
synthetic inputs. The separate three-second calculation uses the
attainable-count method for both extrema.

## Change an existing role instead

For one edited stream subtract 0.005 from each May gain. At each
horizon let the two resulting numbers be x and y. A weight w in [0,1]
such that `w x + (1−w) y < 0` at every state excludes a successful
common mixture. Each pair constrains an interval in w. If the intervals
do not intersect, either one point reaches both targets or the two
binding points can be mixed to do so. [may.py](may.py) verifies each
separator on all states or checks an explicit witness on both dates.
The role and clip tests use the full Shape step. They do not include
simultaneous insertions or training edits.

## How the question changed

In the preliminary known-time comparison, let w be the earlier-only
C/W odds in [#3500](../mark-odds/plan.md), rounded on the probability
scale to 12 decimals after adding 0.01/s to each side. J indicates
joining. Compare the equality null with odds w x² to an alternative
with odds w x / 2^J. A positive x may be different on every date.
The alternative uses half the unknown log shift. For each fixed true
shift this is a product of conditional probability ratios. Its
infimum is dominated by the product at the true shift
([method background](../../SOURCES.md#s3814e-composite-tests)).
The infimum itself need not be a martingale.

[pilot.py](pilot.py) verifies the retrospective minima. In each day
multiply the ratios and clear their positive denominators. For each
proposed lower bound the resulting polynomial has nonnegative
coefficients after the two substitutions x = r(1+t) and x = r/(1+t)
with t ≥ 0, clearing positive denominators again. Together the rays
cover all positive x. Evaluation at r gives an upper witness.
The products were about 288.54 and 291.16 under isolated and all-start
training. The plan also needed six positive dates in each fit.
There were seven and five. This exploratory equality test uses
a different null from the one-sided rule in #3500. It supplies neither
a new significance claim nor a way to issue that mark forecast before
the event time.
