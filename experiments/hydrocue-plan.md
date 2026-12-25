# Does uncertainty about the next click forecast a second whale’s movement?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory. These recordings, clocks and earlier motion analyses are familiar. No new score examined yet.

Test three possible consequences of a less predictable continuation at click four. Compare forward projection error, the timing of acceleration changes and recovery of the initial direction against movement and opening history. Related to #743, #369, #13, #37, #642 and #744.

Require three positive click gaps spanning at most 1.5 s. For each opening find 24 other-development-date nonwearer examples with a positive next interval by Euclidean distance on the first three log gaps. The cue is the 90th minus 10th percentile of their log fourth gaps. Exclude both the scored date and the query's date even for training rows. In history include all three log gaps, neighbour median, distance to the last neighbour and the analogous width based on log span alone. The target opening need not continue. Check whether larger width actually predicts larger absolute error about the neighbour median where a fourth gap exists.

Less predictable timing could disrupt an ongoing turn, delay movement, or induce a brief scan and recovery. Ongoing motion and acoustic rarity could explain each.

- **H1.** Wider predictions precede larger forward-axis projection error. Continue the great-circle step of the last two seconds three times. Score angular distance in degrees from the actual direction six seconds later.
- **H2.** Wider predictions shift acceleration changes later. Score the last three seconds' fraction of the sum of lengths of successive three-axis tag acceleration differences over six seconds, assigning half for zero motion.
- **H3.** Wider predictions precede greater return toward the initial orientation. At one-second steps measure the maximum departure angle from the decision axis, then the fraction recovered by second six (zero if no departure).

Use pitch and heading to build forward axes in trailing half-second windows. For H1 exact antipodes invalidate the window.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) and the matching recorder's [S06](../SOURCES.md#s06-depth-and-posture) clock. Treat a nonwearer start (Focal zero, role other than 1) as a possible source and the wearer as possible recipient. Exclude competing starts from 0.1 s before opening through decision. Omit T-207 disputed wearer credits from assigned history. Reject incomplete or nonfinite windows. Count overlapping trials, then greedily thin to separate six-second outcomes. Also drop any competing marked click during the screened interval.

For each H predict with ridge (penalty 10, training z scores, free intercept) from all three prior outcomes, recent movement and depth, wearer and nonwearer start counts over 12 s and the stated acoustic controls. Compare with the same fit adding the specified cue. Use the immediately preceding six seconds for prior outcomes. Clip to possible ranges. Compare to persistence, replace the cue with the previous eligible cue cyclically within each date and separately shift the motion 24 s earlier.

Hold out development dates one at a time (114b, 119b, 078a, 085a, 090b). Fit on all development for spent later dates (091a, 097a, 100b, 133a, 134a). Require ≥50 cases on ≥4 dates in each set and variable predictors or call coverage inconclusive. For each H separately require the expected slope sign throughout, ≥2% less date-mean squared loss than history, improvement on a majority of dates, lower loss than persistence and rotated cue and more relative gain than with earlier motion in both sets. Otherwise retire it. Report date omissions. No biological replication claim.
