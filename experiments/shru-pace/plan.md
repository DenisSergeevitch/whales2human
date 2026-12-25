# Frozen Plan: Gulf of Mexico SHRU Vertical-Array Foraging Listener Test

Date: 2026-12-24 · Owner: `@QuiltyVal` · Track: `[NEW]` (rename to `T-<PR>` after draft PR creation)
Parent tracks: [T01](../../theories/current/dive-intention.md), [T-1522](../../discoveries/group-keeps-course.md), [T-1060](../../theories/failed/adeon-3d-listener.md), [T-339](../../theories/failed/buzz-copy.md).

## 1. Scientific Question & Competing Explanations

**Question (Stage 4 · LISTENER):** On continuous ~3.8-hour 4-channel 100 m vertical hydrophone arrays in the northern Gulf of Mexico (WHOI/BOEM NGoMexPAM, `SHRU_2018` and `SHRU_2019`, Mississippi Canyon and adjacent Slope ~49 km apart), when one foraging sperm whale **A** changes its clicking pace (`Δ log ICI_A(t−1→t)`), pauses clicking, or accelerates toward a pursuit, does a simultaneously clicking whale **B** at a distinct vertical elevation (`|Δ sin θ| ≥ 0.06`, echo-vetoed) change its **next-minute click pace** (`Δ log ICI_B(t→t+1)`) or steer vertically toward **A**'s elevation — **beyond B's own prior pace, trend, elevation, and vertical velocity**?

Two competing explanations make different predictions:
- **H1 (Direct acoustic response / eavesdropping):** `A`'s past-to-present pace change `Δ log ICI_A(t−1→t)` predicts `B`'s future pace change `Δ log ICI_B(t→t+1)` (starting after a `+5 s` propagation guard, covering up to 7.5 km at `1500 m/s`), and **forward prediction beats anti-causal future `A` (`t+1→t+2`)**, within-file circular shifts (`≥ 15 min`), and simultaneous 49-km cross-mooring decoys. Under H1, `B` may also steer vertically toward `A`'s elevation when `A` accelerates sharply.
- **H0 (Shared prey layer / shared foraging state / common drift / mooring tilt):** Simultaneous whales share a slowly varying pace and depth/elevation (producing positive contemporaneous correlation `P4`, similar to Atlantic `ADEON` and Gulf of Maine), **but** after conditioning on `B`'s own prior state and trend, `A`'s change adds no forward forecast skill beyond `0`, does not beat anti-causal future `A`, circular shifts, or cross-mooring same-UTC-minute decoys, and produces no directional vertical steering toward `A`.

## 2. Closest Prior Work & Encounter Overlap

- **Closest results:**
  - [T-1254](../../discoveries/shared-course.md) / [T-1257](../../discoveries/shared-depth.md) / [T-1522](../../discoveries/group-keeps-course.md) (`@abarsegov`, Atlantic `ADEON` Blake Escarpment 2017–2020): whales share course and depth; neighbours add `+0.01` (`−0.03` to `+0.06`) beyond a pooled course, and neighbour depth failed to predict next 2-min vertical speed (`+0.04`, `p = 0.26`). Explicitly left open: *"We used where the clicks came from, not what they were."*
  - Open `#1978`, `#2022`, `#2388` (`@abarsegov`, Atlantic Blake Escarpment & Gulf of Maine): whales heard within hours share a click pace; a neighbour's *present* pace added nothing measurable to forecasting a whale's next pace.
  - [T-1060](../../theories/failed/adeon-3d-listener.md) (`@rskvazh`, Atlantic `ADEON` 9-min clips): `A`'s 3-click speedup / 8-s pause did not predict `B`'s 3D angular turn over 30 s (`−0.16 deg/min`, CI `−0.91` to `+0.58`), limited by duty cycle and `n=1` dates.
  - [T-1152](../../theories/current/adeon-onsets.md) (`@weals-theater`, Atlantic `ADEON`): 3-click acceleration onset test had only 2 observable test exposures.
  - Open `#2061` (`@kateryna-che`, `ADEON`): companion did not swim toward buzz depth in the next minute (`+0.15 m`).
  - [T-339](../../theories/failed/buzz-copy.md) (`@ildarshidullin-png`, Norway tags): minute-to-minute buzz co-occurrence (`+2.65` pp, `p = .005`) failed its frozen lead rule because the symmetric reversed score was `+2.47` pp.
- **What observation separates the explanations:** Asymmetric forward prediction `Δ log ICI_A(t−1→t) → Δ log ICI_B(t→t+1)` with **B** held fixed, compared against anti-causal future `Δ log ICI_A(t+1→t+2)` (non-overlapping with `w_curr`), within-file circular shift (`≥ 15 min`), and simultaneous 49-km cross-mooring decoys (`Canyon` vs `Slope`), on **continuous ~3.8-hour** recordings from a **different ocean basin and population** (Gulf of Mexico vs Atlantic).
- **Shared encounters:**
  - Gulf of Mexico `SHRU`: zero prior `whales2human` foraging-coordination PRs. Only [T-1812](../../theories/failed/gulf-receiver.md) (`#1812`) inspected 292 s of `SHRU_2018_0709_083719.flac` (`2018-07-09`, excluded here ±1 day). Issue `#1062` noted sperm whale clicks and codas in `SHRU_2018_0707_065929.flac` (`2018-07-07`, placed strictly in `dev` and excluded from all holdout panels ±1 day).
  - Shipboard playback dates `2018-05-22` and `2018-05-23` (from WHOI 2018 report Table 5) are excluded ±1 day.
  - **Atlantic cross-ocean check (`atlantic_files.csv`):** Reuses 12 `ADEON3`/`ADEON4` files (`BLE`, `WIL`, `JAX`) from `T-1152`'s calibrated manifest for a *new* minute-level `Δ log ICI` endpoint. Explicitly labeled **reused recordings / cross-ocean exploratory check**, NOT unseen holdouts.

## 3. Data Splits (Frozen Before Reading Any Holdout Audio)

Deterministic manifest: [`files.csv`](files.csv) (59 files, 32.96 GB streamed and deleted immediately after feature extraction; zero raw audio committed).

| Panel | Deployment | Files (UTC Dates) | Date Rule | Role |
| --- | --- | ---: | --- | --- |
| `dev` | `canyon_2018` | 1 (`2018-07-07`) | `SHRU_2018_0707_065929.flac` (already noted in `#1062`) | Pipeline sanity & placebo check only; excluded from all test scores |
| `panel1_canyon2018` | `canyon_2018` | 14 (`2018-05-25 .. 2018-10-22`) | Evenly spaced, `size >= 350 MB`, first qualifying file/day, `>= 2 d` from `05-22, 05-23, 07-07, 07-09` | Holdout Panel 1 (Summer 2018, Canyon) |
| `panel2_canyon2019` | `canyon_2019` | 16 (`2019-09-20 .. 2020-02-04`) | Evenly spaced, `size >= 350 MB`, `>= 2 d` from endpoints | Holdout Panel 2 (Primary Cross-Year & Cross-Season, CSAC drift `33 µs`) |
| `panel3_slope2019` | `slope_2019` | 16 (`2019-09-23 .. 2020-02-11`) | Evenly spaced, `size >= 350 MB`, `>= 2 d` from endpoints, `>= 3 d` from EVERY `panel2` date | Holdout Panel 3 (Cross-Site 49 km away, zero date overlap with `panel2`) |
| `cross_slope2019` | `slope_2019` | 6 (matching `panel2` idx `[0,3,6,9,12,15]`) | Maximal UTC overlap (`>= 7200 s`) with `panel2_canyon2019` | **Control only:** 49-km simultaneous cross-mooring decoy |
| `panel4_slope2018` | `slope_2018` | 6 (`2018-05-25 .. 2018-07-26`) | Evenly spaced, `size >= 200 MB`, `>= 2 d` from `ex18` | Secondary hardware-caveat sensitivity (`Ch3` −20 dB, 51 ms drift) |

Note on `NGoMexPAM_SHRU_2018_Canyon.json`: `DEPLOY_LAT`/`DEPLOY_LON` are swapped in the JSON (documented in `#1812`); true WHOI report coordinates are `28°24.59'N, 89°47.06'W` (Canyon) and `28°31.52'N, 89°17.92'W` (Slope), ~49 km apart. Note that vertical arrays (`z = [175, 200, 250, 275] m`, `dz = [0, 25, 75, 100] m`) have CSAC atomic clocks (`0.8 ms`, `33 µs`, `−2.75 ms`, `51 ms` over 6 months) and Stablemoor buoys (minimal blow-down on Canyon 2018, Canyon 2019, and Slope 2019).

## 4. Exact Signal Processing, Tracking & Echo-Veto Rules

Every rule and constant below is fixed before examining any holdout audio:

1. **Decoding & filtering (`extract.py`):**
   - Native rate `sr = 9766 Hz`, 4 channels, 16-bit FLAC (read directly via `soundfile`). Compute SHA-256 and check GCS base64 MD5.
   - Process in non-overlapping `300 s` blocks. Discard trailing blocks `< 10 s`.
   - Sperm whale band: 4th-order Butterworth bandpass `2000–4600 Hz`, zero-phase `sosfiltfilt`. (Nyquist `4883 Hz`.)
   - Envelope: 7-sample (`0.72 ms`) moving RMS of bandpassed waveform.
   - Blockwise noise floor per channel: `med = median(env[::16])`, `mad = 1.4826 * median(|env[::16] - med|)`. Trigger threshold: `med + 6.5 * mad`. Peak refractory: `18 ms`.
   - Plane-wave association (`z = [0, 25, 75, 100] m`, `c = 1500 m/s`): for each `Ch0` peak, consider `Ch3` peaks within `±72 ms`, predict `Ch1` at `t0 + 0.25 * d03` and `Ch2` at `t0 + 0.75 * d03`, require nearest `Ch1` and `Ch2` peaks within `±2.0 ms`, least-squares `sin_el = (z · τ) * c / (z · z)`. Keep best-fitting match with `|sin_el| <= 0.85` and `rms_ms = 1000 * sqrt(mean((τ - z * sin_el / c)^2)) <= 0.85 ms`.
   - Note: `sin_el > 0` means sound arrives at `Ch0` (175 m, shallower) first (from above / shallow / surface reflection); `sin_el < 0` means sound arrives at `Ch3` (275 m, deeper) first (strictly below array midpoint, physically impossible for a surface reflection).
   - Spectral ratio on `Ch0` (64-sample Hanning window around click peak): `hilo_db = 10 * log10((E[3200..4650] + 1e-18) / (E[1900..3200] + 1e-18))`.
   - Low-frequency airgun monitor on `Ch0`: 4th-order Butterworth bandpass `20–200 Hz`, peaks `> 8 * median(|lf[::16]|)` separated by `>= 4 s`. Flag block as `high_airgun = 1` if rate `>= 3.0 peaks/min`.
   - **Channel-shift placebo (`--placebo`):** shift `Ch3` by `+1.037 s` (10,127 samples) circularly within each 300-s block before association; require `>= 99%` collapse in coherent plane-wave clicks and `0` passing sperm-whale tracks.

2. **Online causal elevation tracking (`extract.py`):**
   - Process clicks in strict chronological order (no lookahead, no post-hoc stitcher).
   - Assign click to the nearest active track with `dt <= 12.0 s` and `|sin_el - track_ema| <= 0.020`; update `track_ema = 0.85 * track_ema + 0.15 * sin_el`. Otherwise start a new track.
   - **Track-level sperm-whale filter** (excludes dolphins/fast clickers, isolated transients, and airguns):
     - `duration >= 120 s`
     - `clicks >= 40`
     - `0.25 <= median_ICI <= 1.80 s` (computed on click gaps in `[0.04, 4.0] s`)
     - `median_hilo_db <= -5.0 dB`
   - **Pairwise multipath echo veto** (catches both surface and bottom bounces):
     - For every pair of passing tracks `(i, j)` in a file overlapping by `>= 60 s`, examine non-overlapping `60 s` bins where both have `>= 10` clicks. Build a `4 ms` histogram of `t_j - t_i` in `[-500, +500] ms` (`250` bins).
     - Veto the pair `(i, j)` for the entire file if in **any** 60-s bin the peak count is `>= 10` AND `peak >= 5.0 * max(mean_bin, 0.25)`, OR if across pooled overlapping bins the peak count is `>= 20` AND `peak >= 4.0 * max(mean_bin, 0.5)`.
   - **Exported derived minute grid (`tracks-minute.csv`):** for every passing track and every non-overlapping `60 s` UTC-aligned minute bin (aligned to integer multiples of 60 s from `epoch_utc`), store:
     `panel, deployment, date, file, epoch_min, track_id, n_clicks, n_valid_ici, med_log_ici, sin_el_med, sin_el_iqr, med_snr, med_hilo_db, last_click_offset_s, max_gap_s, high_airgun, lf_rate_pm, rms_ms_med`.
     A valid ICI is a within-track inter-click interval in `[0.15, 2.50] s`.

## 5. Exact Forecast Windows, Models, Controls & Decision Rules

All scoring operates on the strictly causal `60 s` UTC minute grid (plus the `+5 s` propagation guard applied directly via `guard_s = 5.0` during minute aggregation: for each integer minute index `m` covering `[t0 - 60, t0)`, the target bin `m_next` is aggregated over `[t0 + 5, t0 + 65)` — zero clicks from `[t0, t0 + 5)` enter any target metric!).

- **Qualification for pair `(A, B)` at decision time `t0` (end of minute `m`):**
  - `A` and `B` are distinct passing tracks in the same file, **not** echo-vetoed, with `|sin_el_A(m) - sin_el_B(m)| >= 0.06` (`~3.4°`, > 6× median angular residual).
  - For **P1 (Primary)**: `A` has `>= 12` valid ICIs in `m−1` and `m`; `B` has `>= 12` valid ICIs in `m−1`, `m`, and guarded `m_next`.
  - Anti-causal future control `A_fut`: additionally requires `A` to have `>= 12` valid ICIs in `m+1` (`[t0+5, t0+65)`) and `m+2` (`[t0+65, t0+125)`). Compare `r_fwd` and `r_fut` on the **exact same matched rows** as well as full rows!
  - Define:
    - `d_ici_A = med_log_ici_A(m) - med_log_ici_A(m-1)`
    - `d_ici_B_prev = med_log_ici_B(m) - med_log_ici_B(m-1)`
    - `d_ici_B_next = med_log_ici_B(m_next) - med_log_ici_B(m)` (outcome `y` for P1)
    - `d_ici_A_fut = med_log_ici_A(m+2) - med_log_ici_A(m+1)` (anti-causal control; zero overlap with `m−1, m`!)
- **Unit of inference:** UTC station-date. Only station-dates with `n >= 5` eligible `(A, B, m)` rows enter the primary **equal-date mean**. Also report pooled/event-weighted partial `r`, 10,000 station-date cluster bootstrap 95% CIs, leave-one-date-out (LODO) ridge regression (`λ = 1.0`) MSE saving (`M0 − M1` and `M0 − M2`), and drop-top-2-dates sensitivity.
- **Primary Test P1 (Stage 4 LISTENER):**
  - Baseline `M0` covariates: `[1, med_log_ici_B(m), d_ici_B_prev, sin_el_B(m), sin_el_B(m) - sin_el_B(m-1)]`.
  - `M1`: `M0 + d_ici_A`.
  - `M2`: `M0 + med_log_ici_A(m) + d_ici_A` (separates *level* vs *change*).
  - **Primary statistic:** `r_fwd =` equal-date mean of within-date partial correlation (or pooled partial `r` with station-date cluster bootstrap 95% CI, plus LODO `ΔMSE = MSE(M0) − MSE(M1)`). Primary verdict uses the **combined untouched holdout** `panel1_canyon2018 + panel2_canyon2019 + panel3_slope2019` (46 distinct dates; also reported separately for EVERY panel!).
  - **Controls (all required):**
    1. **Anti-causal future control:** `r_fut` (`d_ici_A_fut` predicting `d_ici_B_next | M0`) on matched rows; require `r_fwd - r_fut > 0` with cluster-bootstrap 95% CI `> 0`.
    2. **Within-file circular shift:** shift `A`'s minute sequence by a random offset `>= 15` minutes inside the same file (999 permutations); require one-sided `p_shift < 0.025`.
    3. **49-km simultaneous cross-mooring decoy (`panel2_canyon2019` vs `cross_slope2019`):** pair whale `A` at Canyon with whale `B` at Slope at the exact same UTC minutes (and vice versa). Require real within-mooring `r_fwd` to exceed cross-mooring `r_cross`.
    4. **Other-date decoy:** pair `B` on date `d` with `A` from a different date `d'` in the same panel.
    5. **Surface-reflection-free subset:** restrict BOTH `A` and `B` to `sin_el <= 0.0` (strictly below array midpoint 225 m — impossible for a surface reflection).
    6. **Low-airgun-only subset:** restrict to `high_airgun == 0` blocks.
    7. **Separation sensitivity:** `|Δ sin_el| >= 0.10` and `>= 0.15`.
    8. **Drop-top-2-dates** sensitivity: must keep sign!
- **Frozen Decision Rule for P1:**
  - **Underpowered / Inconclusive:** `< 8` scored station-dates (`n >= 5` rows) OR `< 200` total eligible rows across `panel1 + panel2 + panel3`, OR `95%` cluster-bootstrap CI straddles `0` and includes `+0.10` (cannot rule out moderate coupling).
  - **PASS (candidate listener signal — NOT yet "settled" until independent ocean replication & review):** Pooled partial `r_fwd > 0` with 95% cluster-bootstrap CI strictly `> 0`, LODO `ΔMSE > 0`, `r_fwd - r_fut` 95% CI `> 0`, `p_shift < 0.025`, beats 49-km cross-mooring decoy, keeps positive sign after dropping top-2 dates AND in `sin_el <= 0.0` subset AND in `>= 2` of 3 holdout panels (`panel1`, `panel2`, `panel3`).
  - **FAIL:** CI excludes `+0.10` OR fails any primary superiority gate (forward vs future, circular shift, cross-mooring decoy, or sign flips across panels / after dropping top-2 dates).
- **Secondary Tests (reported transparently, do not override P1):**
  - **P2 (Vertical Steering):** `y_steer = sign(sin_el_A(m) - sin_el_B(m)) * (sin_el_B(m_next) - sin_el_B(m))` predicted by `d_ici_A` (and `A` acceleration indicator `d_ici_A <= -0.15`), controlling for `[1, sin_el_B(m), d_el_B_prev, sin_el_A(m) - sin_el_B(m)]`. Includes mooring-tilt diagnostics: split `A > B` vs `A < B`, and contemporaneous `corr(d_el_A, d_el_B)`.
  - **P3 (Discrete Pause / Acceleration):**
    - `A_pause`: `A` active in `m-1` (`>= 12` ICIs) and ends `>= 25 s` silent before `t0` (`last_click_offset_s <= 35.0` in `m`), while `B` remains active in `m` (`>= 12` ICIs, proving non-masking!). Outcome: `B`'s `d_ici_B_next` and pause rate (`n_clicks < 5` in `m_next`) vs `B`'s ordinary minutes on the same track & date.
    - `A_accel`: `d_ici_A <= -0.15` (≥14% faster clicking). Outcome: `B`'s `d_ici_B_next` vs ordinary minutes.
  - **P4 (Cross-Region Baseline Replication):** Contemporaneous `corr(med_log_ici_A(m), med_log_ici_B(m))` and `corr(sin_el_A(m), sin_el_B(m))` vs 49-km cross-mooring same-UTC-minute pairs and other-date strangers. Compare directly against Atlantic `ADEON` / Gulf of Maine (`T-1257`, `T-1522`, `T-1978`, `T-2022`).
- **Cross-Ocean Check (`atlantic_check.py`):** Same `P1` forward-vs-future pace-change test on 12 calibrated Atlantic `ADEON3`/`ADEON4` 9-min recordings (`BLE`, `WIL`, `JAX`, reused from `T-1152`), using 30-s windows + `+3 s` propagation guard and 6-DOF tetrahedral bearing separation `>= 15°`. Reported separately as a cross-ocean check.

## 6. Note on Pre-Scoring Changes
- **2026-12-24 (before reading ANY holdout audio):** Three calibrations made strictly from the already-seen `dev` file (`SHRU_2018_0707_065929.flac`) and synthetic `--self-test`:
  1. **Tracker continuity (`extract.py`):** Relaxed `TRK_MAX_DT_S` from `12.0 s` to `20.0 s` and `TRK_MAX_DSEL` from `0.020` to `0.025`, and `MIN_VALID_ICI` (`score.py`) from `12` to `8`, after `dev` showed only 13 passing tracks / 2 eligible `P1` rows at the initial tight settings versus 28 passing tracks (retaining `echo_vetoed_pairs` detection of both surface reflections!) at `20 s / 0.025`.
  2. **Multi-channel staggered placebo (`extract.py`):** Added staggered non-periodic shift (`Ch1 +0.413 s, Ch2 +1.197 s, Ch3 +2.731 s`) alongside `Ch3 +1.037 s` because `1.037 s` (~2 sperm-whale ICIs) left 13% random single-click coincidences (`0` passing tracks) in dense multi-whale `dev` audio.
  3. **Exact time-reversal symmetry & anti-causal future checks (`score.py`):** Synthetic `--self-test` verified two important properties before holdout scoring: (a) under zero-listening stationary AR(1) drift (`P4 ici_r = +0.683`), pooled `r_fwd` is small (`+0.048`), exact time-reversal satisfies `r_fwd ≈ r_rev` (CI contains `0`), while conditioning on `B`'s past (`M0`) can give a modest positive `r_fwd - r_fut` (`+0.049`); (b) under one-way `0 -> 1` copying, pooling both `(0 -> 1)` and `(1 -> 0)` cancels time-reversal asymmetry (the `T-339` role-swap identity). Therefore, we report **both** `p1_fwd_vs_fut` (gate, flagging that shared drift alone can reach `+0.05`) and `p1_time_reversal` (sanity check, plus per-ordered-pair `(A -> B)` vs `(B -> A)` asymmetry when any signal appears). Any claim of genuine acoustic listening requires **substantially** beating the shared-drift ceiling (`+0.05`–`+0.10`), beating circular shift (`p < 0.025`), beating the 49-km simultaneous cross-mooring decoy, and surviving `LODO`, `drop-top-2`, `sin_el <= 0.0`, and `>= 2/3` holdout panels.

## 7. Stage 2 Addendum (Frozen 2026-12-24 Before Downloading Stage 2 Audio)

- **Stage 1 outcome (preserved unchanged):** All 59 unscreened SHRU files (`files.csv`, `225+` hours, `59/59` MD5 verified, `rms_med = 0.276–0.524 ms`, staggered placebo `97.9–100.0%` collapse with `0` passing tracks on all 4 deployments) yielded only **`4` eligible `P1` rows on `1` date (`2018-09-19`)** across `panel1 + panel2 + panel3`, giving frozen verdict **`INCONCLUSIVE` (underpowered: 0 dates ≥ 5, 4 rows < 200)**. During Stage 1 extraction we fixed a critical decoder bug: `ffmpeg -ac 4` remixed `quad` FLACs and zeroed `Ch3`; removing `-ac 4` matches `soundfile` bit-exactly (`max_abs_diff = 0.00e+00`) with zero change to detection, tracking, or scoring constants.
- **Stage 2 Gulf of Mexico presence-screened panel (`stage2_files.csv`):** Because unscreened `00–04 UTC` SHRU files rarely contained two simultaneous sperm-whale foraging bouts, we select **16 disjoint `SHRU_2018_Canyon` dates** using **independent presence metadata** (`experiments/gulf-codas-minutes.csv`, single-channel `SRHGOM` Rockhopper S6 ~10 km away — zero SHRU tracks or outcomes). Exclusion rule: drop all Stage 1 `canyon_2018` dates and keep `>= 2` days from `2018-05-22`, `2018-05-23`, `2018-07-07`, and `2018-07-09`. Keep files `>= 350 MB` with overlapping `SRHGOM` `train >= 3`, pick the best file/day by `tot_clicks`, and greedily pick top **16** dates with `>= 2` days spacing. **Exact same frozen `extract.py` and `score.py` constants** (zero threshold tuning).
- **Stage 2 Atlantic cross-ocean dense panel (`atlantic_dense_files.csv`):** To avoid the low power of the 12 unscreened `T-1152` Atlantic files (3 active dates, `447` rows, `BLE:2020-07-06` = 80% weight), we deterministically pick the **top 16 distinct `BLE` dates** by `pair_windows` from `experiments/adeon/heading-recordings.csv` (`AMAR705` 2019–2020, reused explicitly for a *new* 30-s `Δ log ICI` endpoint, never claimed as unseen). Scored with upgraded `atlantic_check.py`: pairwise lag-lock echo veto (`4 ms` bins, `[-500, +500] ms`), `M0` own-history baseline, LODO ridge MSE saving, anti-causal future control, circular shift (`999` perms), cluster bootstrap (`5000` draws), and drop-top-2-dates.
- **Stage 2 verdict rules:** Same thresholds as §5 applied separately to `stage2_canyon2018` (with `panel1` reported pooled as a sensitivity line) and to `atlantic_dense_files.csv` (requiring `>= 6` dates with `>= 5` rows and `>= 200` rows, otherwise `INCONCLUSIVE`). Stage 1's `INCONCLUSIVE` result in `summary.json` stays untouched.

## 8. Post-Scoring Correction & Rule Alignment (2026-12-25)

Added after PR `#2634` review by `@DenisSergeevitch` (all rescored outcomes are **corrections after scoring**, with pre-correction numbers preserved in the report and git history `876884ddf`):

1. **Off-by-one target window fixed (`extract.py`, `score.py`, `atlantic_check.py`, `check.py`):**
   - `extract.py` / `atlantic_check.py` write row `m`'s guarded bin `g_*` over `[m*W + guard, (m+1)*W + guard)` (`W = 60 s, guard = 5 s` for Gulf SHRU; `W = 30 s, guard = 3 s` for Atlantic ADEON). For a decision at the end of bin `m` (`t0 = (m+1)*W`), the planned target `[t0 + guard, t0 + W + guard)` is row **`m + 1`**'s `g_*` columns — NOT row `m`'s.
   - Earlier code read row `m`'s `g_*`, overlapping 55/60 s (SHRU) and 27/30 s (ADEON) with the baseline. This affected `P1`, `P2`, `P3`, `cross_mooring_decoy`, `other_date_decoy`, `time_reversed_control`, and anti-causal future `A` (`m+2 - m+1`, now reading rows `m+2` and `m+1`'s `g_*`).
   - `score.py --self-test` now includes an end-to-end click-level test through `extract.summarize_minutes`: (a) planted next-minute copy (`n=608`, `dir 0→1=+0.9053, 1→0=+0.0305`), and (b) same-minute jump leak trap (`n=608`, `partial_r=-0.0071`).
2. **Single primary statistic:** **Pooled partial `r` with station-date cluster-bootstrap 95% CI** (`10,000` draws for SHRU, `5,000` for Atlantic). Equal-date mean partial `r` is reported as a secondary leverage check.
3. **Explicit numeric definitions replacing earlier prose in §§4–6:**
   - Threshold for *"substantially"* above the shared-drift ceiling (§6.3): **`pooled_r >= +0.10`** with 95% CI lower bound `> 0.0`, matched `fwd − fut` CI lower bound `> 0.0`, and `p_shift < 0.025`.
   - Revised placebo limit (superseding §4's `Ch3 +1.037 s >= 99%`): **non-periodic staggered shift `[0.413, 1.197, 2.731] s` collapses `>= 97%` of coherent clicks with `0` passing tracks** (`Ch3 +1.037 s` retained as a periodic-ICI diagnostic).
   - Active tracking & scoring constants (superseding initial §4–5 prose): `TRK_MAX_DT_S = 20.0 s`, `TRK_MAX_DSEL = 0.025`, `MIN_VALID_ICI = 8`.
4. **Verdict rule alignment (`score.py`):**
   - Stage 2 minimum rows aligned to **`200`** (`>= 6` dates `>= 5` rows and `>= 200` rows, matching §7).
   - CI straddling both `0.0` and `+0.10` returns **`INCONCLUSIVE`** (matching §5).
   - Missing 49-km cross-mooring decoy data (`cross_r is None`) never auto-passes `beats_cross`.
5. **Circular-shift span limitation disclosed explicitly:**
   - Plan §5 specifies `>= 15 min` shifts. In 9-min Atlantic `ADEON` files, tracks span at most **`8.5 min`**, so `atlantic_check.py` shifts within-track over `[L//4, L−L//4]` 30-s bins.
   - In Gulf `SHRU` Stage 2 (`102` rows), **`77/102` rows** come from `A` tracks spanning `< 30 min` (unable to take `>= 15 min` shifts), and only `25/102` rows satisfy `span >= 30 min` and `L >= 30` (`p_shift_strict15 = 1.0`). Both diagnostics are now exported directly in `shift_null`.
