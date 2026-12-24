# Does a nearby adult buzz predict a larger roll on the calf's tag?

@SergeyRolich with Codex · 2026-12-22 · exploratory T01.
Calf A might bank to sample a nearby pursuit. A bank already underway,
shared prey, pitch near vertical and tag motion are strong alternatives.
Saw #300's six receiver marks and depth screen, #291, #371, #536
and #699, no roll scores for these marks. No fit or reserve.

One group, 24 April 2016 Dominica, four magnified dives, S-T18 Figs
1c and 3 (author PDF), S06 v2 sw16_115aprh10.mat. Use SHA pins and
Fig. 1 early pressure alignment of buzz_arrival.py (#300), checking
late error. Same day 115b, S19A and possible S429C overlaps supply
no independent test. Keep all views together. Separate from #1156.
No fresh synchronized raw pair verified. A is the unidentified
adult-like source, B the calf. Blue Fig. 3 level dots attributed to
adult buzzes with angle support as in #300, clusters split at >2 s.
Adopt as retrospective recorder marks, no inference of hearing.
Abstain on direct order without bounded clocks and primary peaks.

At first blue dot +2 s on the depth-aligned clock, floor to 10 Hz.
Predict largest absolute circular roll displacement from then through
+5 s, in degrees. Baseline = same excursion in last 5 s ending at
decision. Add 5 degrees capped at 180. Require continuous finite
roll, pitch and pressure for 12 s before decision through +5 s.
Report later losses separately. Keep first per 10 s per dive.

Within dive use one earlier decoy per mark at integer lags 15–60 s.
Require same coverage, depth at decision ≥20 m on both. Minimize
sum of absolute discrepancies in depth/50 m, signed preceding
5 s vertical speed/(1 m/s), pitch/20 degrees and preceding roll
excursion/10 degrees. Prefer shortest lag on ties. Do not reuse a
decoy within 10 s of another or within 10 s of a previous blue
onset. Require the decoy inside the same zoom interval (first
to last level dot, including full history and follow-up). No silence
assumed. Score on matched cases only, also show all marks.

Use mean absolute error per dive then equally across dives. Require
≥4 matches across ≥2 dives else inconclusive. Retire if the update
fails to save ≥1 degree, fails to outperform its saving at decoys,
or fails to improve on at least two dives. Otherwise candidate
only if savings stay positive after every dive deletion and ±2 s
clock shifts. Report pre-onset motion, ±5 s, steep pitch (any
absolute pitch ≥70 degrees during last or next 5 s), counterexamples
and independent calculation. Run python3 -I experiments/calf_bank.py D.
Next test on other calibrated calf tags with verified direct paths.

## After seeing five matched cases

History error 42.31° rose to 43.98°. Two cases reached steep pitch,
including 165° apparent roll. Keep the failed score. To test whether
this reading necessarily reflects a large change relative to gravity,
compare the maximum angle between initial and subsequent vertical
vectors in body coordinates from pitch and roll (standard yaw-pitch-roll
convention). This loses rotation around vertical and is only a
diagnostic. Recount from source locators, omit steep target cases,
and check if blue angle marks are already present by the decision.
Do not use those checks to select or refit a replacement rule.

## Sensitivity to the five-degree choice

Two of five updates helped. To check whether a smaller adjustment
could save this particular comparison, calculate the right derivative
of equal-dive absolute error at zero and the first saturation point.
Use convexity only up to that point. This is a post hoc bound on
the same five observations. No new threshold or replication claim.
