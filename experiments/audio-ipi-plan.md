# Plan · Are the table pulse intervals right, and can the waveform replace them?

Frozen before the new estimator was run on any labelled coda. Owner:
@egbred. Agent: Claude Opus 5.5 wrote this plan and will implement,
adjudicate and score. Track ID `[NEW]` until a PR number exists; follow-up
to [caller from tag audio](../theories/current/caller-audio.md).

## Why this question

Many tracks treat the published inter-pulse interval (IPI) of a coda as a
voice: T-71 (voice marker, far views and double credits), T-176
(alternating voices), T-403 (size and reply), T-158, T-386/#388, and the
open #348 and #386. Most of them use IPIs of codas that the tag wearer did
not make. The caller-from-audio prototype found that a simple waveform IPI
agrees with the [S19A](../SOURCES.md#s19a-retagged-deployment) table within
0.10 ms for 91.9 % of 86 wearer codas but only 64.8 % of 71 other-whale
codas on sw061b, and with the [S04](../SOURCES.md#s04-may-recordings)
worksheets for 84.0 % / 53.1 %, mostly by half or double the interval.
It could not say which side was wrong. Same-day tagged whales differ by
0.02–0.2 ms, so both gross and small errors matter.

## Already seen (exploratory status)

Wave 0 printed the table-vs-audio agreement rates above and the list of
the 19 S07 and the 40 largest S04 disagreements (row keys and both
values) from the prototype estimator. Any comparison of a new waveform
estimator with the table on these same codas is therefore exploratory.
The adjudication below is the part that is new: it decides which side is
wrong by looking at the waveform, blind to the two values.

## Data (no new downloads)

- S04: 30 mono 60 kHz FLACs and first-sheet worksheets (`Focal`,
  `IPI [ms]`, click `ToA`), 2018. 604 flagged rows (focal 329, non-focal
  275) and 243 rows on eight sw140b sheets with an empty focal column.
- S07 DSWP revision a2e5d6d, 219 stereo 120 kHz clips joined to S19A
  sw061b rows (2 March 2015) by clip length and click check (177 views,
  90 focal / 87 non-focal), channel 1 used.
- S19A table (SHA-256 checked): per-click `IPI1…IPI40`, `Focal`.
- S01 and S19A for the dependent-finding replays; no public audio exists
  for the 2014–2016 two-tag pairs.

## Part 1 · Estimator (`experiments/audio_ipi.py`)

Per click (band 2 kHz to min(40 kHz, 0.45 fs), Hilbert envelope):

1. Anchor at the largest envelope peak within ±2 ms of the mark.
2. Window anchor −6 ms to +14 ms. Noise floor from anchor −14 to −7 ms
   (clipped to the file). SNR = anchor envelope / noise median, in dB.
3. Clipping: count samples at ≥ 99.5 % of full scale in the window.
4. Pulse list: envelope local maxima ≥ max(10 % of the anchor, 4× noise
   median), at least 0.5 ms apart, times by parabolic interpolation.
5. Envelope autocorrelation r(τ) (noise-floor subtracted), τ in
   1.0–8.0 ms; power cepstrum of the windowed waveform in the same range.

Per coda:

6. **Period selection on the coda average.** Average r(τ) over clicks with
   SNR ≥ 10 dB and no clipping. Top peak τ1 in 1.2–8.0 ms. Half/double
   guard: take τ1/2 instead when the average has a local maximum within
   ±4 % of τ1/2 of at least 0.5·r(τ1) and the pulse lists support it
   (median fraction of pulse energy on a τ1/2 comb at least that on the
   τ1 comb); test τ1/3 the same way. Report every replaced τ1.
7. **Per-click sub-sample IPI.** Peak of the click's own r(τ) within ±8 %
   of the coda period, parabolic interpolation; cross-checked against the
   median successive spacing of pulses on that comb and the cepstral peak
   within ±8 % (agreement within 0.05 ms).
8. Coda IPI = median of valid click IPIs (SNR ≥ 10 dB, unclipped,
   r ≥ 0.2). Confidence: **confident** if ≥ 3 valid clicks (≥ 2 for
   three-click codas), ≥ 60 % of the clicks' free picks (argmax of their
   own r in 1.2–8.0 ms) within 8 % of the coda period or its half/double,
   click MAD ≤ 0.04 ms, and at least one of cepstrum or pulse spacing
   agreeing on ≥ 50 % of valid clicks; **low** if it has a value but fails
   one of these; **abstain** if fewer than two valid clicks.

Thresholds may be tuned only on synthetic clicks and on label-free
stability of the 243 unflagged sw140b rows; the frozen version is
committed before any labelled row's table IPI is compared.

### Validation (no labels)

- Synthetic: three to five pulses (decaying, random P0/P1 ratio) at IPI
  1.5–6.0 ms, 60 and 120 kHz, SNR 6–40 dB, plus (a) a surface echo of
  the whole click with inverted polarity at 0.3–4 ms, (b) an extra
  off-axis pulse between P0 and P1, (c) clipping at 30–70 % of the peak.
  Report coda-level error distribution, gross-error (half/double/other)
  rate and abstention by condition. Target: median |error| ≤ 0.010 ms and
  gross errors ≤ 2 % among confident codas at SNR ≥ 15 dB without
  confounders.
- Within-coda stability on real audio: click MAD and fraction of free
  picks that agree with the coda period, by source and confidence.

## Part 2 · Adjudication of disagreements

Population: labelled coda views with a table IPI and a new-estimator IPI.
Disagreement d = audio − table. Strata: source (S07/S19A, S04) × focal
flag (1, 0) × size (large |d| > 0.25 ms, small 0.10 < |d| ≤ 0.25 ms),
plus agreement controls (|d| ≤ 0.03 ms). Random sample with seed 20261221:
up to 6 per disagreement stratum and 2 controls per source × focal flag,
all estimator confidence levels included.

Blinding: each case is rendered as `case_NNN.png` (coded order) showing,
for up to four of the coda's clicks with the highest SNR, the band-passed
waveform and envelope from −6 to +14 ms around the anchor, every detected
envelope peak annotated with its time, and the coda-average envelope
autocorrelation. Neither the table value, the audio value, the focal flag
nor the source is shown. I read each image, write down the IPI I see
(ms) or `ambiguous`, and commit those readings before opening the key.

Unblinded rule: table right if |reading − table| ≤ max(0.08 ms, 3 %) and
audio is not; audio right in the mirror case; both right if both within;
`ambiguous` if my reading was ambiguous or neither is within (the latter
reported separately as "both wrong").

## Part 3 · Error profile and consequences

- Table error rate by source and focal flag, weighting each stratum by
  its population share; error types: half (table/truth ≈ 0.5), double
  (≈ 2), other ratio, small (|d| ≤ 0.25 ms). Wilson 95 % intervals per
  stratum; population rates with a stratified bootstrap.
- Small bias: median audio − table among confident agreeing codas, by
  source and focal flag.
- Dependent findings: list repo results that use non-focal table IPIs.
  For those whose scripts run on `main`, re-run them on S19A copies with
  non-focal IPIs perturbed by the measured profile (Monte Carlo, ≥ 200
  draws, half/double flips and small noise) and report how often the key
  count or verdict changes. For our branch `t297-pair-voice` (2015 pairs,
  no public audio) bound the verdicts with the same profile and with
  near-view-only and far-view-only recounts.

## Decision rules

- **Table trustworthy for non-focal codas** if the stratified table-error
  rate for non-focal codas is ≤ 10 % on both sources; **not trustworthy**
  if ≥ 20 % on either source with a Wilson lower bound above 10 %;
  otherwise inconclusive.
- **Waveform can replace the table** (for the confident subset) if (a)
  synthetic targets are met, (b) among adjudicated decisive cases the
  confident audio value is right in ≥ 90 % and (c) confident coverage is
  ≥ 70 % of labelled views on each source. If (b) holds but not (c), the
  estimator is a screen, not a replacement.
- A dependent finding is **sensitive** if its verdict changes in ≥ 10 % of
  perturbation draws or under either single-view recount.

## Strongest rival

The table annotators saw the same audio with better tools (spectrograms,
manual pulse picking); a disagreement may be the estimator's octave error
on a weak or off-axis click, or a surface echo it mistook for a pulse.
The blind adjudication tests this directly; the synthetic echo and extra
pulse conditions test the estimator's known failure modes.

## Independent check

A second, separately written script recounts the decisive numbers (the
adjudication confusion from the readings file and key, the stratified
error rates and the agreement rates) from the per-view output without
importing `audio_ipi.py`.

## What this cannot show

Two recording days in 2018 and one tag on one day in 2015. The S19A error
profile comes from one tag and is transferred to other 2014–2016 tags by
assumption. Visual adjudication is one reader (the agent), not an
independent expert.

## Addendum · development changes before the estimator was frozen

Made after looking only at synthetic clicks and at nine unflagged sw140b
rows (plots of their waveforms; their table IPIs were not read). No
labelled row was measured with the new estimator before this freeze.

1. **Clipped clicks are kept and counted, not dropped.** On the unflagged
   rows 71 of 243 views had a clipped click and dropping them made 72
   views abstain. The plots show that pulse timing survives clipping, so
   the clipping check now only flags (`n_clipped` per view).
2. **Click MAD for "confident" tightened from 0.04 to 0.025 ms.** Real
   loud clicks can carry a secondary pulse whose delay drifts by 0.1–0.2 ms
   from click to click within one coda (an echo or another path), while a
   true IPI is a fixed property of the animal over one second. Confident
   unflagged views have a click MAD median of 0.004 ms (p90 0.017 ms).
3. The plan's band, windows, guard and cross-check values are otherwise
   as written. The guard replaced the top period in 3 of 211 unflagged
   views.

## Addendum · readings committed before unblinding

All 43 case images were read in coded order. For 8 cases no regular pulse
train was visible (`ambiguous`). Where the pulse train was clear but its
spacing varied between clicks or pulses by more than the 0.08 ms
tolerance, the reading was written as a range `lo-hi` instead of one
value (14 cases). The scorer treats a range as follows: a value is right
if it lies within the range widened by 0.03 ms; error kinds use the range
midpoint. This rule was added before the key was opened. SHA-256 of the
readings file (case, reading, note; no source rows):
`2d6a8aaedf7cb8f09e37a2b2a9f079a283a472c54c50a266aa104657cb192e53`.

## Information received after the freeze (from swarm reviewer R1)

- Implausible IPIs (< 1.75 ms or > 4.5 ms) come from the wave-0 audio
  estimator at least as often as from the tables (sw061b: 9 audio, 7
  table; S04: 16 audio, 1 worksheet). Consistent with this plan's blind
  design; no change.
- Table-internal check: the two tags' S19A views of the same coda agree
  within 0.10 ms in 117 of 138 linked cases. Used in Part 3 to bound the
  2015 error profile without audio.
- t297-pair-voice: near-view-only recount reported as Δ +0.150 ms and
  agreement 41/55, 13/13; far-view-only 33/55. Part 3 recomputes these.
- Clipping in the S04 window (merged PR #389; wearer reference levels
  +0.3 to +1.0 dBFS). The estimator already flags clipped clicks and
  keeps their timing (addendum 1); clipped share is reported per stratum.

## Information received after the freeze (from swarm reviewer R2)

- The 219 stereo 120 kHz DSWP clips are S19A lines 2–219 in order
  (REC, whale number, time); 218 of 218 clip lengths match `Duration`
  within two samples, clip 1390 has no row. The click check of the
  prototype dropped 12 true joins (loud non-focal codas whose located peak
  jumped to another pulse) and the duration join left 29 ambiguous.
  `audio_ipi.py --s07-map` now accepts a clip-to-line map; each entry is
  re-verified by length before use. The estimator itself is unchanged.
- R2 adjudicated the prototype's 19 sw061b disagreements > 0.25 ms from
  its own plots: table wrong 6, audio wrong 4, unclear 9. Used below as a
  second reader where the same clips appear.
- R2's critique of the prototype (no baseline removal, search range
  containing IPI/2, window taking in other whales' clicks, clean-only
  self-test) matches failure modes this estimator was built to address;
  the half errors that remain (cases 5 and 34) are the IPI/2 mode.
- Method offset: wearer codas read about 0.02 ms lower in audio than in
  S19A (also seen here: median −0.020 ms on confident focal views).
- S07 clips 1–1203 follow `DominicaCodas.csv` rows 611–3562 (2005–2010).
  That table has no IPI column, so these clips cannot audit a published
  IPI; not used.

## Addendum · census of the sw061b non-focal disagreements (after the first unblinding)

The first sample decided only 4 of the 25 sw061b non-focal views with
|d| > 0.25 ms, and this stratum carries the S19A error profile that Part 3
transfers to the 2015 two-tag pairs. With the 218-clip join, every
sw061b non-focal view with |d| > 0.25 ms that was not in the first sample
is rendered with the same renderer, coded from 101 in a random order
(seed 20261222), read blind with the same rules, and the readings'
SHA-256 is recorded before the key is opened. The census replaces the
sample for that stratum; first-sample numbers stay reported. Where a
clip was also judged by R2, the two readers' verdicts are compared.

Census readings (23 views; 22 read as a point or range, 1 ambiguous)
recorded before the key was opened, SHA-256
`0ece228e1880aa7844cd73ecd5240b1e66abc6373c9a21b0eca1ee14380255e5`.

## Addendum · Part 3 error model corrected after the maintainer's review (2026-12-22)

The maintainer's review of #748 found that the bound scripts did not use
the measured profile Part 3 asks for. They made 22.5 % of all non-wearer
values wrong at random and doubled half of the errors. In the census, the
wrong values sit at low table values: 19 of 20 are too low, all at
2.72 ms or below, and one is too high, at 4.33 ms. About a quarter are
halves. This addendum was written after the census was scored and before
the bounds were re-run under the corrected model. It is post hoc.

- **Model** ([audio_ipi_errors.py](audio_ipi_errors.py)), derived from the
  99 sw061b non-wearer views of the census. The table value is cut into
  three bands, at the largest table value of a half error and at the
  largest table value of any too-low error. In each band the error
  probability is the stratum-weighted census rate: the agreement stratum
  counts as right, the small stratum takes its sampled rate, and
  ambiguous readings are left out. A wrong value takes one of the
  measured ratios (table / reading) of its band, with equal weight. The
  plausible truth is the table value divided by that ratio.
- **Self-test.** Simulated on the same 99 values, the model must reproduce
  the measured rate within 1 point and the share too low and the share
  of halves within 3 points, weighted and raw. The too-low errors must
  stay inside the measured range of table values.
- **Bounds.** T-176, T-403 and pair voice are re-run with this model, with
  the same draws and seed as before. Pair voice imports main's
  `pair_voice.py`, which includes the #747 equivalence check, and the
  bound runs that check where the one-voice condition holds. A ceiling
  run makes every value at or below the edge wrong. The 10 % sensitivity
  rule is unchanged. The pre-review runs stay reproducible with
  `--model uniform` and are reported only as an unrealistic worst case.
- **Limit, stated before the re-run.** The model is tied to sw061b's table
  values. On a day whose whales have longer IPIs, an error of the same
  relative size can land above the edge, where the model puts only the
  rare too-high error. No public audio exists to measure that.
