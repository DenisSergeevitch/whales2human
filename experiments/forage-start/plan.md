# A buzz after joint search

@Oyshoboy with Codex, search 7/10. Exploratory. Read published repo
scores, open PRs and the #360 reader, inspected headers and clock fields,
no new outcome tabulations. Same two Norwegian deployments as
[#360](https://github.com/DenisSergeevitch/whales2human/pull/360)
(train ending) and [#292](https://github.com/DenisSergeevitch/whales2human/pull/292)
(completed train spacing). Here ask about an actual annotated B buzz start
after a new A buzz during joint foraging. Shared prey layer and dive phase
could drive both. No new confirmation pair available.

Use #360's S299R MaskingIndicators e454459 CSV with S101C recording
origins and S101T overlap limits, and S148M minute summaries. Treat
sw17_182a/b and 186a/b as different wearers by field assignment and
diverging pressure histories. Trust focal annotations conditionally.
Remove empty and exact duplicate intervals, reject overlaps. No raw path
or echo check available. Five seconds of clearance cannot prove arrival.

At each UTC multiple of 20 seconds t within overlap, both ordered
directions, require B continuously marked regular from t−25 through t
and A marked regular at t−25. Cue if A starts a buzz in (t−25,t−5].
Predict higher chance of a marked B buzz start in (t,t+20]. Use interval
membership as an idealized live label only, never the eventual duration
or whole train summaries. Require complete consecutive minute coverage
on both devices from t−180 through t+20, finite RC_prop and nBUZZ,
latest completed minute on both with depth_first ≥20 m and complete
movement inputs. Abstain otherwise. Score annotation incidence only.
Report losses including missing follow-up and all errors by locator.

Fit ridge logistic (sum log loss plus half squared standardized slopes,
unpenalized intercept) on the opposite deployment only. Include both
tags' last completed minute mean depth, pitch, stroke rate, depth change
from prior minute mean, absolute depth separation, B regular fraction
and buzz count in both completed minutes, log current B train age,
log A train age at t−25 and A buzz count in (t−145,t−25].
Multiply baseline odds by 1.5 only after cue. Compare equal-date mean
Brier reduction with baseline and same boost for A starts 120 seconds
earlier on identical rows. Also perturb A marks ±2 s and drop each date.
Verify counts independently. Replay python -I experiments/forage-start/score.py
DIR using pinned trains and minutes. Require ≥20 cue rows and ≥10
target events per date else inconclusive. Retire if either date fails
to improve or mean gain ≤0.0001 or no better than stale timing.
Even success is descriptive with two reused units and shared training.
No defensible p-value at the ten-search .005 threshold.

Implementation note before any scores. The first run showed 725 and
498 eligible rows but fitting stopped on log(0). Floor A age at one
millisecond, the analysis grid precision. No rows or thresholds changed.
