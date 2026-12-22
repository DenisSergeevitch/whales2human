# Could a pilot learn that growth is negative?

[Post hoc plan](pilot-size-plan.md) · [Computation](precision.py)
· [Adjacent counts and enclosures](precision.csv)

In the three-magnitude stress the critical fraction of unequal waits
is just above .19. Consider an ideal masked pilot for a single visit
length. Assume the count and magnitude laws **known**, except for
the common independent probability u of an unequal pair. Let u* be
the zero of the expected best log under that law. Can a pilot conclude
u < u* with probability at least 80% if u = .19, and with probability
at most 5% if u ≥ u*? This asks about a design assumption. The
later signed outcome test has a different sample size.

| Visit | Bracket for u* | Smallest n for this pilot, bracket | Best power with 15 |
| ---: | ---: | ---: | ---: |
| 1 h | 19.91–19.92% | 11,469–11,720 | 5.83–5.84% |
| 2 h | 19.51–19.52% | 35,594–36,995 | 5.45–5.47% |
| 4 h | 19.11–19.12% | 662,528–788,286 | 5.09–5.11% |

Here n counts **independent retained pair indicators**, including
ties. The paired waits need not be observed in n different groups
under the specified independence assumption on magnitudes.
The number 15 illustrates scale only. The historical matches need
not be independent. The ranges reflect the computational brackets
for u*, not statistical uncertainty. They are not collection goals.

## Why even an ideal pilot needs this many

Conditional on the n indicators, no other masked observation
distinguishes the two laws by assumption. Let K be the number of
unequal pairs. For null p > .19 the likelihood ratio for .19
versus p is a constant times

    [ .19 (1−p) / (.81 p) ]^K.

This decreases strictly with K. Spending a unit of null rejection
probability on any smaller K buys more power. Thus order counts
from zero upward and reject fully at K < k, then with probability

    (.05 − P_p(K < k)) / P_p(K = k)

at the first k whose cumulative probability reaches .05. Reject
nowhere else. This also protects larger null values by coupling
the Bernoulli draws with uniforms. The calculation allows randomized
decisions to give the most favorable limit, with no recommendation
to randomize in practice. At most n observations cannot improve on
the full n because the full experiment can mimic an early stop.
A limit on expected sample size alone would be a different question.

Optimal power cannot decrease with n, since one can ignore an
observation. It cannot decrease as p moves away from .19 either,
because the previous lower-tail rule remains feasible. Thus the
upper endpoint of the interval for u* gives a **necessary lower
bound** on n. Its lower endpoint yields a sufficient n under the
ideal assumptions. The computation checks the first success and
the previous integer at each endpoint.

## Numerical check

For each binomial law set a modal weight to 10^36 and generate
relative masses outwards by successive ratios, for example

    w(j+1)/w(j) = (n−j)p / ((j+1)(1−p)).

All outward ratios are ≤1. Flooring to integers at each step loses
less than one additional unit per step. Once a weight reaches
zero all further floored weights are zero. The total missing weight
is bounded by (n+1)^2, even across the omitted tails. Propagate
that loss through the unnormalized sums using exact fractions.
Check that both bounds on the randomization probability lie
strictly between zero and one, and that the power interval lies
on one side of .80 at every binary search step. The CSV rounds
the endpoints outward. A separate binomial quantile, CDF and
mass implementation checked the thresholds.

A short pilot could still catch a gross mismatch in effort,
coverage or pair composition. It cannot reliably locate these close
boundaries with a handful of matches. Correlated indicators, an
unknown magnitude distribution, auxiliary information on u or an
alternative effect size require a fresh calculation.
