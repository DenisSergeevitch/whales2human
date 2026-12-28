# Does an arrival-order exclusion survive removal of Rec-B before detection?

28 December 2026 · @siriusfreak with Kimi · pre-registered plan · Parent: [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)

## 1. Question and closest result

T-4242 found 47/158 direct-path exclusions among fitted strict common-order pairs on six S09 dates, but an independent omission check left 0/22 wider-model exclusions when the second channel in `A,B,C,D` order was omitted everywhere. The direct model retained 13/47 under that common omission and at least 7/47 with a separately fixed omission per file. The present sample shares **no recording date** with T-4242's six-date candidate panel. The discriminating observation is a direct exclusion on previously unscored segments when `Rec-B` never enters peak nomination, tracking, pair selection, direct fits or the directional test.

**Primary forecast.** With only `Rec-A`, `Rec-C` and `Rec-D` available throughout the pipeline, at least two of the three frozen dates will each contribute at least one strict common-order pair with (i) an explicitly verified three-receiver two-emission direct fit and (ii) exclusion of the apparently available reply direction for every configuration allowed by the frozen direct geometry. Fewer than two such dates defeats the forecast. The coverage gate below can make the study underpowered rather than failed.

This is a retrospective physical exclusion after both rows are known, not a forecast of behavior. X is the earlier row at the reference receiver and Y the later row. Test X prompting Y with zero reaction time. Propagation from X's emission must reach Y's emission point by Y's emission time. The reverse direction is excluded by strict observed order. No animal, caller, recipient, hearing, response or subsequent action is identified.

No translation-progress check is at stake. The study resolves whether the sufficient physical certificate survives a genuinely three-channel pipeline on unused intervals. Sensitivity depends on the unknown candidate yield: fewer than 30 fitted strict common-order pairs on at least two dates and fewer than 10 on each of those dates is declared underpowered before any success or failure is scored.

## 2. Strongest competing explanations

1. **A changed three-channel detector creates spurious pairs.** Require all three arrivals for every row, high cross-correlation on both non-reference receivers, continuous two-delay tracks, explicit direct fits, and shifted-channel decoys. Report every abstention and do not treat failure to find a fit as impossibility.
2. **Three receivers leave too much geometric freedom.** Keep the primary direct-fit requirement and the full 32-bin inverse-range proof. A fitted example proves feasibility only. An exclusion must hold for every allowed direct configuration, not just the fitted points.
3. **Wrong pulse association, surface or missing paths.** Preserve the direct result, then apply the frozen surface relaxation and forced-sorting reassignment check as secondary sensitivity. Losing a certificate means unresolved, not a demonstrated reply.
4. **Returning animals and reused winter conditions.** Dates are new to T-4242 but not necessarily new individuals or an independent population. Earlier S09 analyses of other questions are disclosed below. No prevalence or biological replication is claimed.
5. **Earlier or additional cues, bottom/refraction and larger errors.** The test concerns only the specified initiating pulse and stated propagation/error model. These alternatives remain outside the verdict.

## 3. Source, frozen sample and overlap audit

Source: Rychen et al., ETH Zürich, [WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140), 2026, [S09](../../SOURCES.md#s09-whalesonic), CC BY 4.0. Use calibrated 100 kHz `Tetra-Top` audio and 1 Hz `(x,y,z)` tracks only for `Rec-A`, `Rec-C`, `Rec-D`. `Rec-B` audio and navigation are never read. The official archive identities are pinned in [archives.sha256](archives.sha256). Only recording metadata, HDF5 shapes and retained-channel tracks were inspected before freezing; no fresh-segment click, pair, fit or exclusion outcome was computed.

| Date | HDF5 file | Segment `[start,end)` s | Prior-use audit and retained geometry |
|---|---|---:|---|
| 2023-12-11 | `2023-12-11--22-17-30--02-03-33.hdf5` | `[6480,7200)` = 720 | Earlier `lead_download` used `[0,180)`, pace coupling `[5400,5880)`, wideband `[5460,5700)`, click bandwidth `[5880,6480)`; this segment starts exactly after their latest endpoint and does not overlap them. A–C 90.952–94.141 m, A–D 648.562–719.771 m, C–D 562.246–629.672 m. |
| 2023-12-18 | `2023-12-18--10-18-00--00-35-00.hdf5` | `[360,900)` = 540 | Repository search found this file only as an excluded candidate in `s09-buzz-approach-plan.md`, not a scored recording. Metadata reports sperm clicks from second 360 and increasing engine noise after second 900. Rec-B/Tetra-Top is absent from HDF5. A–C 798.258–822.332 m, A–D 910.729–926.075 m, C–D 802.983–830.800 m. |
| 2023-12-19 | `2023-12-19--00-09-19--00-56-20.hdf5` | `[0,1800)` = 1800 | Repository search found no prior experiment using this continuation file. It naturally contains only A,C,D audio and tracks. A separate deployment later that date (`10-45-27`) was used by `male-slow-clicks`; bind this date when considering any broader generalization. A–C 114.009–124.782 m, A–D 206.368–260.730 m, C–D 130.296–173.739 m. |

T-4242's candidate dates were 2023-12-07, 12-24, 12-29, 2024-01-02, 01-04 and 01-11. None occurs here. No reserve batch or additional segment is permitted. If the coverage gate fails, stop as underpowered rather than scanning replacements. All views on one date stay together; returning individuals and same-winter conditions remain possible.

Before scoring, only navigation and coverage were checked: finite tracks throughout each segment, maximum one-second displacement at most 0.27 m, and the retained-pair distance ranges above. The packed nine-column little-endian float64 arrays are identified by [navigation.sha256](navigation.sha256). Raw HDF5 files, audio and position arrays stay outside the public tree.

## 4. Clock, envelope and three-channel tracking

### Clock and paths

- Sample rate 100,000 Hz; document UTC alignment below 1 µs from the source guide. Nominal `c = 1469.1 m/s`, matching T-4242. Sensitivity uses 1450 and 1500 m/s separately and the whole interval.
- Apply identical fourth-order Butterworth bandpasses `1.5–12 kHz` and `15–35 kHz` with continuous `sosfilt` state across 120 s chunks. Their common filter delay cancels in relative cross-channel delays; chunk edges do not reset state.
- Form RMS envelopes at `FS_E = 2000 Hz` (0.5 ms bins). Use no `Rec-B` value at any stage.
- Direct straight paths are primary. The flat-surface secondary model mirrors each retained receiver independently. Bottom and refracted paths are not modeled.

### Reference and peaks

- For each segment choose `ref` as the retained receiver with minimum median sperm-band envelope over its first 20 s. The other two receivers are `others` in `A,C,D` order.
- Background is the median envelope in each completed 1 s block, repeated from the preceding block. Divide by `max(background,1e-12)` to obtain SNR and `log1p(SNR)` for correlation.
- On `ref`, find peaks with height `SNR >= 3.0`, minimum spacing 25 ms and sperm/high-frequency energy ratio at least `+6.0 dB` over ±5 ms. Remove peaks within `max_pair_triangle_delay_bins + 40` bins of either segment boundary.
- For each receiver pair, the delay bound is `ceil((max_second_to_second_distance + 15 m)/1450 m/s * FS_E)` bins.

### New track seed

For each reference peak and each other receiver, compute normalized Pearson cross-correlation in a 25-bin template (`h = 12`) over the pair's delay bound. Retain at most five local maxima, separated by 15 ms, with `r >= 0.58` and other-receiver `SNR >= 2.0`.

Enumerate the Cartesian product in `A,C,D` order. Require both matches `r >= 0.68` and `SNR >= 2.2`, and the two matched non-reference arrival bins to satisfy their triangle bound. Unlike T-1469, no four-buoy 3D closure is available or assumed. Select maximum mean `r`; break ties by the lexicographically smallest pair of arrival-bin indices. If none qualifies, abstain on that peak as a seed.

### Continuation and finished tracks

- A track stores up to the last seven observed two-delay vectors. Consider tracks with last click `0.04 <= dt <= 45.0 s` earlier, including short tracks; they enter the ordinary active set at three clicks.
- At each expected delay, search ±12 bins. Continuation requires both `r >= 0.45`, both `r >= 0.65` with `SNR >= 2.0`, both `|observed-expected| <= 6.0 ms`, and mean absolute delay error `<= 8.0 + 0.25*dt` ms. Reject a buoy collision within two bins of the corresponding observed click in the previous track row.
- Score a candidate by `mean(r) - 0.02*mean_delay_error`. Take the highest; if the top two differ by `<0.06`, abstain as ambiguous. Otherwise append the click and update the last-seven delays. All rows must have all three receivers; there is no two-of-three continuation.
- Emit only tracks with at least 10 clicks. Track IDs are local descriptive grouping labels, not animal identities.

### Shifted-channel decoys

Repeat the complete reference choice, peak detection, seeding and continuation on every segment after each of these envelope shifts, with no wraparound. **Implementation note, 28 December before scoring:** a positive shift pads the vacated initial bins with that channel's first-20-second median; later bins contain the unmodified earlier envelope.

1. C `+3 s` and D `+7 s` jointly;
2. A `+5 s`, C `+5 s`, D `+5 s` separately.

For single shifts where `ref` is shifted, report that the two-unshifted-receiver control is not applicable. Combined decoy candidate pairs must be `<5%` of real candidate pairs, otherwise the tracker gate fails and the study is inconclusive. Decoys never enter the real sample.

## 5. Candidate pairs and navigation

Group emitted tracks by `(date,file,segment_start,ref,track_id)`. Convert reference relative seconds to integer microseconds and each cross-receiver delay in milliseconds to integer microseconds, rounding ties to even. Sort by reference time then original source line. Within each group use every pair with reference gap in `(0,40000]` microseconds. There is no additional short-delay filter and no selection by track similarity, source level or outcome.

For each row and receiver, take the track position at `segment_start + round_half_even(relative_arrival_seconds)` on that receiver. Use absolute depth and round coordinates to millimetres. Center horizontal coordinates on the first row's A position. Require all nine navigation values; otherwise report missing navigation and omit the pair.

For the directional test, each receiver's nominal position is its sample at the earlier of the two local arrivals. Motion allowance is the displacement between its two samples rounded up to mm. Add 1 mm rounding, 2 m position error, and `c` times `(1 ms picking + 1 µs clock)` per mark, rounding the total W upward to whole mm. These are assumed scenario bounds, not jointly certified instrument errors.

The expected denominator is reported as: detected reference peaks, spectral survivors, tracks, tracks with at least 10 clicks, candidate pairs, pairs missing navigation, fitted pairs, strict common-order fitted pairs, exclusions, abstentions and decoys. No target candidate count may be used to add data.

## 6. Three-receiver direct-fit search

A fit is a constructive feasibility example, never an impossibility proof. Search each row independently using only A,C,D:

1. Enumerate station clock corrections in the deterministic product order `(0,-450,+450,-900,+900) µs` per receiver. For each corrected arrival vector, enumerate integer source depth `z = 1..2000 m` in ascending order.
2. At fixed depth, subtract the reference squared-range equation from the two other-receiver equations. Solve the resulting two linear equations for horizontal position and reference range as functions of range, then substitute into the reference equation and solve the resulting quadratic. This is the three-receiver analogue of T-4006's four-range inversion. Consider real nonnegative roots in ascending order.
3. Convert proposals to mm and emission time to µs. Require positive depth `1..2000 m`, horizontal coordinates within 25 km of the retained array centre, and exact squared-range agreement with every unadjusted arrival within ±1 ms at `c = 1469.1 m/s`, with no clock shift in verification.
4. Enumerate the second row's accepted proposals once and cache them in the same order. For each first-row proposal, test second-row proposals until the two emission points satisfy separation strictly greater than `10 m/s * abs(emission_delay)`. The first such pair is the verified example. Search failure is not evidence of impossibility.

Check whether either emission direction satisfies `c * nonnegative_emission_delay >= source_distance`. Every such constructively causal example must remain open in that direction under the primary test; any discrepancy stops the claim as an implementation error.

## 7. Frozen directional exclusion

Use T-4242's direct proof without changing its constants or dropping any surviving constraint. Use all three choices of pivot retained receiver. For each pivot, form both ordinary baselines and their nonzero `-1,0,+1` combinations with the first nonzero coefficient positive.

- Bound each nominal direct distance-equivalent arrival difference by the observed signed difference times `c`, plus the two W allowances, outward to whole mm. Strict positive lower Y−X bounds at all three receivers define the common-order gate. A negative upper bound excludes that direction by order.
- Clip each direct range-difference interval to `±ceil(|g|)` in mm. Bound range below by the largest `(floor(|g|)-upper_delta)/2` over baselines. Abstain on a pivot if either pulse lacks a positive lower range.
- Cover inverse range `q = 1/R` from zero to the reciprocal lower bound in 32 equal closed bins. Enclose each baseline projection using the exact interval identity `g·n = -delta + (|g|²-delta²)q/2`. Add signed baseline-combination intervals and intersect with `±ceil(combined_length)`. An empty intersection rejects a bin.
- For each surviving X/Y bin pair, use any positive projection-interval separation divided by combined baseline length as a lower bound on `|n_Y-n_X|`. Compare its square with both `2 Delta q_Y` and `2 Delta(q_Y-q_X) + Delta² q_X q_Y`, where Delta is the upper local Y−X lag in distance units. Reject on strict excess, including a negative upper bound.
- If every bin pair fails at any one pivot, exclude that direction. A single-pulse contradiction is reported separately as inconsistent. Verify every field rejection with an independent rational-arithmetic implementation. An unresolved comparison supplies no solution.

Repeat at 1450 and 1500 m/s, jointly over `[1450,1500]`, and with 5 m plus 3 ms instead of 2 m plus 1 ms. Keep the baseline direct-fit set fixed for these sensitivities. Also allow direct or surface picks independently at every retained receiver by lowering the direct nominal arrival lower endpoint by twice that receiver's nominal depth.

For the arbitrary-association secondary test, locally sort the two observed arrivals at each receiver. Keep only receivers where `floor(c_min*gap) > 2W + 2*nominal_depth`. Under a reply these receivers force distinct emissions in initiating-then-response order. Require at least two forced receivers, rerun the surface-relaxed test on the sorted rows, and count direction exclusions and forced-row inconsistencies. Apply standard and combined `[1450,1500]`, 5 m, 3 ms scenarios. This is a sufficient exclusion only; other cases remain unresolved.

## 8. Controls, reporting and verdict

- Run shifted-channel decoys from Section 4 and report their full candidate and exclusion counts.
- Report each date separately, the largest segment/track group, and greedy non-reuse of source rows in table order. Multiple pairs are not independent trials; there is no p-value or animal-level confidence interval.
- Test artificial common and opposite orders, a same-source case, exact equality at the travel boundary, constructive causal replies and every direct/surface path assignment on a three-receiver artificial array. Include an artificial reversal caused only by local misassociation.
- The primary denominator and all exclusions are deterministic panel counts. Publish only aggregate counts and checksums, not original coordinates, event times, row identifiers, waveforms or individual field examples.

**Underpowered/inconclusive if any holds:**

1. fewer than two dates with at least 10 fitted strict common-order pairs each, or fewer than 30 such pairs summed over the dates meeting that floor;
2. combined decoy candidate pairs are at least 5% of real candidate pairs;
3. a rational checker rejects the primary implementation's result or a constructively causal fit is excluded in its feasible direction.

**Pass:** the coverage and guard gates hold, and at least two dates each contribute at least one fitted strict common-order direct exclusion.

**Fail:** the coverage and guard gates hold, but zero or one date contributes such an exclusion.

Surface, speed, wide-error, reassignment and non-reused-row results are secondary and cannot convert a failed primary forecast into a pass. A pass establishes only a conditional physical counterexample on these segments. A fail does not prove replies occurred and does not rule out direct exclusions on other recordings.

## 9. Replay and independent check

From the repository root:

```sh
python3 -I -B experiments/channel-blind-arrival DATA > results.txt
```

`DATA` contains the three packed `.acd.f64` arrays named in [navigation.sha256](navigation.sha256). The program reads only A,C,D tracks and fetches only those audio channels by HTTP byte ranges from the pinned public archive. Stdout is redirected to aggregate `results.txt`; the program also writes decoded-audio SHA-256 receipts, per-date counts and a private working miss table outside the public input directory. No full HDF5 download, notebook, external pickle or credential is used.

A separately written checker must reconstruct at least one decisive field exclusion from the frozen inputs with exact rational arithmetic and verify every constructive causal example without importing the primary directional implementation. Any disagreement is reported and resolved before review. The independent calculation checks reproducibility, not biological independence; the three previously unscored segments supply the new observations.
