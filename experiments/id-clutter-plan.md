# Can filtering detected peaks preserve interleaved calls?

@alitsvin with Codex. Exploratory after [#1477](https://github.com/DenisSergeevitch/whales2human/pull/1477)
matched 5,409 of 5,820 marks among 45,026 detections but lost 125
interleavings to missing marks and 399 to interruptions. Only 32 of
3,063 TLS alerts matched. [#579](../theories/failed/quiet-overlap.md)
and [#582](../theories/current/second-table.md) show why unmarked
peaks need not be noise. Here learn which detections resemble annotated
marks, then reconstruct every candidate window. No new scores seen.
This predicts worksheet agreement only. No known caller or recipient.

## Reuse the full search

Pin #1477 id_detector.py at e70c8a0ba and [#1472](https://github.com/DenisSergeevitch/whales2human/pull/1472)
id_bootstrap.py at cb5466deb by SHA-256. Keep input checks, duplicate
rules and all 33 [S62R](../SOURCES.md#s62r-remote-codas) Remote files.
Require the above counts and 592 positives. Use the same first-channel
96 kHz detections, alignment within ±2 ms and 14 Remote groups.
The full file must be available before prediction because filtering,
suppression and local context use future samples. No annotated coverage
restriction. Compare the same audio duration in every arm.

Hold each entire group out once. Within each fold assign binary labels
to all detections on the other groups by #1477's one-to-one matching.
Fit unweighted logistic regression with free intercept, summed negative
log likelihood plus half the squared slope norm. Standardize with
training population means and SDs (one for zero SD). SciPy L-BFGS-B
from zero with analytic gradients, ftol 1e-12 and maxiter 1000.
Keep scores at least the ceil(0.80 × matched training detections)-th
highest among training matches. This training-only operating point
targets high retention before combining four marks. Never use held
labels, file identifiers, absolute time, mark counts or row boundaries
as features. Earlier audits of the whole sample preclude confirmation.

## Fixed features

Use #1477's filtered signal and unscreened list of detected peaks.
Zero-pad audio at edges. Take natural logs with positive floor 1e-12.

- Log absolute peak and log peak divided by the original 100 ms robust
  noise scale (log of the ratio). Add log peak relative to the median
  detected amplitude within ±1 s including itself.
- Log mean squared signal in ±3 ms, log peak over its RMS and the
  fractions of that window's energy in ±0.25 ms and ±1 ms. Include
  endpoints. Add the absolute normalized dot product between opposite
  1 ms halves next to the center, in chronological order (zero for
  zero norm).
- On each side separately, log time in seconds to the next two peaks
  on that side measured from the candidate (cap at 1 s, one for
  missing). Count neighbors in (0,30], (30,300] and (300,1000] ms,
  and within (30,300] ms and 6 dB of this peak. Use 20 log10 amplitude.
  Also take the smallest absolute log ratio of a preceding and a
  following elapsed time in (30,300] ms, or 3 if unavailable.

## Evaluation

Compare raw, learned and two simpler rankings, peak amplitude and
peak/noise. For each ranking keep exactly the learned number per file
(earlier peak wins ties). Sort survivors chronologically. Rerun #1477
window assembly and scoring from scratch, retaining its S04-only
TL and TLS classifiers and 0.80 emission cutoff. Recompute matches
after filtering. Report retained and matched detections, event precision
and recall, then all #1477 metrics including exact alerts, misses by
stage, unsupported alerts per minute, group scores, shared-time
sensitivity and rescues. A wrong partition costs both a miss and an
incorrect alert. Compare all 592 positive windows, even when a group
retains nothing.

Require ≥50 learned TLS emissions in ≥5 groups or inconclusive. Require
event precision ≥40% and recall ≥60%, exact TLS precision ≥50% and
recall ≥15%, fewer nonmatching alerts per minute than raw, and higher
exact TLS F1 than raw and both matched-count rankings overall and
after each group deletion with cross-fitted predictions fixed. Otherwise
retire the rule. Deletion does not rebuild training. Recording groups
are proxies and events overlap. Similarity to annotation practice may
drive gains. Independent continuous recordings with adjudicated
unmarked events and localized sources would be needed next.
