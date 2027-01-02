# A bound on variation in the common pace

This is the calculation for the [second plan](joint-plan.md). It uses
rigid templates unless explicitly stated. The [order theorem](proof.md)
is for two repetitions. Here all occurrences of a role and form within
one block have the same latent positions relative to their own onset.
Each overlapping pair gets a new offset for B and a new shared clock,
even if the recording has a third call.

## Why the linear inequalities suffice

For a pair let tᵢ be each printed arrival time, Lᵢ its latent time and
δ the per-mark allowance, in consistent units. We seek an increasing
function from corrected arrivals to latent time whose every secant
slope is strictly between u and Ku. The lower scale u is a positive
unknown for this pair. K is fixed and greater than one.

For all ordered pairs of distinct marks write d = tᵢ − tⱼ − 2δ.
A necessary condition at positive corrected separation is that
Lᵢ − Lⱼ exceed u times d. At negative separation the lower bound
uses Ku. Thus we impose

```
Lᵢ − Lⱼ > u min(d, Kd).
```

Coincident corrected times at exactly touching error intervals can
make this an equality. We test **strict** feasibility as planned.
On the pinned inputs no retained overlap has a between-role separation
of exactly 4 ms, and all within-role gaps exceed it. There are no
equal marks at δ = 0.

For sufficiency first keep the bounds weak. For a candidate set of
latent positions take the inverse clock

```
f(L) = min over j of { tⱼ + δ + max( (L − Lⱼ) / u, (L − Lⱼ) / (Ku) ) } .
```

Every function inside this minimum has all secant slopes between
1/(Ku) and 1/u. A pointwise minimum retains these bounds, as can be
seen by applying the same increment bounds to every function. At
Lᵢ the term j = i gives an upper bound tᵢ + δ. Each other term is
at least tᵢ − δ by the inequalities. This is a single increasing
clock into all the allowed intervals. For strict feasibility shrink
the range slightly from both ends before this construction. There
are only finitely many strict inequalities, so some shrinkage works.
Dropping between-role inequalities gives the same construction
separately for each role with the same u.

For unrestricted pace take just the forced orders, retaining positive
template increments. A strict solution can be perturbed to separate
unforced ties between roles by adjusting the onset offsets. The
running-maximum construction in the [proof](proof.md) then applies.

## How solutions and failures are checked

Each latent position is an onset plus a template coordinate. With
fixed K all constraints including positive increments are linear and
homogeneous. For Hx > 0, search for Hx ≥ 1, which is equivalent by
scaling. Check the returned coordinates as exact fractions against
every strict inequality. For failure seek nonnegative row weights
summing to one whose weighted sum of coefficients is zero. Applied
to a proposed solution this would give 0 > 0. Reconstruct the
weights on the solver's support by rational elimination and recheck
the complete sum. A missing certificate stops the run.

[joint.py](joint.py) searches for the first feasible K on the grid.
Larger K only weakens negative-gap constraints. A finite fit meets
every unrestricted forced order. Separate and common tests use the
same templates and the same permitted speed range, refitted for
each test.

## A four-row check by hand, selected after the scores

For [S19A](../../SOURCES.md#s19a-retagged-deployment) lines 1664 and
1665 (p), 1669 and 1670 (q), both roles have five marks of type
1+1+3 in both fields. These are isolated overlaps in sw085a.
Let u and v be the two minimum speeds. Use ±2 ms and measure time
in ms. Write β for B's latent onset relative to A.

1. The first marks bound βₚ above by 7.2 Ku and βᵩ below by 46.6 v.
2. B₄ comes after A₅ in p and before it in q. Subtract their latent
   differences. Template terms cancel, leaving
   βₚ − βᵩ > 43.6576 u + 66.5665 v.
3. B's first latent gap is the same length in both. Hence
   343.8646 u < 332.434 Kv.

Together these require

```
K (7.2 K − 43.6576) > (46.6 + 66.5665) × 343.8646 / 332.434 .
```

The left side at 8 is 111.5392. The right side is about 117.0577.
Thus **even K = 8 fails**. The first marks in p are just 3.2 ms
apart. A 5 ms duplicate screen loses this example. The bound is on
the fitted arrival model and depends on the marks and ratings used.

## Two further checks after scoring

**Propagation offset.** Allow a shift ξ for every B mark of one
overlap, independent across overlaps. Keep the per-mark allowance.
Within the specified offset range, cut at each A time minus B time
plus or minus 2δ. Between cuts the sign of each adjusted d is fixed.
Replace uξ by a free variable between u times the two cut points.
All the constraints are linear again. Try all pairs of intervals
for two overlaps. Any strict solution right on a cut also works
slightly inside a neighboring interval by continuity. A variable
delay within a call is outside this check.

**Independent scales.** Multiply each role's template positions by
its own measured duration in seconds, leaving the onset free. These
known multipliers preserve linearity. After the only remaining
failure, omitting overlap (351,352) restored that block's fit.
Varying one multiplier then gave a rational witness with the
duration on line 352 multiplied by 103/100. The [audit](audit.py)
checks this particular choice across all blocks and both type fields.
This use of outcomes is deliberate. A single explicit fit proves
existence in the model with free positive scales. It gives neither
an estimate of a rate change nor a way of predicting it.
