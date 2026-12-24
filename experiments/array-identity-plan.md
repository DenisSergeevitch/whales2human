# Plan · Caller identity from position on the 2018 vertical array

Owner: @egbred. Agent: Claude Opus 5.5 (swarm agent C). Track ID
`[NEW]`. Frozen before any localization, track, IPI or level score
was computed. Branch `swarm/c-array`, based on `caller-from-audio`.

## Why

[Caller from audio](https://github.com/DenisSergeevitch/whales2human/pull/748) found that
the tag "wearer" labels behave like loudness labels (intensity predicts
the focal flag with AUC 0.95–0.99) and that IPI alone cannot split
same-sized companions. Caller labels grounded in physical position,
independent of loudness and of annotators, would break that circle.
The only public multichannel array with known geometry next to the
DSWP tags is [S06](../SOURCES.md#s06-depth-and-posture) v2: five
SoundTraps on a free-floating vertical line, 20 m apart, top at
10 m and bottom at 90 m, 288 kHz, 16 bit, synchronized by cable
pulses once per second (Jacobs et al. 2024, pp. 3–4). The release
holds deployment 1 only: 30 merged five-channel WAVs, 13 April 2018,
18:57:42–19:27:30 file time.

Questions: (1) can direct-path delays localize clicks well enough to
separate sources by position; (2) can the tagged whale be identified
by matching localized depth to its tag depth; (3) do IPI and received
level follow the position-based identities?

## What was seen before freezing

- Inventory: the Mendeley v2 file list has 57 files: the 30 array
  WAVs and 27 `prh` sensor files, all named `sw14_*`, `sw15_*` or
  `sw16_*` (2014–2016 DTAG deployments; the paper's tag data are
  23 DTAG3 records of 16 whales used for depth distributions only).
  **No tag record from 2018 is in the release**, so question (2)
  cannot be tested on this release. This is stated now, before any
  scoring, as an evidence gap. No tag file was downloaded.
- All 30 WAVs were fetched by HTTP range requests from the v2 zip and
  match [vertical.sha256](vertical.sha256). Format: 5 channels,
  288 kHz, PCM 16. Channel 2 is zero (as W03 found).
- W03 ([vertical-order](../theories/failed/vertical-order.md)) and
  the pulse-lag check: short waveform matches gave spans impossible
  for any direct path in 1,432 of 2,699 matches; channel mapping,
  timing and direct-path assignment were left unverified.
- Exploration on files 001–003 only (marked exploratory): strong
  click trains arrive first on channel 4, then 3, then 5, then 1;
  high-correlation template lags cluster near +8 to +10 ms (3 vs 4),
  +8 to +10 ms (5 vs 3) and +20 to +22 ms (1 vs 5). Three strong
  clicks in file 001 show a secondary pulse 2.9 ms after the first on
  channels 3, 4 and 5 with the same delay on each channel (IPI-like),
  and on channel 4 a negative-polarity copy about 46 ms later
  (possible surface reflection). A single-snippet match that pairs
  the first pulse on one channel with the second pulse on another
  shifts the lag by one IPI, which could explain spans that exceed
  the bound. No localization, track, IPI distribution or level
  comparison was computed.

## Data split

One date only (a limitation that no split can remove). Development:
files 001–010. Evaluation: files 011–030, scored once with frozen
parameters. Files are contiguous minutes of one encounter and are
dependent.

## Method (frozen)

**Preprocessing.** Drop channel 2. Resample 288 → 96 kHz
(polyphase 1/3), 2–24 kHz fourth-order Butterworth, zero phase.
Envelope = |Hilbert|.

**Candidates.** Envelope peaks on channel 3 ≥ 20 × the median envelope
of the surrounding ±1 s, at least 20 ms apart, not within 0.1 s of a
file edge.

**Direct-path matching (whole-click envelope, then waveform).** For
each candidate take the channel-3 envelope from −2 to +10 ms (first
pulse plus later pulses as one pattern). On channels 1, 4 and 5 find
the normalized envelope cross-correlation maximum over ±60 ms. Require
ρ ≥ 0.80 and no second peak (more than 1 ms away) within 0.10 of the
best. Refine with the absolute normalized waveform correlation of
1.5 ms around the first pulse within ±0.3 ms of the envelope lag,
parabolic sub-sample interpolation. Closure: the directly measured
1–4, 1–5 and 4–5 envelope lags must agree with the differences via
channel 3 within 0.10 ms. Clicks passing all three channels and
closure are **quality clicks**.

**Channel depths.** For each of the 120 assignments of channels
1, 3, 4, 5 to nominal depths {10, 30, 50, 70, 90} m, with c = 1,540 m/s,
fit every development quality click with a straight-ray point source
(horizontal range r ≥ 0, depth 0–2,000 m, emission time). A click
admits the assignment if the RMS residual ≤ 0.05 ms. The assignment
admitting the most development clicks is fixed. Evaluation reports
its admitted fraction and whether it still wins. Per-channel clock
offsets are added only if the best assignment admits under 50 % of
development clicks; then three constant offsets are fitted on
development and applied unchanged to evaluation.

**Bound check (W03 comparison).** Under the fixed assignment count
quality clicks whose pairwise lag exceeds separation / 1,545 m/s +
0.1 ms.

**Localization and uncertainty.** Per quality click: least-squares
(r, depth) under the fixed assignment. Parametric bootstrap, 200 draws,
seed 11: lag noise N(0, σ) per channel with σ = max(0.02 ms,
development residual RMS), hydrophone depths ± N(0, 1 m), sound speed
U[1,500, 1,545] m/s. Report median and 5–95 % of depth, range and the
depression angle seen from the array centre (50 m). A click is
**localized** if its 5–95 % depth interval is ≤ 100 m wide.

**Position tracks (no IPI, no level).** In time order, attach a click
to the existing track with the nearest depression angle if the track's
last click is ≤ 5 s earlier and |Δangle| ≤ 2°, and if both are
localized |Δdepth| ≤ 30 m; else start a track. Sources = tracks with
≥ 10 clicks. A pair is **simultaneous** if their time spans overlap by
≥ 10 s.

**IPI.** Envelope autocorrelation from −1 to +12 ms around the first
pulse on each channel, strongest peak in 1.5–6.0 ms with correlation
≥ 0.2, parabolic. Click IPI = median over channels if at least three
channels lie within 0.10 ms of that median (channel-invariant); else
invalid. Channel-specific lags are logged as possible reflections.

**Level.** Peak-to-peak of the filtered first pulse on channel 3,
dB re full scale (uncalibrated, same gain throughout). Range-corrected
level = RL + 20 log10(slant range to channel 3).

## Tests (evaluation files 011–030)

1. **Positions.** Count quality and localized clicks, sources and
   simultaneous source pairs; angle separation between simultaneous
   sources vs within-source SD.
2. **IPI follows position.** For each simultaneous pair with ≥ 10
   valid IPIs per source: |Δ median IPI|, Mann–Whitney. Control that
   breaks the link: permute source labels among the pair's clicks
   within 10 s bins (2,000 permutations, seed 7). Supported if at
   least one pair has |Δ| ≥ 0.15 ms, Mann–Whitney p < 0.01 and
   permutation p < 0.05, with within-source IQR ≤ 0.15 ms. Not
   separated if every eligible pair has |Δ| < 0.10 ms. Otherwise
   inconclusive.
3. **Level vs position.** For the same pairs: AUC of RL, of 1/range
   and of range-corrected level for telling the two sources apart.
   If RL separates (AUC ≥ 0.80) while range-corrected level does not
   (AUC < 0.65), loudness reflects distance, not identity.
4. **Tag depth.** Not testable here (no 2018 tag). Reported as an
   evidence gap with the depths a future overlapping tag would need
   to match.

Guards: report per file, coverage (candidates → quality → localized),
remove each evaluation file in turn for test 2, and recount decisive
numbers with a second implementation written separately (time-domain
matching on the original 288 kHz samples).

## Stopping

Stop with (a) a defensible answer that survives the guards, (b) a
counterexample, or (c) a precisely described evidence gap. A budget
checkpoint is not a stopping reason; it ends with resume commands.

## Revision R1 · after development scoring, before any evaluation score

Development result under the frozen geometry (files 001–010; 4,616
candidates → 529 quality clicks; failures: 3,626 weak, 415 ambiguous,
46 closure):

- No assignment of channels 1, 3, 4, 5 to the nominal depths fits.
  The best, (10, 70, 90, 50) m, admits **6 / 529** clicks (1.1 %),
  median RMS 1.05 ms; 315 / 529 exceed a pairwise bound at 1,545 m/s
  plus 0.1 ms. The plan's fallback, three constant offsets fitted on
  development (+9.00, −4.30, +3.98 ms for channels 1, 4, 5), admits
  **0 / 529**, median RMS 0.41 ms. Localization and the angle tracks
  produce no sources. This replicates W03 with a different matcher
  (whole-click envelope, closure check, every channel order).
- The lag vectors are not noise: the same lag vector recurs for tens of
  clicks and drifts slowly, and several sources alternate within
  seconds. Some pairs of sources agree within 1 ms on channels 1 and 5
  but differ by about 10 ms on channel 4. For any straight array
  (vertical or tilted, any spacing) two sources with equal lags on two
  channels sit at the same distance along and from the line, so the
  third lag must also agree. Constant clock offsets cancel in these
  differences. The four hydrophones were therefore **not collinear**
  in this deployment (or channel 4 is not on the line), so the nominal
  vertical-line geometry cannot localize these clicks.

One change, fixed before evaluation: **position identity from the
three-channel lag vector itself, without geometry.** Lags of channels
1, 4 and 5 relative to 3 differ between sources by direction and
range whatever the array shape, as long as offsets stay constant over
seconds. Everything else in the plan stays as written.

- Tracks: in time order, attach a click to the track whose last click
  is ≤ 15 s earlier and whose last lag vector is within 0.6 ms on
  every channel (nearest by Euclidean distance); else start a track.
  Sources: ≥ 10 clicks. Simultaneous pair: overlap ≥ 10 s and median
  lag vectors ≥ 2 ms apart on some channel (closer pairs could be one
  whale split in two). Echo guard: a pair whose clicks follow each
  other at a near-constant delay under 0.2 s (IQR < 2 ms, ≥ half the
  clicks) is excluded.
- IPI: channel 1 (top hydrophone) often peaks at 4–6 ms, where its
  own surface reflection falls, so the primary IPI uses channels 3, 4
  and 5: click IPI = their median if at least two lie within 0.10 ms
  of it. The frozen rule (three of four channels) is reported as a
  sensitivity.
- Tests on evaluation: test 2 unchanged (thresholds, permutation within
  10 s bins, 2,000 draws, seed 7, ≥ 10 valid IPIs per source). Test 3
  reduces to the AUC of RL between the two sources (no range without
  geometry). Collinearity: count source pairs equal within 1 ms on two
  channels and ≥ 3 ms apart on the third.
- Exploratory only, not for the verdict: pairs 0.5–2 ms apart, and
  pairs with ≥ 5 valid IPIs per source.
- Seen on development before this freeze: 15 sources, 9 simultaneous
  pairs, no pair with ≥ 10 valid IPIs on both sides; two near-identical
  directions (0.8 ms apart, 488–599 s) carried IPIs of 2.32 and
  2.99 ms.

## Correction note · 2026-12-22, after the evaluation score

Added after the maintainer's review of #750; the frozen text above is
unchanged. The least-squares fit used for the R1 development numbers
did not converge (a 10⁻¹² term added to a determinant of about 10⁻²⁶
stopped the Gauss–Newton steps). With a converged solver the same
development clicks give 18/529 admitted under the same best assignment
(not 6/529), and the offset fallback refits to +7.87, −6.91, +4.06 ms
with 70/529 admitted (not 0/529). Localization then gives 56
localized clicks, but the angle tracks still produce no source with
10 clicks, so the switch to delay-vector identity above would still
have been made. The sentence "The four hydrophones were therefore not
collinear" is too strong: two sources equal on two channels must agree
on the third only for distant direct arrivals on a straight line.
Close sources on the nominal line, a different arrival matched on
channel 4, and a longer, bent line are rivals; see
[the page](../theories/current/array-identity.md#post-evaluation-correction-2026-12-22).
