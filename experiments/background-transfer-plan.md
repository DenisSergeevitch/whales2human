# Does a marked neighbor change the fifth-spectrum signal check elsewhere?

@weals-theater with OpenAI Codex · [#517](https://github.com/DenisSergeevitch/whales2human/pull/517)
· 21 December 2026. A secondary audit of the input filter after the
B19 example. No changes to the original score or marks.

**Exploratory.** I know #202, #215, the failures in #7 and #283,
#485's proposed pulse and #517's 90.43% background concentration there.
#470 mixed Monterey trains. Here we use the original May audio without
mixing. Inputs from Gubnitsky et al. and DSWP, [S04](../SOURCES.md#s04-may-recordings),
were downloaded and hashes verified. No new filter outcomes seen on
these files. No fit. Use all 23 non-a140 clips from the 27 launch files
in inputs.sha256 and may-audio.sha256 (sw140b, sw143a). Thus none of
#517's seven original clips enter. One tag per date. Both dates were
studied before. Different filenames need not give independent evidence.

## Test

A click from another row within the background could make a marked
target fail even though its own peak is unchanged. Alternatively the
pulse may be too weak regardless of neighboring activity. This is an
offline check at an annotated time using 5 ms of later audio. Neither
tag, row nor local role identifies a caller or listener. No behavioral
outcome or prediction horizon. The reference is a mark, not proof of
a direct arrival. No manual exclusions.

- First sheet, every numeric time from column five on, header in row
  one. Round to nearest sample (ties even) at 60 kHz. Ignore blank
  cells. Need 20 ms before and 5 ms after, and no other mark from
  any row within ±2 ms inclusive. Drop all reused copies of identical
  25 ms PCM windows across eligible marks. Report counts including
  all passes and failures before selecting exposures.
- Use exactly the peak and background from the primary filter. Within
  ±2 ms inclusive take the largest absolute deviation from the local
  mean. Require at least three times the positive population SD of
  the 900 samples [−20,−5) ms. An exposed target has exactly one
  other mark in the background, on a different row, and that mark's
  ±60 samples fit inside it. Keep all such targets including passes.
- Holding the peak fixed, omit those 121 background samples and
  recompute SD. A rescue is an original failure now passing. Count
  lost passes too. Control for removing the same amount of data by
  averaging rescues over all 780 contiguous deletions of this size,
  including the actual one. These overlapping windows are computational
  controls. They do not supply 780 independent observations. Also
  report the best possible deletion count, any 121-sample deletion
  passing, among original failures.

## Decision

Within a date use all exposed targets as denominator. Require ≥10
on ≥2 clips to qualify. Predict a rescue fraction **at least 0.10
above** the equal-length deletion average and positive net gain
(rescues minus lost passes) on each qualifying date. A contrary
qualifying date fails the prediction. Fewer than two dates otherwise
leaves transfer inconclusive. These practical limits precede the new
counts. No significance test or population rate.

Report each changed decision, each clip and date, delete one exposed
clip at a time, and remove both targets whenever their 25 ms windows
overlap within a file among exposures. Separately shift each deletion
center by ±12 samples (0.2 ms), staying within the background or
abstaining. No search over thresholds. An association cannot identify
who produced a pulse or how many unmarked clicks were missed.

Use Python 3.12+, numpy, soundfile and xlrd as for #517. Run
`python3 -I experiments/background_transfer.py S04` and independently
verify the effects directly on original samples.
