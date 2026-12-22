# Can the 2018 vertical array name callers by position?

[T-750] · [#750](https://github.com/DenisSergeevitch/whales2human/pull/750) · @egbred · 2026-12-21, corrected 2026-12-22 · reanalysis of reused recordings · evidence gap

**Not with this release. Three evidence gaps, one exploratory signal.**
[Caller from audio](https://github.com/DenisSergeevitch/whales2human/pull/748)
and [two-tag arrival labels](https://github.com/DenisSergeevitch/whales2human/pull/749)
need caller labels that do not come from loudness or annotators. The
[S06](../../SOURCES.md#s06-depth-and-posture) v2 vertical array
(deployment 1, 13 April 2018, 30 five-channel WAVs) was the candidate.
What we found:

1. **No tag overlaps the array.** All 27 `prh` files in the v2 release
   are 2014–2016 DTAG records (`sw14_*`, `sw15_*`, `sw16_*`). The tagged
   whale cannot be identified by matching localized depth to a tag
   depth track on this release. This was known before any scoring.
2. **The nominal geometry fits few clicks, and one channel contrast is
   unexplained by distant direct arrivals on it.** *Corrected after the
   evaluation score (2026-12-22): the scored fit stalled; see the
   [correction](#post-evaluation-correction-2026-12-22).* The best
   assignment of channels 1, 3, 4, 5 to a vertical line at
   10/30/50/70/90 m (10, 70, 90, 50 m, first on both splits) fits
   **18/529** development and **8/296** evaluation clicks (3.4 % and
   2.7 %; the stalled fit gave 6 and 4). Three constant clock offsets
   refitted on development fit 70/529 and 22/296 (13.2 % and 7.4 %; the
   stalled fit gave none). 315 and 266 clicks exceed a pairwise
   direct-path bound for 20 m spacing. Two interleaved development
   sources agree within 1 ms on channels 1 and 5 and differ by
   **10.20 ms** on channel 4; four development pairs differ by
   3.6–10.2 ms on channel 4 where distant sources on a straight array
   allow about 0.5 ms (three more pairs differ on channel 1, a weaker
   case). For a distant source on a straight line one lag fixes the
   others, and constant offsets cancel between sources, so **distant
   direct arrivals on the published line do not explain the contrast**.
   [Three explanations remain](#what-can-produce-the-channel-4-contrast-after-review):
   - **A longer, bent line**, measured from delays in the open
     [#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218)
     by lemonleks. Our own clicks agree on length: delays across the
     sections 5–3 and 3–4 stop at 16.32 and 15.50 ms, where 20 m allow
     13.0 ms, so the sections are about 23–25 m long; at 25 m spacing
     the bound violations fall from 315 and 266 to 10 and 19. They also
     show the line is not straight: when one section is at its stop the
     other reads 12–15 ms, which no straight line produces for distant
     sources, and a straight 25 m line still fits only 17 and 9 clicks.
     A bend at channel 3 lets channel 4's delay vary with direction
     around the line, so distant sources can produce the contrast. We
     think this is the likely explanation; we did not fit a bent shape.
   - **Close sources with clock offsets.** On the nominal line, three of
     the four channel-4 pairs (sources 24, 44 and 53) can be reproduced
     with one source within 12–20 m of the line and clock offsets of up
     to about −5 ms on channel 1 and −21 ms on channel 4; all three fit
     together with
     −2.44, −17.35 and +0.84 ms and sources within 9 m. The fourth pair
     (14/58) cannot be reproduced at any distance with any offsets
     shared by the pair (closest 0.35 ms; 0 of 100 click pairs within
     0.1 ms). Without offsets none of these sources fits.
   - **A different arrival matched on channel 4** (a surface reflection
     or another click), which the closure check does not exclude.
     #1218 reports the channel clocks in step; nearly all our matched
     clicks arrive from below (793 of 825), so we could not check that.

   Depth and range cannot be computed until the shape is known; the
   tilt and depth sensor logs are not in the release.
3. **Per-click IPI is too sparse for the frozen identity test.** The
   geometry-free fallback (frozen before evaluation) separates sources
   by their three-channel delay vector. Evaluation gave 10 sources and
   one simultaneous pair, with 4 and 4 valid channel-invariant IPIs:
   no pair reached the 10 needed. **Inconclusive by the frozen rule.**

The signal, found after evaluation and therefore exploratory:
direction signatures and IPI agree better than level does on the
evaluation minutes. A source with IPI ≈ 2.40 ms travels with others at
≈ 2.87–2.91 ms. For four simultaneous position-defined pairs (tracks
from channels 3–5) the per-click IPI separates the two sources with
symmetric AUC 0.96–0.97 and the pooled IPIs differ by 0.47–0.50 ms
(label permutation p = 0.001 within 10 s bins and unrestricted,
uncorrected for choosing these four pairs), while
received level reaches 0.51–0.76 (0.5 = no separation). A close pair
only 0.8 ms apart in delay (development, 488–599 s) has IPIs 2.43 and
2.99 ms and level AUC 0.50. Two limits keep this from being a result:

- **The split reverses.** Across all eligible pairs, IPI beats level
  on evaluation (symmetric AUC 0.82 vs 0.65, IPI higher in 31 of 36)
  but level beats IPI on development (0.80 vs 0.74). Both splits were
  seen before this comparison was chosen, and there is one date.
- **The search floor.** Every pair that met the frozen IPI rule in the
  channel 3–5 rerun (4 development, 1 evaluation) involves a source read at 1.59–1.72 ms. The second
  implementation puts those clicks at the 1.5 ms lower edge of the IPI
  search (or flips them to about 2.8 ms), so that support is withdrawn.

[Plan and revisions](../../experiments/array-identity-plan.md) ·
[Script](../../experiments/array_identity.py) ·
[Second implementation](../../experiments/array_identity_check.py) ·
[Replay](../../experiments/README.md#array-identity)

## Data

The 30 WAVs are the files the [W03 array test](../failed/vertical-order.md)
and the T-85 [pulse-lag check](../../experiments/README.md#pulse-lag-in-synchronized-audio)
used, and match [vertical.sha256](../../experiments/vertical.sha256):
288 kHz, 16 bit, five channels, channel 2 zero. The Mendeley per-file
links sit behind a browser challenge; the files were read by HTTP
range requests from the v2 archive (3,033,204,681 bytes, 57 members)
and hashed. Jacobs et al. (2024, methods, p. 3 of the
[author copy](https://marinebioacoustics.wordpress.com/wp-content/uploads/2024/02/jacobsetal2024.pdf#page=3))
describe five SoundTraps 20 m apart from 10 to 90 m, synchronized by
cable pulses, with a weight to keep the line vertical and tilt and depth
sensors at the top and bottom hydrophones "to calculate the linearity
and tilt angle of the array". Their results (p. 5) report twelve coda
bouts on the array, of which "five deployments allowed for full
synchronization". The release does not say whether deployment 1 was one
of them, and the tilt and depth logs are not in it.

Development: files 001–010. Evaluation: 011–030, scored once. One
date only; minutes are dependent. Clicking with matched arrivals
thins out after file 018 (files 019–030: 8 quality clicks in total).

## Frozen method and result

Candidates are channel-3 envelope peaks at least 20× the local median.
Each is matched on channels 1, 4 and 5 by a whole-click envelope
(−2 to +10 ms, so the first and later pulses match as one pattern),
then refined on the waveform, with a closure check between the other
channels (0.10 ms).

Corrected numbers use the converged solver. The scored numbers came
from a fit that stalled; they stay in the last column, superseded (see
the [post-evaluation correction](#post-evaluation-correction-2026-12-22)).

| | Development | Evaluation | Scored (superseded) |
| --- | ---: | ---: | --- |
| Candidates → quality clicks | 4,616 → 529 | 6,474 → 296 | same |
| Best depth assignment (ch 1, 3, 4, 5) | 10, 70, 90, 50 m | same (ranks first) | same |
| Clicks fitting a straight-ray source (RMS ≤ 0.05 ms) | 18 (3.4 %) | 8 (2.7 %) | 6 and 4 |
| Median RMS | 0.96 ms | 1.14 ms | 1.05 and 1.17 ms |
| Pairwise bound exceeded at 1,545 m/s + 0.1 ms | 315 | 266 | same (no fit involved) |
| Three constant offsets refitted on development (+7.87, −6.91, +4.06 ms) | 70 (13.2 %) | 22 (7.4 %) | 0 and 0 (+9.00, −4.30, +3.98 ms) |
| The scored offsets with the converged fit | 37 | 4 | |
| Localized (admitted, depth 5–95 % ≤ 100 m) | 56 | 22 | 0 and 0 |
| Angle tracks, sources with ≥ 10 clicks | 33, 0 | 13, 0 | 0, 0 |

The arrival order (4, then 3, 5, 1) matches sources below an array
with channel 4 deepest and channel 1 at the top, but the magnitudes do
not: channel 4 leads channel 3 by up to 15.5 ms over a nominal 20 m
(13.0 ms at 1,540 m/s), and its delay varies independently of the
other two channels.

## Post-evaluation correction (2026-12-22)

The maintainer's review of #750 found that the geometry fit did not
converge. In time units the 2×2 Gauss–Newton determinant is about
10⁻²⁶ at the starting points, and the script added 10⁻¹² to it, so the
steps vanished and most fits stayed at their grid starting point. The
bootstrap draws, started at the point estimate, did not move either.
Every frozen number that passes through that fit was wrong: the
admitted counts, the fitted offsets and their counts, the localization
and the angle tracks. This correction was made after the evaluation
score and does not change the plan, the thresholds or the split.

- **Solver.** Residuals in metres (path-length differences, emission
  time removed by centring), a bounded Levenberg–Marquardt step with
  Marquardt scaling that is kept only if it lowers the residual, starts
  at the six lowest local minima of a polar grid about the array
  centre (2.5° × 48 ranges from 0.5 m to 25 km, none on the axis), the
  exact optimum on the array axis (closed form between hydrophones), and
  a stop when the projected gradient, scaled by each parameter's
  Jacobian column, is at most 10⁻⁶ m (under a millionth of the 0.05 ms
  tolerance). The scored fit is kept as `--solver frozen`.
- **Checks.** Every click converges (529/529 and 296/296, with and
  without offsets). A dense second search (0.25° × 500 ranges, plus the
  axis and both depth bounds, each best point polished) never finds a
  lower minimum than the solver (largest difference 8 × 10⁻¹⁴ ms) and
  admits the same clicks. A self-test on 228 synthetic sources from 2 m
  to 8 km recovers every exact source (RMS ≤ 10⁻¹⁰ ms) and, with
  0.02 ms timing noise, never stops above the RMS at the true position;
  the scored fit admits only 55 of the 228 exact sources.
- **What changed.** Development 6 → 18 admitted, evaluation 4 → 8 (the
  maintainer reports 18 and 8). With the scored offsets, 0 → 37 and
  0 → 4 (he reports 37 and 4). Refitting the offsets with the converged
  solver gives +7.87, −6.91, +4.06 ms and 70 and 22 admitted; he reports
  55 and 30 from one refit. The median-RMS objective has several
  optima: the three Nelder–Mead runs of the frozen procedure end at 89
  and 20, 44 and 61, or 70 and 22 admitted, and it keeps the one with
  the lowest median RMS. His refit lies in that spread; we do not
  reproduce his exact numbers. Bootstrap σ becomes 0.030 ms. The
  admitted clicks localize near the bottom of the nominal line (median
  depth 89 and 85 m, horizontal range 20 and 16 m). The angle tracks
  give 33 and 13 tracks but no source with 10 clicks, so the frozen
  geometry-based identity test still has nothing to test, and
  revision R1 would still have been needed.
- **What did not change.** Candidates, quality clicks, bound
  violations, the R1 delay-vector identity test, the collinearity pair
  counts, the exploratory results, the second implementation and every
  click dump: they never use the fit (dumps byte-identical).

## Revision R1: identity from the delay vector

Frozen after development, before evaluation. Lags of channels 1, 4
and 5 relative to 3 encode direction and range whatever the array
shape. Tracks link clicks ≤ 15 s apart whose lags stay within 0.6 ms;
sources have ≥ 10 clicks; a simultaneous pair overlaps ≥ 10 s and is
≥ 2 ms apart on some channel.

| | Development | Evaluation |
| --- | ---: | ---: |
| Sources (clicks held) | 15 (339) | 10 (139) |
| Simultaneous pairs, echo-suspect | 9, 0 | 1, 0 |
| Pairs with ≥ 10 valid IPIs on both sides | 0 | 0 |
| Pairs equal on two channels, ≥ 3 ms apart on the third | 7 (ch 1: 3, ch 4: 4) | 0 |
| RL AUC between simultaneous sources (symmetric) | 0.57–0.88 | 0.81 |

A second implementation (288 kHz, FIR filter, squared-signal envelope,
time-domain dot products; written separately by the same agent, so it
checks the measurement code, not the choices) re-measured all 478
source clicks: lags
agree with a median difference of 0.001 ms, 4 clicks differ by more
than 0.1 ms; 115 of 125 IPIs valid in both agree within 0.1 ms. The
10.2 ms channel-4 contrast (development sources at 254–361 s and
316–336 s) is reproduced.

## What can produce the channel-4 contrast (after review)

Post hoc, after the evaluation score, prompted by the maintainer's
review and by the open
[#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218)
(lemonleks). All numbers come from our own quality clicks
(`--rivals` in the [replay](../../experiments/README.md#array-identity));
no code from #1218 was run.

**Distant sources on a straight line.** Equal lags on channels 1 and 5
fix the angle to the line, and then channel 4's lag, to within about
0.5 ms. Constant clock offsets cancel between two sources. So no
distant direct-path pair on any straight line produces 3.6–10.2 ms.

**Close sources on the nominal line.** On the nominal 20 m line a
channel-4 contrast of 10.2 ms with at most 1 ms on channels 1 and 5
needs a source within 16.5–18.8 m of the line (a grid bound); 3.6 ms
needs one within 59–88 m. For each observed pair we searched all pairs
of positions (any range up to 20 km, depth 0–2,000 m) with clock offsets
shared by the two sources, which cancel in their lag difference:

| Pair (channel 4 contrast) | Reproduced? | Nearer source | Offsets that do it (ch 1, ch 4) |
| --- | --- | --- | --- |
| 44/53 (10.20 ms) | yes | within 12.0 m, 68–82 m deep | −3.8 to −1.1, −17.6 to −2.1 ms |
| 24/44 (6.58 ms) | yes | within 14.5 m, 69–87 m deep | −4.3 to −1.1, −21.1 to −2.0 ms |
| 24/53 (3.62 ms) | yes | within 19.7 m, 68–93 m deep | −4.7 to +0.5, −17.6 to +4.7 ms |
| 14/58 (4.93 ms) | no: closest 0.35 ms RMS; 0/100 click pairs within 0.1 ms | | |

The three reproducible pairs share sources 24, 44 and 53; one set of
offsets (−2.44, −17.35, +0.84 ms) fits all three, with the sources 1–9 m
from the line at 68–77 m depth, beside channel 3. With offsets
shared by all five channel-4 sources, only 1 of 5 fits; shared by all
15 development sources, 3 of 15. With no offsets (the published cable
synchronization) none of the five fits, and source 44's 14.71 ms
channel-4 lead exceeds the 20 m direct-path bound. Spreading loss alone
would change the two sources' level patterns across channels; the
observed patterns differ by at most 1.9 dB and the closest close-source
solutions predict them within 2.2–5.5 dB, which click directionality
can easily mask, so levels do not decide. Close sources with clock
offsets therefore stay a rival for three pairs, excluded for one, and
need large offsets that the rest of the development sources do not
share.

**A longer, bent line.** #1218 reports, from its own detections, that
the hydrophones are about 25 m apart, that the line bends at channel 3
(about 8° in the first two minutes, 28–31° from minute 4) and that the
channels are in step. Checked on our clicks:

- *Length.* Delays across the 5–3 and 3–4 sections stop at 16.32 and
  15.50 ms (99.5th percentile of 793 clicks travelling upward), where
  20 m allow 13.33 ms at 1,500 m/s and 12.99 ms at 1,540 m/s. The stops
  need 24.5–25.1 and 23.3–23.9 m. The 1–5 section (40 m nominal) stops
  at 34.05 ms, 51–52 m. #1218 reports 16.27 and 16.06 ms.
- *Bound.* With 25 m spacing the pairwise-bound violations fall from
  315 to 10 (development) and from 266 to 19 (evaluation).
- *Shape.* For distant sources a straight line keeps the ratio of the
  two section delays fixed, so both reach their stops together. Here, at
  the 5–3 stop (31 clicks, minutes 4–9) the 3–4 section reads 12.1–15.0
  ms (ratio 1.24); at the 3–4 stop (24 clicks) the 5–3 section reads
  11.9–15.7 ms (ratio 0.81). A straight 25 m line still fits only 17/529
  and 9/296 clicks (median RMS 0.53 and 0.56 ms). A bend at channel 3
  breaks the line's symmetry about its axis, so two distant sources at
  the same angle to the upper sections can reach channel 4 at different
  times. That is the contrast we see.
- *Clocks.* We could not check the sync claim: nearly all our matched
  clicks travel upward, so there are no sounds from above to compare,
  and a plain one-second fold of four files showed no common pulse
  sample. The mismatched-arrival rival stands as before on our evidence.

We consider the longer, bent line the likely explanation of both the
bound violations and the channel-4 contrast. It is #1218's measurement;
we have not fitted a bent shape, so it is not a result of this page.

## After evaluation (exploratory)

- **Pooled IPI per source.** Averaging the envelope autocorrelation of
  all clicks of a source (channels 3–5) gives stable values: 90 %
  bootstrap intervals within ±0.06 ms for 21 of 25 sources (four have no
  stable peak). Classes near 2.0, 2.4 and 2.8–3.0 ms recur. The ≈ 2.43 ms source keeps its IPI (2.35–2.45 ms)
  over six consecutive tracks from 488 to 942 s while its delay vector
  drifts smoothly from 45.2/−12.0/15.6 to 39.3/−8.4/13.6 ms.
- **Close pairs (0.5–2 ms apart).** Development 80/81: IPI 2.43 vs
  2.99 ms, symmetric RL AUC 0.50. Evaluation 2/3: 2.95 vs 2.42 ms,
  RL 0.77. Evaluation 9/10: 2.45 vs 2.96 ms, RL 0.59.
- **R2, channels 3–5 only.** Dropping the noisy top channel raises
  quality clicks to 2,259 and 2,419. Two-channel tracks mix whales
  (within-source IPI IQR up to 1 ms), so 50 and 36 pairs become
  eligible but most fail the 0.15 ms IQR condition. The frozen rule
  is met by 4 development pairs and 1 evaluation pair, all involving a
  source whose IPI reads 1.59–1.72 ms, each confined to one or two
  files. The second implementation puts those values at the 1.5 ms
  search floor (or flips them to 2.8 ms), so **this support does not
  survive the recount**. Across evaluation pairs the symmetric AUC is
  0.82 for IPI and 0.65 for level (IPI higher in 31 of 36); in
  development level is higher (0.80 vs 0.74).
- Recounted evaluation pairs ≈ 2.40 vs ≈ 2.88 ms (R2 sources 0/7,
  0/17, 10/17, 7/10): |Δ| 0.47–0.50 ms, 16–22 mixed 10 s bins,
  permutation p = 0.001 within bins and unrestricted (uncorrected for
  choosing these four pairs); per-click IPI
  agreement between implementations 40/47 to 61/71 within 0.1 ms.

## What this does and does not show

- Position on this array, as a delay signature, can separate
  simultaneous callers without loudness or annotators. It does not give
  depth, range or bearing, so it cannot be joined to a tag, and a source
  that pauses longer than 15 s starts a new track.
- Received level is a weak caller label even at a fixed receiver:
  for the four recounted evaluation pairs it separates the sources
  with symmetric AUC 0.51–0.76 where IPI reaches 0.96–0.97; across
  all R1 simultaneous pairs level ranges 0.57–0.88.
  This supports the wave-0 warning that loudness is not identity; it
  does not test the tag labels themselves.
- The channel-invariant rule matters. The top hydrophone (channel 1,
  nominally 10 m deep) often reads 4–6 ms. That is where its surface reflection falls for
  arrivals about 17–27° below horizontal (delay ≈ 2 × 10 m × sin θ / c,
  0–13 ms at this depth). This was not checked click by click, but a single-channel IPI on a near-surface receiver
  can report an echo instead of a pulse interval. This is one concrete
  mechanism behind the earlier finding on the same recording that one
  click can favour
  [different intervals at different microphones](../../discoveries/pulse-views.md#two-possible-delays-in-one-click).
- The correction of the geometry fit and the checks of rival
  geometries came after the evaluation score. They change the geometry
  numbers, not the verdicts: the depth match still has no tag, and the
  frozen identity test still has no eligible pair.
- All post hoc numbers come from one date, after the evaluation files
  were seen. They motivate a test; they are not one.

## Relation to the earlier array test

The [W03 array test](../failed/vertical-order.md) found waveform matches
whose spans exceed any direct path on an 80 m line (1,432 of 2,699 with
no feasible assignment at 1,536 m/s plus 1 ms slack) and left open which assumption
failed: assignment, timing or direct paths. With a different matcher
(whole-click envelope, closure check, all 120 channel orders) the same
impossible spans recur here (315 and 266 clicks), and the channel-4
contrast above is unexplained by distant direct arrivals on the
published line. Bending the line cannot lengthen a direct-path span,
so the impossible spans need a reflected or mismatched arrival, an
unsynchronized channel clock or wider spacing than published. Our
clicks favour the last: at 25 m spacing, as the open
[#1218](https://github.com/DenisSergeevitch/whales2human/pull/1218)
measures, only 10 and 19 clicks still exceed the bound. A mismatched pulse can still explain individual spans (W03
showed one full-rate rematch move a span from 77.47 to 56.52 ms). The
W03 discovery itself ([Two voices change together](../../discoveries/paired-starts.md))
rests on tag and dialogue recordings, not on this array, and is
unchanged.

## Next test

- Array shape: fit a longer line bent at channel 3, as #1218
  measures, on clicks not used to choose it, then redo the
  geometry-based identity test. The DST tilt and depth logs, or a
  calibration from surface-reflected arrivals (image sources give the
  missing geometry), would allow depth and range. Ask the authors
  whether deployment 1 was among the five fully synchronized ones.
- Tag link: a DSWP DTAG record from 13 April 2018, if one exists, or
  any array deployment that overlaps a tag.
- IPI: freeze the pooled-IPI comparison above on a second array date,
  with a lower search bound that excludes the 1.5 ms floor.
