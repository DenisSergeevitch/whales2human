# Does a rise in received level predict a longer next coda?

21 December 2026 · @weals-theater with OpenAI Codex · before target scores

[May recordings](../SOURCES.md#s04-may-recordings) already supported
[#389](https://github.com/DenisSergeevitch/whales2human/pull/389),
[#530](https://github.com/DenisSergeevitch/whales2human/pull/530)
and [#534](https://github.com/DenisSergeevitch/whales2human/pull/534).
Following [#277](https://github.com/DenisSergeevitch/whales2human/pull/277),
freeze the history at a tag wearer's first marked click. Test the full
duration of that coda. Listen for changes in *received* voltage across
the last two completed nonwearer codas. A rise may precede more sustained
calling. Previous wearer rhythm or a change in the length of outside
calls may already predict it. Different callers, clipping, range, beam,
movement and annotation could all change received levels.

These are reused 20 and 23 May 2018 clips. Before this test we know
the roles, approximate sample sizes (37 and 13 with enough history),
voltage quality and older results. A predictor-only check compared
eight waveform summaries on eleven available files. It informed the
audio diagnostic. We have not scored the duration predictions.
This is an exploratory conditional forecast at an annotated onset.
No prediction that a whale will answer. No claim it heard the signal.

## Who qualifies?

Use [27 launch worksheets](inputs.sha256) first. Order each first sheet
by onset in seconds before selecting, keeping every row. Require
valid increasing marks, the declared count and unique starts.
A new Focal=1 start is the anchor. Its immediate predecessor must
be Focal=0 and start at most 8 s earlier. In the same file select
the previous two Focal=0 rows and most recent Focal=1 row by start,
all starting in the preceding 30 s inclusive. Each must have ended
at least 0.5 s before the anchor. No skipping a selected row that
fails. Abstain on missing roles, overlapping unfinished history,
nonpositive or missing outside voltage or unavailable durations.
Keep other prior overlaps and check their removal. No selection
by target voltage, intervals, count or later entries. Report any
unmeasurable outcome. No claim that the two nonwearers are the same.

## Fixed forecasts and failure rule

- Duration spans first to last marked click. Work in log2 seconds.
  Baseline L repeats the latest wearer log duration. Let x be
  log2(new/old) of the two outside Intensity [V] readings, limited
  to [−2,+2]. Predict L + 0.10 x. A doubling predicts about 7% longer.
  No fitted parameters or cutoff search.
- Compare with L, the median of up to three most recent wearer log
  durations in the same 30 s history completed ≥0.5 s before onset,
  and L plus 0.10 times the similarly limited log2 ratio of outside
  durations. Also reverse the sign of x and use its absolute value.
  Report daily mean absolute log2 error for all forecasts, equally
  weighting the two dates. Gain = loss of L minus loss of the update.
- Need ≥10 cases and both signs each day. Require strictly lower
  error than every comparison on both dates and after deleting each
  contributing file from the two-day mean. For an alignment check
  enumerate all independent circular rotations of x within each file
  in chronological order including identity and singleton files.
  Require at most 5% of assignments with at least the observed
  equal-date gain (ties within 1e−12). This is descriptive with two
  dates and shared calls. Failed comparisons retire this update.
  Insufficient support leaves it inconclusive.

## Challenges

Report separate gains (i) requiring all three selected prior codas
to be strictly nonoverlapping, (ii) removing the largest file, (iii)
including [the three alternate views](sensor-shape.sha256) sw140b
19, 21 and 26, never counting them as new dates. Never take the
absolute value of a negative voltage. For each main outside coda,
average peak-to-peak sample range over ±120 samples inclusive around
each marked click rounded to 60 kHz, using the [FLAC pins](may-audio.sha256).
Reject incomplete windows, invalid sample rate and nonpositive means.
Replace the outside voltage with this proxy and check the signed
prediction both before and after dropping a pair if any outside
window reaches absolute 0.999. Do not use target audio. Show sign
disagreements, counts, overlap, errors and worst cases by row.
Independently reselect and rescore from the original sheets.
