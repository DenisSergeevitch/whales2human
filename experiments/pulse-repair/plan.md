# Do repaired rows change the half-interval estimate?

Performed by: @weals-theater (with OpenAI Codex)

Exploratory replay, 29 December 2026. [T-748](../../theories/current/audio-ipi.md)
underlies the 5.6% cited in [Same clicks, different pulse measurements](../../discoveries/pulse-views.md).
[PR 4592](https://github.com/DenisSergeevitch/whales2human/pull/4592)
could not repeat this audio check. Same spent sw061b encounter, 2 March
2015. The published counts, reading sheets, proposed repairs and prior
crop coverage are known. A repeated click may change a median or count
twice towards confidence. A split can invalidate the crop join. Echoes,
overlap and a shared octave error can fool both readers and microphones.
This tests a measurement, with no forecast, speaker identification,
recipient, hearing or absence test.

## What must reproduce

Use the original [S19A](../../SOURCES.md#s19a-retagged-deployment)
(Assayag et al.) and [S07](../../SOURCES.md#s07-wham-clips) (Paradise et al.,
DSWP, CC BY 4.0). Verify WAVs 1204–1422 against
[the manifest](../stereo-caller-label.sha256). Freeze [T-748's estimator,
sampling and readings](https://github.com/DenisSergeevitch/whales2human/tree/6cf836a0a6c264a38bd74a035e24f185d0324cce/experiments)
and [its full rules](../audio-ipi-plan.md).

1. On the original only, sort lines 2–219 by REC in first appearance order,
   numeric Whale and line. Pair to 120 kHz stereo WAVs in number order,
   skipping 1390. Require every duration plus 1 s within two samples.
   On each channel separately use `audio_ipi.measure` unchanged (channel
   one primary). At 0.5 s plus cumulative gaps through nClicks use its
   2–40 kHz Hilbert peaks within ±2 ms, ±30 ms context, clip flag retained,
   ≥10 dB, 1.2–8 ms autocorrelation, one-third then half guard, ±8%
   refinement and median including low-confidence estimates. Compare
   with the median of table IPIs strictly between 0 and 100 ms. Report
   abstentions separately. Lock all other numerical details to
   [the estimator](../audio_ipi.py#L22-L223).
2. Recover the first sample on original channel one from duration matches
   unique across S19A within two samples, first clip per row. Require ≥80%
   of predicted clicks to have a 2–24 kHz envelope maximum (±2 ms search,
   ±50 ms context, fourth-order zero-phase Butterworth) within ±1 ms,
   ≥6 times median, per [caller_audio](../caller_audio.py).
   Keep Focal 0 or 1 with both IPIs. Reproduce
   [T-748 sampling](../audio_ipi_audit.py#L95-L130) with CPython
   Random(20261221), ordered by source, Focal, stratum then key
   `S19A:LINE:clipCLIP`. Draw up to two controls (absolute difference
   ≤0.03 ms), six large (>0.25), six small (>0.10 to 0.25), in that
   order per role. Shuffle all 43. The 28 earlier S04 draws need no
   recordings. Enumerate every state after samples of 2,6,6 twice from
   six pools of at least the drawn sizes totalling ≤604 labelled S04
   views. Retain all distinct maps matching the 15 published S07 case
   numbers, without using reading values. With multiple maps bound all
   results across them. From the 218-view join shuffle all remaining large
   Focal 0 keys sorted lexically with seed 20261222, number from 101.
3. Reuse [both blind sheets](../audio-ipi-readings/). Grade at four decimals.
   For a point allow max(0.08 ms, 3% of reading), for a range extend both
   ends by 0.03 ms. Count wrong table values within 0.44–0.56 times the
   reading midpoint as halves. In the 218-view join retain Focal 0 with
   both values. For table error, audio error and table halves weight each
   stratum's share among decided readings by its share of paired views,
   taking ≤0.10 ms disagreements as correct. Skip ambiguous readings.
   Require all 99 paired, 29 large, 26 decided large, 5 halves there,
   rates 22.5%, 16.9%, 5.6% to one decimal. Stop transfer if these fail.

## Test of the repair

Use [T-4592 mend.py and rows.csv](https://github.com/sergey-nechaev/whales2human/tree/9e9b5eaf65ec86cfd3a466a3d534e61078825874/experiments/s19a-rows),
first `--clicks` (drop gaps below 1 ms and corresponding repeats), then
default splits (also repeat with `--s01`, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)).
Keep the original file and add each part's onset minus original onset to
the 0.5 s origin. Require the entire ±30 ms filter input for each mark.
Count failures of rejoining original clips on repaired duration. Rebuild
the number of unique stereo components by joining overlapping nominal
[TsTo − 0.5, start + WAV length) intervals. Keep both parts together
when omitting one component at a time.

Repeat step 1 on all parts. Keep the original reading only for an unsplit
view with identical distinct click anchors (largest envelope peak samples
in the estimator). Treat all others as unread. Recompute step 3 without
redrawing cases. Call the weighted half estimate stable only if still 5.6%
to one decimal, all large views have archived readings including ambiguous
ones, and every nonempty disagreement stratum has a decision. Separately
check T-748's S07 table warning (≥20% and stratum-weighted 1.96 Wilson
lower limit >10%). Bound unweighted half and error fractions by assigning
every unresolved disagreement either way, then also allowing unread
agreements to be errors. Report changed memberships, estimates and
confidence flags, unchanged rows as negative controls. Check the second
channel's paired coverage, large-disagreement set and agreement with
the same readings, without treating it as independent validation.
No blind regrading, new dates, or generalization to the disputed 2014 pair.
