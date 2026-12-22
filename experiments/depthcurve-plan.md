# Does a handover predict more vertical travel against body tilt?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory. These dates, their tags, coda timing and movement have been studied repeatedly. No new outcome scores yet.

Measure metres travelled deeper while pitched up or shallower while pitched down after a nonwearer start. Compare a change of role with repeated nonwearer starts, controlling for prior mismatch, motion, activity and recency. This coupling test differs from pitch forecasts #30 and #336, angular order #670 and depth retracing #693.

At the first click require a unique latest strictly preceding marked start in the same recording segment within 8 s. Predict more mismatched travel if that start was by the wearer. In a handover the wearer might reorient before its depth trend changes. Other starts can come from multiple animals.

In the next eight one-second depth increments sum absolute metres where pitch at the end (nose up positive) and depth change (deeper positive) have the same sign. Also challenge the score by requiring absolute pitch ≥10° and step ≥0.05 m. This operational mismatch need not be backwards swimming.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) starts in recorder time and [S06](../SOURCES.md#s06-depth-and-posture) pressure depth and pitch. A focal-zero row with local role other than 1 is a candidate sound from another animal. The wearer is the possible recipient. Exclude a competing start from 0.1 s before onset through the decision. Reject incomplete or nonfinite sensor windows. No assumption of hearing, silence or a known caller.

The main rival is ongoing motion in the same bout. Use mismatched travel in eight seconds as both outcome and earlier predictor on adjacent intervals. Represent each second by median depth and pitch in the preceding second excluding its right boundary. Forecast with history (prior outcome, depth, pitch, recent signed and absolute motion, wearer and nonwearer start counts in 12 s, time since that start) then add the one cue. Compare also to repeating the prior outcome. Fit linear ridge with penalty 10 on standardized training features, free intercept. Keep overlapping examples but also thin greedily to nonoverlapping outcome windows. Shift all sensor windows back 24 s for a timing control and rotate the cue one eligible event each way within date.

Hold out development dates one at a time (114b, 119b, 078a, 085a, 090b). Train on development for spent later dates (091a, 097a, 100b, 133a, 134a), one view per date. Require at least 40 cases across four dates and 10 of each cue state per set or call coverage inconclusive. In each set require a positive cue slope in every fit, ≥2% lower date-average mean squared error than history, improvement on a majority of dates, lower loss than persistence and both rotations, and greater relative gain than at the earlier time. Report date omissions. A miss retires this forecast, no discovery claim.
