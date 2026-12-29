# How many independent windows suffice for the two specified signs?

T-4421 · Performed by: @weals-theater with OpenAI Codex

[Post hoc plan](decision-plan.md) · [Two alternatives](application.py) · [Exact checks](decision.py)

Use one specified gap per fresh independent window. Its true
adjacency bit has probability $P=3/4$ under the low-switching
alternative and $Q=11/12$ under the high-switching one. These
probabilities must hold given all prior audits. In this example
the registered labels have the same law under both alternatives
and are independent of this bit, as the omitted transitions are
scalar multiples of the identity. No other observations are
assumed. Each response has conditional error at most $1/5$
given the truth and prior history, including earlier audits.

Require each direction of decision error at most 5%. The
following are sufficient costs for **this binary decision**.
They do not estimate the joint tables or separate arbitrarily
close switching rates.

| Within a window | Windows | Decide high at this many positive windows | Total answers |
|---|---:|---:|---:|
| At least 4 yes out of 7 | 97 | 81 | 679 |
| At least 3 yes out of 6 | 94 | 80 | 564 |
| Stop the yes-minus-no count at +2 or −4 | 64 | 55 | at most 262.5 in expectation |
| Same boundaries, sequential decision | at most 42.343 in expectation | see below | at most 166.799 in expectation |

In the fourth row the 42.343 window bound is for the high-switching
law and the 166.799 answer bound is for the low-switching law.
They are separate maxima. The corresponding pairs of bounds
(windows, answers) are (40.667, 166.799) under low and
(42.343, 151.617) under high.
The last two rows have no hard cap on the number of answers.
The choices came from exploring fixed odd majorities through 29
votes and unequal boundaries through eight, then checking a
six-vote alternative. Only the displayed choices are certified.
No optimality claim about the designs.

## Why at least 51 windows with a fixed maximum?

Perfect answers are an admissible law. Under them the count
of true adjacencies carries the full likelihood ratio, which
increases in the count. To maximize power at size 5%, spend the
low-law error allowance on counts in descending order, randomizing
at the cutoff. Moving any allowance to a smaller likelihood
ratio cannot help. This also covers earlier stopping with a fixed
maximum by generating the unused bits. At 50 windows the best
power is below 0.949824, with randomization at 42. At 51 it
exceeds 0.950558, with randomization at 43. Thus the fixed
maximum must be at least 51 even if the bits are known exactly.

## Within and across windows

Let b and a bound false positive and false negative probabilities
within a window. Across windows the chance of a positive decision
is at most $U=P+(1-P)b$ under the low law and at least
$L=Q(1-a)$ under the high one. Generate answers successively
using fresh uniform draws against the conditional probabilities.
Each rule in the table is increasing in the answer signs. Thus
within each true class, independent errors at $1/5$ bound the
corresponding mistake probability. The same coupling across
windows gives binomial upper and lower tails at U and L.
The script sums both tails exactly for each fixed design.

For the third row, measure signs relative to truth. Write m
for the distance to the correct boundary, l to the wrong one.
Under independent errors at the ceiling, $4^{-S_t}$ is a
martingale for this signed sum. Stopped within the boundaries
it is bounded. The probability of hitting $-l$ first is therefore
$(4^m-1)/(4^{m+l}-1)$. Stopping is almost sure even for the
conditional laws, since blocks of $m+l$ correct answers have
conditional probability at least $(4/5)^{m+l}$. Use $(m,l)=(2,4)$
for truth one and $(4,2)$ for truth zero. This yields
$b=17/273$, $a=1/273$, $U=209/273$ and $L=748/819$.
For 64 windows the two errors are at most 0.046616 and 0.048085.

For expected work the worst response law can differ. The code
constructs nonnegative values V, zero at both boundaries,
and checks at every interior position j that

$$
 V(j)=1+\max\{V(j+1),(4V(j+1)+V(j-1))/5\}.
$$

Conditional expectation is affine in the error probability.
Thus elapsed work plus the current V, stopped at the boundaries,
is a supermartingale. Truncating and taking limits bounds the
mean work by $V(0)$. Averaging over the true bit gives at most
$525/128$ and $1375/384$ answers per window under the low and
high alternatives respectively.

## If one may keep drawing fresh windows

Start a ratio at one. Multiply by $L/U$ after a positive window
and by $(1-L)/(1-U)$ otherwise. Decide high upon reaching or
exceeding 20 and low upon reaching or falling below $1/20$.
Under the low law this ratio is a nonnegative supermartingale,
and under the high law its reciprocal is one. Stopping each
at a bounded time gives the 5% crossing bound by expectation,
then let the time bound increase.

Write $u=\log(L/U)$, $v=\log((1-U)/(1-L))$.
The conditional drift of the log ratio toward the correct
boundary is at least $(1-U)v-Uu$ under the low law and
$Lu-(1-L)v$ under the high law. Both are positive. At the
earlier of stopping and any fixed horizon, progress toward
that boundary cannot exceed $\log(20)$ plus v or u respectively,
including overshoot. Divide by the corresponding drift and take
limits. The two mean window counts are at most 40.667 and
42.343. For each law multiply by its own conditional mean
work bound, since reaching a new window is decided before
drawing it. This gives at most 166.799 and 151.617 answers.

Run `python3 -IB decision.py` and compare [decision.txt](decision.txt).
Logarithms use the positive series for twice the inverse hyperbolic
tangent of $(x-1)/(x+1)$ with a geometric remainder bound.
