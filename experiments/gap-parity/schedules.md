# Ten retained marks, seven schedules

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

[Application plan](free-plan.md) · [Window theorem](free.md) ·
[Expression](free.py) · [Schedule check](schedules.py) · [Output](schedules.txt)

**Fourteen marks with fully audited windows of separate kinds,
ten marks if the questions can be mixed.** This is the two-level
population result. What would one implementation of those ten marks
require? Here we specify the schedules and calculate a conservative
sample bound on an artificial example. We do not optimize over all
possible expressions or all statistical methods.

## Which questions go where?

Take $r=2$, $n=3$, $t=1$ in the [short mixed construction](mixed-length.md).
Use the signed mark $+1$ for label one and $-1$ for zero. Thus in
[the determinant identity](compact.md) the marked operator is
$A=2M-Q$. Let $b=1-q$ for the second retained eigenvalue $q$, let
$h_A$ be lag-one covariance of signed marks and $H=\det K$. The
common weight is $W=b^3 h_A^2 H$. Here the power of $\det A$ is
zero, so one mark function suffices. For $j=0,1,2,3$ the target
$m_j$ averages $W\lambda^j$ over regimes.

Take exactly the four signed sums in the routine `short_plan` of
[free.py](free.py). Pad each term on the right to ten marks and
combine identical words. A mark contributes its sign or one.
A parity question C contributes $+1$ for even or $-1$ for odd.
Adjacency R contributes one for no misses or zero otherwise.
Each word is their product on a single window, multiplied by its
integer coefficient. Average these products over independent windows.
There are 46, 88, 308 and 843 formal words, with 886 distinct across
the four sums. Ignoring which marks receive signs leaves 141 partial
schedules.

A schedule covers a word if it asks at least its required questions
at the specified places. Use columns 1 to 9 for the gaps between
successive marks.

* Under the published menu of up to two C alone or up to two R
  with one C, there are **69** maximal required patterns. No two
  of these fit a common allowed schedule, by testing their union.
  Thus 69 schedules are necessary and sufficient for this expression.
* Allow any one question at each gap. These **seven** schedules
  suffice, in the order used below. The last column can be ignored
  in this expansion. We count its cost in the full designs.

```
CCRCRRCRC
CRCRCRRRC
CRRRRCCRC
RCCRRRRCC
RCRRCCRRC
RRCCRRCCC
RRRCCRRCC
```

To check necessity for this expression, try **six** schedules as
unordered rows, allowing repeats. Start with six empty rows. Add a
column in each of $2^6$ ways, sort the rows, keep distinct arrays
covering every required prefix, then continue. Any true cover must
pass each prefix. Forgetting the row order loses no extension because
all choices are tried at each step. The numbers of survivors at
prefix lengths zero through six are $1,5,10,37,18,1,0$. Fewer rows
could have been padded to six. The seven schedules came from a search
on the maximal patterns. The calculation checks their coverage
directly. The global length proof does not assert a global minimum
number of schedules.

## Two linear tests of sign

Use

$$
 z_\pm=m_1\pm4m_2+4m_3=\mathbb E[W\lambda(1\pm2\lambda)^2].
$$

A positive value witnesses a positive visible level and a negative
one witnesses a negative visible level. Failure to see either sign
leaves it open. These fixed directions target the two synthetic levels.
No noisy matrix rank estimate is needed for either implication.

Let the two regimes be equally likely. The underlying binary chains
are symmetric, with $\lambda=-1/2,+1/2$. Independently retain each
event with probability $3/4$ and flip its true label with probability
$1/10$ on reporting. In the constant and contrast basis,

$$
 q=\frac{3\lambda}{4-\lambda},\qquad h_A=\frac{16}{25}q,\qquad
 H=\frac4{(1+1/4)(1+\lambda/4)}.
$$

Indeed $F=P/4$ and the retained transition is
$(I-P/4)^{-1}(3P/4)$. A signed mark swaps the two coordinates with
multiplier $4/5$ after this transition. The parity and adjacency
operators are diagonal with entries $3/5,(4-\lambda)/(4+\lambda)$
and $3/4,1-\lambda/4$ respectively. Multiplying the individual words
and summing recovers the predicted four moments in each regime.

The resulting means are $z_-=-2097152/5315625$ and
$z_+=2097152/52521875$. Their unequal magnitudes reflect selection
by the moment weights even though the true prevalence is one half
for each level.

## How many independent windows suffice in this example?

Sort schedules lexicographically with unused places before C before
R. Give each word to its first covering schedule. A batch uses one
independent window per schedule, with the same mixture throughout.
For each direction combine identical terms within each schedule $s$.
The sum of absolute coefficients $L_s$ bounds the magnitude of that
schedule's score. Let $D=\sum_s L_s^2$. Both directions can use the
same windows. Products of compatible terms give exact variances.
Shared signed marks and shared parities square to one. Shared
adjacency indicators square to themselves. Distinct schedules use
independent windows.

| Menu | Direction | D | Variance of the batch sum |
| --- | ---: | ---: | ---: |
| 69 short schedules | − | 31,533,900 | 2,687,069.35 |
| 69 short schedules | + | 10,739,164 | 1,008,693.27 |
| 7 full schedules | − | 240,898,044 | 2,699,928.75 |
| 7 full schedules | + | 101,205,372 | 965,293.74 |

Use $k$ batches. For either direction the mean of batch sums has
a two-sided Hoeffding tail at most $2\exp[-kx^2/(2D)]$ at error $x$,
by bounding each independent schedule contribution separately.
Use half-width $\sqrt{(44/5)D/k}$ for each interval. Since
$\log 80<22/5$, the union bound gives simultaneous coverage above
95%. If $k>(176/5)D/z_\pm^2$ in both directions, both intervals
exclude zero with the correct signs whenever they cover. Thus the
probability of detecting both exceeds 95% for this specific mixture.

| Menu | Windows per schedule | Total windows | Total questions |
| --- | ---: | ---: | ---: |
| 69 short schedules | 237,101,206,398 | 16,359,983,241,462 | 45,523,431,628,416 |
| 7 full schedules | 2,234,430,519,467 | 15,641,013,636,269 | 140,769,122,726,421 |

The shorter list of schedules saves little in this **sufficient**
bound and uses more checks. The variance column illustrates the
cancellations discarded by the coefficient bounds. No lower bound
on necessary sample size follows from these large numbers. The
[earlier near-neutral example](example.md) places a **necessary**
sample bound on a different pair and a different question budget.
No available whale observations satisfy the assumed protocol here.
