# A reversible pair and a limit on the ambiguity

T-4497 · 28 December 2026 · @weals-theater with OpenAI Codex

[Plan](plan.md) · [Results](README.md) · [Construction](construct.py)
· [Direct path check](check.py) · [Recovery check](recover.py)

## What a shuffle compares

For a stationary chain P on true roles with shares π, put

```text
cⱼ = Σᵢ πᵢ (Pʲ)ᵢᵢ − Σᵢ πᵢ²,      c₀ = 1−Σᵢ πᵢ².
```

The probability of a change per true step is c₀−c₁. Given n true
starts with counts bᵢ, the permutation mean of the number of changes
is n−Σᵢ bᵢ²/n. In expectation it is the sum of lag-j change
probabilities with weights 2(n−j)/n for j=1,…,n−1. There are n−j
such pairs and each pair becomes adjacent with probability 2/n.
Thus the expected actual count minus that mean is

```text
Hₙ = Σⱼ₌₂…ₙ₋₁ [2(n−j)/n] (cⱼ−c₁).
```

A rate, a change count and its excess over the permutation mean are
different targets. All lengths below count **true starts**.

## Two hidden rotations

Let π=(1/2,1/4,1/4), Π have all rows π, L=I−Π. Use

```text
       [ 0  −1   1 ]           [ 0   1  −1 ]
S = ½  [−2   2   0 ] ,  J = ½  [−2   0   2 ] ,  T = SJ.
       [ 2   0  −2 ]           [ 2  −2   0 ]
```

All three kill constants and have π-weighted column sums zero.
Multiplication gives S²=2L, J²=−2L, SJ=−JS, T²=4L and ST=−TS.
Weighting the rows of either S or T by π makes a symmetric matrix.
The π-weighted diagonals of S and T sum to 0 and 1/4 respectively.

Given any error limit 0<ε≤1/10, set

```text
t = ε/8,   a = (1−2t²)/(1+2t²),   b = 2t/(1+2t²),   s = 1/(1+8t).
R = Π + s(aL + η bJ),   η in {+1,−1}.
```

Use each R as the posterior from recorded label to true destination.
It preserves π and is stochastic. Its off-diagonal entries are
positive since (1−sa)/4>sb. Each diagonal is πᵢ+sa(1−πᵢ)>1−ε,
independent of η. Here 1−sa≤8t+4t² and t≤1/80. Since
a²+2b²=1, its inverse is Π+(aL−η bJ)/s.

In common recorded coordinates let W=Π+mS+uT.

| Family | m | u | Target |
|---|---:|---:|---|
| A | t/2 | 0 | Opposite signs for every n≥3 |
| B | 1/15 | 1/15 | Fixed well-conditioned W, opposite signs at n=3 |

Choose a common miss operator G and write V=W−G. For both families
take G=0 or G=W/4. For A also try G=I/10+Π/20, making the
reported kernel well conditioned even as ε goes to zero.
The true miss matrix F and the true transition matrix for report
j, denoted Dⱼ, are

```text
F = R⁻¹ G R,   B = R⁻¹ V,   Dⱼ = B[:,j] R[j,:],
P = F + Σⱼ Dⱼ = R⁻¹ W R.
```

These are legitimate probabilities. W is stochastic with minimum
at least 3/20 for both families. The maximum absolute row sum
norm of R−I is less than 2ε, giving ‖R⁻¹−I‖∞<1/4 by the geometric
series. Its rows sum to zero, so applying R⁻¹−I to a column changes
each entry by less than one eighth of that column's range, or zero
if constant. Thus R⁻¹W>0 and B>0 for the first two choices. For
the extra choice in A, min V≥1/4−1/160−1/10−1/80>1/8, again
sufficient. For this choice F=G>0. Otherwise F is zero or P/4,
with P=(R⁻¹W)R positive. Thus all three marks have positive
probability on every true transition, and misses when allowed
have positive probability there. Row sums of F are 0, 1/4 or
3/20. Reporting is eventual.

**Equality of the full observed laws.** Each Dⱼ is the conjugate
by R of V[:,j] times unit row j. The miss is conjugate to G.
For any finite word of marks and misses, multiply the corresponding
matrices between π and the ones vector. The changes of basis cancel,
including the ends since πR=π and R1=1. Thus even seeing every
miss position cannot distinguish the two models. Conditional on a
report, its label has distribution π because πV is proportional to π.
After label j the true state has row j of R. Its distribution at
retention is πR=π, so within retained true class i the correct
label probability is exactly Rᵢᵢ. These accuracies agree in both
models. They do not specify the off-diagonal assignments.

## Opposite signs

By multiplication,

```text
P = Π + [m(a²−2b²)−4ηabu] S + [u(a²−2b²)+2ηabm] T,
c₁ = [u(a²−2b²)+2ηabm]/4,
(P−Π)² = v L,   v=2m²+4u²,   det P=−v,
cⱼ = v cⱼ₋₂  for j≥2.
```

Thus both positive chains are reversible with the same stationary
shares. In A, c₁=ηabt/4 and c₂=5t²/16. Since ab>5t/4 on this
range, |c₁|>c₂. All later |cⱼ| are smaller than |c₁|. Every
summand in Hₙ therefore has sign −η, for every n≥3.

In B, v=2/75, c₂=1/60 and c₁−c₂=(2ηab−4b²)/60.
Since a>2b, H₃ has sign −η. Both Hₙ are negative for n≥4.
Indeed 0.9 c₂<c₁<1.1 c₂ and all cⱼ with j≥3 are below
0.04 c₂. In the weighted average of cⱼ over j≥2 the share
of lag two is 2/(n−1)≤2/3.

**Conditioning.** The reported kernel is Q=(I−G)⁻¹V, positive
by construction. For G=0 it is W. For G=W/4 the inverse is
(4W⁻¹−I)/3. Both kernels are invertible since v>0. In B,
W⁻¹=Π+(W−Π)/v has maximum absolute row sum 10. The corresponding
value for the quarter-miss case is 13. For the extra choice in A,

```text
Q = Π + (mS−L/10)/(9/10),
Q⁻¹ = Π + (9/10)(−mS−L/10)/(1/100−2m²).
```

Since ‖S‖∞=2, ‖L‖∞=3/2 and m≤1/160, ‖Q⁻¹‖∞<20.
These are condition numbers in that norm as ‖Q‖∞=1.
The **true** matrices of A still approach singularity.

## What an independent audit can resolve

This part allows any equal finite number of true roles and reported
labels. The hidden steps follow a stationary Markov chain with
fixed transition-dependent miss and label probabilities, independent
across steps given the path. Assume eventual reporting. Use the
stationary reported pair kernel Q of full rank, the direct kernel C
with Cᵢⱼ=Qᵢⱼ times the chance of no intervening miss given that pair,
and the reported lag-two kernel H. The reports need not be Markov.

For general mechanisms let R be the conditional true destination
after a report, B have columns Dⱼ 1 and K=(I−F)⁻¹B. Then

```text
Q = RK,      C = RB,      H = R(I−F)⁻¹(P−F)K,
E = I−CQ⁻¹ = RFR⁻¹,
W = E + CQ⁻¹ H Q⁻¹ = RPR⁻¹.
```

For Markov reports H=Q² and W=E+C. If the true shares are all
equal, every lag-j agreement is tr(Wʲ) divided by the number of
roles. This determines every Hₙ without label calibration.

For unequal shares, independently sample report positions and
learn the **entire** table of recorded labels given retained
true destinations. Call that row-stochastic table U with true
classes as rows. With reported row frequencies α and retained
true frequencies τ,

```text
diag(τ) U = Rᵀ diag(α),   τ = α U⁻¹.
```

All frequencies are positive and R,U are invertible by the rank
of Q. Knowing U gives R and hence P, including the true change
probability and, for irreducible P, π. With the reported triple
law split by middle label j into matrices Hⱼ, the same cancellation
gives RDⱼR⁻¹=CQ⁻¹ Hⱼ Q⁻¹. These statements assume exact compatible
population quantities. A sample estimate requires uncertainty
bounds and attention to small singular values.

## A uniform margin and a necessary cost for all lengths

For known true shares π and accuracy at least 1−ε in every retained
true class, set

```text
δ = maxᵢ ε(1−αᵢ)/[(1−ε)αᵢ],      wπ = minᵣ Σᵢ |πᵢ−r|,
γ = 2δ wπ/(1−2δ),                   require δ<1/2.
```

At most ε of each of the other classes is assigned label i.
Hence αᵢ(1−Rᵢᵢ)≤ε(1−τᵢ)≤ε(1−αᵢ Rᵢᵢ), so 1−Rᵢᵢ≤δ.
The following comparison holds uniformly over lags j,

```text
‖Wʲ−Pʲ‖∞ = ‖(RPʲ−PʲR)R⁻¹‖∞ ≤ 4δ/(1−2δ).
```

Expand the commutator with R−I and use stochasticity of Pʲ.
Each difference row sums to zero, so any single entry is bounded
in magnitude by half this amount. The trace difference is zero.
Subtracting a constant r from every weight πᵢ thus preserves the
weighted diagonal difference, proving the latter is bounded by γ.

Compute a proxy for Hₙ using W in place of P and the same π.
If its absolute value exceeds 2γ(n−1)(n−2)/n the sign is fixed.
This bound can be loose. It requires neither a Markov recorded
process nor exact off-diagonal calibration.

Finally consider two **positive three-state chains** with the same
W,π and opposite strict signs at every n≥3. Their c₁ values differ
by at most 2γ. They bracket zero since Hₙ/n tends to −c₁ by mixing.
If both c₁ had the same strict sign the contrasts would eventually
agree. On the two-dimensional centered subspace
the trace is h=tr W−1 and determinant is det W. Cayley–Hamilton
gives

```text
c₂−c₁ = (h−1)c₁ − det(W)c₀.
```

Opposite signs at n=3 require h≠1 and the root of this expression
strictly between the two c₁ values. Since zero is also bracketed,

```text
|det P| c₀ < 2γ |h−1|.
```

With fixed positive shares and recorded frequencies bounded below,
opposite signs for all lengths as ε tends to zero therefore require
the true determinant to tend to zero. The same restriction need
not hold for a single length, as B shows.
