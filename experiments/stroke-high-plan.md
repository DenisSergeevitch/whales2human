# Does a new buzz predict a burst of swimming effort on the other tag?

@zelibobi4 with OpenAI Codex · 2026-12-21 · exploratory · [T-495](https://github.com/DenisSergeevitch/whales2human/pull/495)

We have read the launch results, [#179](../theories/failed/repeated-buzz.md),
[#368](../theories/failed/buzz-direction.md), the duplication check
[#164](../theories/failed/two-tags.md) and related PRs including
[#414](https://github.com/DenisSergeevitch/whales2human/pull/414).
These recordings are spent. No new endpoint counts or scores examined.
Unlike trend reversal, we ask whether B exceeds its own recent maximum,
even if B was already swimming steadily. A newly marked feeding attempt
might signal an opportunity worth extra effort. Shared dive stage or prey,
and B's own persistence and regression toward its usual effort, could
explain the same pattern.

## Freeze the opportunities

Use [S160W](../SOURCES.md#s160w-norway-2019-paired-tags), pinned Rdata,
mtab. Use the field assignments for 241a/b, 244a/245a, 255b/c and 259a/b,
both directions. Exclude the [double deployments](../SOURCES.md#s164f-double-deployments).
Hold out one entire pair including overnight data at a time. No tuning.
No paired raw audio to establish direct paths, audibility or exact onset.

At B's minute boundary t require first depth ≥100 m. Predict whether the
stroke count in [t,t+60 s) strictly exceeds all three preceding counts.
Use A's last complete minute ending at least 30 s before t (lag <90 s).
Require two explicit zeros immediately before it. Cue = at least one
marked buzz start in that minute vs explicit zero. This does not distinguish
continuing sounds or prove silence. Require for both tags five contiguous
completed minutes with finite strokes, depths and flags, endpoint depth and
baseline mask throughout through the boundary. Drop missing target strokes.
Assume first depth is available at the boundary. The buffer allows travel
but cannot verify arrival. No selection on a future B call.

## Forecast and try to break it

Fit standardized ridge logistic regressions on the other three groups,
summed log loss plus 5 times squared slopes, unpenalized intercept.
H uses B's five stroke counts, last-three maximum, current depth, last
two depth changes, five-minute depth change, last buzz flag and five-minute
buzz fraction. C adds the same A movement features, first two of A's five
flags, signed and absolute depth gap and lag. Estimate cue probability q
from C inputs on training groups. F adds log(1.5) × (cue − q) to C log
odds, raising relative odds 50% at equal history. Check the opposite sign
and report the derivative of log loss at zero to test smaller boosts.

Score mean log loss in nats within pair, then equally over pairs. Report
events / decisions by cue, changed losses, cases and all exclusions.
Require ≥3 pairs with ≥10 cue cases, ≥10 controls and ≥10 events each.
Below that, inconclusive. With support retire this rule on nonpositive
mean C − F or fewer than three pair wins. For a candidate require ≥1%
relative saving vs C, beating H, positive saving after any pair deletion,
and beating 95% of 1,999 circular rotations of cue residuals within
direction and UTC hour (seed 241). Otherwise inconclusive. Report
leave-one-pair-out sensitivity and all pair bootstrap means' central 95%.
Recheck fixed predictions where B's last count did not rise from the
previous one. Compare raw high rates in the last B minute completely
before A's cue window versus its three predecessors. A similar earlier
contrast would weaken interpretation. Check ±20 s alignment changes.
Recount from source with independent indexing before reporting.

Run python3 -I experiments/stroke_high.py Supplementary_data.Rdata --cases
with the input path outside the checkout. Print A/B row names, cue, target,
probabilities and loss changes for all decisions including misses.

## After first score (exploratory checks only)

At b6eef2c7 C → F was .42501265 → .42279675, three pair wins, below 1%.
At −20 s the sign flipped. Keep the verdict. Two challenges before reporting:

- Bound the best possible saving if any single nonnegative boost could
  be chosen in hindsight. Bisect the loss derivative and use concavity
  of the saving to bound the maximum. Keep C, q and the sample fixed.
- Refit without each pair entirely. Separately count what changed under
  each clock perturbation, and compare the same B decisions with the
  same A cue row using the original vs refitted forecasts. This
  distinguishes sensitivity of the comparison from relabeling cases.

Check all primary decisions independently by scanning forward from A
instead of looking backward from B. No new test encounters.

## Timing diagnostic after the clock check

On 244a/245a even the same rows switched sign when the clocks moved.
The lag covariate may identify a particular pair or direction and extrapolate
poorly. As a sensitivity only, drop that column from both C and the cue model,
refit at all three alignments and keep all original scores and the decision.


## Publication record

The plan and scorer were first committed locally (c88f3302, b6eef2c7)
before scoring. While fork authentication was pending we ran the analysis
and committed both later diagnostic plans locally before their checks.
The first public commit [c603e1b](https://github.com/zelibobi4/whales2human/commit/c603e1b180b90ffb291e90d748d5d413d15a2bd6)
has the same Git tree as the initial plan. The other local revisions are
summarized here. This was not a public preregistration. The final script
retains the first score. Adding diagnostic output initially confused the
case reader. An explicit end marker fixed that parsing failure.
