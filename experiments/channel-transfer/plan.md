# Does knowing which hydrophone was calibrated help?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory detector audit

Closest is [T-3600](../audible-listeners/README.md) on the same five minutes of 13 April 2018 as [T-3872](../interval-loss/README.md). If receiver sensitivity explains the failure, assigning earlier planted recovery rates to the **right** channels should beat both pooling and swapping them on fixed natural queries, even without selecting on a witness. [#4230](https://github.com/DenisSergeevitch/whales2human/pull/4230) found witness selection informative on SMONACO (25 March 2002, no overlap). Here both directions can count the very same triple in their numerators with different denominators. That could mimic different sensitivities.

## What this can settle

Measure incremental predictive value of receiver labels, distinct from lowering every level forecast. No translation check. These are digital detector efficiencies, not physical gains or hearing thresholds. No tagged recipient, known caller, verified coda, direct path, movement history or behavioral horizon. An echo can win. This is retrospective masked-channel reconstruction after seeing the whole reference and, where used, witness minute. Zero-phase filtering and local normalization use later samples. Do not interpret it as a live forecast. The outcome is a unique assignment in the same triple (up to 700 ms plus 17 ms), not absence or presence of a whale.

Use only [S06 v2](../../SOURCES.md#s06-depth-and-posture), Jacobs et al. (2024), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). All views belong to **one spent deployment**, outside the launch set. No test date or reservation. I read both studies' results including the minute breakdown and the control counts before writing this plan. No new scores or raw events inspected. No S06 tag fields or derived angles affected by [known faults](../../tools/known-faults.csv). Use the synchronized sample indices with no offset or drift correction, without inferring distance from nominal geometry ([T-1218](../../theories/current/vertical-line.md), [T-750](../../theories/current/array-identity.md)).

| Deployment 1 files, seconds [0,60) each | Views and role |
| --- | --- |
| 001, 005 | 4 and 5, earlier insertion summaries only, control calibration |
| 009, 013, 017 | 3 reference, 4 and 5 alternate as witness and hidden receiver, original WAVs. The same minutes also supplied T-3872 backgrounds. Do not fit on their insertions. |

## Fixed predictions

Pin inputs at 57e412f52103f329f04ae97856d0674c2de0ba4f. From [T-3872 counts](../interval-loss/result.txt) use q=80, intended only (I), all noise (A), 58 events per file per channel, no hints. Let s be unique **correct** / n pooled over the two earlier minutes for that channel. These are the [original planted events](../interval-loss/plan.md) with one known path, power 80 times the minute reference, 24 samples tolerance per true centre. Use only reported counts. No pseudocounts. Score the following deliberately simple transfer model. Given T-3600 probability p of clearing all three level cuts, allow an additional constant probability s of preserving the two intervals, zero if the cuts fail. This factorization can double-count detection loss. It is a testable adjustment, not a physical law.

Compare p, s·p, mean(s4,s5)·p, s_other·p (label control), and the smoothed earlier natural frequency (1+successes)/(2+queries) on 001 and 005 together by hidden channel from [T-3600, first 17 ms sequence blocks](../audible-listeners/result.txt), rounding each rate times n to the nearest integer. Use the same frequency reference on both panels. Repeat the three scaled scores with (correct + wrong_unique)/n because the natural score cannot distinguish a wrong unique path. Also repeat both definitions with the equal-power rival (IR) as a stress test. Keep all versions even when a pair ties. The control tables already show that the two I rates coincide if wrong paths count.

## Natural replay and selection

Use [vertical.sha256](../vertical.sha256) rows 9, 13 and 17, full SHA-256 before parsing. Reuse [T-3600](../audible-listeners/audit.py) at 17 ms only. Require 60 seconds of 288 kHz signed 16-bit, five channels numbered from 1. Divide by 32768, SciPy resample_poly(1,3) defaults. All filters are fourth-order Butterworth bandpasses with sosfiltfilt at 96 kHz. In 15–35 kHz use uniform_filter1d of squared signal over 24 samples, divide by linearly interpolated positive half-second block medians at block centres with constant tails. find_peaks height ≥20, distance ≥960 samples, then reject within <4800 samples of edges or <288 of integer seconds.

Enumerate every channel 3 triple starting ≥59520 samples, both gaps 4800–33600 inclusive, intervening peaks allowed. For each receiver count assignments of one peak per mark within ±1632 samples and delay span ≤57 samples. Cross-tabulate unique (exactly one) versus other on 4 and 5 **before thinning**. With 4 hidden require uniqueness on 5 and vice versa. For each list sort by last, first, middle. Greedily take the first then each first mark >4800 samples beyond the previous retained last. Count hidden uniqueness as success, zero or multiple as failures. Count common retained successes by exact reference indices.

Use 172 + 10 log10(mean square) for dB. For each mark average reference and assigned witness dB over [−48,+384) samples filtered at 500–20000 Hz. Drop queries with zero power or a raw 16-bit endpoint in those cuts after thinning. Target noise N uses 2800–5700 Hz in [−57600,−9600) samples from first reference mark excluding samples <288 from whole seconds. Stop on zero. For mark levels L take p = product of three standard normal CDFs at (L−N−4)/6. No hidden peaks may affect this prediction.

To isolate witness selection at equal coverage, greedily thin the **entire** reference list by the same rule, reject bad reference cuts, then take ranks floor((i+0.5)·M/n), i=0,…,n−1 from these M chronological rows, n the witnessed count in that minute and direction. If M<n or n=0 report insufficient. Use reference levels alone on this panel and also rescore witnessed rows with reference alone to isolate level averaging. The paired rate difference measures selection, including any loudness difference. For a timing control shift all hidden peaks +48000 samples modulo 5760000 on each panel without changing queries or predictions.

## Decision and check

Report counts, misses (none or multiple), shifted hits, mean predictions and mean squared probability error (Brier) by minute and channel. Average minutes equally within channel and show the range omitting each minute without refitting. Expect ≥0.001 Brier reduction (one squared-error unit per thousand queries) against pooling and swapping in each direction on witnessed and reference-only panels, positive after each omission, and more hits than shifted on both. Otherwise reject that useful label gain here. Separately report whether it beats the earlier frequency and unadjusted model. No independent sampling interval from one date. Check counts independently by enumerating matches from sorted peak slices, reproducing the published natural scores to printed precision and recalculating scaled errors via moments. No outcome-based changes.

Run from repository root with Python 3.12, NumPy 2.3.5 and SciPy 1.16.3, using the [three source links](../audible-listeners/README.md#repeat).

```sh
python3 -I -B experiments/channel-transfer/score.py WAV_DIR
```
