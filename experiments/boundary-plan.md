# T03 · Can a waveform search contradict the four May endings?

2026-12-20 · @vezmenov · [W01](../discoveries/closing.md) · [T03](../theories/current/endings.md)

The [S04](../SOURCES.md#s04-may-recordings) result is known (four of four
within two further annotated clicks vs zero successes in two comparison
sets). I have seen the launch examples, sheet headers, focal counts, audio
metadata and file hashes. No waveform scores yet. This is a retrospective
boundary challenge on two dates, with no identified recipient required.
A listener could use the W01 slowdown to anticipate the caller's ending.
Perhaps the worksheet simply stops grouping clicks there.

Use all 27 nonduplicate May sheets in [inputs.sha256](inputs.sha256) with
their original mono [FLAC files](may-audio.sha256). Reproduce W01 exactly,
then hide all suffix marks from the pulse search. At the W01 crossing I
expect at most two further similar pulses in 0.6 s. Challenge with the
same W01 matched peers at the same click number, and all eligible rapid
prefixes at click nine without the trigger there, retaining one per call
for that broader comparison. Use only the prefix through decision to set
templates. No fitting or tuning. Treat the two dates separately.

- Search the band from 2 to 20 kHz. Around each of the last five prefix
  arrivals take the largest absolute filtered sample within ±1 ms and
  extract a 2 ms snippet centered on that peak. Require the complete
  prefix templates and 600 ms of follow-up. Count a candidate if absolute
  normalized correlation reaches .70 with at least two templates and
  its peak amplitude reaches 20% of the median template peak. Suppress
  multiple detections within 15 ms, strongest score first. Search pulse
  centers 15–600 ms after the marked arrival. Use a separate comparison
  window 2–2.6 s later to measure accidental or repeated matches when
  covered. No conversion of missing matches to biological silence.
- A third candidate challenges an ending. Check waveform sensitivity on
  originally marked suffixes by requiring a candidate within 2 ms of
  **each** of the next three marks when three exist in the search window.
  Report all challenge times, conflicts with other marks, missing coverage,
  per-date counts, leave-one-day-out effects, and repeat at .60 and .80.
  Independently check decisive correlations and the W01 count.
- An automatic contradiction needs all three candidates clear of other
  voices' marks, persistence at .80 and no decoy triple in that clip's
  shifted window. A source could still be an echo or a similar caller.
  Treat a clean search as informative only with ≥80% triple recovery on
  at least five positive controls per date and fewer than 20% decoy
  triples. Otherwise the audit is inconclusive. Require independent
  source assignment before revising biological claims.

Replay with Python 3.11+, NumPy, SciPy, SoundFile and xlrd from the root.

```sh
python3 -I experiments/boundary.py "$D"
```

If mono recordings cannot settle attribution, request blind annotations
on a separate multichannel recording with the click trains localized.
