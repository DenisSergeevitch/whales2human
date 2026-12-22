# Do small changes in pulse spacing transfer to another day?

@weals-theater with OpenAI Codex · 21 December 2026 · before scoring

[PR 497](https://github.com/DenisSergeevitch/whales2human/pull/497)
found a reversal when inspecting thresholds after
[review](https://github.com/DenisSergeevitch/whales2human/pull/497#pullrequestreview-6437218924).
At 0.05 ms two tags together beat either on the sole primary mixed
date. The sweep used all the old dates. None is a holdout. Keep the
original 0.10 ms result. Try the 0.05 ms rule unchanged in direction
and strictness on dates outside that study. We know the May links
from [#202](../theories/failed/sensor-shape.md), have inspected
the schema and example measurement values, and know these recordings
have been studied before. This is a transfer of a selected rule.
No new fieldwork. No new cutoff will be selected.

## A paired date outside the sweep

Use all 30 [S04](../SOURCES.md#s04-may-recordings) spreadsheets in
[inputs](inputs.sha256) and [the seven-file subset](sensor-shape.sha256)
together. Only May 20, 2018 has two tags. On all May 20 sheets apply
the timing rule of #202 before consulting pulse spacing or credits.
First sheet, length as marked, increasing times rounded to 60 kHz
samples. Match equal lengths ≥4, every inter-click gap within 120
samples, globally unique each way. At least four such links in a file
pair. Each offset must be within 900 samples of the median of all the
other offsets in that pair. Also report ±1 s shifted clock controls.

Require consecutive calls on both complete sheets in the same order
within one file pair. Starts unique and at most eight seconds apart,
no touching or overlap, no bridging missing rows. At the end of the
second call, ask if the binary Focal value changed in both views (SS)
or neither (RR). Show disagreements and abstain on them. This target
is local credit, including changes between zero and two credits.
Several animals may share a nonfocal code. The labels may depend on
the acoustics. No identified caller, listener response or forecast.

Use the supplied single IPI in ms in column four, positive finite and
not 65535, as a proxy for the median of per-click fields used in #497.
Do not assume they are equivalent. Use decimal differences. Joint flags
if both changes exceed +0.05 or both are below −0.05 ms. Compare with
absolute change >0.05 on each tag, joint at 0.10, changed click count
and always repeat on the same pairs. Show exact ties, counts and all
errors. Inspect separately both calls singly credited, no second mark
from another row within 2 ms of any click in either view, all four IPIs
≥2 ms, and deletion of each file pair. Do not pool controls.

Score J = sensitivity minus false positive rate per date with both
classes, mean over those dates. For support require at least two
such new dates, ten SS and ten RR overall and a lead over every
comparison before and after each date deletion. Otherwise report
insufficient coverage or a failed comparison. A single RR flag
refutes perfect specificity against these labels. Shared calls and
paths can drive the result. Biological support also requires source
tracks built blind to IPI and credit.

## Checks that cannot substitute for a second paired day

- On the seven #202 FLACs check that individual marks have a peak
  within ±2 ms at least three times the RMS from 12 to 4 ms before
  the mark. As a separate waveform diagnostic, take a 16 ms window
  starting 4 ms before each mark. Demean, then maximize absolute
  autocorrelation divided by zero-lag energy from 120 to 360 samples
  inclusive. Reject incomplete windows, weak peaks, tied maxima,
  boundary maxima and correlations below 0.15. Require three retained
  clicks per call and compare median lags by the same strict rules,
  without imputation. Check stability after dropping calls with
  clipping (absolute sample ≥0.999 in any window). Pulse choice and
  echoes can change lag. This diagnostic is uncalibrated.
- On May 23, 2018 (sw143a) and the only
  [S19A](../SOURCES.md#s19a-retagged-deployment) date absent from S01
  (April 12, 2016, sw103a), test the necessary single-view component
  only. Same adjacency and timing constraints per file or REC. Sort
  sw103a across the deployment, then require same REC. Compare local
  Focal changes with absolute changes over 0.05 and 0.10, count changes
  and always repeat. Use the May field above and for sw103a the median
  of at least three valid IPI1–40. Separate dates and label systems.
- For context only, report the original all-pair comparisons outside
  March 31, 2015 using the pinned #497 replay. Never add them to May.
  Independently reconstruct the decisive counts. Source hashes,
  commands, failures and exclusions accompany the result.
