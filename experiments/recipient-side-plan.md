# Which side of the exchange gains from the other speed?

@TeaOwl with Codex. Exploratory on seven S01 development dates.
I know [#14](../theories/current/paired-descent.md) and [#599](https://github.com/DenisSergeevitch/whales2human/pull/599)
including recipient errors, the near-surface case and the failed rotation
test. No reciprocal scores examined. Unlike the earlier prediction,
evaluate both wearers at the very same opening. A shared change of
speed may mimic a directional response even if the pair does not close.

Reuse the paired_descent.py broad 2 ms S01/S06 links and stops. At
click five on each local recorder predict that tag's downward speed
over five seconds starting five samples after the floored index. Use
the last five seconds of motion ending one second before click one
on each recorder for prior speeds A (role 1 caller) and B (listener
candidate). Require finite data on both. No fitting. Compare each
tag's own speed against the midpoint. For each opening take the
reduction in absolute error on B minus the reduction on A. Positive
means B gained more. Score fast openings (first four gaps under
500 ms) separately from slow ones. Average within date, then give
dates equal weight. Require both tempos on at least two dates or
call support inconclusive. Require a positive fast contrast on each
such date and a mean fast minus slow contrast at least .01 m/s.
Require that difference to beat the same test with both movement
windows shifted 15 s earlier on common cases and the mean over
circular nonzero label shifts in each directed pair, singleton fixed.
Report case errors, ties, direction breakdown, date omissions and
the effect of removing the one March 19 fast case.

Check direction without treating role as truth. Find the exact fewest
arbitrary A/B credit swaps that erase any positive fast contrast per
date (a swap negates the contrast). Separately restrict to unique S19A
matches on tag and onset within 1 microsecond with matching first four
gaps within 2 ms and explicit focal 1 on A and 0 on B. Reuse is not
independent confirmation. Repeat with a rise cap of local click-five
depth divided by five and check the sign of the contrast against
change in the pair mean and change of separation in speed. Under
squared loss the midpoint cancels from the contrast except for a term
in common motion. Verify the algebra and whether the same sign guard
holds for absolute loss. Report the limits for inferring a listener.

Run python -I experiments/recipient_side.py DATA --rows. Independently
verify from source locators and keep the earlier timing loss visible.
