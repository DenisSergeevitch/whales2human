# What the bounds cover

The input set consists of **unrounded scalar comparisons compatible with
the printed scalar values**, conditional on the other fixed inputs in
the [plan](plan.md). Each optional peak has one bit for the conjunction
of its two comparisons. One set bit costs one admission, even if both
fields were tied. No probabilities are attached to these bits.

## From rounded values to choices

Both filters act on binary32 arrays. The release uses NumPy rounding
to one and two decimals. Multiplication by a positive scale, rounding
to nearest with ties to even and division by that scale preserve order
in the neighbourhoods used here. [release.py](release.py) finds the
endpoints of the preimage of each printed cutoff and checks the next
representable value on either side. [verify.py](verify.py) rounds back
every binary32 value between the endpoints as well. The cut itself is
a failing witness. The upper endpoint passes. Higher stored values
round back to themselves in these files. Thus every allowed pattern
can be realized at the scalar comparisons. The five fields need not
be independently realizable by a four-channel signal.

## A certificate for a whole set of masks

[search.py](search.py) splits one admission bit at a time. Each leaf
specifies bits on, free and implicitly off. It certifies the same
accepted centres and active bins for **every subset** of the free
bits. Counting only bits forced on gives the cheapest witness in a
leaf. Choosing none or all of the free bits alone would be insufficient.

For a possible winner C, only neighbours within the suppression
radius can prevent selection. A neighbour J maximizes its lead
over C by admitting all free peaks in J alone and none in C alone.
Shared peaks cancel. Compare integer counts and then scan index.
If C has at least 30 fixed peaks and wins every such comparison,
it must be selected. Distant winners commute with this choice.
Always suppress neighbours, even when C fails the gap test.

Inserting one time deletes at most one qualifying gap and creates
at most two. Use these bounds for any number of free times, splitting
a bit if the result could cross 20. With the centre locked, bin counts
are monotone. Only split on a bin if it can cross two peaks.
Activity words record bin 0 as the low bit, through bin 23 as the high bit.

The verifier instead scans global maxima, checks that every potential
unselected centre has a guaranteed higher-priority suppressor, and
finds minimum and maximum gap counts by paths through all mandatory
times. It checks that all boxes are disjoint and their sizes sum to
the full cube in each file. The two extreme masks in each box agree
on the scored bins. It also tests every mask in files with ≤8 switches.

## Combining the files

[weekly.py](weekly.py) retains each feasible (N,D) per file with
its cheapest witness. Combining these by addition within a week
keeps all feasible totals. Repetitions in a bootstrap draw multiply
the same weekly result. Enumerate each possible set of weeks with
positive N. For any trial ratio r the sign of the minimum of D−rN
tells which side of the minimum D/N the trial is on. Optimize that
linear expression separately in each week, then set r to the ratio
of the chosen totals. Integer cross-products test equality. There
are finitely many choices. After the first update every nonterminal
step strictly improves the ratio. The same argument works for maxima.

Choosing separately per draw gives a conservative interval. As a
second check [profiles_check.py](profiles_check.py) enumerates
vectors of weekly pair counts. With counts fixed, the lowest weekly
numerators minimize every draw simultaneously. Their upper counterparts
maximize it. This both verifies the per-draw limits and identifies the
most extreme percentile endpoints attained by **fixed** assignments.
Each endpoint has its own witness. For the sign search, keep the
greatest total D at each cost after adding each file. A more expensive
witness for the same file totals cannot lower the first passing cost.

## Exact weekly tails

The [additional check](checks-plan.md) asks about the whole discrete
bootstrap distribution. A draw reaches −4 percentage points if
12N + 25D ≤ 0 and +4 if 12N − 25D ≤ 0. Within a support set minimize
the relevant signed margin in each week. Since all draw weights are
nonnegative, that fixed assignment maximizes the tail over all fillings.
This argument works separately at each boundary.

For k weeks, subtract the smallest margin from each one to obtain
nonnegative shifts. The generating polynomial P has one term for
each shift, with repeats. Coefficients of P to the power k count
the k^k ordered week samples. [tails.py](tails.py) counts coefficients
only up to the translated threshold. Larger sums cannot return.
Two calculations agree, one by repeated integer convolution and
one by equating coefficients in P F′ = k P′ F for F = P^k.

For the [2022 search](diagnostics-plan.md), the upper tail is below
1/40 in every case. A week with equal or greater lower margin for
no greater cost dominates a weaker option. For each surviving
combination, round probability **down** after each convolution in
units of 2⁻⁵⁶. Each bin loses less than one unit and propagation
through a probability distribution cannot increase total loss.
Adding one unit per computed bin gives a safe upper bound. Reject a
candidate when even the lower bound is ≥1/40. Otherwise use both
integer counts. The seed-specific and exact-law minima are separate.

## Choosing what to keep

[diagnostics.py](diagnostics.py) compares every pair of boxes with
different outputs. If they disagree on just one jointly fixed bit,
choose common values on all other coordinates. This proves that
bit is necessary for any fixed list of individual admission queries.
Conversely two boxes with different outputs must disagree on at
least one retained bit, which the program verifies. [lookups.py](lookups.py)
provides a witness pair for each retained bit. The two masks can
be replayed separately in the file named in that row.
