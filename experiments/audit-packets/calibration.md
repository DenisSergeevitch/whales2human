# What if calibration covers only the reviews that actually happen?

T-4420 · [Supplement plan](reached-plan.md) · [Results](README.md) ·
[Numbers](calibration.txt) · [Whole-record cut](cut.txt)

These two extensions answer different measurement questions. Neither
justifies applying its thresholds to the original sequential rule.
No actual sensitivities were measured.

## One panel stopping on the first flag

Stop unresolved at the **first flag**. Certify after $h$ clean
reviews. Keep the same fixed truth, uniform order without replacement
and hidden future draws. Suppose a reviewer achieves 80% sensitivity
on defective packets. How is that sensitivity defined?

* **History.** Require the bound on each defective packet after any
  preceding history, as in the [original proof](risk.md).
* **Position.** Require it per defective packet at each position,
  given that this review is reached and that packet drawn. Average
  over the different histories that do so.
* **Pooled.** Over repetitions with fixed truth, divide the expected
  number of flags on defective packets by the expected number of
  defective packets actually reviewed. Require at least 80% in that
  ratio. No review after stopping enters either expectation.

| N | K | Smallest h at 5%, history | Position | Pooled | Pooled risk at the original clean look |
|---:|---:|---:|---:|---:|---:|
| 2,863 | 78 | 134 | 135 | 275 | 11.293% at 148 |
| 1,597 | 45 | 128 | 129 | 260 | 11.287% at 141 |
| 2,829 | 78 | 132 | 133 | 272 | 11.316% at 146 |
| 1,563 | 45 | 125 | 127 | 254 | 11.285% at 138 |

The last two rows follow the [whole-record cut](cut-plan.md).
In the first row at 275 reviews a worst reviewer flags the first
defect if it occurs before review 107. If it first appears after
107 the reviewer hides **all** defects on that run. At 107 itself
the reviewer chooses the latter policy with probability about 46.08%.
This meets 80% in the pooled ratio while almost 5% of runs certify
falsely. Calibration measured on one stopping design need not carry
over to another.

### Exact certificates for one panel

A null completion has at least $K$ defects. Designate any $K$ for
the first two cases. For pooling choose the $K$ defects with largest
expected contribution to $F-4M$, counting each reviewed defect as
one flag $F$ or one miss $M$. The total expectation is nonnegative,
so the designated sum is too. Allow any behavior on other packets.
For lower bounds use an [attaining completion](packets.md) with
exactly $K$ defects.

Under full history calibration, the sharp risk is the mean of
$5^{-j}$ for hypergeometric $j$ defects among the first $h$.
For the other two cases [reached.py](reached.py) verifies both
an attainable policy and an upper bound.

**Pooling.** Initially flag the first designated defect, with no
other flags. Among the $\binom{N}{K}$ equally likely placements,
the first hit at $t\le h$ occurs in $a=\binom{N-t}{K-1}$, with
$b=(h-t)\binom{N-t-1}{K-2}$ additional hits across those placements
through $h$. Hiding all these defects instead of flagging the first
adds $a$ successes at a cost of $5a+4b$ to the sum of $F-4M$.
Spend the initial slack on latest first hits, randomizing at the split.

For a matching upper bound, let $\lambda=a/(5a+4b)$ at the split.
Add $\lambda(F-4M)$ for designated packets to the success indicator.
This only increases its expectation under the calibration bound.
Maximize that augmented expectation backwards. The terminal payoff
on reaching $h$ clean is one. After $i$ reviews with $j$ designated
defects seen, write $p=(K-j)/(N-i)$ and $V_j$ for the next-layer
values. The previous-layer value at $j$ is

$$
(1-p)\max(0,V_j)+p\max(\lambda,V_{j+1}-4\lambda).
$$

This allows arbitrary history dependence and early flags even on
other packets. The maximizing choices need not satisfy the budget,
so this is an upper bound. Equality with the feasible construction
is checked exactly at the reported looks and their immediate
predecessors for the thresholds. For every shorter horizon an
explicit feasible construction alone exceeds 5%.

**Position.** After $i$ clean reviews propagate the probability
mass by $j$ as above. Sum each mass times its $p$ to get the next
designated-hit mass. Allocate one fifth of that mass to misses,
starting with the largest $j$. Continue on other packets without
flagging. Symmetry of designated packets gives the required sensitivity
separately for each at this reached position. For the upper bound add
a nonnegative multiple $\lambda_i$ of one fifth of the designated-hit
indicator minus the designated-miss indicator at each position.
With terminal value one the recursion is

$$
(1-p)V_j+p\left(\lambda_i/5+\max(0,V_{j+1}-\lambda_i)\right).
$$

Values stay nonnegative. At $p=0$ omit the second term in either
recursion. Choose $\lambda_i$ to equal $V_{j+1}$ at the forward
allocation boundary and **check** that the resulting bound equals
the forward success probability. This verifies these instances
without assuming a general greedy theorem. Earlier horizons in the
history and position cases admit truncated longer policies, so the
worst risk is nonincreasing. Short examples separately enumerate hit
placements and deterministic response trees on those hits.

## Two panels with dependent potential responses

Now return to [preassigned responses and two looks](risk.md).
Each panel can miss each defective packet with probability at most
20%. Each defective packet can be missed by **both** with probability
at most $B$. The vectors can otherwise depend arbitrarily on each
other. Their two random orders are independent of each other and
of the vectors. Within each panel require no flag through $t$ or at
most one by $H=\lfloor N/3\rfloor$. Require both panels to pass.

| N | H | Independent t | Worst risk there at B=4% | First safe t at B=4% | Risk there | Risk one earlier |
|---:|---:|---:|---:|---:|---:|---:|
| 2,863 | 954 | 129 | 5.04147% | 131 | 4.98751% | 5.01408% |
| 1,597 | 532 | 126 | 5.07419% | 129 | 4.99516% | 5.02068% |
| 2,829 | 943 | 128 | 5.02604% | 129 | 4.99879% | 5.02604% |
| 1,563 | 521 | 123 | 5.08215% | 127 | 4.97529% | 5.00073% |

The attaining panels at $B=4\%$ have independent misses **on each
given defective packet**. Their whole vectors remain dependent.
Even with $t=H$, the largest permissible $B$ is about 4.872% for
$K=78$ or 4.778% for $K=45$. These caps are rounded for comparison.
Use [paired.py](paired.py) for exact values.

### Exact certificates for paired misses

Ignore flags outside a designated $K$ defects. Conditional on missing
$i$ and $j$ of these, the probability of both passing is
$\alpha_{K-i}(t)\alpha_{K-j}(t)$ from the
[two-look formula](risk.md#two-independent-panels-with-preassigned-responses).
Write $d=i+j$ and $e$ for their number of common misses. Then

$$
E[d]\le 2K/5,\quad E[e]\le KB,\quad e\ge\max(0,d-K).
$$

At every $d$ maximize the product over feasible $i,j$ and call it
$v_d$. The program constructs nonnegative $x,y$ such that

$$
v_d\le v_0+xd+y\max(0,d-K).
$$

Take the largest slope from zero through $1,\ldots,K$ for $x$, then
the smallest $y$ satisfying the remaining inequalities. The expected
risk is at most $v_0+2Kx/5+KBy$. Mix the origin and the two maximizing
slope points to attain both moment bounds. The code checks positive
weights and exact equality for the instances reported. Choose
minimally overlapping missed sets at each point, randomly permute
the defect names and randomly exchange panel roles. Every individual
defect then has marginal miss probability 20% on each panel and
joint miss probability $B$. This verifies feasibility at packet level.

For example, at $N=2863$ and $t=131$, the panels miss counts
$(0,0)$, $(75,3)$ or $(77,77)$ before the random exchange.
The last case has probability about 4.105% and both panels always
pass it. The two other cases supply the remaining risk. At $t=H$,
solve the same upper line for equality at 5%. Its positive attaining
weights persist under a small increase of $B$ and $y>0$, so no
larger cap can guarantee 5%. Later first looks cannot increase risk.
The short-list check enumerates all response-set pairs, orders up to
the final look and vertices of the two-moment problem independently.
