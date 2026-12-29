# Give a different score to a run that contradicts its first answer

T-4437 · [Post hoc comparison plan](score-plan.md) · [Integer and rational checks](score.py)

The [main result](proof.md) characterizes the leading cost without
specifying a short experiment with good numerical performance.
Here is one for the [artificial pair](https://github.com/DenisSergeevitch/whales2human/pull/4421)
with true adjacency probabilities 3/4 (low) and 11/12 (high),
and conditional error at most a fifth. Use a separate rule for each
direction. A yes is a vote for **adjacency** in both rules.

## Rule for one window

Count yes as +1, no as −1. Always ask once.

* If the first vote is yes, **after** receiving it draw a fresh
  independent coin to end the window now with probability r. In
  that case take weight E. Never take this early exit after a no.
* Otherwise retain the first vote in the sum and keep asking until
  +2 or the negative boundary. The negative boundary is −4 after
  an initial no and −d after an initial yes. Take the weight for
  the first answer and the final boundary in the table.

| Target | r | d | E | No then +2 | No then −4 | Yes then +2 | Yes then −d |
|---|---:|---:|---:|---:|---:|---:|---:|
| low | 0.58 | 4 | 878 | 848 | 2500 | 836 | 4740 |
| high | 0.55 | 6 | 1135 | 1179 | 414 | 1197 | 123 |

Return the natural logarithm of the selected weight divided by B.
Here this means $Z=\log(w/B)$. The normalizer B is the **greatest**
mean weight under the opposite hypothesis.

| Target | B | Guaranteed mean score per mean answer |
|---|---:|---:|
| low | 32508831/32500 | 0.025918 |
| high | 56783642459/56797000 | 0.022580 |

For example, the high rule assigns its smallest weight to a first
yes followed by enough contrary evidence to reach −6. The scores
are calibrated for these two alternatives. They need not be
posterior odds or describe any one reviewer's behavior.

## Verification under varying errors

For the target law verify that the mean of Z minus c times the
number of answers is nonnegative, where c is the tabulated rate.
For the opposite law maximize the expected weight. During a run
after the first vote, assign fixed values to both exits. Write
V for the expected terminal value less the price of future votes.
With true answer fixed, let A be its successor value and D the
other one. For the target calculation require the current value
to equal

```text
min(A, (4A+D)/5) − c.
```

For the opposite calculation use max and zero charge with the raw
weights. The respondent sees whether the question was repeated.
These recurrences allow a new choice at every vote. At every
interior state the program tests both endpoints of the conditional
error interval. To produce candidate values it takes the better of
two policies for the relevant extremum. One uses independent errors
of 1/5. The other forces a correct vote one step from the wrong exit
and uses independent errors of 1/5 elsewhere. Their exit probabilities
and costs are given in [the earlier recursion](https://github.com/weals-theater/whales2human/blob/5c77ddfeb3c5226abaa9bb8fb658d6f66b007b23/experiments/random-reviews/precise.md).
The **statewise checks** certify the values, regardless of how the
candidates were found. Conditional on any past, eight consecutive
correct answers, or stopping sooner, have probability at least
$(4/5)^8$ and force termination. Thus bounded residual values vanish
in expectation.

At the first vote take the coin average on the yes branch **before**
choosing the adverse first-vote error probability. Average the two
truth-specific values at the specified prevalence. This gives
B exactly by rational arithmetic. The same calculation for Z uses
lower bounds on all log weights. Extract a power of two and bound
the remaining log on [1,2] by the first 14 terms of
$2\sum u^{2j+1}/(2j+1)$ for $u=(x-1)/(x+1)$ and $j\ge0$. Bound
the remainder by $2u^{29}/(29(1-u^2))$. For negative powers use
an upper bound on log two. Rounding down again gives rational
lower bounds on the scores.

[The independent check](check.py) enumerates all stationary choices
of zero or 20% at each interior position for both first-vote
branches and both truths. For each policy it solves the boundary
equations by forward substitution with an unknown first value,
using rational numbers. The minima with 45-digit logarithms
change sign between 0.025918 and 0.025919, and between 0.022580
and 0.022581. This locates the guarantee for **these scores**.
The lower endpoints are certified separately as above.

## Why this bounds a limit of finite trees

Truncate the procedure after D votes with score zero on unfinished
runs. The exponential moment on the opposite law can increase by
at most the uniform tail probability. The target mean score can
drop by at most that probability times the maximum absolute score.
Truncation only reduces work. The geometric bound makes these
errors tend to zero uniformly, including for any extension of a
finite answer law. At fixed D the private mixture consists of
deterministic stopping rules with scores. Using the variational
inequality from the [proof](proof.md) for each, their average
stopped divergence is at least c times their average cost minus
a vanishing error. Since the cost is at least one, at least one
deterministic rule has ratio at least c minus that error. Thus
each tabulated rate is a lower bound on the corresponding $C_h$.

## How chosen

The binary +2/−4 scores alone give joint bounds of 0.024524 and
0.021049, only slightly above the separate cost comparison in
[the initial calculation](README.md#numerical-checks). We tried
finite stopping trees to depth 11 with discretized terminal scores,
then simplified them by replacing parts with ordinary vote-count
exits. Randomization on every visit to a selected count and on
its first visit did not yield a verified 3% improvement for both
directions in our searches. Keeping the **first answer** and
randomizing only after the initial yes sufficed. We tried negative
boundaries of magnitude 3 to 6 and positive boundaries 2 or 3
depending on that first answer. Numerical optimization suggested
weights and coin probabilities. The rounded choices above require
no optimizer to verify. They improve the two original guarantees
by about 8.3% and 7.9%, respectively. This does not establish
optimality or a saving of those percentages at fixed 5% risk.
