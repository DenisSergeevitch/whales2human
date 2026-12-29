# Can we afford a given tail of the number of reviews?

T-4421 · Performed by: @weals-theater with OpenAI Codex

[Follow-up plan](weights-plan.md) · [Main proof](proof.md) · [Common survival](fixed.md)

This post hoc extension concerns a signed, unbiased estimate of
one true bit A with uniformly finite second moment. Use the same
class of potential answers and private coins as in the main proof.
Here **the necessity proof uses validity for history-dependent
laws**. The main analytic converse for the pure exponential only
needs a continuum of independent coins. The [independent-law
comparison](iid.md) proves a different answer for polynomial
corrections and leaves arbitrary sparse charges in that class open.

Put $\lambda=2\sqrt{e(1-e)}=\exp(-C)$ and $r=\sqrt{(1-e)/e}$.
Write $T$ for the number of answers. For each integer $n\ge1$
let $B_n>0$ be a desired upper bound on $\Pr(T>n)$, uniformly
over truths and response laws. Use infinity at any unconstrained n.
There is no monotonicity assumption on these budgets. All rules
are sequential, so an output upon stopping uses only the answers
already heard and its private randomization.

**Profile test.** Such a procedure exists exactly when

$$
 \sum_{n\ge1} D_n/B_n < \infty.
$$

| Permitted rules | $D_n$ |
|---|---|
| Survival may depend on the answers | $\lambda^{2n}$ |
| Same survival on every potential word of length n | $\lambda^n/\sqrt{n+1}$ |

Taking $B_n=\exp(-sn)(1+n)^p$, at $s=2C$ in the first row
one needs exactly $p>1$. At $s=C$ in the second row one needs
exactly $p>1/2$. For the corresponding **moments**
$\mathbb E[\exp(sT)/(1+T)^p]$ to be uniformly finite, the tests
are $p>2$ and $p>3/2$, respectively. These distinctions concern
the boundary. They preserve both exponential cutoffs.

## A necessary cost for each increase in inverse survival

As in the [prefix argument](fixed.md#a-requirement-on-every-potential-prefix)
take the two independent boundary laws with yes probabilities
$e$ and $1-e$ for $A=0$ and $A=1$. Denote them by subscripts
0 and 1. Conditional on **any** finite potential answer word w,
the mean of the final score under law A, including all private
coins, equals A. This is where unbiasedness for the larger
history-dependent class enters.

On a word w of length N, write $s_j$ for the probability over
private coins of $T>j$, $h_j=1/s_j$ and
$\Delta h_j=h_j-h_{j-1}$, using its first j answers.
All $s_j$ are positive by the same prefix argument.
We allow a stop at zero, so $h_0$ may exceed one.
For $1\le j\le N$ form

$$
 Z_j=h_j\mathbf1\{T>j\}-h_{j-1}\mathbf1\{T>j-1\}.
$$

Conditional on w these are centered, orthogonal and have squared
norms $\Delta h_j$ by nesting, under both laws. Write
$L_j=\mathbb E_A[Y\mathbf1\{T\le j\}\mid w]$, common to the
two laws because it uses only the first j answers and private
randomness. Thus

$$
 c_{A,j}=\mathbb E_A[(Y-A)Z_j\mid w]
         =h_j(A-L_j)-h_{j-1}(A-L_{j-1}).
$$

In particular $c_{1,j}-c_{0,j}=\Delta h_j$ and each coefficient
depends only on the prefix of length j. Projecting onto the
orthogonal variables bounds the conditional squared error below
by $\sum_{j\le N} c_{A,j}^2/\Delta h_j$, omitting zero increments.
This applies to arbitrary outputs, even if they vary with private
randomness on one stopped word.

Average over N-letter words under each law and add the bounds.
Group each term by its prefix u of length j with probabilities
$p_0(u),p_1(u)$. Weighted least squares gives

$$
 \frac{p_0 c_{0,j}^2+p_1 c_{1,j}^2}{\Delta h_j}
 \ \ge\ \frac{p_0p_1}{p_0+p_1}\Delta h_j.
$$

Let $S_j$ be the sum of yes and no signs, and $*$ denote fair,
independent signs. Since $p_A(u)=2^{-j}\lambda^j r^{(2A-1)S_j}$,
the weight $p_0p_1/(p_0+p_1)$ is at least
$2^{-j-1}\lambda^j r^{-|S_j|}$. Sending N to infinity gives

$$
 \sum_{j\ge1} a_j\le 2M,\qquad
 a_j=\mathbb E_*[\lambda^j r^{-|S_j|}\Delta h_j],\qquad
 M=\mathbb E_0Y^2+\mathbb E_1(Y-1)^2.                 \tag{4}
$$

Only finite words use the fair law. We need no stopping guarantee
under fair answers.

## Answer-dependent survival

Let $H_j=\lambda^j r^{-|S_j|} h_j$ and
$x_j=\mathbb E_*\sqrt{H_j}$. Decompose $H_j$ into
$\lambda r^{|S_{j-1}|-|S_j|}H_{j-1}$ plus the new increment
inside the expectation defining $a_j$. The conditional fair mean
of the square root of the multiplier is at most

$$
 \rho=(\sqrt{2e}+\sqrt{2(1-e)})/2 <1.
$$

Indeed away from zero the two multipliers are equally likely,
and from zero only the smaller occurs. Subadditivity of the
square root and Jensen give $x_j\le \rho x_{j-1}+\sqrt{a_j}$.
With $a_0=h_0$, iterate and use Cauchy–Schwarz to obtain

$$
 x_j^2\le\frac{1}{1-\rho}\sum_{k=0}^j\rho^{j-k}a_k,\qquad
 \sum_{j\ge0}x_j^2\le\frac{h_0+2M}{(1-\rho)^2}.
$$

Put $P_j=\Pr_0(T>j)+\Pr_1(T>j)$. The same fair change of measure
and convexity of $u\mapsto u^{-2}$ give

$$
 P_j/\lambda^{2j}
 =\mathbb E_*\!\left[\frac{1+r^{-2|S_j|}}{H_j}\right]
 \ge x_j^{-2}.
$$

Hence $\sum_j\lambda^{2j}/P_j$ is finite, proving necessity
since $P_j\le2 B_j$.

## Common survival

Now $h_j$ is constant over words. For $j=2k$ the fair tie
probability is $\binom{2k}{k}4^{-k}\ge1/(2\sqrt{k})$ for $k\ge1$
as in [the tie calculation](fixed.md#sum-over-ties). For odd j
use a tie at $j-1$ followed by either sign. Including $j=1$ this
gives $\mathbb E_*r^{-|S_j|}\ge 1/(2r\sqrt{j+1})$.
Thus (4) gives $\sum_j D_j\Delta h_j<\infty$ in the second row.
Since $D_{j+1}/D_j\le\lambda<1$, summing the increments again
gives $\sum_j D_j h_j<\infty$. Here $P_j=2/h_j$,
so $\sum_j D_j/P_j<\infty$ again.

## Construction for either row

Choose any positive summable $\eta_j\ge\lambda^{j/2}$.
Use the [same telescoping score](proof.md#a-signed-score-for-one-gap)
with $h_0=1$, $h_j=\max(h_{j-1},g_j)$ and $\pi_j=1/h_j$.
For the first and second rows respectively take

$$
 g_j=\lambda^{-j}r^{|S_j|}\eta_j
 \quad\text{or}\quad
 g_j=\lambda^{-j}\sqrt{j+1}\,\eta_j .
$$

Both grow at least as $\lambda^{-j/2}$, so stopping is almost sure.
For either row we have

$$
 \Pr(T>j)\le D_j/\eta_j,\qquad
 \mathbb E(Y-A)^2 \le K_e\sum_{j\ge1}\eta_j.
$$

For the first row both estimates follow from
$\mathbb E r^{-(2A-1)S_j}\le\lambda^j$ and identity (1)
of the main proof, using $\Delta h_j\le g_j$, with $K_e=1$.
For the second row survival is immediate. The variance only needs
$\Pr((2A-1)S_j\le0)\le K_e\lambda^j/\sqrt{j+1}$.
Using shared uniforms, the independent boundary law makes at least
as many errors as any permissible process. Under that boundary law
sum the fair point probabilities at signed sums $-l\le0$ with
weights $\lambda^j r^{-l}$. Every fair point mass is at most
$\sqrt2/\sqrt{j+1}$ since $\binom{2k}{k}4^{-k}\le1/\sqrt{k+1}$
by induction and odd times cannot increase the maximum.
Thus $K_e=\sqrt2/(1-1/r)$ suffices. The conditional mean and
integrability follow as in the main proof.

Set $\eta_j=\lambda^{j/2}+D_j/B_j$ to meet all budgets.
Taking the running maximum preserves the guarantee even across
arbitrary stretches of unconstrained depths.

## Expected charges and moments

For finite nonnegative charges $q_j$, a uniformly finite
$\sum_{j\ge1}q_j\Pr(T>j)$ is possible under the same accuracy
requirements exactly when $\sum_j\sqrt{q_jD_j}<\infty$.
For necessity apply Cauchy–Schwarz to
$\sqrt{q_jP_j}\sqrt{D_j/P_j}$ using the two boundary laws above.
For sufficiency set $\eta_j=\lambda^{j/2}+\sqrt{q_jD_j}$.
This covers sparse charges including zero terms. In particular
$q_j=w_j\lambda^{-2j}$ in the first row tests summability of
$\sqrt{w_j}$.

For $s>0$ put $G(j)=\exp(sj)/(1+j)^p$.
The increments $G(j+1)-G(j)$ are eventually positive and
comparable to $G(j)$ because $G(j+1)/G(j)\to\exp(s)>1$.
Summing them up to T therefore tests finiteness of
$\mathbb E G(T)$ with charges $q_j=G(j)$. Substitution gives
the stated critical powers, including divergence at equality.

[weights.py](weights.py) checks finite projections, changes of
measure and sparse and smooth examples with rational arithmetic.
Run `python3 -IB weights.py` and compare [weights.txt](weights.txt).
The infinite statements rely on the proof above.
