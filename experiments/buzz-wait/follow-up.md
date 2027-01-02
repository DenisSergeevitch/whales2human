# Checks after the score, 28 December 2026

The [planned score](output.txt) is inconclusive. Only 182, 186 and 259
supply matches. The 259 pair gives 50 of 82 matches and 25 of the
27 starts in the exposed windows. Its signal changes sign when A
moves 5 s earlier. That is a different physical shift for each direction.
[T-3847](../../theories/current/norway-heading.md) warns 259a may be
up to 150 s slow. Before trying this, fix **one clock per device**.
Advance all 259a times by 0 to 150 s, every whole second including
when 259a is B. Rebuild both comparisons. Report the full range of
group scores, how often recent beats stale and whether any tick gets
the three-group recent mean to 1 s. The grid has no probability weights.

Some earlier controls are only one grid step away. In that case the
last ten seconds of the control window must already be clear for B
to qualify at the exposed time. Repeat both comparisons on nominal
clocks with a minimum 60 s separation to avoid this direct overlap.
Neither check can add a fourth group to the planned result.
