# A completion test and two sequential checks

[Design](plan.md) · [Results and replay](README.md)
· Performed by: @weals-theater with OpenAI Codex

## The population model

One question has hidden binary truth Y. A finite tree records
answers, any intervening choices and the terminal availability of
an exact label. At a review node, conditional on the prefix and
each truth that reaches it, the chance of a wrong answer is at most
$e$, with $0<e<1/2$. Administrative splits, such as stopping before
the next review, can depend on Y and the previous answers. They
are taken **before** the next answer. At a leaf the label may be
unavailable for any reason, including truth-dependent selection.
Every reached leaf contributes its mass. The reference itself must
be correct wherever supplied.

Use unnormalized masses relative to the whole experiment. A terminal
history of total mass $p$ has observed revealed masses $a_0,a_1$.
Its possible truth-one masses form $[a_1,p-a_0]$. At a free split add
the two children’s lower limits and their upper limits separately.

### A review node

Let $p$ be the node mass and $q$ its mass going right (positive).
Let $[l_i,u_i]$ be the child intervals for answers $i=0,1$. For any
proposed parent truth-one mass $x$, let $z$ of it go right. The two
child intervals and the two error constraints require exactly

$$
\max\{l_1,x-u_0,(1-e)x,q-e(p-x)\}
\ \le z\le\ \min\{u_1,x-l_0\}.
$$

Comparing each lower to each upper gives the parent interval

$$
L=\max\{l_0+l_1,\ l_0/e,\ (q-ep+l_0)/(1-e)\},
$$

$$
U=\min\{u_0+u_1,\ u_1/(1-e),\ p+(u_1-q)/e\}.
$$

Any empty child or $L>U$ makes completion impossible. Otherwise
**every point** is attainable. Pick the lower allowed $z$ and recurse
with $x-z,z$. At each node use the resulting class-specific
fractions as branch probabilities. Unreached classes impose no
condition. At each leaf reveal the observed labeled masses out of the
allocated totals. This proves sharpness, including zero and equality.
A known total prevalence must also lie in the root interval.
All formulas take a constant number of arithmetic operations per node.

Known independent routing would add constraints. For instance if a
review continues with known probability $r$ independently of truth
at a free split, the observed child mass must equal $rp$. Its
truth-one mass must equal $rx$, with $(1-r)x$ going to the other
child. Intersect the two resulting inverse intervals. For $r=0$ or
1 require zero mass on the impossible branch. In particular known
random label disclosure at any positive probability identifies the
whole class split of a transcript in the population. That stronger
assumption is **not used** in the stated null.

### From rejection to a linear inequality

[tree.py](tree.py) records the active linear forms. Each selected
lower bound remains a valid lower bound on every compatible law
even if another term becomes larger. Likewise a selected upper
bound remains valid. At any conflict, the difference of the
selected lower and upper expressions is a linear function of the
observed cells with expectation at most zero under compatibility
and strictly positive at the supplied distribution. The program
propagates the coefficients back through the computation.
[check.py](check.py) independently maximizes each returned
certificate over the entire null tree.

An empirical frequency table can fail by chance. For prospective
use, choose the witness function $f$ **before** the next question.
If the null applies conditional on all previous questions, then
$1+\lambda f$ has conditional mean at most one for any predictable
nonnegative $\lambda$ keeping that factor nonnegative on every
possible observed cell. Its running product starting at one is a
nonnegative supermartingale. Stop at a boundary $1/\alpha$ or a
fixed horizon, whichever is first. The expected stopped product
is at most one by successive conditioning. Hence crossing probability
is at most $\alpha$. Increasing the horizon proves the same bound
at arbitrary stopping. A witness fitted to the current outcomes
cannot be used retroactively for that claim.

## Two answers and the verification budget

Use $A,D,H,B$ for observed masses of −−, −+, +−, ++.
Write subscript 0 or 1 for the corresponding **revealed** mass.
Put $a=A_1$, $b=B_0$, $c=(1-e)/e$. For unknown prevalence it is
always safe to give unverified agreements their agreed truth.
Moving a hidden double-negative error from class one to zero
removes two errors from one class and adds two correct answers to
the other. Every error constraint remains satisfied. Double
positives are symmetric. This argument need not preserve a known
prevalence.

Let $x$ be total truth-one mass on −+ and $y$ total truth-zero
mass on +−. The second answer bounds and the disclosed labels give

$$
x\ge\max\{D_1,ca,D-(A-a)/c\},\qquad
y\ge\max\{H_0,cb,H-(B-b)/c\}.
$$

Choose the two minima. Feasibility is then equivalent to

$$
x\le D-D_0,\qquad y\le H-H_1,\qquad
c(a+x)+y\le H+B-b,\qquad c(b+y)+x\le D+A-a.
$$

Indeed the final two inequalities are exactly the first error
constraints and increasing either unknown cannot help. Expanding
the maxima gives 24 linear inequalities, including redundancies.
With known prevalence [known.py](known.py) instead expands the
general tree conditions including root membership.

For the design calculation let a fraction $r_j$ be verified in
transcript $j$, the same in both classes. Its cost is the transcript
mass times $r_j$. Only the verified cells and total transcript
masses are used in the test. The null can propose a different
selection mechanism. To force a violation, exceed zero for at least
one affine constraint. Starting from no labels, take positive gains
in decreasing order of gain per unit cost. Exchange equal-cost
increments to see that this maximizes progress toward the chosen
constraint. A constraint that cannot become **strictly** positive
is discarded. Minimize the costs of reaching equality over the
remaining constraints. If already incompatible the attained cost
is zero. Otherwise the resulting infimum stays compatible and
arbitrarily small extra verification toward the indicated violation
suffices. Equality alone does not reject.

As a second calculation, each constraint cuts a cube of permissible
verification rates. A minimum of linear cost on its closed
violating side occurs at an original vertex or on a cube edge where
the constraint is tight. For positive costs and a compatible
origin one can start the cheapest strict crossing from a compatible
lower vertex. Otherwise an incompatible lower vertex already has a
cheaper adjacent crossing. Enumerating all edges with an incompatible
upper vertex and taking the earliest such crossing recovers the
same infimum. This works also after fixing some rates to zero.

## Prospective agreement test

Consider double negatives. A verified wrong double negative has
conditional probability $w$ no greater than the true plant mass on
−−. The second-answer constraint bounds this mass by one quarter of
the plant mass on −+, hence $w\le l/4$ where $l$ is total −+ mass.
These bounds must hold given all prior questions. Adding two for
a win, subtracting one on −+, and multiplying capital by $(3/2)$
per score unit gives expected factor

$$
1+(5/4)w-l/3\le1-l/48.
$$

The per-test chance of ever reaching eight units is therefore at
most $(2/3)^8$. Reverse both signs for the separate double-positive
check. Missing verification cannot count as a win.

Under the stated independent replay, omit draws changing neither
capital nor budget. Conditional on the remaining draws, let
$u,v,t$ be the probabilities of a win, neutral paid verification,
and loss. Let $F(k,s)$ be the chance of crossing from score $s$
with $k$ verifications left. Set $F=1$ for $s\ge8$ and $F=0$
for $s+2k<8$. Otherwise

$$
F(k,s)=uF(k-1,s+2)+vF(k-1,s)+tF(k,s-1).
$$

[power.py](power.py) computes from low to high scores at each
budget, rounding each probability down to a multiple of
$10^{-30}$. There can be at most $k$ charged steps. The remaining
slack $s+2k-8$ never increases and a loss reduces it by one.
Starting below eight, at most $2k$ losses are possible before a
boundary. Thus total rounding loss is at most $3k\,10^{-30}$.
An exact forward probability calculation checks the small budgets.

## Prospective dispute test with known balance

Now require a fair truth draw conditional on all preceding questions.
This is stronger than knowing an average prevalence. With subscript
masses still referring to exact verifications,

$$
1/2\le H+B-H_0+(5/4)(D-D_0).
$$

The first part bounds all plants with first answer positive. Among
first negatives the plant mass on −− is at most a quarter of the
plant mass on −+. The right side deliberately overcounts if some
disputes stay unverified.

Four times the difference between the two sides gives the expectation
of the [specified Z](prior-plan.md#a-prospective-dispute-audit).
Its conditional mean is nonpositive under the null. The independent
coin with chance $(3+Z)/5$ has conditional success probability at
most $3/5$. Multipliers $31/30$ on success and $19/20$ on failure
give conditional expected factor at most one since
$(3/5)(31/30)+(2/5)(19/20)=1$. This gives the 5% stopping guarantee.

For power under the proposed independent replay, the unrestricted
number of successes at a fixed horizon is binomial. The total
number of paid disputes is also binomial. The events need not be
independent. If the first total reaches the terminal likelihood
threshold and the second stays strictly below the cap, the test
must have rejected by then. Subtract the entire probability of
hitting the cap from the first tail for a lower bound.
[disputes.py](disputes.py) sums both tails as exact fractions.
