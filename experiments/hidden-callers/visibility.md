# Can a partial record still distinguish the sign?

T-4407 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Supplement plan](visibility-plan.md) · [Examples](visibility.py) ·
[Output](visibility.txt) · [Both comparisons and window formula](signatures.md)

The [perfect signatures](signatures.md) result concerns deterministic
reports on every event. Here reports can be noisy and events can be
missed. A distinction survives even if true individual identities are
available at **every recorded** event.

## What must be known

Let a stationary finite speaker chain have strictly positive transition
matrix $T$ and frequencies $\pi$ (row vectors throughout). Given
current speaker $i$, record the event with probability $r_i>0$.
Conditional on recording, draw its joint report from row $i$ of a
**known** stochastic matrix $B$. The draw and capture probability
depend on the current state alone, including no dependence on the
previous speaker once the current one is given. Different events use
independent draws conditional on the state sequence. The reporters
within one event need not be independent.

No spurious events or order errors. Observe consecutive detected
reports and, on a representative sample of such pairs, whether there
was **no** missed event between them. The bit stays linked to those
reports. All arguments use population probabilities. This follows the
[adjacency audit in #4005](https://github.com/weals-theater/whales2human/pull/4005)
with a calibrated joint report matrix and any finite number of states.
We do not estimate $B$.

Write $R=\operatorname{diag}(r)$, $V=TR$, $Q$ for the speaker transition
at detections and $\rho=\pi R/(\pi r)$ for the stationary detected
frequencies, with $r$ in the denominator a column. The ordinary pair
law and the pair law weighted by the true-adjacency indicator are

$$
B^\top\operatorname{diag}(\rho)QB,\qquad
B^\top\operatorname{diag}(\rho)VB .
$$

If $B$ has full row rank, use a right inverse and its transpose.
Summing rows of the recovered first matrix gives $\rho$, so division
recovers both $Q$ and $V$.

## Known true frequencies

**Full row rank of B is necessary and sufficient for a universal
guarantee on either sign.** With full rank and $\pi$ known, use
$r_i=\lambda\rho_i/\pi_i$. The sum of any row of
$V\operatorname{diag}(\pi_i/\rho_i)$ gives $\lambda=\pi r$ because
the product equals $\lambda T$. This needs no inverse of $T$.

If rank is deficient, choose nonzero $u$ with
$u^\top\Pi B=0$, where $\Pi=\operatorname{diag}(\pi)$. Thus $\pi u=0$.
Set $J_{ij}=\pi_j$ and

$$
T_z=J+z\,uu^\top\Pi/(u^\top\Pi u).
$$

For sufficiently small opposite nonzero $z$ these are strictly positive
reversible chains. Since $T_zB=JB$, every next report before thinning
has law $\pi B$ whatever the previous state. The unthinned reports are
independent, as are fair independent retention decisions. Even exact
gap sizes therefore leave the two observed laws identical. But lag
coincidence is

$$
q_k=\sum_i\pi_i^2+z^k\frac{\sum_i\pi_i^2 u_i^2}{u^\top\Pi u}.
$$

Both signs reverse by the [window formula](signatures.md#proof). For
three equally frequent speakers use binary first-mark probabilities
$1,1/2,0$, $u=(1,-2,1)^\top$ and $z=\pm1/4$. The rows are all
different, yet true switch probabilities are $7/12$ and $3/4$
against $2/3$. Distinct rows alone do not suffice.

## Unknown true frequencies, calibrated B of full row rank

Put $d_i=1/r_i$ and $D=\operatorname{diag}(d)$. One missed step has
matrix $V(D-I)$. It has row sums strictly below one, hence

$$
Q=[I-V(D-I)]^{-1}V=V[I-(D-I)V]^{-1}.
$$

The second inverse exists by the same nonzero spectrum of the two
products. **All compatible rates** are given by $d_i\ge1$ and

$$
V D Q=Q-V+VQ.
$$

Necessity follows on multiplying out. Conversely multiplying this
equation by the ones column gives $Vd=\mathbf1$, so $T=VD$ is
stochastic and reproduces $Q$. Also $Q=V+Q(D-I)V$ implies
$\rho D V=\rho$. Thus $\pi=\rho D/(\rho d)$ is stationary for $T$.

Two solutions differ by a direction $h$ satisfying

$$
V\operatorname{diag}(h)V=0 .
$$

This follows by replacing $Q$ on the right of $V\operatorname{diag}(h)Q=0$
using the second factorization above. Conversely every such
change staying within $d_i\ge1$ works. Even the full law of reported
sequences with the **number** of missed events in every gap adds no
restriction. The kernel for exactly $m$ misses is $[V(D-I)]^m V$.
Each occurrence of a change is flanked by $V$ on both sides, so all
terms with changes vanish. Combining these kernels with $\rho$ and $B$
gives all finite detected sequences with gap counts.

Although individual rates can vary, **overall coverage is fixed**.
We have $Vh=0$ by the stochasticity condition, and $\rho$ is in the
row space of $V$ since $\rho D V=\rho$. Thus $\rho h=0$ and coverage
$1/(\rho d)$ stays fixed.

Invertible $T$ suffices for uniqueness. It is unnecessary. With three
uniform states, $r_i=1/2$ and $T_{ij}=(1+u_i u_j/4)/3$ for
$u=(-1,0,1)$, $T$ has rank two. The null condition forces the sums
of $h_i$, $h_i u_i$, $h_i u_i^2$ all to vanish, hence $h=0$.

## A direct interval for either comparison

The feasible rates give exact ranges even when they are not unique.
Let $L=\rho d$ and $H_k=T^kR=(VD)^{k-1}V$. As for the gap kernels,
$H_k$ is unchanged by any feasible change of $d$. Thus

$$
q_k=\frac1L\sum_i\rho_i(H_k)_{ii}d_i^2,\qquad
\sum_i\pi_i^2=\frac1{L^2}\sum_i\rho_i^2d_i^2 .
$$

Optimize the desired linear combination of these quantities as a
quadratic on the feasible polytope of **inverse** rates. It is compact
since $Vd=\mathbf1$ and $V$ is strictly positive. For a finite procedure,
fix each possible subset of coordinates at one and impose the linear
equalities. Solve for a feasible point where the gradient along that
affine space is zero. On each face, all such stationary points have the
same value since the derivative is linear along any line joining them.
Include zero-dimensional faces. Extremizers occur in the relative
interior of some face, so the smallest and largest candidates suffice.
Continuity along a line between them gives every intermediate value.
The input here is an exact population law. Sampling uncertainty in
$Q,V,B$ would need separate treatment.

## Why three states still give the sign

With at most three states, even if rates are ambiguous, **both signs
are determined**. In rank one every possible $T$ has independent
successive speakers. Full rank already gives uniqueness. The only
remaining case is rank two on three states.

If a nonzero feasible difference $h$ exists, it has exactly two nonzero
entries. A single entry cannot satisfy $Vh=0$ by positivity. With
three, the rank-two image of $\operatorname{diag}(h)V$ could not
lie inside the one-dimensional kernel of $V$. Thus two columns of
$V$ are proportional. The null condition then forces the corresponding
two rows to be equal. Every feasible difference uses this same pair
since $\ker V$ has dimension one.

Merge this pair. In every compatible $T=VD$ its two rows remain equal.
The column of the remaining state stays fixed, so the two-group
transition stays fixed. Within the merged group the split has the same
probabilities from any previous speaker by proportionality of columns.
At stationarity these probabilities are $\pi_i/\mu_g$ in group $g$
of mass $\mu_g$. Let $s$ be the second eigenvalue of the two-group
chain. At lag $k\ge1$ group $g$ returns with probability
$\mu_g+(1-\mu_g)s^k$, giving

$$
q_k=\sum_i\pi_i^2+s^k\sum_i\pi_i^2(1/\mu_{g(i)}-1).
$$

The coefficient is positive and $|s|<1$, so both excess signs equal
$-\operatorname{sign}(s)$. The actual switch fraction may vary. This
three-state argument was derived after writing the supplementary plan.

## The first ambiguity at four states

Report every detected speaker perfectly ($B=I$). Take

$$
\pi=(1/4,1/4,1/4,1/4)\quad\text{or}\quad
(1/8,3/8,1/4,1/4),\qquad r_i=1/(16\pi_i).
$$

Use $u=(1,1,-1,-1)$, $w=(0,0,1,-1)$, $a=1/64$, $b=-17/1024$ and

$$
T_{ij}=\pi_j[1+a u_i u_j+2b w_i w_j].
$$

Both chains are positive and reversible. The vectors $u,\sqrt2 w$ are
orthonormal with zero mean under either $\pi$. Coverage is $1/4$.
Both have the same uniform $\rho$ and the same $V$. Its first two
columns coincide, as do its first two rows, so the rate change
$h=(-2,2,0,0)$ satisfies the null condition. All gap kernels agree.

Writing $A=\sum_i\pi_i^2$, orthogonality gives $q_k=A+A a^k+b^k/4$.
The two $A$ values are $1/4$ and $9/32$. At lag one the true switch
excess is respectively **+1/4096 and −1/4096**. For all later lags,
$|q_k-A|\le(9/32)a^2+b^2/4<1/4096$. The expected finite-window signs
therefore also differ for every fixed length at least three. In this
example **the true frequency baseline changes too**.

Here the full feasible set has $d=(4-t,4+t,4,4)^\top$ with
$-3\le t\le3$. Indeed $V$ has rank three, the direction is admissible,
and the lower bound on each coordinate gives the endpoints. Hence
$A=1/4+t^2/128$. The excess against independent draws is
$(2-t^2)/8192$, with **sharp interval $[-7/8192,\,2/8192]$**. At either
endpoint of the inverse-rate interval one speaker is always captured.
Both strict signs above also occur with every capture probability
below one.

These are exact population boundaries. The examples require no noisy
adjacency judgments or dependence between events beyond the speaker
chain itself. They say nothing about the conditioning of these
inversions with limited data, the actual number of speakers in S19A,
or which assignments in the [field audit](README.md) are biologically
plausible.
