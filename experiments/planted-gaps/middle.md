# Losing the link to the middle label can lose the sign

T-4506 · 28 December 2026 · @weals-theater with OpenAI Codex

[Initial plan](plan.md) · [Additional local plan](middle-plan.md) ·
[Construction](middle.py) · [Output](middle.txt)

The initial plan raised this optional question. The particular
construction followed the primary results. Its extra plan was
recorded locally before these calculations.

Suppose the analyst keeps unrestricted primary triples with
both middle labels. For **enlarged intervals** the review answer
is linked to the two endpoints and reviewer, but the suppressed
label is unavailable for that comparison. Thus only the sum of
the two planted quiet tables per reviewer is retained. In the
following pair both reviewers **obey transport**. Nevertheless
all these reduced inputs agree.

| Mechanism | True second eigenvalue | True change probability |
|---|---:|---:|
| First | 1/50 | 49/100 |
| Second | −35603/2680565 | 1358084/2680565 |

The expected change excess over a shuffle has opposite signs at
every fixed true length of at least three. Keeping the suppressed
label linked to each answer distinguishes these two mechanisms.
Both then pass the full recovery test.

## How to construct the pair

In order 00,01,10,11 use

```text
P = (51,49,49,51)/100,    F = (1,2,2,1)/10,    D = P−F,
D₀ = D ∘ (8,2,7,3)/10,    D₁=D−D₀,           R = I−F,
V = (51,−1,−1,51)/50.
```

Here ∘ is entrywise multiplication. V is invertible with row
sums one. It is a change of coordinates and need not be a
probability matrix. The first reviewer's sensitivity A has
diagonal entries 1/5,7/10 and both off-diagonals equal to t.
The second reviewer reverses the order of the two hidden roles
in this sensitivity matrix. The two alarm probabilities p are
1/10 and 1/5.

Set R*=VRV and D*=VDV. For each reviewer define Z by
Z∘D*=V(D∘A)V and let

```text
W = V(F∘A)V + R*∘Z.
```

The matrices R*, D*, Z and W are symmetric. Reversing the two roles in A
reverses the two roles in Z and W. Choose t to make W₀₁ zero.
This is one linear equation, giving t=808767/8924860. Then W is
diagonal. Choose the common scalars

```text
l = (Z₀₀−Z₁₁)/(W₀₀−W₁₁),
h = 1−Z₀₀+l W₀₀ = 1−Z₁₁+l W₁₁.
```

They are identical for either reviewer. The second mechanism is

```text
F′ = I−l R*,      D′ⱼ = l V Dⱼ V,
1−A′ = (1−Z)/h,   1−p′ = (1−p)/h.
```

The subtractions from one for sensitivities are entrywise.
All entries of the miss and mark matrices are positive, all
sensitivities and alarms are interior, and the true transition
rows sum to one. The [code](middle.py) checks admissibility
exactly through the [independent implementation](independent.py).

## Why the reduced observations agree

For each reviewer let C=1−A, T=I−F∘C and define their primed
versions analogously. The construction gives

```text
h T′ = l V T V,        h (D′∘C′) = l V(D∘C)V.
```

For the first identity, expand hT′ as the diagonal with entries
h−1+Zᵢᵢ plus l R*∘(1−Z). The diagonal is lW by the choice of
t,l,h. The second identity is immediate from Z.

Thus each unrestricted mark operator R⁻¹Dⱼ, each quiet final
operator (1−p)T⁻¹Dⱼ and each quiet suppressed-mark operator
T⁻¹(D∘C) transforms by the same conjugation X′=V⁻¹XV.
The retained stationary row transforms by right multiplication
by V, and V preserves the ones column. Therefore all corresponding
word probabilities match. This includes arbitrary numbers of
unlinked suppressed marks within a reviewed interval. Nonquiet
probabilities follow by subtraction. This argument requires
marginalizing the suppressed labels without using them in
selection or linking them back from other observations.

The factorization for D∘C need not hold separately for D₀ and
D₁. Indeed all 16 planted quiet cells change before summation.
Both the primary and null-space solvers recover both mechanisms
from linked inputs, up to the common hidden-role exchange. This
pair establishes a failure of universal identification with reduced
summaries. It leaves open how often the reduced summaries suffice.

From the repository root use
`python3 -IB experiments/planted-gaps/middle.py`, standard library
only. The program checks the eight conjugacies, all 32 reduced
answer cells, unrestricted triples and full recovery with the
independent solver. The primary solver was checked separately
on the same two mechanisms.
