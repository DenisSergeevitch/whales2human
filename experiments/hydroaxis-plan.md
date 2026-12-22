# Do runs of nonwearer starts predict how the wearer rotates?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory. These recordings, clocks and earlier motion analyses are familiar. No new score examined yet.

Distinguish three properties of rotation after consecutive nonwearer starts. Ask whether motion concentrates on a single axis, continues in a consistent direction and preserves the previous axis. Related to #567, #670, #688, #728 and #737.

At a nonwearer first click require two distinct earlier starts in the same REC within 12 s, their roles unambiguous. Flag two previous nonwearer starts vs at least one by the wearer. A sustained run could accompany simpler steering. Ongoing manoeuvres and turn-taking state could explain the same geometry. Include both previous waits, the immediately previous role, prior activity and movement in the baseline. Different nonwearer marks can represent different animals.

Build orthogonal frames from trailing half-second means of the tag accelerometer and magnetic vectors at half-second spacing. Use the successive relative rotations as signed vectors in fixed tag coordinates. Reject zero or collinear defining vectors and windows of exactly zero rotation energy. Treat the result as sensor motion, without inferring a body frame.

- **H1.** A run predicts more concentration of rotation on one axis. For the next six seconds score the largest eigenvalue of the sum of rotation-vector outer products divided by its trace.
- **H2.** A run predicts less cancellation. Score the norm of the sum of the twelve rotation vectors divided by the sum of their norms. A back-and-forth roll can pass H1 yet cancel in H2.
- **H3.** A run predicts retention of the earlier principal axis. Score the absolute dot product between leading unit eigenvectors for this and the preceding six seconds. A clean switch can pass H1 and H2 while failing H3. Prior H3 uses two preceding windows.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) and the matching recorder's [S06](../SOURCES.md#s06-depth-and-posture) clock. Treat a nonwearer start (Focal zero, role other than 1) as a possible source and the wearer as possible recipient. Exclude competing starts from 0.1 s before opening through decision. Omit T-207 disputed wearer credits from assigned history. Reject incomplete or nonfinite windows. Count overlapping trials, then greedily thin to separate six-second outcomes. Also drop any competing marked click during the screened interval.

For each H predict with ridge (penalty 10, training z scores, free intercept) from all three prior outcomes, recent movement and depth, wearer and nonwearer start counts over 12 s and the stated acoustic controls. Compare with the same fit adding the specified cue. Use the immediately preceding six seconds for prior outcomes. Clip to possible ranges. Compare to persistence, replace the cue with the previous eligible cue cyclically within each date and separately shift the motion 24 s earlier.

Hold out development dates one at a time (114b, 119b, 078a, 085a, 090b). Fit on all development for spent later dates (091a, 097a, 100b, 133a, 134a). Require ≥50 cases on ≥4 dates in each set and variable predictors or call coverage inconclusive. For each H separately require the expected slope sign throughout, ≥2% less date-mean squared loss than history, improvement on a majority of dates, lower loss than persistence and rotated cue and more relative gain than with earlier motion in both sets. Otherwise retire it. Report date omissions. No biological replication claim.
