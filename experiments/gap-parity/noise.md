# Which clicks belong in the stream?

T-4317 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Exploratory extension after the parity result. The algebra and a
candidate example preceded the [extension plan](noise-plan.md).
All checks use synthetic laws. The sensitivity is relevant to an
unresolved assignment such as [T-4280](https://github.com/DenisSergeevitch/whales2human/pull/4280)
only if an extraneous click would actually enter the analyzed stream.
A swap of labels on retained genuine starts is a different error.

**Even checking every gap for parity can leave the direction
undetermined.** One observable law below is compatible with genuine
second eigenvalues 1/10, 0 and −1/8. A joint audit can resolve the
ambiguity under a specified insertion model. It must tell both the
parity of missed genuine starts and whether the mark on the right
was an insertion.

## A false mark consumes no genuine step

In state i a detector inserts a false mark with probability γᵢ<1
and the state stays fixed. Otherwise take a genuine step with miss
and label kernels F,D₀,D₁ and P=F+D₀+D₁. Two diagonal nonnegative
matrices Γ₀,Γ₁ give the probabilities of inserting each label.
Their sum is Γ=diag(γ₁,γ₂). Use one regime per retained window.
Assume the original genuine chain is irreducible, genuine retention
eventual, and the observed retained law stationary and unique.
The kernels per opportunity in the stream are

    F* = (I−Γ)F,       D*ₓ = Γₓ + (I−Γ)Dₓ,
    P* = Γ + (I−Γ)P,   R = I−F*.

Thus a miss always corresponds to a genuine start. A parity check
counts such misses between two recorded marks, including intervals
with one or both endpoints false. With w Q = w and w 1 = 1 set

    Q = R⁻¹(D*₀+D*₁),    M = R⁻¹D*₁,
    N = R⁻¹Γ,            C = (I+F*)⁻¹ R.

Here N consumes the next recorded mark and scores one if false
and zero otherwise. C evaluates the signed gap parity, +1 for
even and −1 for odd, just before a consumed mark. In particular
CN is the joint score. It uses **one gap and one recorded mark**.
Visibility means h=w M² 1−(w M 1)² ≠ 0 on the observed stream.
The target at a visible regime is λ=det P for genuine starts.
As before, the sign of genuine expected change excess in a fixed,
unselected stationary true block is opposite λ when λ is nonzero.
No such interpretation is asserted for a block selected by the
observed marks.

## Same records, opposite conclusions

Take

    F* = I/10,           D*₁ = 9 [[8,4],[5,3]] / 200,
    D*₀+D*₁ = [[9,9],[9,9]] / 20.

Then Q has every entry 1/2, M has rows (0.4,0.2) and (0.25,0.15),
h=3/200, and det P*=1/10. For γ in {0,1/10,1/5} let Γ=γI,
Γ₁=3Γ/5 and Γ₀=2Γ/5. Recover F=F*/(1−γ) and
Dₓ=(D*ₓ−Γₓ)/(1−γ). All entries are nonnegative, the genuine P
is stochastic and irreducible, and the miss probability is below
one at each state. The genuine eigenvalue is

    λ = (1/10−γ)/(1−γ),     giving 1/10, 0, −1/8.

Every marked word and every joint parity pattern depends only on
F*,D*₀,D*₁ and the same stationary start. Thus even a mixture of
the positive and negative levels looks identical to the positive
level alone without the extra flag. The parameter γ is a probability
per opportunity. Using the fraction of recorded marks flagged false
in its place would generally give a different correction.

## One regime needs only separate marginal audits

Suppose a single regime has h ≠ 0. Put U equal to the matrix with
rows w and wM, and V the matrix with columns 1 and M1. The observed
matrix H=UV has determinant h, so both unknown factors are invertible.
For any operator Y the matrix H⁻¹(U Y V) is V⁻¹Y V. We can obtain
three such matrices from observed moments.

* For C use two marks with scores 1 or X on each side, multiplying
  by signed parity at the gap. This works since wQ=w and Q1=1.
* For Q and N use three marks with the same outer scores. Take
  unit score on the middle mark for Q or its false flag for N.

The two types of check can be on different windows sampled from
the same regime. Use these matrices in the following formulas,
all in their common observable coordinates,

    R = 2C(I+C)⁻¹,   Γ = R N,   P* = I−R(I−Q),
    P = (I−Γ)⁻¹(P*−Γ).

Similarity leaves λ, tr Γ and det Γ unchanged. Thus the unordered
pair of insertion rates is also identified. The argument gives no
corresponding claim for a mixture of regimes using pooled moments.

## Multiple visible levels

Suppose at most r ≥ 2 distinct genuine λ values carry visible mass.
Keep n=2r−1 and the [paired word](compact.md). Use

    K = I+C−2CN,    Δ = −2C(I−Q),    L = K+Δ.

Because (I+C)R=2C, these satisfy

    K = (I+C)(I−Γ),   L = (I+C)(P*−Γ) = K P.

Hence det L = λ det K and det K>0. Indeed I+C=2(I+F*)⁻¹ with
det(I+F*)>0 by eventual retention, and det(I−Γ)>0. No commutation
of Γ and P is assumed.

Let B=I−Q and choose A from M, Q−M, 2M−Q. Write b=1−det Q and
h_A=w A² 1−(w A 1)². Form Uⱼ from n slots separated by n−1 A
factors. Use L in the first j slots and K in the rest. The two
copies in the next expression are consecutive pieces of one window.
By the [two-by-two identity](compact.md),

    w A B ( Uⱼ B A Uⱼ A − Uⱼ A B A Uⱼ ) B A 1
        = b³ h_A² det(A)^(n−1) det(K)^n λ^j.

Only K has changed in the determinant argument. Summing over the
three A choices gives a nonnegative weight independent of j,
strictly positive exactly at visible regimes. In particular if M
and Q−M are singular the contrast may still carry the level.
Moments j=0,…,n identify the support by the same Hankel argument.

### Every query precedes a real mark

The full expansion uses only I, C, CN and CQ at a slot.
I consumes nothing, C attaches to the next mark, and CN or CQ
contains its own next mark. In CN the right mark receives the
false flag score and does not have to be genuine. Inside each copy
a separating A follows every nonterminal slot. At the ends of the
two copies the continuations in the first term are B A and A,
and in the second term A and B A. Expanding B as I−Q still leaves
a mark in each case. The leading A prevents a query before the
first mark. The two copies use distinct gaps. There is no parity
after the last mark and no need to observe a phantom closing mark.

Both copies together contain 2(n−1) separating marks, four other A
marks, up to three Q marks from B, and up to 2n marks within slots.
Thus **2n joint checks and 4n+5 retained marks suffice**. Each joint
check obtains two answers. A term requiring only parity can ignore
the flag. This is a sufficient length. The earlier minimal length
for the model without insertions does not establish optimality here.
Even the full expansion has total absolute weight bounded by
48·36^j·16^(n−j) for all three scores, so expectations can be pooled
over arbitrary allowed regimes. The compact cancellation of paired
Δ terms also remains valid since Δ has rank at most one.

## Imperfect answers and exact checks

As a sensitivity check let each parity bit flip with known
probability p<1/2 and each false flag with known probability f<1/2,
independently conditional on the entire record, both within and
between checks. Write O for the noisy odd bit and Z for the noisy
false flag. Use (−1)^O/(1−2p) and (Z−f)/(1−2f) respectively.
Their conditional means are the required scores and their product
corrects a joint check. This can inflate variability substantially.
Unknown reliability or dependence between the two errors invalidates
this correction.

Run `python -BI noise.py` here with Python 3.11 or later and
assertions enabled. Only the standard library is needed. Compare
with [noise.txt](noise.txt). The [code](noise.py) builds the even
and odd marked kernels by first-return equations. It evaluates
the full words and a separate expansion omitting paired Δ terms.
For 16 synthetic laws, including unequal state-dependent rates and
singular mark operators, all 480 moment checks agree exactly. The
short reconstruction works for all 12 visible examples. Independent
flips at p=1/10 and f=1/5 recover the same scored operators. For
mixtures of the indistinguishable laws the recovered supports are
{−1/8,1/10} and {−1/8,0,1/10} with at most six and ten joint checks
respectively. The script checks possible slot operations, both word
endings and the mark budget.

These are results for exact probabilities. There is no evidence
here that an ambiguous click can be classified in the field. A real
audit would need independent evidence of which starts belong to
the stream and which genuine starts were missed. If a click hides
a simultaneous genuine event, changes the ordering or affects later
detection, the insertion law needs to be reconsidered.
