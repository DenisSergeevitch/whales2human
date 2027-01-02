# If two checked gaps cannot share a mark

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

Post-publication addition to T-4245. Use the same model with at
most r distinct visible values and a budget of n=2r−1 interior
checks, n≥3. Require the indices of successive checked gaps in
sorted order to differ by at least two on every transcript.
A universal guarantee then needs **N≥4n+2 retained marks**.
For n=3 this is 14 and the two-product construction attains it.

See the [general argument](sharp.md) and the [two-level construction](length.md).

## Lower bound

Use the preceding separation and change-of-basis argument, restricting
the event vector to the allowed check sets. Recall its consequences.
Separation at arbitrarily close alternating levels requires a nonzero
nonnegative weight W(u,z,h), with h=vt, divisible by h². Write W_m for
its part homogeneous of degree m in the entries of M, counting h as
degree two. Set S=u+z and D=uz−h. For each nonzero W_m let s be
its degree in z at fixed S,D. The shear bound gives

    n+s ≤ N−m+1.

In the coefficient of degree n in R only words with n distinct
inspected gaps contribute. Each contributes the term selecting R at
every such gap, up to sign. If two gaps have indices i<j, the mark
operators between the R factors are exactly those for positions
i+1 through j. This counts every mark, including an unrestricted Q.
Thus **each of the n−1 intervening stretches has length at least two**.
Marginalizing over marks or summing measurement branches gives a
linear combination of such words.

Set R formally to the projection on the second coordinate. In a
nonzero coordinate path every check is visited in that coordinate.
An excursion with l≥1 visits uses a factor h to leave the first
coordinate and return. The l−1 intervening stretches in this
excursion contribute at least 2(l−1) factors z, since Q₂₂=0.
Thus every monomial h^k z^b times a power of u satisfies

    k+b ≥ n,       2k+b ≥ 2n.

Uninspected excursions can only increase the left sides. Since n
is odd and W is nonnegative on either side of the origin in (h,z),
its part of total degree n there must vanish. Consequently G=W/h²
has total degree at least n−1 in (h,z) in every monomial and
weighted degree at least 2n−4 with weights 2 on h and 1 on z.

Fix a nonzero G_m=W_m/h². In coordinates S,D,z put E=D−Sz, so
h=−E−z² and u=S−z. Substitution preserves both lower bounds in
(E,z), including the weighted one. For a nonzero component of
total degree d in (D,z), the change E=D−Sz also preserves this
total degree at fixed S. Hence d≥n−1. A term E^a z^(d−a) has
weighted degree d+a, so the component is divisible by

    (D−Sz)^k,       k=max(0,2n−4−d).

At generic nonzero S write b_min and b_max for the extreme powers
of D in this component. Put z=1 and divide out D^b_min. The
remaining polynomial has a root at D=S of multiplicity at least k
if k>0. Hence b_max−b_min≥k. The largest power of z in G_m is at
least d−b_min. The factor h² adds four more at fixed S,D. Also
D has degree two in the entries of M. Therefore

    s ≥ 4+d−b_min,        m ≥ 4+d+b_max,
    m+s ≥ 8+2d+k ≥ 3n+3.

Together with the shear bound this gives N≥4n+2. The argument
allows data-dependent changes of query order that respect the
spacing rule on every realized branch.

## A design using at most 5n−1 marks

The two-product design for three checks extends without losing
the spacing rule. Put B=I−Q and g_i=(A^i)₂₂ in the Q eigenbasis.
Use the three mark scores with matrices M, Q−M and 2M−Q. For a
fixed choice A, begin with the signed difference

    w A B A² B A⁴ B A 1  −  w A B A³ B A³ B A 1.

For n>3 insert n−3 copies of A^k B **just before the final A**
in both products. Take k=2 throughout or k=3 throughout and sum
the statistics from the two designs. For n=3 use just the original
difference. For moment j replace the first j of the n insertions
B by BRB=(1−λ)B where 0≤j≤n. Check the gaps indicated by R
as in the two-product design. Every intervening power of A has
exponent at least two, even when both optional Q factors are
absent at a checked gap. Each expansion choice therefore uses
separated checks. The largest possible mark count is

    8 + 3(n−3) + 2n = 5n−1.

Since g₂g₄−g₃²=A₁₂ A₂₁ det(A)², the resulting moment for A
is (1−λ)^j times

    (1−q)^n (A₁₂ A₂₁)² det(A)² [g₂^(n−3) + g₃^(n−3)]

for n>3, omitting the bracket for n=3. The exponent n−3 is even.
When det(A)≠0 the recurrence
g_{i+2}=tr(A)g_{i+1}−det(A)g_i prevents two consecutive zeros,
since g₀=1. Summing over the three masks thus gives strictly
positive weight on exactly the visible components. Using the
same weights at every j yields all required moments.

Using only k=2 would shorten the design to 4n+2 marks. It can
lose every visible component for n>3. For example take q=0,
z≠0 and h=−z², with z sufficiently small in the open family of
the lower bound. One may take v=z and t=−z. Then (M²)₂₂=h+z²=0.
Every linear mark score has matrix A=aM+bQ, so (A²)₂₂=0 as well.
This explains the need for an extra design here. It does not rule
out a better general upper bound. With separated checks the proved
interval is **4n+2 through 5n−1**, exact at n=3.
