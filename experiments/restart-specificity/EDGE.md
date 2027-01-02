# Secondary check of the first adverse grid step

The first tested positive shift with nonpositive gain and the first
with a changed A sign on a common issue were both +15.1 s. The grid
did not establish an exact boundary or identify which quantity mattered.

Before inspecting intermediate scores, query all integer millisecond
shifts in [15000,15100]. Locate the first nonpositive gain. Compare
one millisecond on either side of the change (last positive and
first nonpositive). Check membership, restart, earlier A depth row,
A sign, B outcome and training model. Keep rows and weights fixed
if the keys agree. At the new time retain the previous A sign only
in the log-odds update. This diagnostic is not an available forecast.
Report how much of the gain survives and whether the sign replacement
alone removes the reversal. A failed membership or label check leaves
the isolated-sign interpretation open. Do not infer the physical
offset or tune a decision time from the scores. Keep the primary
result unchanged. Recheck with the other join and solver.

## After the membership check

Membership changed at 15001 ms. Keep that failure. For attribution
only, repeat on the intersection of 15000 and 15001 ms rows,
renormalizing the parent weights within the intersection at both
times. Show entry, exit and change counts and whether both directions
remain. If a direction is lost, the common comparison addresses
only the remaining direction. Do not transport this contrast to the
full set. Reproduce the common contributions with independent QR.
