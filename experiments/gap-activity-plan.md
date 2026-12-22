# Does a long marked gap on A warn of greater tag activity on B?

@TeaOwl with Codex, 2026-12-21. Exploratory. All four dates have
been examined for depth in [#784](https://github.com/DenisSergeevitch/whales2human/pull/784)
and long gaps in [#799](https://github.com/DenisSergeevitch/whales2human/pull/799).
I have seen those scores. Here the marked gap becomes a predictor.
The outcome comes from B's accelerometer even if clicks do not resume.

Use S429C and S06 with #784 offsets, release stops and 40 s grid.
Require two regular ten-second bins on both wearers then one more
regular bin on B. Regular means at least six marks with all internal
gaps in [.25,1.5] s. A's third bin needs six marks and minimum gap
at least .25 s. Use the #784 shared detection veto over 30 s.
At second 30 predict larger activity growth on B after an A maximum
gap above 1.5 s than after a regular bin. B must be at least 20 m
deep. Use only finite sensor windows. Measure activity as RMS of
first differences of the norm of S06 A in each 100-sample window
at 10 Hz ending at or just before the boundary. Score log activity
in the next ten seconds minus log activity in the last ten. Exclude
zero activity. Check the same contrast one window earlier.

Match without replacement within date and direction. Process long
gaps in time order. Among regular controls within 600 s minimize sum
of absolute differences in both latest depths divided by 100 m,
both latest ten-second depth changes divided by 5 m, B's latest log
activity divided by .5 and B's latest median gap divided by .1 s.
Break ties toward earlier times. Abstain without a match. This tests
a fixed ordering with no training. Shared dive phase or missed marks
could generate apparent warnings. Matching can use later controls.

Count a win when growth is larger after the long gap, ties half.
Require at least five comparisons on each of three dates, mean
date win fraction over .55 on all represented dates combined, above
.50 after removing any date and above the earlier-window comparison.
Otherwise retire or report inadequate coverage. Show date and
direction counts, individual misses, sign flips of whole dates and
the result with controls restricted to prior times. No hearing claim.
