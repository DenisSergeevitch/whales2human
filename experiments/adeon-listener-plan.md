# Does a neighbor's foraging transition predict a 3D trajectory bend in a deep-foraging sperm whale?

Stage 4 (`LISTENER`) · pre-registered plan · 2026-12-21

Deep-foraging sperm whales (*Physeter macrocephalus*) emit high-source-level echolocation clicks (~225–236 dB re 1 µPa) audible to conspecifics across 1–6 km. When a spatially separated neighbor `A` (≥ 15° away in 3D direction of arrival) transitions from steady search clicking into prey capture — either via **abrupt click-rate acceleration** (`A_ACCEL`: target lock / creak entry) or **abrupt sustained silence** (`A_PAUSE`: terminal buzz falling below detection threshold + post-buzz pause) — eavesdropping / local-enhancement theory predicts that a simultaneously tracked listener `B` bends its 3D trajectory **toward `A`**, whereas spatial deconfliction / flank-spacing theory predicts `B` bends **away from `A`**, beyond `B`'s own past-only pre-cue trajectory.

This test introduces an independent multi-year 4-channel bottom-lander 3D array archive (**ADEON**, NOAA NCEI `doi:10.25921/0ysj-0c90`, `gs://noaa-passive-bioacoustic/adeon/`, deployments `ADEON3` and `ADEON4`) at its two deep continental-slope stations: Blake Escarpment (`BLE`, −868 m / −900 m) and Savannah Deep (`SAV`, −790 m / −814 m). No ADEON dates overlap any previously used Dominica (`S01/S06`), Bahamas, Hawaii (`S08`), or Norway (`S09/S23`) records.

## Prior inspection and spent development dates

Before freezing this plan, we inspected ADEON hardware/calibration documents (`ADEON_HW_Spec.pdf`, `ADEON_Calib_Guide.pdf`, `ADEON_Data_Processing_Specification_FINAL.pdf`), Figshare CTD bottom sound speeds (`10.6084/m9.figshare.7406672`), Figshare hourly marine-mammal presence spreadsheets (`10.6084/m9.figshare.16595684.v2`, Kowarski et al. `10.1111/mms.12962`), GCS JSON object listings (metadata only), and **five spent development dates** (11 FLACs total) used exclusively for array geometry calibration, species-filter design, multipath collapse, feasibility gating, and variance/power calibration:

| Split | Site | Deployment | Date (UTC) | Files touched | Purpose (spent — excluded from holdout) |
| --- | --- | --- | --- | --- | --- |
| Dev (deep) | `BLE` | `ADEON3` (`amar384`, −868 m) | `2019-04-16` | `AMAR384.20190416T{170618,174618,180618}Z.flac` | 6-DOF array calibration, species veto, multipath collapse, cue & kinematic noise calibration |
| Dev (deep) | `BLE` | `ADEON3` (`amar384`, −868 m) | `2019-11-02` | `AMAR384.20191102T{180618,184618}Z.flac` | Downslope Blake Escarpment check (`el < 0°`), dolphin burst audit, kinematic noise calibration |
| Dev (deep) | `SAV` | `ADEON3` (`amar509`, −790 m) | `2019-07-31` | `AMAR509.20190731T{160141,164141}Z.flac` | `SAV` geometry calibration, minke veto, Lloyd's mirror check, kinematic noise calibration |
| Dev (shallow) | `HAT` | `ADEON3` (`amar501`, −291 m) | `2019-03-29` | `AMAR501.20190329T{200105,204105}Z.flac` | Shallow-site coda feasibility check (0 confirmed codas; excluded shallow sites) |
| Dev (shallow) | `VAC` | `ADEON3` (`amar510`, −212 m) | `2019-02-14` | `AMAR510.20190214T{150139,152139}Z.flac` | Shallow-site coda & multipath feasibility check (0 confirmed codas; excluded shallow sites) |

All five dates (`2019-02-14`, `2019-03-29`, `2019-04-16`, `2019-07-31`, `2019-11-02`) are permanently excluded from the holdout cohort. **Zero bytes of holdout audio have been downloaded or examined prior to freezing this plan and primary scorer.**

## Holdout cohort (selected strictly from metadata)

Holdout dates were selected deterministically from Column C (`Time(UTC)`) of the four deep-site hourly presence CSVs (`ADEON3_2018-11_{BLE,SAV}.csv`, `ADEON4_2019-10_{BLE,SAV}.csv`) and GCS JSON object listings before touching any holdout audio:

1. Exclude all five spent dates above.
2. Require `ValidatedSpermWhale == 1` (analyst-confirmed presence), `ValidatedMinkeWhale == 0`, `AutomatedMinkeWhale == 0`, and `ValidatedSeismic == 0` in the UTC hour.
3. **Site & deployment balance (`N = 26` unique independent UTC calendar dates: `13 BLE + 13 SAV`):**
   - `SAV` (`13` dates): all `5` untouched clean `ValidatedSpermWhale == 1` UTC dates in `ADEON3 SAV` (`amar509`) plus all `8` in `ADEON4 SAV` (`amar679`).
   - `BLE` (`13` dates): exclude any UTC date taken by `SAV` (`2019-06-16`), restrict to clean `ValidatedSpermWhale == 1` hours that also have `AutomatedSpermWhale == 1` (`P = 0.94` in `ADEON3`, `0.63` in `ADEON4`), assign late-Oct/Nov 2019 deployment-overlap dates exclusively to `ADEON4`, and pick `6` chronologically quantile-spaced dates from `ADEON3 BLE` (`amar384`) plus `7` from `ADEON4 BLE` (`amar705`).
4. **File rule:** On each selected UTC date, pick the earliest clean validated UTC hour (breaking ties in favor of `AutomatedSpermWhale == 1`) and select the **first 9-minute 4-channel 16 kHz / 24-bit FLAC** starting inside `[hour_start − 1 min, hour_start + 60 min)`. Never replace an empty or single-whale date after download.

This selects **26 independent UTC dates (26 nine-minute FLACs, 3.90 hours, 734.86 MB total)** spanning Nov 2018 – Nov 2020 while leaving **121 / 152 manually validated sperm-whale dates** and **740 / 771 total archive calendar dates (96.0%)** completely untouched for future holdouts.

| Date (UTC) | Dep | Site | AMAR | Depth (m) | `c` (m/s) | Validated UTC Hour | AutoSW | Selected 9-min FLAC | Size (MB) |
| --- | --- | --- | --- | ---: | ---: | --- | ---: | --- | ---: |
| `2018-11-29` | `ADEON3` | `BLE` | `amar384` | 868 | 1494.2 | `2018-11-29T06:56:00Z` | 1 | `AMAR384.20181129T070618Z.flac` | 31.55 |
| `2018-12-18` | `ADEON3` | `BLE` | `amar384` | 868 | 1494.2 | `2018-12-18T20:56:00Z` | 1 | `AMAR384.20181218T210618Z.flac` | 29.51 |
| `2019-01-30` | `ADEON3` | `BLE` | `amar384` | 868 | 1494.2 | `2019-01-30T22:56:00Z` | 1 | `AMAR384.20190130T230618Z.flac` | 31.76 |
| `2019-02-21` | `ADEON3` | `BLE` | `amar384` | 868 | 1494.2 | `2019-02-21T00:56:00Z` | 1 | `AMAR384.20190221T010618Z.flac` | 36.69 |
| `2019-08-26` | `ADEON3` | `BLE` | `amar384` | 868 | 1494.2 | `2019-08-26T04:56:00Z` | 1 | `AMAR384.20190826T050618Z.flac` | 28.06 |
| `2019-10-15` | `ADEON3` | `BLE` | `amar384` | 868 | 1494.2 | `2019-10-15T22:56:00Z` | 1 | `AMAR384.20191015T230618Z.flac` | 25.51 |
| `2019-10-30` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2019-10-30T09:57:00Z` | 1 | `AMAR705.20191030T095956Z.flac` | 30.60 |
| `2019-11-05` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2019-11-05T17:57:00Z` | 1 | `AMAR705.20191105T175958Z.flac` | 26.50 |
| `2020-04-14` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2020-04-14T08:57:00Z` | 1 | `AMAR705.20200414T085958Z.flac` | 34.28 |
| `2020-06-08` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2020-06-08T21:57:00Z` | 1 | `AMAR705.20200608T215958Z.flac` | 23.08 |
| `2020-06-15` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2020-06-15T17:57:00Z` | 1 | `AMAR705.20200615T175956Z.flac` | 25.88 |
| `2020-08-16` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2020-08-16T16:57:00Z` | 1 | `AMAR705.20200816T165956Z.flac` | 28.32 |
| `2020-10-24` | `ADEON4` | `BLE` | `amar705` | 900 | 1494.2 | `2020-10-24T08:57:00Z` | 1 | `AMAR705.20201024T085956Z.flac` | 26.27 |
| `2019-04-17` | `ADEON3` | `SAV` | `amar509` | 790 | 1488.1 | `2019-04-17T15:52:00Z` | 0 | `AMAR509.20190417T160141Z.flac` | 20.40 |
| `2019-04-30` | `ADEON3` | `SAV` | `amar509` | 790 | 1488.1 | `2019-04-30T12:52:00Z` | 0 | `AMAR509.20190430T130141Z.flac` | 20.15 |
| `2019-05-01` | `ADEON3` | `SAV` | `amar509` | 790 | 1488.1 | `2019-05-01T02:52:00Z` | 1 | `AMAR509.20190501T030141Z.flac` | 23.16 |
| `2019-06-07` | `ADEON3` | `SAV` | `amar509` | 790 | 1488.1 | `2019-06-07T17:52:00Z` | 1 | `AMAR509.20190607T180141Z.flac` | 33.07 |
| `2019-06-16` | `ADEON3` | `SAV` | `amar509` | 790 | 1488.1 | `2019-06-16T07:52:00Z` | 1 | `AMAR509.20190616T080141Z.flac` | 21.09 |
| `2020-01-12` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-01-12T20:53:00Z` | 1 | `AMAR679.20200112T205359Z.flac` | 33.86 |
| `2020-04-02` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-04-02T05:53:00Z` | 1 | `AMAR679.20200402T055401Z.flac` | 33.74 |
| `2020-04-12` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-04-12T02:53:00Z` | 1 | `AMAR679.20200412T025401Z.flac` | 28.38 |
| `2020-05-03` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-05-03T07:53:00Z` | 1 | `AMAR679.20200503T075401Z.flac` | 22.48 |
| `2020-05-16` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-05-16T00:53:00Z` | 1 | `AMAR679.20200516T005359Z.flac` | 32.04 |
| `2020-06-22` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-06-22T19:53:00Z` | 1 | `AMAR679.20200622T195401Z.flac` | 28.91 |
| `2020-09-28` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-09-28T21:53:00Z` | 0 | `AMAR679.20200928T215401Z.flac` | 23.60 |
| `2020-11-02` | `ADEON4` | `SAV` | `amar679` | 814 | 1488.1 | `2020-11-02T10:53:00Z` | 1 | `AMAR679.20201102T105359Z.flac` | 36.00 |

*(Note: `2019-04-30` and `2019-05-01` are 14 hours apart; a mandatory sensitivity check drops `2019-05-01` to confirm independence. GCS root prefix is `https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/{ble,sav}/adeon_{ble,sav}_{amar}.1-2-3-4.16/audio/`.)*

## Frozen acoustic pipeline and hardware locks

1. **Decoding & SHA-256:** Read 4-ch 16 kHz / 24-bit FLACs directly via `soundfile.read(..., dtype="float32")` (verified bit-exact against `flac -dc`: `max_abs_diff = 0.0`, `r = 1.0000000` on all 4 channels). Verify SHA-256 against the pinned checksum file before processing.
2. **4-Channel Detection & Sub-Sample TDOA:** Bandpass 4th-order zero-phase Butterworth `2.0–7.5 kHz`. Detect peaks on `Ch1` (index `0`, top vertical mast) ≥ `8.0 dB` above 2.0 s blockwise median+MAD Hilbert envelope (`12 ms` refractory). Across all 6 channel pairs in `±4.0 ms` (`128`-sample) Hanning windows (`±0.85 ms` lag search, `16×` FFT interpolation + parabolic peak), compute band-limited GCC-PHAT (`tau_phat`), waveform NCC (`WavR`, `tau_wav`), Hilbert envelope NCC (`EnvR`), and 4-triangle cyclic closure `clos`. Retain coherent 4-ch arrivals with `min_ch_SNR >= 6.0 dB`, `min_EnvR >= 0.70`, `min_WavR >= 0.45`, `clos <= 30 µs`, `|tau_phat - tau_wav| <= 80 µs`, and `max |tau_phat| <= 0.55 ms`.
3. **Per-Deployment 6-DOF Orthogonal-Triad Calibration:** Operational `ADEON3` and `ADEON4` bottom landers carry a ~50 cm right-angle orthogonal triad (`Ch3` corner `(0,0,0)`, `Ch1` top mast `+Z`, `Ch2`/`Ch4` orthogonal horizontal arms `+X/+Y`) rather than the 2017 prototype 58.9 cm equilateral tetrahedron, and carry no internal compass (making relative azimuths `Δaz`, angular velocities, and elevations `el` compass-invariant). For each deployment (`amar384`, `amar705`, `amar509`, `amar679`), pool high-SNR clicks (`min_SNR >= 12 dB`, `min_EnvR >= 0.78`, `min_WavR >= 0.50`, `clos <= 25 µs`), fit the unconstrained 6-DOF TDOA ellipsoid across all 4 candidate corners, and verify:
   - `Ch3` (index `2`) has minimum orthogonal leg-length dispersion (`CV < 6.0%`), `L_eff ∈ [0.44, 0.56] m`, inter-arm angles `∈ [80°, 100°]`, and `Ch1` (index `0`) is physically above `Ch3` facing the water column (`p95(τ_13) >= +0.10 ms` and upper-hemisphere asymmetry `p95(τ_13) + p05(τ_13) >= +0.05 ms`, which remains robust even when seaward Blake Escarpment tracks arrive at `el < 0°`). Any deployment violating these bounds aborts calibration loudly.
   - Invert 3D unit bearing `u` via 6-pair least squares using that deployment's `L_eff` and site `c`, enforcing `||u|| ∈ [0.88, 1.12]` and 6-pair fit RMS `<= 25 µs`.
4. **Non-Chaining Multipath Collapse (`D/S/SBS`):** Track clicks causally in 3D (`max_dt = 10.0 s`, `max_ang = 6.5°`), keeping tracks with `>= 20` clicks. Sort tracks by click count descending; merge a track into an existing whale cluster **only** if within `10.0°` of that cluster's anchor azimuth (no transitive chaining) OR within `16.0°` azimuth AND time-locked as a multipath echo (`>= 10` paired arrivals at lag `25–1150 ms` with `>= 5×` histogram enrichment). Within each whale cluster, select the direct-arrival track as the lowest-elevation member with `>= 25%` of the cluster's max click count.
5. **Deterministic Full-Band (`50 Hz–7.8 kHz`) Uniform-Track Species Filter:** Evaluate uniformly across up to `120` evenly spaced clicks spanning the **entire** direct track (zero first-20 bias) relative to the file's quiet-floor PSD (`P_floor`, 20th percentile of 400 evenly spaced 512-sample Hanning blocks across the recording). Using per-frequency 75th-percentile (`P_p75`) and median (`P_med`) PSD plus median 1.5–7.5 kHz envelope `FWHM` (25 evenly spaced clicks):
   - **Minke veto:** `(SNR_p75(200–500 Hz) > SNR_p75(500–2000 Hz) + 3.5 dB AND SNR_p75(200–500 Hz) >= 10.0 dB)` OR `(SNR_med(200–500 Hz) > SNR_med(500–2000 Hz) + 3.5 dB AND SNR_med(200–500 Hz) >= 9.0 dB)` OR `(exc_p75(200–500 Hz) > 10 × exc_p75(2–4.5 kHz) AND SNR_p75(200–500 Hz) >= 11.0 dB)`.
   - **HF Delphinid veto (Wenz-slope immune):** `FWHM_med < 0.55 ms` OR `(exc_ratio_p75(1–4.5 kHz / 6.5–7.8 kHz) < +5.0 dB AND exc_ratio_med < +5.0 dB)`.
   - **Confirmed sperm whale (`SW`):** Passes both vetoes, `max(SNR_p75(500–2k), SNR_p75(2–4.5k)) >= 8.0 dB`, and `exc_ratio_p75(1–4.5 kHz / 6.5–7.8 kHz) >= +6.0 dB`. No manual overrides; all vetoed tracks are logged by reason.
6. **Dual Shift Audio Placebos:** Run BOTH `+1.037 s` single-channel shift (`Ch4`) AND multi-channel staggered shift (`Ch2 +1.037 s`, `Ch3 +2.173 s`, `Ch4 +3.419 s`) through the exact same pipeline, verifying `>= 99%` 3D click collapse and `0` surviving confirmed `SW` tracks / `0` Stage 4 events.

## Freeze the opportunities, cue, outcome and past-only baseline

- **Acoustic cue (`A_FORAGE_CUE = A_ACCEL ∪ A_PAUSE`) on confirmed `SW` whale `A`'s direct track** (30 s refractory per subtype on `A`):
  - `A_ACCEL` (beam-sweep-immune click-rate acceleration): 6 consecutive prior ICIs with `max <= 2.5 s`, `median ∈ [0.40, 1.50] s`, `IQR <= 0.35 × median`, followed immediately by 3 consecutive ICIs with `mean <= 0.72 × median` and `max <= 0.85 × median`. Causal decision time `t0` = arrival time of the 3rd accelerated click.
  - `A_PAUSE` (foraging cessation / buzz-pause proxy): `>= 6` clicks in `[t_last − 10.0 s, t_last]` followed by `>= 8.0 s` silence on `A`'s direct track. Causal decision time `t0 = t_last + 8.0 s`.
- **Single-lander acoustic travel-time causality:** Let `L` be the lander, `A` the caller, and `B` the listener. A click emitted by `A` at `t_emit_A` reaches `L` at `t0 = t_emit_A + |AL|/c` and reaches `B` at `t_hear_B = t_emit_A + |AB|/c`. Any physical response by `B` at `t_resp >= t_hear_B` arrives at `L` at `t_arr_B = t_resp + |BL|/c >= t_emit_A + (|AB| + |BL|)/c >= t0` by the **Euclidean triangle inequality** (`|AB| + |BL| >= |AL|`). Therefore `[t0 − W, t0]` is strictly pre-response with zero causal leakage. Because `(|AB| + |BL| − |AL|)/c` can delay arrival of `B`'s response by ~0.5–3 s, we also run a mandatory `+3.0 s` guard-band check (`[t0 + 3 s, t0 + 33 s]`) and an exact `t_emit` check on the Lloyd's mirror subset where `(r, z)` are solved.
- **Horizon & recipient eligibility (`W = 30.0 s`):**
  - Require `t0 ∈ [32.0 s, dur − 32.0 s]`.
  - Caller causal bearing `u_A(t0)`: unit-normalized mean of `A`'s last up to 5 clicks in `[t0 − 20.0 s, t0]` (requiring `>= 2` clicks for observed cues; under circular time shifts when `A` is silent at shifted `t_eval`, use `A`'s track-median unit bearing).
  - For each distinct confirmed `SW` whale `B != A`: require `>= 10` clicks and `>= 19.5 s` (`0.65 W`) temporal span in `[t0 − W, t0]` AND `>= 10` clicks and `>= 19.5 s` span in `(t0, t0 + W]`.
  - Compute `B`'s past-only reference bearing `u_ref` from `B`'s last 5 clicks in `[t0 − W, t0]` and require 3D angular separation `arccos(u_A(t0) · u_ref) >= 15.0°`.
  - Enforce **non-overlapping outcome windows per listener `B`**: process cues chronologically; after scoring `(A -> B)` at `t0`, abstain on further cues for that same `B` for `30.0 s`. Count all abstentions by reason (`edge`, `sparse_pre`, `sparse_post`, `sep<15deg`, `refractory_B`).
- **3D kinematic outcome and frozen past-only baseline:**
  - Project `B`'s pre- and post-window clicks onto the local orthonormal tangent plane `(e_az, e_el)` at `u_ref` (degrees) and estimate 3D angular velocities `v_pre` on `[t0 − W, t0]` and `v_post` on `(t0, t0 + W]` by exact **Theil-Sen pairwise median slope** (`deg/min`, 29.3% breakdown point).
  - Let `e_AB = normalize(u_A(t0) − (u_A(t0) · u_ref) u_ref)` be the unit tangent vector at `u_ref` pointing toward `A`. Define `y_pre = v_pre · e_AB` and `y_post = v_post · e_AB` (`deg/min`).
  - **Past-only baseline (`M0`):** `y_hat_0 = 0.20 × y_pre` (damped persistence coefficient `ρ = 0.20` frozen from dev dates where `r(y_pre, y_post) = 0.235`, `ρ_dev = 0.193`, cutting residual SD by 29.5% to `1.98 deg/min` with zero holdout fitting).
  - **Primary event residual:** `r = y_post − 0.20 × y_pre` (`deg/min`; `+` = bends toward `A`, `−` = bends away from `A`). Unlike unsigned maneuver magnitude `||v_post − v_pre||`, signed `r` is zero-mean under isotropic angular jitter and immune to shared vertical diving.

## Try to defeat it

Strongest competing explanations:
1. **Pre-existing movement already underway (`#244`):** `B` was already turning toward/away from `A` before `t0`. Defeated by four independent controls: (a) past-only `0.20 × y_pre` subtraction, (b) within-bout circular-shift mean subtraction, (c) **pre-cue symmetry control** (`[-W, 0]` vs `[0, +W]`), and (d) zero-shrinkage acceleration co-check (`a_twd = y_post − y_pre`, `ρ = 1.0`).
2. **Shared foraging patch / bathymetric drift / perspective curvature:** Constant-velocity whales curving gently in bearing space create identical drift at shifted times within the same bout; cancelled directly by the within-bout circular-shift null.
3. **Beam-sweep artifact in `A_PAUSE`:** `A` rotating its directional sonar beam off-axis can mimic a pause at the lander without `A` actually stopping. Tested directly by requiring the beam-sweep-immune `A_ACCEL` subgroup (where `A` remains actively detected throughout) to agree in sign with the primary effect.
4. **Multipath ghost whales or non-sperm-whale bursts (minke/delphinid):** Defeated by non-chaining multipath collapse, uniform-track full-band species vetoes, and dual audio shift placebos.
5. **Single-date outlier dominance or acoustic propagation lag:** Defeated by equal date weights, whole-date sign flips, leave-one-date-out deletion, `<= 35%` max single-date leverage bound, `+3 s` guard-band check, and Lloyd's mirror `t_emit` check.

### Primary score, inference and mandatory controls

- **Date-level aggregation (equal date weights):** For each eligible calendar date `d`, compute `R_obs(d) = mean(r_i on date d)`.
- **Within-bout circular-shift null (`K = 999`, NumPy `default_rng(42)`):** On each draw `k`, shift each file's cue times independently by `s ~ Uniform(45.0, dur − 45.0)` modulo `dur`, holding all 3D whale tracks fixed and re-applying identical eligibility and 30 s refractory rules to obtain `R_shift(d, k)` and equal-date mean `T_k = mean_d(R_shift(d, k))`.
- **Primary effect size:** `Δ_hat = mean_d(R_obs(d) − mean_k(R_shift(d, k)))` (`deg/min`).
- **Primary p-values (both two-sided):**
  - `p_shift = (1 + #{|T_k − mean(T)| >= |T_obs − mean(T)|}) / 1000`
  - `p_date = (1 + #{|mean(s_d · Δ_d)| >= |mean(Δ_d)|}) / 10000` over `9,999` whole-date sign flips `s_d ∈ {−1, +1}` (`default_rng(43)`).
- **Mandatory co-checks:**
  1. **Pre-cue symmetry placebo:** Shift every cue by `−30 s` (`[t0 − 60, t0 − 30]` predicting `[t0 − 30, t0]`) to get `Δ_pre` and paired `Δ_diff = Δ_obs − Δ_pre` (`p_pre_diff`, two-sided whole-date sign-flip).
  2. **Zero-shrinkage acceleration (`ρ = 1.0`):** `a_twd = y_post − y_pre` shift-adjusted mean & `p_shift_acc`.
  3. **Leave-One-Date-Out (`LODO`) forecast skill:** On each held-out date `d`, predict `y_post` with `M0 = 0.20 × y_pre` vs `M1 = 0.20 × y_pre + α_(−d)` where `α_(−d)` is the shift-adjusted mean of the other `N − 1` dates; report date-equal `MSE` and `MAE` savings (`M0 − M1`).
  4. **Stability & leverage:** Report every date `d`, leave-one-date-out range of `Δ_hat`, and max single-date contribution `max_d(Δ_d · sign(Δ_hat)) / |Σ_d Δ_d|`.
  5. **Propagation guard band (`[t0 + 3 s, t0 + 33 s]`)** and **adjacent-date sensitivity** (dropping `2019-05-01`).
- **Secondary / diagnostic readouts (cannot overturn a primary `FAIL`):**
  1. Subgroup splits: `A_ACCEL`-only vs `A_PAUSE`-only; `BLE` vs `SAV`; `ADEON3` vs `ADEON4`.
  2. **Lloyd's mirror 3D depth-rate subset (`el_d >= +3°`, `el_surf_closure <= 1.0°`, `>= 6` echo pairs/half-window):** `Δ(dz_B/dt)` (`m/min`) and exact `t_emit = t_arr − R/c` causality verification (flat-bottom inversion strictly restricted to `el_d >= +3°`, excluding downslope Blake Escarpment arrivals `el_d < +3°`).
  3. Unsigned 3D maneuver magnitude `||v_post − v_pre||` (checked alongside click-count/jitter differences) and listener vocal pace shift `ΔICI_B`.

### Unambiguous verdict rules (`PASS` / `FAIL` / `INCONCLUSIVE`)

- **Coverage gate (required before interpreting `PASS` or `FAIL`):** `>= 12` scored holdout dates (`>= 4` on `BLE` AND `>= 4` on `SAV`), `>= 100` total non-overlapping holdout events, per-deployment 6-DOF calibration passing on every deployment with scored events, and dual audio shift placebos yielding `>= 99%` 3D click collapse and `0` surviving confirmed `SW` tracks / `0` events. Otherwise **`INCONCLUSIVE (coverage gap)`**.
- **`PASS`:** Coverage gate passes AND ALL of:
  1. `|Δ_hat| >= 0.35 deg/min` (≥ ~12° course bend at 2.5 km range),
  2. `p_shift <= 0.05` AND `p_date <= 0.05` (two-sided),
  3. Pre-cue symmetry passes: `|Δ_hat| > |Δ_pre|` AND `p_pre_diff <= 0.05` with `sign(Δ_diff) == sign(Δ_hat)`,
  4. Zero-shrinkage `a_twd` (`ρ = 1.0`) agrees in sign with `Δ_hat` and achieves `p_shift_acc <= 0.05`,
  5. Positive `LODO` out-of-sample `MSE` gain (`MSE(M0) − MSE(M1) > 0`),
  6. Same sign of `Δ_hat` after deleting any single date AND max single-date contribution `<= 35%`,
  7. Consistent sign across `BLE` and `SAV`, and consistent sign in the beam-sweep-immune `A_ACCEL` subgroup.
- **`FAIL`:** Coverage gate passes AND (`p_shift > 0.05` OR `p_date > 0.05` OR `|Δ_hat| < 0.35 deg/min` OR pre-cue symmetry fails `|Δ_hat| <= |Δ_pre|`).
- **`INCONCLUSIVE`:** Coverage gate fails, OR primary permutation & symmetry pass but stability (`> 35%` single-date leverage or LODO sign flip), `LODO` skill, site consistency, or `A_ACCEL` consistency fails.

## Replay target

Run from the repository root with Python 3.12, NumPy, SciPy, and SoundFile, with external FLAC audio kept outside the checkout:

```sh
python3 -I experiments/adeon_listener.py --selftest
python3 -I experiments/adeon_listener.py --power-check
python3 -I experiments/adeon_listener.py --dev "$DEV_AUDIO_DIR" --placebo
python3 -I experiments/adeon_listener.py --holdout "$HOLDOUT_AUDIO_DIR" --sha256 experiments/adeon-listener.sha256 --placebo --details
```

No cutoff search or date substitution is permitted after downloading holdout audio. Retain negative results honestly.
