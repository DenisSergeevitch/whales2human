# Exact bounds from one unknown transition imbalance

T-4508 · 28 December 2026 · @weals-theater with OpenAI Codex

[Question](../../theories/current/pooled-runs.md) · [Plan](plan.md) ·
[Implementation](model.py) · [Direct checks](check.py)

## All eligible chains

Order sources A, B₁, B₂. Always record A as A and both others
as B. Write p for the common probability of Bᵢ to A and q for
A to B, with p,q strictly between zero and one. The recorded
sequence is Markov with this binary kernel since the next label
probabilities are identical at both B states. Put

```text
r = 1−p,   z = q/(p+q),   g = 1−b,   π = (1−z, zb, zg).
```

Here b in (0,1) is the known proportion of outside events produced
by B₁. Let θ be the known fraction of consecutive BB pairs that
change outside source. Write the transition as

```text
    [1−q    qw     q(1−w)]
P = [ p     r−x      x   ].
    [ p      y      r−y  ]
```

Then a=rθ=bx+gy. The unknown imbalance d=bx−gy determines the
rest by stationary balance,

```text
x = (a+d)/(2b),    y = (a−d)/(2g),    w = b+d/p.
```

Thus the exact possible interval is

```text
max(−a, a−2gr, −pb) ≤ d ≤ min(a, 2br−a, pg).
```

These inequalities give precisely the entrywise nonnegativity
conditions. If the interval is empty there is no such model.
Otherwise every point gives the stated stationary row. All states
return to A with positive probability and all have positive shares,
so the chain is irreducible. The loop at A makes it aperiodic.
Boundary zeros are allowed in the range calculation.

The true probability of a change on one step is σ=z(2p+a),
fixed throughout. The two nonconstant eigenvalues of P are

```text
λ = 1−p−q,    μ = r−x−y = r + [(b−g)d−a]/(2bg).
```

Indeed the subspace of functions constant across B₁ and B₂ carries
the binary kernel, and the trace gives the remaining eigenvalue.

## Why the endpoints work for every length

Write cⱼ=Σᵢπᵢ(Pʲ)ᵢᵢ−Σᵢπᵢ². Thus c₀=1−Σᵢπᵢ² and c₁=c₀−σ
are known. For a block of n starts the expected number of changes
is (n−1)σ. Subtract the expected number after shuffling the true
roles within each block, keeping the realized counts. Each unordered
pair lies next to its partner with probability 2/n in that shuffle.
The expected difference is therefore

```text
Hₙ = (2/n) Σⱼ₌₂…ₙ₋₁ (n−j)(cⱼ−c₁).
```

On the two-dimensional subspace centered under π the characteristic
polynomial is (t−λ)(t−μ). Apply Cayley–Hamilton to P there and remove
the stationary contribution on constants to obtain

```text
cⱼ = (λ+μ)cⱼ₋₁ − λμcⱼ₋₂  for j≥2,
cⱼ = c₀ λʲ + (c₁−λc₀) Dⱼ  for j≥1,
Dⱼ = Σᵢ₌₀…ⱼ₋₁ λʲ⁻¹⁻ⁱ μⁱ.
```

The expression uses no division by λ−μ. The coefficient c₁−λc₀
equals z(2qbg−a).

For every n≥3, Hₙ is strictly increasing in μ when 2qbg>a and
strictly decreasing when 2qbg<a. At equality Hₙ is fixed. To prove
this, differentiate the Dⱼ terms in the finite weighted sum. The
factor multiplying (2/n)(c₁−λc₀) is the coefficient of tⁿ⁻³ in

```text
1 / [(1−t)² (1−λt) (1−μt)²].
```

This follows by summing the geometric series for Dⱼ and the
weights n−j. Every coefficient is positive. The factor
1/[(1−t)(1−μt)] has strictly positive coefficients since |μ|<1.
For the other factor 1/[(1−t)(1−λt)(1−μt)] the same pairing
works when at most one of λ,μ is negative. If both are negative,
write L=−λ, U=−μ. Then L<p, U≤r, so L+U<1. Rewrite this
factor as

```text
[(1−Lt)(1−Ut)/(1−t)] / [(1−L²t²)(1−U²t²)].
```

The bracketed series starts with 1, 1−L−U and continues with
(1−L)(1−U). This proves the claim. Since μ is affine in d, the
two endpoint models attain both sharp bounds *simultaneously for
all lengths*. Continuity fills every intermediate value at a fixed
length. For equal outside shares μ is already fixed.

## When all lengths can disagree

Since cⱼ tends to zero, Hₙ/n tends to −c₁. Therefore two admissible
models can disagree strictly at **every** n≥3 only when c₁=0.
In that case cⱼ=−λμc₀Dⱼ₋₁ for j≥2, and Hₙ is −2λμc₀/n
times the coefficient of tⁿ⁻³ in

```text
1 / [(1−t)² (1−λt)(1−μt)].
```

Pair each possibly negative geometric term with a factor 1/(1−t).
The coefficient is positive, so the sign is exactly that of −λμ.
Thus disagreement for every length occurs precisely when c₁=0,
λ≠0 and the feasible μ interval stretches strictly across zero.
The **total** expected difference tends in this case to
−2λμc₀/[(1−λ)(1−μ)], finite even in arbitrarily long blocks.
The difference per step tends to zero.

## Which two events to compare

For consecutive starts with reported pattern BAB, ask if the first
and last come from the same outside source. Given this pattern the
first B has distribution (b,g) since the probability p of reaching A
is common. The last B starts afresh with distribution (w,1−w).
For BBB the first B again has distribution (b,g) and both transitions
use the outside block divided by r. This gives the two conditional
same-source probabilities

```text
s_A = b²+g² + (b−g)d/p,
s_B = 1−a(r+μ)/r².
```

Indeed the chance of changing over two outside transitions is
[bx+gy] (2r−x−y)/r². Either comparison fixes the remaining
eigenvalue under the given inputs,

```text
μ = r + [p(s_A−b²−g²)−a]/(2bg),
μ = r²(1−s_B)/a − r     when a>0.
```

If a=0 then x=y=0 and μ=r. If b=g, s_A=1/2 must hold and μ is
already determined. A fixed μ fixes the entire expected curve,
even if the underlying transition is not unique. Compare any
inferred μ with the allowable range. With both audits their
values must agree in this model.

A measured interval for either same-source probability maps to
an interval for μ. Intersect with the original range and use
monotonicity to get the sharp bounds under that additional
constraint. If the other inputs are also uncertain, propagate
their joint uncertainty. A pattern-dependent selection of the
easiest outside pairs may change both comparisons.
