# Does the order of the two starts matter?

T-737 · @weals-theater with OpenAI Codex · 21 December 2026

[Original question and plan by @Takexito](https://github.com/Takexito/whales2human/blob/b7d2e927819c80f0bbc23f911a116b9ac8dce15e/experiments/wearer-join-plan.md)
· [#737](https://github.com/DenisSergeevitch/whales2human/pull/737)
· [Earlier reverse-role analysis](https://github.com/DenisSergeevitch/whales2human/pull/548).

**Exploratory.** We know the 959 starts, 262 recent onsets, the 2.54
hazard ratio and +0.0654 nats/start gain, the 0.2 s sensitivity and
the opposite-role study. We have used these dates extensively, including
[#552](https://github.com/DenisSergeevitch/whales2human/pull/552) and
[#606](https://github.com/DenisSergeevitch/whales2human/pull/606).
We have not compared earlier and later nonwearer onsets against the
**same wearer events and risk sets**. A symmetric excess could reflect
a common rhythm, mutual timing or more complete annotation near a wearer
start. A later onset might itself respond to the wearer.

## Prediction and target

The recipient candidate is the recorder wearer (Focal 1), the other
source is any Focal 0 series on that tag. No independent localization.
The outcome at t is the instantaneous start of the next marked wearer
series, conditional on no intervening wearer start. Compare intervals
at the same elapsed time since the last wearer end. The earlier cue
is a marked other start in (t−1, t−0.2], available 200 ms before t.
Its mirror is an other start in [t+0.2, t+1), unavailable at t.
Use the mirror solely as a retrospective control. Keep both flags
when both occur. The gap excludes nearly simultaneous openings. It
is not a physiological reaction threshold. Full-series labels, screening
and risk sets are retrospective. This cannot validate online detection.

Prediction: the earlier onset adds more held-out log score than the
later onset, beyond the wearer's own history and shared activity.
This direction is a stronger claim than a positive association in #737.

## Fixed comparison

- Use the original [S19A](../SOURCES.md#s19a-retagged-deployment)
  table at aab40e2b and [S01](../SOURCES.md#s01-dominica-dialogues)
  DominicaCodas.csv at 7228c8ee (dates only), pinned by SHA-256 as
  [in #737](https://github.com/Takexito/whales2human/blob/b7d2e927819c80f0bbc23f911a116b9ac8dce15e/experiments/wearer-join.sha256).
  Rebuild that plan's time arithmetic, modal dates, complete origins,
  duplicate flags on both tags, 30 s clusters, 60 s cap, unknown-end
  blocks and censoring. Stop on mismatch of 457 flagged rows, 1002
  intervals, 959 events, 262 exposures, equal-time expectation 135.90
  or original held-out gain to stated precision.
- For the directional comparison require elapsed time ≥1 s so both
  windows start after the preceding wearer call. At each event use all
  intervals on its tag lasting at least as long, including itself.
  A risk member is evaluated at its own origin plus that elapsed time.
  Retain singleton sets with zero information. Abstain if fewer than
  six dates have at least ten events or fewer than 100 events have
  at least two risk members.
- Freeze shared history at h = t−1, before **either** cue. Include
  an other end in (h−2,h], log(1+counts) for earlier other ends
  (h−60,h−2], other starts and unflagged wearer ends (h−60,h].
  Add log(1+age in s) since the last other start by h, capped at
  60 (also if absent), log(1+duration) of the origin and
  log(1+time from preceding wearer start to origin start) capped
  at 60 (also if absent). Count only complete ends. No other
  information from the two cue windows enters common history.
- Compare this base, base plus past, base plus mirror, and both
  flags together. Fit stratified Cox partial likelihood with Breslow
  ties and ridge penalty sum of squared slopes divided by two, as
  in #737. Leave an entire date out, including all its tags, for
  scoring. No tuning. Report each event's log conditional probability
  relative to base, its source row, cue states and risk size.
- Primary score = mean (past minus mirror) held-out log probability
  over all eligible starts, in nats per start. Require ≥0.01,
  positive past vs base, a positive fitted past slope on all dates
  pooled, and positive differences on a strict majority of dates
  with ≥10 starts. Also require positive difference after removing
  the busiest event date and refitting all remaining folds. Report
  the delete-date range of pooled scores with the original folds
  fixed and an exact one-sided sign-flip reference over date sums
  for the main difference (zeros included). Require tail ≤.05.
  This is a descriptive symmetry check conditional on the fitted
  scores. Training sets overlap and dates can share whales.
  A failed gate retires this prediction on this table.
- Fixed diagnostics only. Repeat separately (i) with both flags
  ignoring any other row sharing any click within 1 ms inclusive
  of a wearer click on that tag, (ii) restricting risk members to
  the same REC of origin as the event origin and requiring both
  endpoints t±1 inside the bracket from first annotated start to
  last known click of that REC for every member, event included,
  (iii) with only the original four #737 base features at t, no
  extra history and all elapsed times, on the same mirrored 0.2–1 s
  windows. For (ii) skip events outside the bracket. This guards
  excerpt edges without asserting continuous coverage. Keep base
  histories unchanged for (i) and (ii). Compare the joint model
  against either flag alone. No diagnostic can rescue the prediction.
  Report sign reversals and individual contrary examples.

Replay with Python 3.11+ and NumPy from the repository root
using `python3 -I experiments/onset_direction.py "$D" --details`.
Check independently from the CSVs. Keep outcomes and revisions visible.
