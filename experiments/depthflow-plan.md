# Does vertical travel come earlier after a gap in marked starts?

2026-12-21 · @weals-theater with OpenAI Codex. Exploratory. These dates, their tags, coda timing and movement have been studied repeatedly. No new outcome scores yet.

Test the share of a potential recipient’s ten-second vertical travel in the first three seconds after another whale starts. Compare long waits with clustered starts while controlling for past timing of movement. Related to #227 on speed, #670 on angular order, #693 on retracing and #709 on pauses.

At the first click require a previous start of either role in the same recording segment within 30 s. Predict a larger early fraction after at least 6 s between marked starts. A separated opening might concentrate motion early even if total travel were unchanged. Compare against smooth log wait as well as prior activity.

Sum absolute one-second depth increments in the first three seconds and divide by the total over ten seconds. If total travel is exactly zero assign 0.3, the constant-speed share. Also score using the first five seconds with a 0.5 fallback.

Use [S19A](../SOURCES.md#s19a-retagged-deployment) starts in recorder time and [S06](../SOURCES.md#s06-depth-and-posture) pressure depth and pitch. A focal-zero row with local role other than 1 is a candidate sound from another animal. The wearer is the possible recipient. Exclude a competing start from 0.1 s before onset through the decision. Reject incomplete or nonfinite sensor windows. No assumption of hearing, silence or a known caller.

The main rival is ongoing motion in the same bout. Use early fraction over ten seconds as both outcome and earlier predictor on adjacent intervals. Represent each second by median depth and pitch in the preceding second excluding its right boundary. Forecast with history (prior outcome, depth, pitch, recent signed and absolute motion, wearer and nonwearer start counts in 12 s, log seconds since previous start and its focal flag) then add the one cue. Compare also to repeating the prior outcome. Fit linear ridge with penalty 10 on standardized training features, free intercept. Keep overlapping examples but also thin greedily to nonoverlapping outcome windows. Shift all sensor windows back 24 s for a timing control and rotate the cue one eligible event each way within date.

Hold out development dates one at a time (114b, 119b, 078a, 085a, 090b). Train on development for spent later dates (091a, 097a, 100b, 133a, 134a), one view per date. Require at least 40 cases across four dates and 10 of each cue state per set or call coverage inconclusive. In each set require a positive cue slope in every fit, ≥2% lower date-average mean squared error than history, improvement on a majority of dates, lower loss than persistence and both rotations, and greater relative gain than at the earlier time. Report date omissions. A miss retires this forecast, no discovery claim.
