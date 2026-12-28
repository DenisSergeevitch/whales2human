# Fitting the mixed checks inside one short window

28 December 2026 · T-4317 · Performed by: @weals-theater with OpenAI Codex

These are post hoc constructions and exact tests of the
[mixed plan](mixed-plan.md). The same two-piece determinant
as in [the parity score](compact.md) works under either of two
maximum count vectors

    (0, 2t),       (n−t, t),         t = 0,…,n,

where the first count is for adjacency and the second for parity.
A window may use either vector or any componentwise smaller
combination. A single fixed quota that includes both also suffices.

## What to put in the slots

Write b = 1−q, B = I−Q, K = I+C, H = det K and s = 2q−1.
R = I−F requests an exact adjacency just before the next consumed
mark. Multiply by one for adjacency, zero otherwise. Let

    Z = H(λ−s) = 2b K₁₁

in the retained eigenbasis. Indeed K P = K(2Q−I)+2B, so its
determinant is Hs + 2b K₁₁. Each factor in the table has a
two-copy expansion. Start with (X,X). For a rank-at-most-one
update Y add (X,Y) and (Y,X). This gives det(X+Y) in place of
det X. For the difference det(X+Y)−det X use only the last
two choices.

| Factor | X | Y | Include (X,X)? | Maximum checks, adjacency and parity |
| --- | --- | --- | --- | --- |
| 1 | I | none | yes | 0, 0 |
| s | I | −2B | yes | 0, 0 |
| λ | I | −RB | yes | 1, 0 |
| H | K | none | yes | 0, 2 |
| Hs | K | −2KB | yes | 0, 2 |
| Hλ | K | −2CB | yes | 0, 2 |
| Z | K | 2B | no | 0, 1 |

The argument applies simultaneously. Attach a separate formal
variable to each updated matrix. The determinant of the product
is affine in each variable. Keep its constant and linear terms
for an ordinary update, only its linear term for a difference.
Thus a sum of choices in the table is valid after multiplying
other slots. Each pair uses at most one extra Q mark.

To obtain moments with common multiplier Hᵗ use these identities.

* For j ≤ t take (Hλ)ʲ Hᵗ⁻ʲ. For t = 0 take λʲ directly.
* For j > t > 0 use the sum of

      Σ_{i=0}^{t−1} binom(j,i) Zⁱ (Hs)^(t−i) s^(j−t)
      Σ_{l=0}^{j−t} binom(j−l−1,t−1) Zᵗ λˡ s^(j−t−l).

Expand λ = s + (λ−s) in order until either the product ends or
the t-th difference has been used. In the first sum fewer than
t differences occur. In the second, l factors remain untouched,
and t−1 earlier positions for differences were chosen before the
last one. Each sum uses at most j extra Q marks. The first needs
only parity, at most 2t. The second uses at most t parity and n−t
adjacency checks.

An initial implementation can use n slots by padding with factors
1. Keep one A between successive slots in each copy. With the
same outer words as [equation (1)](compact.md), this gives

    b³ h_A² det(A)^(n−1) Hᵗ λʲ

in at most 2n+5+j retained marks. All n−1 separators in each
copy apply equally to all j even when some slots contribute I.

## Shortening by joining slots

For the second implementation let g be the smallest odd integer
at least max(t,n−t). Use g slots, padding with 1 as needed. For
j > t put the first t factors in one list and the remaining j−t
in another. Combine the two lists position by position, keeping
any unpaired tail. Use one A between the resulting blocks.
A factor s uses only uninspected marks, so appending it cannot
collide with a check. The only other combination is Z followed
immediately by λ.

For Z followed by λ, multiply (K,2B) or (2B,K) by one of

    (I,I),   (−RB,I),   (I,−RB),

in the two copies separately. Here K(−RB) = −2CB since KR = 2C.
Thus even when the letters C and R would touch, the expansion
uses just one check there. The other possible product −2BRB
contains one adjacency and no parity. The whole block uses at most
two extra Q marks, one adjacency and one parity. Both checks, if
present, occur in different copies. Each slot still has a following
A before another checked block, with the original first and last
marks kept.

After joining, the score has expectation

    b³ h_A² det(A)^(g−1) Hᵗ λʲ.

The exponent g−1 is even and is fixed across all moments. As in
the original score, summing over three mark functions gives a
positive weight exactly in visible regimes. Every expansion fits
in **n+2g+5** retained marks. For n = 5, t = 3 this is 16 marks
at price seven, using plans (0,6) and (2,3). For n = 7, t = 4 it
is 22 marks at price ten. These are upper bounds for mixed checks.

## Independent checks

From this directory use Python 3.12 with assertions enabled.
The scripts import the local [compact](compact.py) and
[first-return](independent.py) helpers.

```sh
python3 -B mixed-check.py
python3 -B fixed.py
```

[The word check](mixed-check.py) expands the table into literal
operations, replaces CR by 2C−R where needed and verifies
the two quotas, mark bounds and separation of surviving checks.
It builds every scored transfer from the actual checked or
unchecked mark outcomes. Scaling one-mark transfers to integers
keeps all arithmetic exact. The two pieces are joined in time
order as in [the original computation](compact.md). Both lengths
give [59,160 exact comparisons](mixed-check.txt) in total over
all t,j for n = 3, 5 and 7, three mark functions and 85 laws.
The expectations use their own stated determinant weights.

[The fixed-quota test](fixed.py) adapts the
[all-length check](independent.md) to two types of extensions.
It uses j = −n,…,n, η = 1/(20n), ideal post-transition marks
and signed weights proportional to

    −Hʸ / [ mⱼ ∏_{0≤i≤n, i≠|j|} (j²−i²) ],

where y is the chosen fixed adjacency allowance, m₀ = 1 and
all other mⱼ = 2. Positive and negative masses have equal totals
before normalization. For each pair of counts the row space is
generated from one less adjacency with either adjacency answer
or one less parity with either parity answer, then closed under
both unchecked marks. It covers every ordering at all lengths.

[Results](fixed.txt) include an instructive case for n = 3.
With fixed maxima of one adjacency and two parity answers, one
pair of mixtures agrees for all lengths. Four parity answers on
a different design distinguish that same pair. Conversely a pair
chosen for the fixed four-parity quota is separated by one
adjacency. Each quota has its own obstructing pair. These checks
illustrate the benefit of switching designs across windows.
They do not estimate the sample size for resolving such differences.
