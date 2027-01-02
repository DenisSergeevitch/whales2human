# Follow-up after scoring, 28 December 2026

At 989a01d798 the primary depth rule left three unresolved pairs.
The pitch rule put 061b's third ascent 12.25 s before 061c's last
mark. Looking at the label rows then showed multiple patches of
ascent in a single excursion. Keep the primary results and also try
the start of the **last** contiguous ascent per excursion on pressure
alone. Keep all other rules fixed. Report order disagreements.

For the two March 2 pairs, inspect the motion behind the labels. For
each tag report successive drops between medians in consecutive
non-overlapping 10 s bins from 60 s before C up to C. As above, require
three finite usual marks per bin with t+0.2 < C. Repeat at B clock
±3 s. Check how many unfiltered marks are listed on A in the next
480 s (strictly inside). These are descriptive checks of motion
and detection, not a new score or validation of the clocks.

## Before opening pressure, after the above checks

I missed the [explicit warning](../behaviour-labels/README.md#checked-against-sound-22-december-2026)
against timing ascent with phase_b. Retire that proxy. Even taking
the last ascent left the same missing pairs: on 061b the depth method
calls [8885,8890) and [9510,9515) surface inside a single dive by
posture. This can break the join before the choice of ascent. The
pitch estimate is not second-accurate either. The 061b3 ten-second
bins already show rising before A's last mark, below the original
30 m/min threshold. Check this directly on the same pair only.

Take 061c runs 2 and 3 and 061b runs 3 and 4 (2 March 2015), as
located in the plan. Verify raw S06 v2 against the two respective
[hashes](../three-more-pairs/inputs.sha256). Use p from zero, 10 Hz,
median of ten ticks per whole tag second. From floor(run midpoint)
through first second <100 m after the last mark, require continuous
finite p within wear. Find start of the final sustained climb:
earliest whole second from midpoint for which every 10 s difference
to that crossing, sliding by 1 s, shows ≥5 m rise. The 0.5 m/s
scale is T-1799's 30 m/min. Require ≥60 s of this climb or abstain.
Check also every 20 s difference ≥10 m, same rate. Report X−C,
Y−C, Y−X and prior rise, with C and C−600, each at B ±3 s,
±30 s and 0, keeping movement fixed in tag time. Prior rise uses
the two original ten-second bins with all 100 pressure ticks in
each (half-open, measured against the shifted clock). A strict
between order must agree across windows, shifts and pitch to survive.
Calculate min/max raw depth for all phase_b surface seconds within
the uninterrupted phase dive containing the run midpoint. Report
any whole label span entirely deeper than 100 m as a contradictory
boundary. No correction of original tables. Check independently by
direct sample indexing and a separate run locator. One reused day,
no estimate of response probability or new prediction.
