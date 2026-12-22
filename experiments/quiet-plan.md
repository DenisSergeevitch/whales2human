# Are quiet, overlapping trains missing from the released annotations?

Exploratory work by @storozhukkk with OpenAI Codex.
All 33 S62R excerpts were previously read. The three apparent omissions
in [two files](quiet-results.md#three-motivating-cases) motivated this test. No whole-audio
enumeration vs the sheets has been scored. Show all files, then exclude
CETI22-027 and CETI23-223 together. No claim of unseen replication.
This is an annotation audit. Neither a named whale nor an intention
is required. A missing label is not necessarily an annotator error.

## Frozen comparison

* Search every 96 kHz WAV on the first channel without XLS. Independently
  implement two searches. Primary uses local RMS peaks, 3–24 kHz band,
  short waveform similarity and repeated within-click lags around 2–5 ms.
  Seek coherent isolated chains of 4–7 clicks, gaps 60–450 ms, total
  duration <=2 s. Keep each peak in one train at most. Veto weaker
  delayed replicas. Freeze code before comparing to annotations.
  The other search uses spectra and lags. Neither sees the label
  outcomes until its candidate table has been saved.
* Level is median click RMS in dB on the same file, never an estimate of
  emitted level. Exposure is positive overlap of first-to-last spans
  with a candidate >=6 dB louder. Use each quiet train once. Controls
  have no overlapping detected train of either level. Report all
  categories. Match in the same file within 4 dB and one click, with
  duration ratio in [1/2,2]. Prefer similar dB, length, duration and
  proximity. Maximize count without replacement before minimizing
  cost. This tests overlap beyond quietness itself. A missed competing
  train could contaminate the control. Also split at the within-file
  median level, independent of local rivals.
* After freezing candidate tables, check deduplicated first-sheet
  annotations using any mark in the file within 1 ms of an acoustic
  click. Primary omission means zero marked clicks in the whole train.
  Report partial and full coverage separately. Also check >=half the
  train marked in one row, and 2 ms and 5 ms tolerances. Whole train
  denominators are audio detections, not ground truth. Do not call
  partial rows total misses or count multiple copies as extra hits.
* Primary estimate is the mean of within-file paired differences in
  omission fraction, giving each contributing file equal weight.
  Show pooled counts, discordant directions, file signs and leave-one-file
  range. Use a one-sided sign flip of entire file contrasts with seed
  6203, enumerate if feasible. Report a file bootstrap interval. Group
  related file suffixes and identified shared dates as a sensitivity.
  Files need not be independent encounters. No model is tuned to outcomes.
* Treat a >=10 percentage point excess as worth following only with
  >=20 matched pairs across >=5 files, one-sided tail <=.05, positive
  without any file and without the two motivating files. Require
  direction agreement on the second detector and credible candidates
  on review. Otherwise distinguish an inconclusive result from a
  reliable reversal. Do not extrapolate beyond detectable chains.

## Falsification and checks

Check narrower 2 dB matching, level contrasts 3 and 10 dB, separation
in pulse lag >0.15 ms, excluding near-coincident clicks (<=10 ms),
within the first/last marked range, matching the louder member to
solos, and artificial offsets of the label clock. Check a non-overlap
nearby loud neighbour. Inspect whether potential echoes, trains of
echolocation clicks, split chains or one noisy recording drive the
count. Compare another acoustic detector, intersections, and independent
recount of the primary join. Use offline planted trains at known levels
in isolation and mixed to assess detector masking. These probes check
selection effects, not the original labelling process. Report failed
controls, examples in both directions and all uninformative files.
Stop after these checks. Keep media, annotations and event-level data
outside version control.

The original plan is preserved in [the first commit](https://github.com/storozhukkk/whales2human/commit/b14187d892214e8ea35ccbc23aa4e8fe266769f4).
This copy replaces local file references and removes the local submission
note. The comparison and stopping rule are unchanged.
