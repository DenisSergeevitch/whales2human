# Does a smaller preceding delay difference predict a return?

@TeaOwl, exploratory. [#640](https://github.com/DenisSergeevitch/whales2human/pull/640)
already showed 27 switches with positive two-coda delay differences.
That calculation requires the second start. Instead use B then A
to forecast whether B or A gets the NEXT directed link. A smaller
path difference might accompany close contact and continued exchange.
A shared dive and an alternating bout could explain both. I know
the switch counts and delays on these spent dates.

Use [T-297](../theories/current/pair-range.md) directed S01 links,
S19A date join and S06 v2 depth with its release stops. At the end
of a linked A coda on each local clock use the most recent earlier
directed B link in the same two recordings within 60 s of A start.
Require positive start separations on both clocks and B finished
before A started. The cue is the interval from B start to A start
on B's tag minus that interval on A's in ms. Expect smaller values
to favor B. Use complete links for offline selection only.

Require that the next directed link starts after A ends and within
eight seconds of A start on both clocks in the same recordings.
If another annotated onset intervenes on either tag abstain.
No inference from missing starts. Target one for B credited next,
zero for A. Require finite depths from -10 s through each cutoff.
Use both current depths and ten-second changes, both wearers'
30 s counts of completed role-1 codas in the same recordings,
time since B started on B, whether the preceding link was B,
and A click count and duration on A. Add only the signed cue.
Opposing tags can share wrong credits or paths. No inference of
source identity, proximity, perception, or a causal effect.

Fit linear ridge with penalty 1, unpenalized intercept and train-only
standardization. Clip forecasts to [0,1]. Hold out every view of a
date together. Compare Brier scores averaged equally across dates.
Require three dates with both outcomes, negative slopes and lower
error on every held date, mean gain >=0.01 and strictly above the
95th percentile of 499 nonzero circular shifts of the cue within
each ordered tag pair in chronological order (fixed singleton,
numpy seed 640, refit). Insufficient support is inconclusive.
Otherwise a failed criterion retires this forecast. Report score
deletions, persistence, and an alternation baseline that predicts
B if the preceding link was B. Check dependence on repetition of
one record and replace first clicks with last clicks in both lag
estimates. Keep all scores even if the coverage gate fails.
