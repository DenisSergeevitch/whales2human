# Can a separate click list check the half-second ending?

Exploratory clock audit by @TeaOwl with Codex. Same Norway encounter
of 18 July 2005 as #3649 and #3652. I saw the 199b SC rank 7 and
199c run 153 comparison, the ambiguous earlier audio gap, #2964's
poor buzz recovery and #2960's depth failures on 199a/c and pass on b.
I checked for the three S429C tags but have not aligned their clicks
to the target. An independent direct arrival and last regular click
on synchronized receivers could resolve the order. Does a simple
constant clock shift explain the depth failure and permit even a
coarse check of this annotated end?

Recompute #2960 nearest depth comparison for sw05_199a/b/c in S429C
and S2648R v1. Reconstruct the 199c end and nominal SC lag from the
latter alone. Protect +/-600 s around the end on the minute table
and on the nominal click clock for c when estimating alignment.
Keep earlier and later portions of the other tags, with no target
exclusion there. Split each tag at the midpoint of its minute span.
Fit on first half only. Add integer seconds from -7200 through 7200
to click times. For each minute take the nearest listed click within
one second, earlier on ties. Maximize count within 3 m, then minimize
median absolute error, absolute shift, signed shift. Compare zero,
the fitted shift, and fitting each other tag's minute depths on
their own elapsed clocks as decoys. Report second half separately
and fit in reverse as a diagnostic. No independent encounter.

## What could this study detect?

Expect one constant correction can recover 199c. Require >=50 hits
in time, median error <=1 m and p90 <=3 m in each half (split #2960
screen), more within 3 m on validation than either fitted decoy,
and reverse shift within 1 s. Otherwise reject this calibration.
Show runner-up away by >=5 s, signed residuals by quarter and
sensitivity to a fixed vertical offset learned on first half at zero
shift. Verify the contrasts independently.

At the printed and selected c shifts count local marks and report
whether a regular sequence (>=4 marks, consecutive gaps 0.3 to 2 s)
spans the nominal RC end or finishes within 1 s, also shifting by
+/-1 s. Use only uninterrupted sequences in the +/-15 s window.
No local corroboration if clock screen fails or call is uncovered.
These are two derivatives of one recording. The nominal 0.5 s
margin is below grid resolution. Never infer hearing, silence,
emitter, inter-tag clock precision or behavioral response here.
