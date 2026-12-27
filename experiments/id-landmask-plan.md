# Does a hidden partner still influence the AMAR705 screen?

Exploratory [#3536](https://github.com/DenisSergeevitch/whales2human/pull/3536)
audit by @alitsvin with Codex. [Choice](id-landchoice-plan.md) tested
timing overlap of selected substitutes, and [calibration](id-landcal.md)
gave nine substitutions versus 72 at 15°. We know these outcomes.
An apparent reduction could come from letting the removed target flag
its remaining neighbours. Expect fewer substitutions when screening
before hiding than after. Require a strict reduction pooled and after
each one-day omission for each gate, else flag lack of robustness.

Use the 102 [beam queries and rotations](id-landbeam-plan.md) unchanged.
For each UTC day 28 October through 4 November 2019, fit on all
reciprocal links of other dates excluding either held file, equal
total weight per recording pair, proper uncentred SVD rotation.
First (minute, 384 index) with ≥2 groups on 705 per recording pair.
Use only the unshifted directed lower → higher edges frozen by
[landscreen](id-landscreen-plan.md), without pruning chains.

1. Hide the timing target only.
2. Oracle. Also remove every immediate neighbour of that target in either direction.
3. Before. Remove every vertex with any incoming edge on the full graph, then hide the target.
4. After. Hide the target and delete all its incident edges, then remove every vertex with any remaining incoming edge. Both graph screens use a single simultaneous pass.

Keep the nearest original angular distance among survivors including
singletons. Abstain on empty lists, invalid fits (second singular
value ≤1e−12), ties within 1e−10 degree or distances above the held
day's printed [nested cutoff](id-landcal.csv), separately above 15°.
No refits or regrouping. Count every issue as a stress-test error.
Report losses and rerouting vs target alone and before vs after,
empty lists, daily counts and fixed-prediction omissions. For issued
substitutes count lower and higher neighbours of target on the
original graph and reciprocal links to another 384 group on the same
file pair and minute in roster.json, including overlap. These are
diagnostics of selection on existing lists. Removed detections could
change grouping. No path, animal, recipient or behavior truth.
