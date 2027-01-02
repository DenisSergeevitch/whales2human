# T-3889 · Bounds on the composition of listed returns

[Result](../../theories/current/return-composition.md) · [Frozen design](plan.md) · [Margins and witnesses](output.txt) · [Independent LP](check.txt)

## Reuse with other complete margins

For each group supply six counts. First unlisted, listed other type,
listed matching type under condition 0, then the same under 1. Do not
silently put missing follow-up into the other-type column. Exclude and
report any group without observations in both arms. Every included
group receives the same weight before restricting to common listings.

```sh
E=experiments/return-composition
python3 -IB "$E/bounds.py"
python3 -IB "$E/bounds.py" 16,106,9,22,145,21 --cap .05
python3 -IB "$E/bounds.py" 0,14,0,3,13,3 1,2,1,0,1,0
```

[The standalone calculator](bounds.py) needs only Python 3.10+.
With no data arguments it checks complete follow-up, equal listing,
no common listings, and all 1,296 pairs of strata with two units per
arm against direct enumeration. At a 5% turnover cap in the pooled
example, the exact interval is 3803/210673 to 16117/210673. The cap
is illustrative, chosen **post hoc**, with no empirical calibration.
Witnesses printed by the calculator are for unrestricted extrema.

## Rebuild from the recordings' annotation table

Set CSV to the unmodified [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
CSV outside the repository. Input digests for S19A and @lemonleks'
[#3074 links](../../tools/coda-pairs.md) are in [the plan](plan.md).
License for the retagged data is unclear. No recordings or rows are supplied.
[Replay](replay.py) uses the standard library. [Check](check.py) uses NumPy
and SciPy. From the project root with assertions enabled, expect empty
diffs apart from possible solver rounding.

```sh
python3 -IB "$E/replay.py" "$CSV" | diff -u "$E/output.txt" -
python3 -IB "$E/check.py" "$CSV" | diff -u "$E/check.txt" -
```

The checker rebuilds the roster and optimizes directly over nine cells
per date. It rescales the joint masses by the reciprocal of the common
listing probability for ratio objectives. In its optimization lines
after the number of groups, columns are minimum and maximum turnover,
two endpoints at minimum turnover, two unrestricted endpoints, least
turnover for zero and excess over minimum. No manual assignment.

## Why the calculator is sharp

Use [#3323's single-table result](../third-coda/identification.md)
within each group. Write q for the fraction listed, f for the fraction
listed with a match, o for the fraction listed with another type. All
are unconditional. Let a be the fraction listed in both potential
states. Then

    max(0,q0+q1−1) ≤ a ≤ min(q0,q1)
    B = mean(q0+q1−2a)
    max net mass at a = min(a,f1) − max(0,a−o0).

Reverse arms for the negative direction. The construction assigns
as many exposed matches as possible and as few clean matches as
possible to the common part. Pair matching labels there first.
Everything left over belongs in the single-arm margins or neither.
Rows of each output matrix are clean, columns exposed, in order
unlisted / other / match. Each table preserves its original margins.

**One shared budget.** For a fixed total intersection, fill every
group to its minimum first. Each extra unit of a has marginal return
+1, 0 or −1 in the maximum numerator. Within a group those slopes
never increase. Sort all pieces by descending slope. Exchanging any
lower slope for an available higher one cannot reduce the objective.
This proves the joint optimum, including partial pieces. The feasible
denominator is the **sum** of intersections, not a set of date-wise
divisors. Between consecutive knots the ratio of a linear numerator to
a positive linear denominator is monotone or constant. Check the knots
and any boundary imposed by the cap. When zero common mass is possible,
report it as undefined there. A segment leaving the origin has constant
ratio, so its positive endpoint suffices.

For the first turnover admitting zero, find the largest intersection
where both signs have nonnegative upper bounds. Each such region is
an interval by concavity. If both signs are feasible overall, mixing
their tables gives a zero with positive denominator. The common
interval therefore ends at the smaller right endpoint. Interpolate
exactly at an internal numerator zero. No numerical grid or sampling
model enters these statements.

This is a grouped sensitivity calculation for a principal stratum,
following the [method references](../../SOURCES.md#s3889m-selection-among-listed-returns).
It does not identify true response strata from incomplete annotations.
