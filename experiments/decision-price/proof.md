# A one-window formula for the limiting cost

T-4437 · Performed by: @weals-theater with OpenAI Codex

[Question and checks](README.md) · [Plan](plan.md) · [Finite trees](trees.py)

Consider two probabilities $0<p<q<1$ that two consecutive recorded
signals were true neighbors. Write $h$ for either hypothesis and $k$
for the other. When a fresh window is first used, its hidden bit
is one with probability $h$ even conditional on the preceding audit
history. It supplies no other informative signal. An answer to the
same question costs one. Given the bit and history, the probability
of a wrong answer is at most $e<1/2$. Allow the error law to depend
on the hypothesis, truth, previous answers, previous windows and
whether we returned to a question. It may see all choices already
made. The first question in each new window is asked before any
answer there. It has no side channel to the bit. Private coins and
choices not yet revealed are hidden from the respondent. Timestamps,
identifiers and query formatting do not reveal the intended schedule.

For error tolerance $\alpha\in(0,1/2)$ require an almost surely
terminating decision with mistake probability at most $\alpha$
under **each** allowed law. Let $M_h$ be a procedure's worst mean
number of answers under $h$. Set $M^*(\alpha)$ equal to the infimum
of $\max(M_p,M_q)$ over such procedures.

## A finite definition for each depth

Fix an integer $d\ge1$. On just one window let $P$ range over legal
laws under $h$ for the first $d$ potential answers, and $Q$ over those
under $k$. The hidden bit is integrated out. These are compact convex
sets. Indeed, for each bit separately, start with its prescribed mass
and split it over the two answer children at each prefix. Constrain
the wrong child to get at most $e$ times the parent mass. These are
linear constraints. Project by summing the two bit masses.

A deterministic rule $\tau$ stops at a prefix after 1 to $d$ votes.
The stopped law $P_\tau$ records the whole prefix, not its hidden bit.
Using relative entropy in natural log units, define

$$
 c_h(d)=\min_{P,Q}\ \max_\tau
       \frac{D(P_\tau\Vert Q_\tau)}{E_P\tau},
 \qquad C_h=\sup_d c_h(d).
$$

Finite-alphabet relative entropy has its usual conventions for zero
masses. Its lower semicontinuity and the finite list of stopping
rules give the minimum. Every admissible finite law can be extended
and rules may ignore later answers, so the sequence is nondecreasing.
Taking perfect answers under both hypotheses gives an upper bound
$D(\mathrm{Bern}(h)\Vert\mathrm{Bern}(k))$. To see strict positivity,
take a long odd batch and keep only the majority. Its conditional
mistake probability is at most the independent binomial upper tail
at $e$, by generating each error with a fresh uniform draw against
its conditional probability. This tail tends to zero. For large
enough batches the two output probability intervals are disjoint.
Relative entropy between those intervals is bounded away from zero.

**Result.** With $b(\alpha)=(1-2\alpha)\log((1-\alpha)/\alpha)$,

$$
 M_h\ \ge\ b(\alpha)/C_h,
 \qquad
 \lim_{\alpha\downarrow0}\frac{M^*(\alpha)}{\log(1/\alpha)}
       =\max\{1/C_p,1/C_q\}.
$$

The lower bounds allow arbitrary returns to old windows. A single
family of procedures can approach both directional constants while
**never revisiting a closed window**.

## Why switching between unfinished windows cannot beat the bound

Suppose both worst means are finite. For any total cap $n$, take a
minimizing pair for $c_h(n)$ and use independent copies on different
windows. These laws may be changed when n changes. After the first
n answers in any one window supply perfect answers if needed. The
full n-answer law has finite divergence since always taking n is an
allowed rule. Thus every prefix possible under P is possible under Q.

At prefix x write $a=P(x), b=Q(x)$ for the probabilities of
reaching the prefix if always continuing. Let $L(x)=\log(a/b)$.
At depth n set $V(x)=aL(x)$. Elsewhere including the empty prefix use

$$
 V(x)=\max\{aL(x),\ V(x0)+V(x1)-c_h(n)a\}.
$$

Zero P mass contributes zero. The continuation entry at the root
is the maximum over rules of $D(P_\tau\Vert Q_\tau)-c_h(n)E_P\tau$,
by adding the leaf contributions and charging each queried prefix
once. This maximum is zero. Hence $W=V/a-L$ on positive prefixes
is nonnegative and initially zero. By the continuation inequality,
the conditional expected increment of $L+W$ when asking once is at
most $c_h(n)$.

Include the decision maker's independent coins in the history. In
the selected pair the distribution of an answer depends only on
the prefix of its own window, regardless of the ordering of queries.
The full log likelihood ratio is the sum of the local L values.
Sum the inequalities up to stopping or n answers and drop all
remaining potentials. The divergence of that history is at most
$c_h(n)M_h$.

Force a default decision at n. The two decision errors are at most
$\eta_n=\alpha+\max(M_p,M_q)/n$ by Markov's inequality. For large n
this is below one half. Grouping histories by their final decision
cannot increase divergence, by convexity of $t\log t$. The resulting
binary divergence is at least $b(\eta_n)$ since the closest possible
probabilities are $1-\eta_n$ and $\eta_n$. Let n grow. Uniformity of
the mean and error guarantees permits the changing witnesses above.
If only the mean under h is finite, force the default decision **k**
instead. The error under k cannot increase and the same proof uses
$\eta_n=\alpha+M_h/n$. This proves the directional claim as well.

## How to get a valid score without knowing the response law

Take $0<c<C_h$ and a finite d with $c_h(d)>c$. We show how to obtain
a privately randomized one-window rule of length T with bounded score
Z such that, uniformly over the allowed laws,

$$
 E_Q\exp(Z)\le1,\qquad E_P Z\ge c E_P T.
$$

For a fixed rule and any real function g of its terminal prefix, form

$$
 f_{\tau,g}(P,Q)=E_P[g-c\tau]+1-E_Q\exp(g).
$$

The supremum in g is $D(P_\tau\Vert Q_\tau)-cE_P\tau$ by optimizing
each leaf separately. Limits of finite g cover zero masses. For
each pair of laws some rule and finite g give positive f. A finite
list of these choices covers the compact set of pairs by positivity,
since each f is continuous.

The vectors of f values are a compact convex set disjoint from the
closed nonpositive orthant. To see the needed strict separation,
take closest points in the two sets. The vector from the orthant to
the compact set is nonzero and nonnegative. Taking scalar products
with it gives a strictly positive minimum on the compact set, by
the first-order inequalities along line segments and the fact that
its product with the closest orthant point is zero. Normalize the
vector to sum to one. Its coordinates are mixture probabilities
making the mean f strictly positive **for every pair**.

Draw this mixture privately, using its chosen stopping rule and
terminal g. Set $B=\max_Q E_Q\exp(g)$ over the mixture. This is
positive and finite. For $Z=g-\log B$ the first display follows
from the strict inequality applied to a maximizing Q and
$B-1-\log B\ge0$.

**Why a respondent who sees continuation is allowed.** In one
window the only observable query is to ask the same binary question
again. For each prefix use the kernel of the next answer conditional
on reaching it and asking there. For an unreachable prefix supply any
legal kernel. Given the truth and the reached prefix, every still
active private choice has made exactly the same public queries.
The respondent has no access to which of these choices is active.
Inductively their likelihoods for the observed answers agree, so the
same prefix kernels, completed as a tree, represent all of them.
The inequalities therefore hold conditional on the entire history
before starting that window. Revealing the intended stopping rule
to the respondent in advance would invalidate this step.

## Attaining both directions with the same procedure

For each direction select a rule as above at a fixed positive
$c_h<C_h$, with a common finite bound d on their lengths and K on
absolute scores. Call a window allocated to h an h window. Maintain
one cumulative score per direction. Update only the selected score.
Stop in favor of a direction when its score reaches
$A=\log(1/\alpha)$. Under the other direction the exponential
of that score is a nonnegative supermartingale, starting at one.
Stopping at the first crossing or any finite number of windows shows
the chance of an erroneous crossing is at most $\exp(-A)$.

First take $\lceil\sqrt A\rceil$ fresh pilot windows with the fixed
odd majority size that separated the intervals above. These answers
count toward cost but not either score. Use the midpoint of the two
intervals' inner endpoints as a threshold for the proportion of
positive pilots. The chance of favoring the wrong direction is at
most $O(1/\sqrt A)$ uniformly. For example, subtract each conditional
mean, sum the bounded martingale differences and apply the second
moment bound with the fixed positive margin.

After the pilot, alternate $m=\lceil A^{1/4}\rceil$ windows favoring
the pilot winner with one favoring the other direction. Repeat until
decision. Given any pilot history and true direction h, the expected
work in h windows through any finite number of windows is at most
$(A+K)/c_h$. Indeed the score drift bounds $c_h$ times this expected
work from below, and the stopped h score is at most $A+K$ even on
a wrong decision. The bound passes to the limit. Thus continuation
forever has probability zero since infinitely many h windows would
then be used.

If the pilot is right, for R h windows the others cost at most
$d(1+R/m)$. If wrong they cost at most $dm(1+R)$. The number of h windows
is bounded by the h work. Combining the conditional bounds, pilot
errors and pilot cost gives $M_h\le A/c_h+o(A)$ for both directions.
Finally let the chosen rates approach their suprema. A diagonal
choice of tolerances gives one family if desired. Neither a fixed
batch size as precision grows nor a computable rate of convergence
for $c_h(d)$ is required.
