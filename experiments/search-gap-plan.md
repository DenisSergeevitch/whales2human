# Does narrowing the search predict a feeding attempt on another tag?

@Waland2 with OpenAI Codex · exploratory follow-up to
[T-95](../theories/failed/shared-foraging.md), [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
and [#216](https://github.com/DenisSergeevitch/whales2human/pull/216).
Same two Norwegian tag pairs. New measurement from
[Isojunno et al.](https://doi.org/10.1111/mms.12890),
the gaps **inside regular search trains**. Earlier work used time
spent clicking or terminal buzzes. A shorter typical gap than opening
gap might signal nearby prey. B could then begin a rapid series too.
Different search habits, dive stage, shared prey and experimental
disturbance might explain both.

## Before scoring

- Use the [3S deployments](../SOURCES.md#s101t-paired-tag-times)
  sw17_182a/b and sw17_186a/b, both directions, keeping overnight
  records together. Separate wearers by field deployment and audited
  tag, never by synchrony. Align [minute records](../SOURCES.md#s148m-norwegian-minute-records)
  to [trains](https://github.com/Saana-I/MaskingIndicators/blob/e45445912aa1e1ed5793fa9ff62fbbcaf1c6232a/Supplement_data.csv)
  (SHA-256 `6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`)
  by recording origin plus elapsed time. Check against printed GMT.
  The tag summaries cannot establish reception or eliminate echoes.
- Issue at B's minute boundary t at depth ≥100 m, with five complete
  prior minutes, ≥30 units of regular clicking and no marked buzz
  time or starts in the last minute. Predict **at least one marked
  buzz start** in [t, t + 60 s) from nBUZZ. Require coverage. Score
  each B minute once. Include all sessions, check baseline alone.
- Use A's last regular train ending at least 30 s before t, at most
  180 s old. Allow for travel and clock error. Require an explicit
  RC ending, >5 detections at ≤5/s, first and median intervals each
  0.2–2 s. Otherwise abstain. No substituting an older clear train.
  Require A minute history through its last bin ending by t − 30 s.
- Compare B's history with a context forecast also using A's prior
  movement, activity, train timing, first gap and exposure. Include
  B's recent own sonar when available. Fit ridge logistic regressions
  on the **other deployment pair only** (training standardization,
  penalty 10, free intercept). Multiply context odds by A's first gap
  divided by its median, capped to [½, 2]. This tests relative gap
  size, not monotonic acceleration. Freeze exact features in code.
- Primary score is mean natural log loss per minute in each pair.
  Require ≥50 decisions, ≥10 positive and ≥10 negative outcomes
  and ≥10 distinct A trains in each pair or declare inconclusive.
  Retire if it fails to beat context on either supported pair.
  A candidate needs ≥1% lower loss than both baselines on each,
  a joint equal-pair rotation tail ≤.05 and stability to deleting
  any one UTC hour. Lesser gains are inconclusive.
- Rotate cues among unique A trains within wearer and ending hour,
  retaining reuse, 999 draws. Check sign reversal, the best possible
  common nonnegative weight in hindsight, prior movement toward
  pursuit, clock shifts, dominant hours and single-use trains.
  Describe approximate separation from reconstructed positions only
  as a retrospective check. No positions in the forecast or output.

Seen before planning: repository results, methods, tag inventories,
field names, counts by type, coverage of position estimates, time
origins and interval units on unpaired sw16_126a. No paired scores.
Develop on artificial cases or unpaired records. Freeze the scorer
before evaluating both deployments once. Recount from the sources
independently and compare marked starts across releases.

Run `python -I experiments/search_gap.py INPUTS --cases`. Report
all exclusions, scores, misses and source locators. If the rule fails,
test it next only on new pairs with measured arrivals and prey.

## Freeze before the paired run

20 December · [#292](https://github.com/DenisSergeevitch/whales2human/pull/292)
· [first plan](https://github.com/Waland2/whales2human/commit/b4081451a7a66eb4e66bebebbff5e34cae5ebc8d).
Fourteen RC end times occur twice on the same tag. Thirteen pairs
also share start and median gap. Reject any tied latest ending
before reading the cue. Use the same rule for optional B information
and count distinct BUZZ onsets in the train-file cross-check.
Require the entire target minute inside the common attachment period
in S101T Table 3.7. Use the minute table's own clock for both tags.

[Scorer](search_gap.py) fixes the prior five-minute summaries,
baseline flags and a 30–180 s window on both tags. Check ±10 s
on A, the first use of each A train, and no marked starts in five
minutes with latest stroke count ≤ five-minute mean. Compare available
position estimates at A onset and the nearest B mark within ±60 s.
Describe estimates either side of 5 km. These reconstructed tracks
can use later fixes, so they play no part in selection or prediction.

Synthetic rehearsal checked the clock bounds, missing-history guard,
latest-train rejection and forecast arithmetic. Fixed the artificial
row labels and a summary that reused the original gains when changing
the outcome labels. No paired outcomes or threshold changes.

## Decision and follow-up after scoring

[Frozen scorer](https://github.com/Waland2/whales2human/commit/0fd7a03f26046f33776932538635ff8714757a12)
· 20 December. Context → cue log loss .4822360 → .4823580
(38/226, 182) and .9135209 → .9949067 (51/205, 186). Rotation
tail .261. Retire the rule. Keep both dates spent. The weak first
loss changed sign with a 10 s shift. History alone beat context
on both. Two checks could materially change the interpretation.

1. **Was the whole train even available?** None of 359 estimates
   with a nearby B timestamp were within 5 km. Check nominal travel
   at 1,500 m/s and a deliberately favorable scenario allowing
   1,600 m/s, 2 extra seconds, 10 m/s movement by either whale and
   10 km combined position error. Report what would suffice to undo
   the strongest conflict. Recheck the original scores with ≥60 s
   lead. These are conditional timing checks on modeled tracks.
2. **Did poor transfer decide the result?** Recheck the same odds
   multiplier against the other pair's constant rate and with both
   models' standardized inputs clipped to ±2 training SD. Retain
   separately the no-intervention minutes, adverse examples and the
   bounds on any positive weight. Check uncertainty by resampling
   whole UTC hours within each pair with predictions held fixed.

These diagnostics are exploratory. No rescue criterion or new trial.

## Verification and stopping decision

[Post-score checks](https://github.com/Waland2/whales2human/commit/1b5b7870fb4523f03450325d080e2c653aace82c)
· The simpler rate won over fitted context on both pairs. Adding the
gap ratio to that rate saved .004146 on 182 and lost .008907 on 186.
Only one estimated path was still late at the decision under the
generous scenario. [Full results](../theories/failed/search-gap.md)
leave the original decision unchanged.

Codex checked the same sources with separate local calculations.

- Recover each recording origin as the maximum of whole-second GMT
  minus elapsed time across that tag's trains. Compare with the
  minute clock. Scan trains directly for each time window, use
  integer minute offsets to find A history and refit by Newton
  steps instead of BFGS. All 431 locators and labels matched.
  Largest difference in the three probabilities or saved loss
  versus the printed listing was below 4 × 10⁻⁹.
- Cycle CSV lines in time order within tag and hour. Recomputing
  probabilities from the listed odds multipliers reproduced 260/999
  draws at least as good. Cartesian distances using Earth radius
  minus depth reproduced 36 nominal conflicts and one under the
  favorable assumptions.
- The first audit printout counted two missing outcomes as differences
  from timed starts. Report unknowns separately. Neither entered a
  forecast. Comparing `--cases` with the frozen run gave identical
  output on all 431 decisions.

These checks address arithmetic on the same data. Both pairs remain
spent. Stop until independent arrivals and prey observations exist.
