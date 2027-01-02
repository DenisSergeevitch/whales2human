# Two small populations that defeat every shorter parity budget

T-4317 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

[Main question](README.md) · [Initial plan](plan.md) ·
[Independent first returns](independent.md) · [Power plan](power-plan.md) ·
[Exact checks](power.py) · [Output](power.txt)

## A finite difference on actual transition laws

Take n=2r−1 with r≥2, m=2n and η=1/(20n). In the basis with
columns (1,1) and (1,−1) hold the retained chain Q=diag(1,−1/2)
fixed and define

    a=3/7,     u=1+a,      d=1/2 + η²/(2u),    z=iη,
    C = [ a  z ],      i = −n,…,n,      s=d−z²/u.
        [ z  d ]

Set R=2C(I+C)⁻¹, F=I−R, D=RQ. The two retained label matrices
D₀,D₁ keep respectively column zero and column one of D in
**physical** coordinates and zero the other. Thus the retained
mark reveals the state after the step. The retained mark operators
are Q with that same column selection in physical coordinates.
They are independent of i. Stationary retained states are uniform
and the covariance of successive marks is −1/8.

These are feasible transition laws for every r. In the displayed
basis R has diagonal entries x,t and both off-diagonal entries y,

    x=3/5−2z²/[u²(1+s)],      y=2z/[u(1+s)],     t=2s/(1+s).

Since |z|≤1/20, we have 0.498<s<0.501, 0.598<x≤0.6,
|y|<0.047 and 0.664<t<0.668. In physical coordinates the diagonal
entries of F are (2−x−t±2y)/2 and the off-diagonal entries are
(t−x)/2. The diagonals of D are (x−t/2±y/2)/2, the others
(x+t/2±3y/2)/2. All are positive. P=I−R(I−Q) has row sums
one, so F is strictly substochastic. Both chains are irreducible.
The second eigenvalue of P is

    λ = 1−3t/2 = (1−2s)/(1+s).

Only i=0 has negative λ. Distinct absolute indices give distinct
levels and every regime is visible. Assign signed weights

    w_i=(−1)^i binom(2n,n+i)/2^(2n−1).

Take the positive weights as one probability law and the absolute
negative weights as the other. Both have total mass one. Each
uses r levels with at most two regimes per level. One contains
both signs and the other only positive λ.

For a fixed retained word and any transcript of j parity checks,
each insertion (I±C)/2 contributes degree at most one in z. All
other operators are fixed. Thus the joint probability is a
polynomial of degree at most j. The signed difference kills
every degree below m, by the m-th finite difference with spacing η
(each difference reduces the degree by one). This includes any
choice made from the entire word or earlier answers, by conditioning
on the decision rule's random seed and specifying its path. Longer
words, extra uninspected positions and randomization cannot help.
With independent symmetric mark flips of probability 1/4 the same
conclusion holds by processing the identical laws. The covariance
is then −1/32 and both label kernels are strictly positive.
[An independent check](independent.md) verifies all lengths at r=2
by a different calculation using finite-dimensional closure.

At degree m the signed moment difference is

    Δ=Σ w_i z_i^m = −m! η^m/2^(m−1).

The minus sign uses odd n. At m checks consider m+1 marks all
zero, every parity even. Given the previous zero state the
probability of another zero with an even gap is affine in z with
slope 1/8. Hence the probability difference for the whole event is
Δ/(2·8^m), equal to −1/1087163596800000 at r=2. This was the
first witness. Its small size alone says little about the best
possible test.

## Why parity and adjacency cannot just be relabeled

Consider instead the hypothetical adjacency operator R′=(I+C)/2.
Let F′=I−R′, D′=R′Q, again with the same physical column choices.
The positivity formulas above now use x=u/2, y=z/2 and t=(1+d)/2.
They remain positive. All observable laws for correct adjacency
answers under this alternative agree with the parity laws of the
original model, coding even as adjacent. The alternative second
eigenvalue 1−3(1+d)/4 is a **single negative value** across both
populations. In particular at r=2 one population with only positive
levels would be called wholly negative. Knowing which question the
auxiliary recording actually answers is essential.

## A limit even for an adaptive tester

This section follows the [separate power plan](power-plan.md).
In the no-flip example the retained state word is independent of z
in distribution. Conditional on it and z, gap answers are independent
by factorization of the transition probabilities. For a stay or a
change the even probabilities are respectively

    (1+2a−d±z)/2,           (1+(2a+d)/3±z)/2.

The sign is fixed by the previous state. These follow from the
entrywise ratio of (I+C)Q/2 to Q in the physical basis. Every
answer has probability at least c=6/25. Even grant the tester
arbitrary choice of these four categories at every step. For each
leaf of a full m-question tree the probability is a product of m
linear factors with slope magnitudes 1/2. Every leaf therefore has
absolute difference |Δ|/2^m. This holds whatever path led there.
The total variation between the two laws is **|Δ|/2**, at r=2
exactly 1/4147200000. Truncating a tree early cannot increase it.
Keeping the whole retained state word and the seed does not change
this calculation since their distribution is shared. An unbounded
word can be handled by conditioning on the whole state sequence.

For a leaf with probabilities p,q≥c^m we have

    (√p−√q)² = (p−q)²/(√p+√q)² ≤ (p−q)²/(4c^m).

Summing gives affinity Σ√(pq)≥1−ε with ε=Δ²/[8(2c)^m].
For N independent windows with fresh regimes the conditional bound
holds given any earlier transcript, even if the next design depends
on it. Applying it recursively gives affinity at least (1−ε)^N.
Cauchy–Schwarz on |√p−√q|(√p+√q) shows that squared total variation
is at most one minus squared affinity, here at most 2Nε.
A decision with each error at most 5% needs a probability
difference of at least 0.9 for outputting one of its decisions.
It follows that

    N ≥ 0.81/(2ε).

[The rational check](power.txt) gives at least
**170,389,332,997,665,561** independent windows for this particular
pair at r=2. The bounds here are conservative. The hard pair was
constructed near λ=0. This is neither a field sample size nor an
estimate of how often the problem occurs. A separation assumption
away from zero or extra observations could make another test much
easier. Without a minimum separation η may shrink further, so even
at this exact budget no finite sample size works uniformly.
