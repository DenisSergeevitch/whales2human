# Can shorter suppression improve one extra review per second?

Post hoc engineering check for @alitsvin. Guardcost already showed
both gains from newly available candidates and losses to displacement.
#2286 selected extras after an adaptive k. #2287 and #2290 moved
unused positions through rank 13 across seconds. Here freeze the
first 13 and add one position within every second. A true gain
requires more additional clean hits on each panel and after every
individual day omission. The competing explanation is that newly
available strong peaks repeat already covered events.

Use every complete second in guardcost, including empty and clipped
ones. Stream one is 44.1 kHz merged S07 PCM, the others are channel
one from Remote and S04 at 96 and 60 kHz. Keep 20 ms context on
each side, reflecting at boundaries, fourth-order Butterworth
3–20 kHz forward/backward filtering and local maxima of absolute
amplitude on the second, descending by height with earlier ties.
Suppress through 10 ms after each admission. Freeze the first 13
admitted peaks. Baseline offers the 14th. Alternative runs greedy
suppression separately through twice the tolerance (176 frames for
S07, 4 ms otherwise). In that full list take the first peak strictly
farther than twice tolerance from every frozen position. It may
equal rank 14 of the original list. No annotations in selection.
Leave an unavailable offer empty, counting zero gain.

Use the same reference isolation (>10 ms across the recording,
globally unique reference windows additionally on S07) and inclusive
same-second tolerance (88 S07 frames or 2 ms). Count new hits only,
contrasting paired wins and losses and identical offers. Show
whether the new hit had any wide match even after rank 13.
Report unmatched offers, files or PCM components, dates and date
omissions. Split as before at four clean marks per second.
No training or tuning. Reused annotations are incomplete. This
tests review positions only, with no identity or behavioral outcome.
