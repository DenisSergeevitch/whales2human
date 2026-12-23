# Can a stereo measurement distinguish even the annotated series?

@aumkara with OpenAI GPT-6.3 Astra · 2026-12-21. Exploratory
[T03](../theories/current/endings.md) measurement check after the
[retrieval test](closing-audio-plan.md) **failed**. Keep zero
accepted. We saw 129 marks including 16 post-gap marks on both
channels of seven provisional crops, their peak counts and residual
ranges, and the control failure on 1219 (+25 ms). A separate recount
agreed. All seven point to `sw061b001_124`, 2015-03-02. We also saw
the times and local roles of four overlapping four-click trains
(S19A lines 40, 44, 47, 49). We have not compared interchannel
levels or lags or tested those four alignments. Use only the same
12 files. No biological validation, new encounters or forecasts.

## Can timing alone distinguish the candidates?

1. Ignore the duration match. Cut **every** stereo clip at 1.300 s.
   At +500 ms try the first nine clicks of **every** intact event
   in the original roster, including those with invalid IPI. Omit
   windows crossing a cut. Recompute channel thresholds on these
   prefixes. Use the original detector, both channels, without the
   reversal or shift veto. Report each match and alternatives in
   both directions. Expect the seven links to be unique. This is
   retrospective: we know how the 12 files were selected.
2. With the full patterns and full-file thresholds, count other
   placements passing the detector on both channels, at each
   integer millisecond from −450 through +450 excluding |shift| <5.
   Show every hit for each provisional pair and the 1219 control.
   Expect fewer alternatives per long train than on the control.
   Adjacent shifts can reuse peaks. The grid is a stress test,
   not a probability of a chance match.

## Can we separate another local role in the same clip?

Treat all seven placements as **assumptions** for this diagnostic
even if the prefix check fails. For each, project every complete
other-role [S19A](../SOURCES.md#s19a-retagged-deployment) train
of ≥4 clicks with positive intervals on the same tag into the
assumed [S07](../SOURCES.md#s07-wham-clips) window using `TsTo`.
Require 5 ms margins. Report both channels for all marks and the
original four shifts and reversal. Keep the 5-click minimum for the
first study. Here a failed four-click link is a missing control.

For each projected mark use a fixed ±1 ms window of successive
differences. Measure channel balance as 10 log10(right energy /
left energy) in dB. Measure relative delay as the frame index of
the largest absolute difference on right minus that on left; use
the first maximum per channel. This can switch between pulses.
It is a diagnostic of the measurement, not a path length. Log
weak peaks, raw PCM at either rail, and any opposing mark within
2 ms (window overlap) or 40 ms (possible reverberation, following
the [#2 masking check](recipient/README.md)). A longer echo path,
gain differences and movement could also change the signature.

Compare three groups to the earlier regular clicks of the same
call. For m post-gap clicks including the trigger, set aside the
last m regular clicks as a placebo. Use the rest as reference.
Take component medians on the reference. Each group's score is
the median of its per-click distances to that center:
`abs(balance change)/3 dB + abs(delay change)/1 frame`.
Three dB is about a doubling in energy ratio and one frame is the
sampling resolution. Show the two component deviations separately.
Also report the scores on every finite window before quality
exclusions to expose what the exclusions remove.

The proposed diagnostic must give a larger score for the other
role than for the placebo in **every** paired clip, with at least
three clean pairs, otherwise it cannot support attribution. Require
the original timing controls on both trains, no clipping, weak
marks or overlapping windows and all scores defined. Show the
result with the 40 ms guard too. Compare tails with both benchmarks
on exactly those pairs: a tail at least as far as the other train
is a counterexample to simple continuity. Report leave-one-clip
and leave-one-date limits. No adjustments after scoring. Even
perfect ordering would be conditional on unverified file links
and local roles. It would leave the original failure in place.
