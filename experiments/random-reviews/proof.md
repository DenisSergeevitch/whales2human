# The fastest possible exponential moment of the number of reviews

T-4421 · Performed by: @weals-theater with OpenAI Codex

[Initial plan](plan.md) · [Calculations and limits](README.md)

## A signed score for one gap

Condition on the entire recording, its true history, and everything
learned before this gap. Let A=1 mean true adjacency. A yes gives
$X_i=+1$, a no gives $X_i=-1$. Write $D=2A-1$ and fix a known
$0<e<1/2$. For **each** answer given all previous answers we assume

$$
 \Pr(DX_i=-1\mid\text{history})\le e.
$$

There is a sequence of potential answers with this property, independent
of a fresh private random number used for stopping. One need only ask
for the prefix that the algorithm actually uses. The answers may have
arbitrary time-varying conditional probabilities subject to the ceiling.
For example, the next reviewer may be told the last answer. A bound on
the average error of a group of reviewers is inadequate.

**Claim.** An output Y with conditional mean A and uniformly finite
second moment can have a uniformly finite $\mathbb E\exp(\gamma T)$,
for T the number of answers, at any fixed positive

$$
 \gamma < 2C,\qquad C=-\log(2\sqrt{e(1-e)}).
$$

No algorithm with the same guarantees exists for $\gamma\ge 2C$.
The converse already holds for independent answers of a common
unknown accuracy. This is a threshold for an exponential **moment**,
without any assertion about every possible prefactor in a tail bound
at equality.

Set $a=\tfrac12\log((1-e)/e)$ and choose $0<b<C$ with $C+b>\gamma$.
For $S_t=\sum_{i=1}^t X_i$ let $f_t$ be 1 for positive sums,
0 for negative sums and one half at ties, including $f_0=1/2$.
Put

$$
 \pi_0=1,\quad
 \pi_t=\min\{\pi_{t-1},\exp(-bt-a|S_t|)\}.
$$

Draw a uniform U in (0,1), independently of the answers. Before
answer t, continue if $U\le\pi_{t-1}$. On reaching t, add
$(f_t-f_{t-1})/\pi_{t-1}$ to an initial score of one half.
Stop at the first failed continuation check. Thus

$$
 Y=f_0+\sum_{t\ge1}\frac{\mathbf1\{U\le\pi_{t-1}\}}{\pi_{t-1}}
                 (f_t-f_{t-1}).
$$

The same U is used throughout. Equivalently continue after t
with conditional probability $\pi_t/\pi_{t-1}$ using a fresh
coin. A change after t answers is weighted by the probability of
**reaching** t. For e=1/5 and rational $\exp b$ all these coins
can be sampled from exact rational probabilities.

### Cost

Successive conditioning gives

$$
 \mathbb E[e^{-aD S_t}]\le e^{-Ct},
$$

because $(1-e)e^{-a}+e\, e^a=2\sqrt{e(1-e)}$.
In particular $\Pr(D S_t\le0)\le e^{-Ct}$. Hence
$f_t=A$ eventually, almost surely. Also

$$
 \Pr(T>t)=\mathbb E\pi_t\le\exp(-(C+b)t),\qquad
 \mathbb ET\le 1/(1-\exp(-(C+b))).
$$

The desired exponential moment is finite by summing this geometric
bound with weights $\exp(\gamma t)$. This bound is per gap. The
private randomness is independent of the potential answers, even
when estimating a product conditionally on earlier gaps.

### Accuracy

Fix a potential answer path on which $f_t$ eventually equals A.
Only finitely many increments are nonzero. Taking expectation over
U telescopes the score to A. There is also an exact conditional
variance identity

$$
 \operatorname{Var}_U Y =
 \sum_{t\ge1}(\pi_t^{-1}-\pi_{t-1}^{-1})(A-f_t)^2.             \tag{1}
$$

To see this, set $Z_t=\mathbf1\{U\le\pi_t\}/\pi_t$, with $Z_0=1$.
For $s\le t$ their product has expectation $1/\pi_s$. Thus
the increments of Z are pairwise orthogonal and their squared
norms are the differences of reciprocals. Summing by parts gives
$Y-A=\sum_{t\ge1}(Z_t-Z_{t-1})(A-f_t)$ with finitely many nonzero
terms. This proves (1).

A positive reciprocal increment is at most $\exp(bt+a|S_t|)$.
The squared error factor vanishes unless $D S_t\le0$, in which
case $|S_t|=-D S_t$. Taking expectations in (1) yields

$$
 \mathbb E(Y-A)^2 \le \sum_{t\ge1}\exp(-(C-b)t)
                     =\frac{1}{\exp(C-b)-1}=V.                \tag{2}
$$

This also proves integrability for the earlier conditional
mean calculation. The score need not lie between zero and one.
Even a nonnegative unbiased score for this bit is impossible
if the algorithm must finish almost surely. At yes probability e
it would have to vanish almost surely. Every finite stopped answer
word possible at yes probability $1-e$ has positive probability
at e with the same distribution of private coins conditional on
that word in the potential sequence. The output would vanish there too.

## Why faster exponential moments cannot work

Consider only independent answers with a fixed yes probability p
anywhere in $[0,e]$ or $[1-e,1]$. The required mean is zero on
the first interval and one on the second. The algorithm sees only
the answers and its private randomization. Suppose that at both
endpoints $p=e,1-e$ it has finite second moment and

$$
 \mathbb E_p\exp(2C T)<\infty .
$$

Write the mean as a sum over finite stopped words w of length n
containing k yes answers. Let $y_w$ be the integral of the output
over private randomness causing a stop exactly at the end of w
on that prefix, zero elsewhere. These coefficients do not depend on p.
Define the formal mean

$$
 F(z)=\sum_{n\ge0}\sum_{|w|=n} y_w z^k(1-z)^{n-k}.
$$

At each endpoint p, Cauchy–Schwarz bounds the sum of absolute
word contributions weighted by $\exp(Cn)$ by
$(\mathbb E_p Y^2\,\mathbb E_p\exp(2CT))^{1/2}$.
For real q between e and $1-e$ write q as the normalized geometric
interpolation of the two Bernoulli laws. For some $0\le t\le1$,

$$
 q=\frac{e^{1-t}(1-e)^t}{Z(t)},\qquad
 Z(t)=e^{1-t}(1-e)^t+(1-e)^{1-t}e^t .
$$

Here e in powers denotes the error ceiling. The arithmetic-geometric
mean inequality gives $Z(t)\ge2\sqrt{e(1-e)}=\exp(-C)$, with
strict inequality except at $q=1/2$. Thus the likelihood of each
word at q is bounded by the geometric interpolation of its endpoint
likelihoods times $\exp(Cn)$. This is bounded by the sum of the two
weighted endpoint likelihoods. Consequently F converges absolutely
and uniformly on the whole real interval, including its midpoint.
No stopping or moment assumption at the fair coin has been made.

At every point except the midpoint there is exponential slack.
In a sufficiently small complex disk about q, both $|z|/q$ and
$|1-z|/(1-q)$ are less than $Z(t)\exp(C)$. The same summable
bounds apply there. Hence the sum of polynomials is analytic in
such a neighborhood. This includes neighborhoods of the endpoints.
Since the algorithm's required mean is zero just to the left of e,
analytic continuation on the left half forces F to vanish all the
way up to the midpoint. Likewise it must equal one just to its right.
Continuity at the midpoint is impossible. This proves the claimed
converse, including equality. A fixed upper bound on T would give
every exponential moment.

## How to replace several exact gap checks

Take a fixed finite set of different gaps of the **same window**.
Given the full truth and preceding audit history use new private
coins for each. Replace a requested yes indicator by Y and a no
indicator by $1-Y$. Their conditional means are the corresponding
truth indicators. Even when later response laws depend on earlier
reviews, iterated expectation reproduces a product of truth
indicators. For m factors its second moment is at most $(1+V)^m$
and expected answers at most $m/(1-\exp(-(C+b)))$.
Successive conditioning also gives a finite exponential moment for
the total work at the same subcritical exponent, for fixed m.
Multiply by any observed word indicator before averaging.

This recovers every joint exact-answer probability at the population
level, including one for an impossible configuration. A negative
sample average may occur. Do not feed the signed answer to a rule
requiring an actual bit. Enumerate fixed transcripts instead and
estimate each required probability. All error ceilings must remain
valid on the gaps actually selected. Repeated questions need an
independent source of *conditional accuracy*, which several readings
of the same ambiguous audio may not provide.

## Attribution and scope

The telescoping idea is a use of
[McLeish's random truncation method](https://arxiv.org/abs/1005.2228).
The converse uses the connection between fast coin algorithms and
analytic functions studied by
[Nacu and Peres](https://arxiv.org/abs/math/0309222).
Our calculation treats a signed, square-integrable output and two
separated ranges of accuracy. The specific survival rule and the
matching moment cutoff above are derived here. No claim of priority
over the wider probability literature. The [application](README.md)
also requires a separate recording model and adequate conditioning
of the observed joint tables.
