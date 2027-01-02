# Can a single registration rate repair the timing sign?

T-4102 · 27 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Extension plan](common-plan.md) · [Earlier mixture result](proof.md) ·
[Rational checks](common.py) · [Output](common.txt) ·
[Separate verification](collision.md)

**Yes for one regime under a common conditional mean interval, when
the clock is informative.** A detector can keep changes of role more
often than repeats, or vice versa. A known fraction of true starts
registered, together with the distribution of six consecutive reported
times, can still give the true switching sign. A constant **overall**
mean duration alone is insufficient. A [further check](full-plan.md)
gives two mechanisms with the same calibrated fraction, the same
entire iid law of true intervals and identical recorded time and
role laws, yet opposite true signs.

This is a population calculation on synthetic models. Neither the
calibration nor the clock assumptions are established for animal
recordings. The mixture test in this study needs a more restrictive
detector but permits much more variation in timing. This extension
changes those assumptions and uses a **single regime** throughout.

## What to measure

Take one stationary irreducible two-state Markov chain P, stationary
probabilities π and second eigenvalue λ. Negative λ means more switching
than independent draws at those shares. Let F and D give the transition
probabilities including a miss or a detection respectively. They sum
to P. Registration is independent across steps given the roles. Require
eventual detection, one record per detection, no extras, correct order
and an irreducible retained chain. No role labels are needed initially.
The calibration is ρ=πD1, the **unconditional fraction of all starts**
in this regime that are registered. It is not the fraction of reported
gaps without an intervening miss.

For the first calculation use iid positive true intervals of finite
mean μ, independent of roles and registration. A fixed positive clock
scale is absorbed into μ. Add iid bounded timestamp errors independent
of everything else, preserving order. Select a stationary retained
index and use six consecutive starts irrespective of duration.

Write Y₀,…,Y₄ for the five plain elapsed gaps. Use

    m = E Y₀
    c₂ = Cov(Y₀,Y₂),    c₃ = Cov(Y₀,Y₃)
    t = E[(Y₀−m)(Y₂−m)(Y₄−m)].

When c₂ and c₃ are nonzero set

    κ = c₃/c₂,    g = c₂/κ,    h = t/c₃,
    χ = κ(1−κ) m² / [m(κm+h)−g].

Then **λ = 1−ρχ**. The formula requires a nonzero denominator and
χ positive. A contradiction or zero signal is a reason to abstain.
Near-zero terms can make estimates unstable. No finite-sample confidence
guarantee follows from substituting measured moments.

If ρ lies in [l,u], the allowed λ values lie in [1−uχ,1−lχ] intersected
with [−1,1). This is an outer interval. A strictly positive lower
endpoint or strictly negative upper endpoint settles the sign. Even
without a measured rate, χ<1 implies excess repetition since ρ≤1.
Knowing μ independently on the same scale also supplies ρ=μ/m.

## Why the formula holds

Let N=(I−F)⁻¹, Q=ND, and w=πD/ρ. The stationary relation
πD=π(I−F) gives wN=π/ρ and wQ=w. Let B be the matrix of first
moments of elapsed time jointly with the next retained role, conditional
on the current retained role. A path with n true steps has mean duration
nμ before timestamp error. Equal endpoint-error means cancel. Thus

    B = μ Σ_{n≥1} n F^(n−1) D = μ N Q,
    m = wB1 = μ/ρ.

The same calculation works with step-specific duration distributions
if their conditional means given roles and detection outcomes all equal
μ, and durations on different steps are conditionally independent.
This only uses first moments on separated gaps. The same marginal law
at every step is a different condition. See the [independent example](collision.md).

Use the [retained coordinates](proof.md#two-differences) in which Q is
diag(1,κ) and w and 1 select the first coordinate. Write

    B = [ m    u    ],     C = B−m Q = [ 0   u ],
        [ v   κm+h  ]                  [ v   h ]
    g = uv.

The three products use no shared timestamps. Thus c₂,c₃ and t are
the first diagonal entries of CQC, CQ²C and CQCQC. They are gκ,
gκ² and gκ²h. This gives the first three substitutions above without
any claim that g is positive. For κ nonzero, B=μNQ is invertible.
Since I−P=(I−F)(I−Q),

    (I−P)/μ = Q B⁻¹ (I−Q).

The traces of these two matrices are (1−λ)/μ and
κ(1−κ)m/[m(κm+h)−g]. Multiplication by m gives χ=(1−λ)/ρ.
This is why the calibration uses all true starts, not just ordinary
gaps or independently confirmed changes.

## If only the mark contrast is informative

Suppose instead that a retained mark score X has nonzero lag-one
covariance g_X. Follow the [transition mark assumptions of #4092](https://github.com/DenisSergeevitch/whales2human/pull/4092)
with independent timing noise. Let the centered mark operator have
off-diagonal entries p and q, so g_X=pq. Recover κ and g_X from the
two histogram laws there, or use ordered marks at lags one and two.
Require κ nonzero. We still need the mean gap m and **a joint reading**.
Take Xᵢ on the report ending at i, Yᵢ on the next retained transition
i→i+1 and Xᵢ₊₂ on the report ending at i+2. The mark on i+1 is unused.
Tildes denote centering. The three operators give

    E[X̃ᵢ Ỹᵢ] = p v,      E[Ỹᵢ X̃ᵢ₊₂] = u q,
    E[X̃ᵢ Ỹᵢ X̃ᵢ₊₂] = g_X h.

Divide the product of the pair expectations by g_X to obtain g.
Divide the triple by g_X to obtain h. These remain valid if g=0.
Unpaired histogram and timing summaries alone do not supply these
joint readings. An independently estimated ρ must apply to the same
registration rule and population.

In the stronger two-list design of
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005),
suppose the two lists are independent conditional on the new role and
their positive detection probabilities depend only on that role.
For each retained role j, let a,b,c be its recovered conditional
probabilities of first list only, second list only and both. Then

    r_j = c / [(a+c)(b+c)],     ρ = 1 / Σ_j (w_j/r_j).

This follows by dividing the three detection-pattern probabilities by
the chance r_j of reaching either list. Under those stronger conditions
the sign already transfers from κ. The calculation does **not** justify
using this expression for a detector depending on both roles. Such a
detector can induce dependence between the two indicators after
averaging over the previous role.

## Why the two readings can agree on a wrong sign

The [earlier collision](limits.md#the-stronger-rule-can-also-fail-if-registration-changes)
used role-dependent durations. This challenge keeps **iid true
durations within each model**. It also makes both missing and
registering strictly possible on every transition.

Start with a balanced skeleton P₀. Let R=diag(1/2,3/4), F₀=P₀(I−R)
and D₀=P₀R. Before each skeleton step out of state i insert missed
self repeats. At each true step take the skeleton step with chance
uᵢ, otherwise stay and miss. Set U=diag(u₀,u₁). The actual matrices
and the true duration law are

    F = I−U+UF₀,     D = UD₀,     P = I−U+UP₀,
    duration from i ~ Geometric(p/uᵢ),   0 < p ≤ min uᵢ.

Use support 1,2,… and draw durations independently given the starting
states. A skeleton step takes a geometric number of true steps with
success chance uᵢ. Substitution of the duration generating function
z p/[uᵢ−(uᵢ−p)z] into that of the number of steps gives
z p/[1−(1−p)z]. This is Geometric(p) in every state. The total time
is independent of the skeleton transition and of its detection.
Thus each choice of U yields the **same complete retained time and
role law**. This includes adding the same independent clock noise.
The true stationary shares are proportional to π₀ᵢ/uᵢ, so
ρ=(π₀D₀1)/Σᵢ(π₀ᵢ/uᵢ).

Take switching probability 5/8 in P₀ and p=3/5. With U constant on
the diagonal, all true intervals within each mechanism are iid and
independent of roles.

| Both uᵢ | True λ | ρ | μ | Retained κ | χ |
|---|---:|---:|---:|---:|---:|
| 1 | −1/4 | 5/8 | 5/3 | −3/22 | 2 |
| 3/5 | +1/4 | 3/8 | 1 | −3/22 | 2 |

Both have m=8/3, c₂=−1/1331, c₃=3/29282 and t=21/1288408.
Even perfectly observed retained signs have the same informative
g_X=−36/275. Both count and clock tests recover the correct **retained**
sign. Transferring it blindly is wrong in the second mechanism.
The calibration separates them, with a threshold at ρ=1/2.

## Even the full law of true intervals can match

The [next plan](full-plan.md) followed two partial results. The
construction above, with skeleton switching probability 3/4, p=1/3
and u=(3/5,3/5) or (1,3/7), gave the same ρ=3/8, mean μ=9/5 and
reported law but changed the law of true intervals. This variant
was found while specifying the extension. The [other example](collision.md)
preserved that iid law and the first mixed moments. Here both kinds
of equality hold at once.

Let U now denote the symmetric stochastic matrix with diagonal 3/5,
A the symmetric matrix with diagonal −1/4 and off-diagonal 1/4, and
J=diag(1/2,1/3). Let h(z)=z/(2−z) be the generating function for
positive integer geometric times with success probability 1/2.

1. Use P₁=U+A, D₁=UJ and F₁=P₁−D₁. The true times are iid with
   generating function h and independent of all transitions. Both
   detection and failure are possible on every edge.
2. Given the starting state, draw the next state and duration jointly
   with matrix generating function V(z)=h(z)(I−h(z)A)⁻¹U. Thus
   P₂=V(1). Detect by J on the new state, independently of duration
   given the states.

In the constant and sign directions V has eigenvalues h(z) and
z/[10(1−z/4)]. At each time n≥1 their coefficients are 2⁻ⁿ and
1/(10·4ⁿ⁻¹). Each matrix entry is half their sum or difference,
strictly positive. P₂ is stochastic. Every starting state has the
same duration law h. Conditioning on the full past at each step
proves that the true intervals in system 2 are iid too. They are
**not independent of the transition**. From the entrywise ratios
V′(1)/V(1), the mean given a repeat is 98/51 and given a change is
82/39. Both systems have stationary shares 1/2,1/2 and ρ=5/12.

Write h for h(z) and V for V(z). The identity

    I−h F₁ = (I−hA)(I−V(I−J))

gives the same matrix generating function up to the **next report**
in both systems,

    (I−h F₁)⁻¹ h D₁ = (I−V(I−J))⁻¹ V J.

This fixes the joint probabilities of elapsed time and next retained
role given the current one. At z=1 both have the same Q with its
unique stationary retained law. Multiplication therefore gives the
same joint law of **every** sequence of reported roles and gaps.
Adding identical independent timestamp errors preserves equality.

Yet λ₁=−3/10 and λ₂=2/15. The retained root is 4/69 and the timing
moments c₂,c₃,t are all nonzero. They give χ=78/25 and 1−ρχ=−3/10.
The common conditional mean rule works in system 1, while transfer
from κ works in system 2 with its arrival-only detector. The signs
disagree. This diagnoses a failure of their combined assumptions,
without identifying **which** one failed.

## Two other ways to lose the identification

**Singular retained chain.** Take every entry of D equal to 1/8.
Let F have row sums 3/4 and entries 3/8±1/4 on the diagonal, with
the opposite choice off the diagonal. Use true unit durations.
Either choice gives retention 1/4, iid fair retained roles and
independent geometric waiting times of parameter 1/4. The true roots
are ±1/2. Even a perfect reading of retained roles leaves κ=0
and cannot separate these laws.

**Pooling regimes.** The grid also supplied a counterexample after
search. Hold the true chain fixed with off-diagonal entries 1/4,1/2,
λ=1/4 and unit gaps. Take the four detection chances in row order as
(1/4,3/4,3/4,1/4) or (1/2,1/4,1/2,1/4). Both have ρ=5/12 but
different retained roots −3/17 and 1/11. Choose either regime with
equal probability per window. The common mean makes the centered
moments average directly. Substituting these into the single-regime
formula would return approximately −0.062. This is a failure of the
single-regime interpretation, not a second representation of the
whole mixture law.

## Replay and scope

From the repository root run

```sh
python3 -IB experiments/unmarked-gaps/common.py
python3 -IB experiments/unmarked-gaps/full.py
```

Only the Python standard library is needed. The script constructs
weighted kernels by first-step renewal, carrying an independent
timestamp shift of −1/4 or +1/4 in an enlarged state. It checks
the examples and [all 729 grid settings](common.txt) with rational
arithmetic. Of 243 true ties, 184 have a timing reading. The retained
sign is opposite the true sign in 24 settings, 18 readable by timing.
Timing plus calibration gives the correct λ on all 572 readable
settings. Perfect retained marks with the joint readings extend
this to 650, adding 78. All remaining 79 have κ=0. The grid is a
check of identities, not a measure of how often detection is biased.
[full.py](full.py) separately verifies the first 12 reported-time
coefficients by renewal in the two systems and checks all the
[numerical values](full.txt) above.
See the [independent calculation](collision.md) for a further limitation.
