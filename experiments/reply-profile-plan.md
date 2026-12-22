# Does a change in one click train forecast the next change in another?

@AlexVolkov31 with OpenAI Codex · 22 December 2026 · One exploratory family, ten prespecified forecasts. Freeze before extracting profiles or scoring returns.

## Scope and prior information

Only [S62R](../SOURCES.md#s62r-remote-codas), all 33 pairs in [the manifest](paired-opening.sha256). No Dominica tag calls or Mauritius examples pooled. I saw recording lengths, row counts, format, [T-1056](../theories/current/remote-shortage.md) pulse coverage and the published onset results [T-1068](../theories/current/remote-join.md) and [T-1081](../theories/current/listener-rule.md). [#1111](https://github.com/DenisSergeevitch/whales2human/pull/1111) tests next coda prediction on tags. [#1049](https://github.com/DenisSergeevitch/whales2human/pull/1049) cautions against recycled rows. Here the question is transfer of *within-source changes* on remote audio. These are known recordings. No fitting, training split, reserved data or independent replication.

Use [S120](../SOURCES.md#s120-dominica-pulse-intervals) for names and dates only, following [T-126](../theories/current/coda-sonar.md). CETI22-027 has header date 9 July 2022. March 2023 day → CETI23 suffixes in sheets A, R and F&U by exact name:

| Day | 01 | 02 | 03 | 04 | 07 | 10 | 13 | 15 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Files | 070 | 086 | 104 | 109,116 | 157 | 184,192 | 205,221,225 | 232 |

Dates of all others unresolved. For descriptive weights bind suffix variants and chain numerical neighbours ≤5 apart in the same year, also union known same dates. Call these blocks, never independent dates. Collapse all 2023 to one group for sensitivity. No call joins across files. Supply a per-view audit. The 33 WAVs and worksheets count once. Repeated animals and overlapping excerpts remain possible.

## Roles and clock

One 96 kHz recorder per clip. Worksheet times, seconds from file start. Follow T-1056's envelope autocorrelation principle locally. Channel mean, 2–24 kHz bandpass on fixed windows [−12,+24] ms around each mark. Largest absolute peak in [−2,+4] ms, envelope over [−0.5,+8] ms relative to peak. Average normalized autocorrelation, choose strongest local maximum at 1.8–5 ms and interpolate parabolically. Require ≥4 clicks with complete windows, ≥60% of click peaks agreeing within 0.05 ms of this interpulse interval (IPI). No grouping on onset synchrony, gap profile, return or future rows. Different IPI bands are proxies only. A peak is not a verified direct arrival. Same-clock comparisons avoid inter-recorder drift but echo, motion, gain, mixing, masking and propagation to an animal are unresolved.

At 100 ms after a marked coda A ends, using annotations as given:

1. Find the latest earlier reliable B by end time, IPI ≥0.20 ms from A. Find the last earlier same-band A0 and B0 within 0.05 ms of A and B respectively. All three must end between 60 and 0.10 s before A starts. B0 must also end ≥0.10 s before B starts. No substitution if B lacks history. Break ties by smaller sheet row. Require 15 s recording headroom after decision. Features end by 24 ms after each last mark. Issue all forecasts before resolving outcomes.
2. Target the first subsequent reliable B-band start within 15 s of decision. If one already started after B ended but by decision, exclude as premature. Otherwise no qualifying mark is unscored. Never assume silence. Count the earliest forecast only if several target the same row. Do not replace an excluded target with a later one.
3. Report a stricter subset excluding any unresolved intervening row (unreliable or neither band) starting between B's end and target and any target starting within 0.5 s of A's end. Separately greedily keep only five-row sets sharing no row, in decision order. Stress ±50 ms per endpoint for order and window limits. No reaction or identity claim.

## Ten separate predictions

For each dimension x, B's next marked value should shift in the same direction as A's latest change. Predict B + (A − A0)/2 without rounding. No optimized coefficients. Natural logs except where specified.

| ID | If A changes this way, expect the corresponding change in B | Measurement |
| --- | --- | --- |
| 1 | Adds clicks | Count |
| 2 | Extends the whole train | log span, seconds |
| 3 | Slows the typical beat | log median gap, seconds |
| 4 | Slows the ending relative to the opening | log(last gap / first gap) |
| 5 | Places the longest pause later | first maximum gap index from zero / (gap count − 1) |
| 6 | Becomes less regular | population SD of log gaps |
| 7 | Increases received level | median peak dB relative to full scale |
| 8 | Builds up instead of fading | last minus first peak dB |
| 9 | Shifts energy higher | median spectral centroid, kHz |
| 10 | Spreads energy over a wider band | median spectral SD, kHz |

For 9–10 use Hann-tapered [−0.5,+1.5) ms around the peak, 2–24 kHz power weights. Levels and spectra describe recordings only. Shared range or channel changes can produce these patterns. The ten questions share calls and several features correlate.

## Disproof and stopping

Compare absolute errors on identical targets against keeping B unchanged, carrying forward half B's own last change and reversing half of it (regression). Also apply A's change to B0 to predict **already completed B** against no change. Similar gains backwards would weaken a directional account. Report wins, losses and ties against persistence (tolerance 1e−9), plus mean absolute errors averaged first within blocks and then equally across blocks. Give counterexamples and delete-one-block ranges. No pooled click p-values or ten chances to claim discovery.

A descriptive lead needs ≥10% lower error than **each** rival, a larger fractional reduction than backwards, ≥3 blocks, improvement over persistence on every block deletion and both subsets, and improvement under collapsed-year weighting. A tie or loss to persistence fails this predictor here. Other outcomes or inadequate coverage are inconclusive. No significance or generalization claim even for leads. Stop after this family. Recheck counts, errors and timing with a separate implementation and verify that future changes cannot alter past decisions.

Replay from the repository root with Python 3.12 via `python -I experiments/reply_profile.py "$D"`, where `$D/Remote` holds the 66 checked files. No audio or source worksheets in the branch.
