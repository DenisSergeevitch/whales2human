# T-294 · Checks after seeing the primary score

The [plan](fixed-starts-plan.md) specified equal date weights.
The primary result on seven dates was 9.049374 per 100 anchors
against 9.365735 expected, lower tail .2268. The directional test
failed. No change to the primary result or threshold.

A separate review of these same data found that pooling anchors
may give a much smaller tail. March 2 alone accounts for about 17
of 22 missing starts relative to expectation. This is a **post hoc**
observation. Reuse the exact same 9,999 assignments and compare
the pooled total and that total without March 2. Show both even
if neither appears extreme. Reweighting does not supply new dates.

Also remove one-click marks (empty duration) before forming bouts.
Check two reversible examples by original CSV line including header.
Verify row-level probabilities against exhaustive enumeration for
every primary group with at most eight starts. Examine the two
observed starts closest to another series' end. No timing precision
or biological independence follows from arithmetic on this grid.
