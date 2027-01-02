# Computing repairs that change the groups

[Question and counts](README.md) · [Code](repair.py) · [Direct enumeration](small.py)

## Geometry

Take a run between permanent breaks and leave the listed times fixed.
We need every corrected gap in a block to be at most ten seconds.
Across a time difference D > 10 the least number of new starts is
h = ceil(D/10)−1. This follows by adding the h+1 lengths. Equal spacing
attains the bound. Any larger number fits too. Across an unjoined
gap no new starts are needed. All extra end copies can be placed
arbitrarily close to the nearest listed start while preserving a strict
gap over ten. Thus grouping original pieces consecutively and selecting
the counts in each joined gap suffices for feasibility with no deletions.
The artificial cheap rule replaces h with one on every join.

A group can instead consist entirely of unlisted starts. Giving all
such groups together m starts, each mixed group has at least one
switch. The sum of the reference values is at most that of the pooled
counts, since for n = a+b,

    2ab/n = n/2 − (a−b)²/(2n).

Use Cauchy–Schwarz on the last term. If at least one group is mixed,
two runs in a single balanced group do at least as well. If none are
mixed, they score zero. Hence the sharp hidden-only option is

    min(0, 1 − 2 floor(m/2) ceil(m/2)/m)

with zero for m = 0. Put it far beyond the last point of one run
in its local coordinate. The suffix recursion keeps this option
explicitly. It is unused in the reported exact constructions.

## Roles inside connected groups

Fix a group of consecutive pieces. Concatenate their listed roles,
counting changes across each joined pair of endpoints too. For
each joined gap reserve h positions. Write M for the number of
additions, including those reserved. Let A and B be the sums of h
for equal-zero and equal-one endpoint gaps. A gap with unequal
endpoints admits any count of inserted ones with a single change
by ordering them from one endpoint role to the other. Equal endpoints
force every mandatory bit to their common role if no extra change
is paid. As a result the free interval for inserted ones is

    B ≤ ones ≤ M−A

when both roles are available for the extra positions. Every integer
in the interval is attainable. Copy a role beside an existing instance
or vary the counts assigned to unequal endpoints. A compulsory gap
between two zeros can instead admit up to h ones at a price of two
changes, by keeping all such ones together. The same holds for
zeros between ones. For t such conversions, take the t largest
capacities on the desired side. Any selection of t offers no more,
and each integer up to their sum is available. Converting both
sides cannot improve the price for a target outside one side of the
interval.

Two endpoint details matter.

* On a constant list, extras can introduce the other role at an
  outer end at price one switch. If a compulsory equal-end gap
  already pays for two changes, it can also take all the extras
  at no further cost when its capacity is unlimited.
* In the one-per-joined-gap test, extras cannot enter a converted
  compulsory gap. Only roles at the group's two outer ends or in
  a piece of length at least two can accept optional copies without
  a switch. If just one role is available that way, the opposite
  role can use an outer end with one switch, even when some
  mandatory positions already cost two. For instance the middle
  singleton in three pieces 0,1,0 has no place for an extra copy
  beside it if both joined gaps are at capacity.

These rules generate nested intervals with costs. A cost can be an
upper bound inside an interval since paying for a conversion one does
not use is unnecessary. For each interval choose the total number of
ones closest to half the final length and subtract the reference.
Taking the smallest result is exact by the necessary costs above.
The relaxation only changes the mandatory gap constraints, granting
the mandatory bits any counts at zero extra switches. This is a
deliberate lower bound. On a constant group the extra nonmandatory
positions alone can still use the one-switch option at an end.

## Global optimization and arithmetic

For each suffix, remaining omission budget and optional limit of
one join, try every admissible first group. For every integer cost
at least the sum of its mandatory counts, add the optimized local
score to the previously solved suffix using the remaining budgets.
Take the smallest sum. No missing event can contribute to two
groups. Conversely every combination of independently attainable
groups fits by the spacing construction. This proves the recursion.

At each group round the score up to a multiple of 10⁻⁹ by integer
division on the subtracted term. For B listed pieces and one optional
hidden group, the true minimum is in (U−(B+1)10⁻⁹, U] for rounded
minimum U. All numerators fit 64-bit integers on this panel.
Reconstruct one allocation on each side of the first failure and
check its exact fractional sum. The [small cases](small.py) compare
every exact local score with a direct enumeration of binary insertions
for up to five listed starts, up to four insertions and gap costs
0, 1 or 2. A [separate prefix calculation](independent/README.md)
uses 10⁻¹² and also solves the joint case.

## Deletions

Restore a deleted row at the original time. Its neighbours retain
their mutual order. At most two new incident edges appear. If two
blocks merge, superadditivity of the reference proved above still
applies. Thus restoring a row with its original bit can increase the
score by at most two. If a hidden start occupied precisely this time,
label it as the original row, with a flip if necessary. This does
not increase either budget. A flip changes at most two edges and
changes the reference by strictly less than two at a fixed size.
Consequently the minimum allowing E wrong or spurious rows is at
least the pure-omission minimum minus 4E. Reinstating just the d
actual deletions leaves at most E−d flips, giving the stronger
bound used in the [mixed proof](independent/README.md).
