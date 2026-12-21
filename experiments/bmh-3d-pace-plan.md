# Does a 3D-localized neighbor's pace shift predict another whale's next 10-second clicking pace?

[T02](../theories/current/shared-rhythm.md) · [F01](../theories/failed/rapid-invitation.md) · `@dreamdes7` · 2026-12-22

> **Pre-registration freeze:** Written and committed **before** downloading, decoding, or inspecting a single byte of audio from any of the 35 reserved test dates (70 ten-minute 7-channel FLAC files). Only official WhaleSonic metadata (`bottom_hydrophones.yaml`, `channels.yaml`, `recording_overview.xlsx`, `SHA256SUMS.txt`, `readme_bottom_hydrophones.pdf`) and three explicitly excluded development/calibration dates (`2023-12-19`, `2023-12-24`, `2023-12-28`) were examined to design and validate the 7-channel 3D localization method.

## 1. Scientific question and motivation

Previous Stage-4 (`LISTENER`) acoustic-coupling tests in this repository hit two structural ceilings:

1. **The 7-date DSWP ceiling** on Dominica paired DTAG codas (`S01`/`S06`/`S19A`), where 30+ tests recycle the same seven development dates and remain underpowered or confounded by single-tag role attribution.
2. **Array localization & coverage bottlenecks on `S09 WhaleSonic`** ([`#29`](../theories/current/array-pace.md), [`#70`](../theories/current/bottom-pressure.md), [`#87`](../theories/current/close-lead.md), `#1030`): two-buoy bearing-only tracking (`#29`) and single-triangle bottom-hydrophone tracking (`#70`) could not determine 3D source positions or inter-whale sound travel times (`d_AB / c`) and yielded too few scored dates (2–5 dates).

The **WhaleSonic Bottom Hydrophones (`BMH-7`)** archive ([S09](../SOURCES.md#s09-whalesonic)) continuously recorded 7 channels (`A1, A2, A3` west slope triangle, deep central `C` at `-288.5 m`, and `B1, B2, B3` east slope triangle spanning a **4.1 km horizontal × 246 m vertical aperture**) at 200 kHz for **52 consecutive days** (`2023-11-21` through `2024-01-11`, 7,488 ten-minute FLAC files).

During development on spent calibration dates, we identified a key timing correction in the consolidated BMH FLACs: the archive's global quadratic clock polynomial leaves **up to `±12.8 ms` nonlinear temperature-driven clock residuals** (`~19 m` timing error per sensor), whereas `bottom_hydrophones.yaml` provides 11–24 exact field synchronization points per hydrophone (`2023-11-20` to `2024-01-12`). Piecewise-linear interpolation of those published residuals reduces 3D GPS-tracked speaker localization error across all three sites (`2023-12-28`) by **5×–8×** (`66.9 m → 8.0 m` at Site C, `32.3 m → 6.4 m` at Site A, `13.4 m → 6.1 m` at Site B) and enables BMH-only 3D localization of a live sperm whale (`2023-12-24 23:10`) to predict unseen 4-GPS-buoy TDOAs to `0.53 ms` RMS.

This study freezes the `BMH-7` 3D TDOA tracker and tests **Stage-4 (`LISTENER`) causal acoustic pace coupling** across **35 strictly blind, independent calendar dates** (70 ten-minute files = 11 h 40 min of raw 7-channel 200 kHz audio, including **26 dates never analyzed in `#29`, `#70`, or `#1030`**, and **0 overlapping files** with any existing manifest).

## 2. Acoustic distinction, timing, caller, recipient, and competing explanation

- **Caller ($A$) and recipient ($B$):** Two distinct 3D-localized sperm-whale usual-click trains (`median ICI ∈ [0.35, 2.20] s`) separated by at least **$d_{AB} = \|\mathbf{x}_B - \mathbf{x}_A\|_2 \ge 400\text{ m}$** inside the validated fjord box ($|x| \le 16\text{ km}, |y| \le 13\text{ km}, z \in [-450, -5]\text{ m}$), surviving raw-arrival duplicate and multipath-echo veto.
- **Acoustic propagation to recipient ($B$):** Using each whale's 3D position $\mathbf{x}_A, \mathbf{x}_B$ and nominal winter fjord sound speed $c = 1471.0\text{ m/s}$, convert $A$'s emission times $t_{\text{emit}}(A)$ to **true 3D sound-arrival times at $B$**:
  $$t_{\text{hear}}(A \to B) = t_{\text{emit}}(A) + \frac{\|\mathbf{x}_B - \mathbf{x}_A\|_2}{c}$$
  (Sensitivity checks test $c = 1469.1\text{ m/s}$, $c = 1474.0\text{ m/s}$, and zero travel-time offset $d_{AB} = 0$.)
- **Prediction time ($t_0$):** Non-overlapping 10-second emission grid anchors $t_0 \in \{20, 30, \dots, 580\}\text{ s}$ within each 600-second FLAC file. All features strictly precede $t_0$.
- **Horizon and target ($y$):** Listener $B$'s upcoming log-pace shift over $[t_0 + 2, t_0 + 12)\text{ s}$ relative to $[t_0 - 10, t_0)\text{ s}$, leaving a **2-second causal buffer** $[t_0, t_0 + 2)$ so no click near $t_0$ crosses the boundary:
  $$y = \operatorname{clip}\!\left(\ln\frac{\operatorname{ICI}_B([t_0 + 2, t_0 + 12))}{\operatorname{ICI}_B([t_0 - 10, t_0))},\; -0.5,\; +0.5\right)$$
  where $\operatorname{ICI}(\text{bin})$ is the median of consecutive click intervals in $[0.25, 2.50]\text{ s}$ within that 10-second bin.
- **Acoustic cue ($\Delta_A$):** Caller $A$'s recent log-pace shift as received at $B$'s 3D position before $t_0$:
  $$\Delta_A = \operatorname{clip}\!\left(\ln\frac{\operatorname{ICI}_A^{\text{hear}}([t_0 - 10, t_0))}{\operatorname{ICI}_A^{\text{hear}}([t_0 - 20, t_0 - 10))},\; -0.5,\; +0.5\right)$$
- **Expected direction (under vocal pace contagion / coordination):** Positive coupling ($\beta_A > 0$): when a neighbor slows its clicks ($\Delta_A > 0$) or speeds up ($\Delta_A < 0$), $B$ shifts in the same direction over $[t_0 + 2, t_0 + 12)$ beyond $B$'s own recent trajectory.
- **Strongest competing explanations:**
  1. *Autoregressive pace drift / mean reversion in $B$ alone* — controlled by baseline $M_0$ containing $B$'s own prior pace shift $\Delta_B^{\text{prev}}$, current $\ln\operatorname{ICI}_B$, and recent rhythmic irregularity ($\operatorname{IQR}/\operatorname{median}$).
  2. *Shared foraging environment* (prey patches, vertical dive phase, currents, ambient vessel noise shifting both whales synchronously without causal acoustic response) — directly tested by the **reverse-time future-$A$ placebo** ($\Delta_A^{\text{fut}}$ over $[t_0 + 12, t_0 + 22) \to [t_0 + 22, t_0 + 32)$, strictly after $B$'s outcome ends) and within-date circular-shift permutation.
  3. *Multipath echoes, split tracks, or periodic cross-cluster TDOA aliasing* — controlled by (i) intra-cluster non-aliased local bearing extraction (`≤ 0.20 s` triangle baseline `<` whale ICI), (ii) strict cross-cluster non-periodic ICI-jitter correlation ($r_{\text{ICI}} \ge 0.96$, median gap error $\le 5.0\text{ ms}$, $z \ge 6.5$), (iii) pairwise remote light-cone consistency and 3D residual closure ($\text{RMS}_{3\text{D}} \le 5.5\text{ ms}$ on $\ge 5$ channels or 4 channels strictly including deep `C`), (iv) raw-arrival-time echo/duplicate veto across all pairs within $\text{MAX\_LAG} + 1.5\text{ s}$, and (v) the **Shifted-Cluster Decoy Control** executed on every reserved file.
  4. *Non-sperm-whale odontocete clicks* (e.g., killer whales) — mitigated by the `ICI ∈ [0.35, 2.20] s` regular-click filter (typical sperm-whale usual clicks vs `< 0.15 s` orca trains) and audited by comparing species-logged Cohort A (`recording_overview.xlsx` confirms sperm whales) against calendar-blind Cohort B.

## 3. Data split and strict blinding

All 77 file hashes (2 metadata YAMLs, 5 dev/calibration FLACs, 70 reserved FLACs) are pinned in [`bmh-3d-pace.sha256`](bmh-3d-pace.sha256) directly from WhaleSonic's official `SHA256SUMS.txt` **prior to downloading any reserved file**.

### Excluded development and calibration dates (3 dates — NEVER scored in test metrics)

| Date | Files (UTC) | Role |
| --- | --- | --- |
| `2023-12-19` | `22-00-00` | Tracker development & decoy check (spent in `#70`) |
| `2023-12-24` | `23-10-00` (+ simultaneous 4-buoy HDF5) | Tracker development & 11-sensor cross-array validation (spent in `#29`/`#1030`) |
| `2023-12-28` | `17-10-00`, `17-40-00`, `18-00-00` | 3-site GPS speaker ground-truth calibration (Sites C, A, B) |

### Reserved blind test set (35 independent calendar dates, 70 files = 11 h 40 min)

Zero files overlap `bottom-pressure.sha256` (`#70`), `array-pace.sha256` (`#29`), or our dev/calibration set.

- **Cohort A — Species-logged excursion dates (17 dates, 34 speaker-free files):** Every non-dev, non-calibration date in `recording_overview.xlsx` within the BMH deployment (`2023-11-21` to `2024-01-11`) whose field content summary reports sperm whales (excluding speaker-sync excursions on `11-26`, `11-27`, `12-28`, `01-12`). Two consecutive 10-minute BMH files are selected mechanically starting at the first 10-minute boundary at or after `excursion_start + 5 min` (stepping past `#70`'s single file if needed, and avoiding any logged speaker emission minute):
  - `2023-11-30` (`04-10`, `04-20`), `2023-12-01` (`01-30`, `01-40`), `2023-12-03` (`02-20`, `02-30`), `2023-12-07` (`08-30`, `08-40`), `2023-12-10` (`08-30`, `08-40`), `2023-12-11` (`22-30`, `23-50`), `2023-12-14` (`01-10`, `01-20`), `2023-12-15` (`21-30`, `21-40`), `2023-12-18` (`10-20`, `10-30`), `2023-12-22` (`10-20`, `10-30`), `2023-12-29` (`17-30`, `17-40`), `2024-01-01` (`17-10`, `19-30`), `2024-01-02` (`18-20`, `18-30`), `2024-01-04` (`19-30`, `21-00`), `2024-01-05` (`11-40`, `11-50`), `2024-01-08` (`17-00`, `17-10`), `2024-01-11` (`08-10`, `08-20`).
- **Cohort B — Pure calendar-blind continuous-archive dates (18 brand-new dates, 36 files):** 18 evenly spaced dates across the 28 calendar dates never used in dev/calibration, Cohort A, `#29`, or `#70`, sampled at fixed UTC slots `01-00-00` and `21-00-00`:
  - `2023-11-21`, `2023-11-23`, `2023-11-24`, `2023-11-26`, `2023-11-27`, `2023-11-29`, `2023-12-04`, `2023-12-05`, `2023-12-08`, `2023-12-09`, `2023-12-13`, `2023-12-23`, `2023-12-26`, `2023-12-30`, `2023-12-31`, `2024-01-06`, `2024-01-07`, `2024-01-10`.
- **Strictly novel date subset (26 dates):** All 18 Cohort B dates plus 8 Cohort A dates (`11-30`, `12-03`, `12-10`, `12-11`, `12-14`, `01-02`, `01-05`, `01-08`) have never been analyzed in `#29`, `#70`, or `#1030`.

## 4. Frozen `BMH-7` 3D localization & window eligibility rules

1. **Click detection (per channel, 200 kHz → 50 kHz):** Block-average 4 samples to 50 kHz; 4th-order Butterworth bandpass `2–18 kHz`; 2 ms uniform power envelope downsampled to 10 kHz; adaptive local threshold `median + 8.0 × MAD` in 10-second chunks (floor `1e-9`) with minimum refractory spacing `30 ms`; refine each peak to nearest 50 kHz (`20 µs`) envelope peak.
2. **Clock-residual correction:** For each hydrophone `h ∈ {A1, A2, A3, C, B1, B2, B3}`, interpolate `res_u = u_ts - (ref_ts + c2·ds² + c1·ds + c0)` from `bottom_hydrophones.yaml` linearly to the file midpoint UTC timestamp and add `corr[h]` to every detected click time (`t_true = t_flac + corr[h]`).
3. **Intra-cluster non-aliased local bearing tracks (`A1-A2-A3` and `B1-B2-B3`):** In 30 s windows stepping every 15 s, histogram pairwise delays `(dt_01, dt_02)` on a `6 ms` grid (smoothed `3×3`, mode threshold `≥ 8.5`), link modes across consecutive windows within `10 + 0.5·dt_w ms`, extract clicks matching interpolated delays within `±6 ms`, keep tracks with `≥ 20` clicks and `median ICI ∈ [0.35, 2.20] s`.
4. **Cross-cluster matching & exact remote-subset 3D TDOA solver:** Match each local bearing train to each remote channel (`C` and opposite-cluster sensors) within physical `MAX_LAG = dist / 1471.0 + 0.012 s` across slopes `{-2, -1, 0, +1, +2} ms/s`; accept a remote match if `n ≥ 15`, `z ≥ 6.5`, `r_ici ≥ 0.96`, `med_gap_err ≤ 5.0 ms`, and (`frac ≥ 0.15` or `n ≥ 25`). Evaluate all physically consistent remote subsets (enforcing pairwise light-cone `|lag_i - lag_j| <= MAX_LAG[i, j]` and temporal overlap within `40 s` of the subset's median anchor time `t_eval`). Solve 3D position via coarse grid initialization + damped Gauss-Newton (`x ∈ [-6, 18] km, y ∈ [-14, 16] km, z ∈ [-450, -5] m`). Accept the highest-channel-count subset achieving `rms_3d ≤ 5.5 ms` inside `|x| ≤ 16 km, |y| ≤ 13 km`, requiring either `≥ 5` channels (overdetermined) or `4` channels strictly with deep `C` (`z ≥ 8.0`, `r_ici ≥ 0.97`, and `frac ≥ 0.25` or `n ≥ 30`).
5. **Raw-arrival duplicate & multipath-echo veto:** Sort accepted tracks by `(-n_ch, -n_clicks)`. Reject any lower-priority track sharing `> 15%` of raw anchor clicks within `±20 ms` on the same base cluster OR matching a higher-priority track's raw anchor clicks within `MAX_LAG[c0_1, c0_2] + 1.5 s` with `r_ici ≥ 0.85`, `med_gap_err ≤ 5.0 ms`, `n ≥ 10`.
6. **Window eligibility and abstention:** At each 10-second anchor $t_0$ for recipient $B$:
   - Require $\ge 4$ clicks and $\ge 3$ regular intervals (`[0.25, 2.50] s`) in each of $B$'s bins `[t0-20, t0-10)`, `[t0-10, t0)`, and `[t0+2, t0+12)`. Abstain otherwise (missing follow-up is never imputed as silence).
   - Require an eligible neighbor $A \neq B$ with $d_{AB} \ge 400\text{ m}$ having $\ge 4$ arriving clicks ($t_{\text{hear}}$) and $\ge 3$ regular intervals in both `[t0-20, t0-10)` and `[t0-10, t0)`.
   - If multiple $A$ qualify at $(B, t_0)$, select the closest eligible $A$ (`argmin d_AB`). Emit at most one scored row per $(B, t_0)$.

## 5. Models, scoring, controls, and power calibration

- **Split:** Strict **Leave-One-Date-Out (LODO)** cross-validation by calendar date. All scaling and Ridge weights ($\lambda = 10.0$) are fitted exclusively on training dates.
- **Primary models:**
  - $M_{\text{zero}}$ (zero-parameter persistence): $\hat{y} = 0$.
  - $M_0$ (recipient history only): LODO Ridge on $[1,\; \Delta_B^{\text{prev}},\; \ln\operatorname{ICI}_B,\; \operatorname{IQR}_B / \operatorname{ICI}_B]$.
  - $M_1$ (recipient + neighbor cue): LODO Ridge on $M_0$ features plus $\Delta_A$.
  - $M_{\text{fixed}}$ / $M_{\text{opp}}$ (zero-learning fixed rules): $\hat{y} = +0.10\,\Delta_A$ and $\hat{y} = -0.10\,\Delta_A$.
- **Primary metric:** Equal-date-weighted MSE across all reserved dates yielding $\ge 1$ scored window:
  $$\text{MSE}_{\text{eq}}(M) = \frac{1}{D} \sum_{d=1}^{D} \text{MSE}_d(M), \qquad \text{Gain}_{\text{LODO}} = \text{MSE}_{\text{eq}}(M_0) - \text{MSE}_{\text{eq}}(M_1)$$
  (Pooled MSE and date-by-date breakdowns are reported alongside.)
- **Mandatory pre-registered controls:**
  1. **Shifted-Cluster Decoy Control** on all 70 reserved files (`A +7.3 s`, `C +19.1 s`, `B +13.7 s` mod 600 s).
  2. **Reverse-Time Future-$A$ Placebo ($M_{\text{fut}}$):** Score $\Delta_A^{\text{fut}}$ over `[t0+12, t0+22) -> [t0+22, t0+32)` on all windows where both past and future $A$ exist (`Gain_past` vs `Gain_future`).
  3. **Within-Date Circular-Shift Permutation:** 999 within-file circular rotations of $\Delta_A$ (seed `20261222`, +1 upper-tail $p_{\text{shift}}$).
  4. **Date-Level Cluster Bootstrap & Leave-One-Date-Out Jackknife:** 2,000 date-resampled replicates (seed `20261222`) for 95% CI of $\text{Gain}_{\text{LODO}}$ and relative MSE saving, plus drop-one-date min/max.
  5. **Synthetic Positive Control Power Calibration:** On the exact extracted reserved design matrix $(M_0, \Delta_A)$, replace $y$ with $\hat{y}_{M_0} + \epsilon_{\text{perm}} + \beta\,\Delta_A$ across 50 Monte Carlo draws for $\beta \in \{0.10, 0.20, 0.30\}$ to report exact detection power (`P(pass)`) and minimum detectable effect size.
  6. **Sensitivity checks:** (a) $\lambda \in \{1.0, 10.0, 100.0\}$; (b) $c \in \{1469.1, 1471.0, 1474.0\}\text{ m/s}$ and zero travel-time ($d_{AB}=0$); (c) overdetermined $\ge 5$-channel whales only; (d) 26 strictly novel dates only; (e) Cohort A vs Cohort B separately; (f) most-clicks caller instead of closest caller.
- **Secondary exploratory axes (clearly labeled secondary; cannot override primary verdict):**
  - *3D distance stratification:* $d_{AB} \le 3.0\text{ km}$ vs $d_{AB} > 3.0\text{ km}$.
  - *Pause / halt coupling:* When $A$ halts ($\ge 8$ clicks in `[t0-10, t0)` followed by 0 clicks in `[t0, t0+8)` at $t_{\text{hear}}$), compare $B$'s halt probability (`0 clicks` in `[t0+2, t0+15)`) and $|\Delta_B|$ against matched non-halting $A$ windows (explicitly noting beam-turn / nondetection limits per `AGENTS.md`).

## 6. Pre-registered verdict rules

- **Power floor (required for any positive or retired verdict):**
  - $\ge 100$ scored windows across $\ge 10$ independent reserved dates, with $\ge 6$ dates contributing $\ge 5$ windows, **AND** Synthetic Positive Control power $\ge 80\%$ at $\beta = 0.20$.
  - If below this floor → verdict is **Inconclusive (underpowered)** regardless of observed gain.
- **Pass (Held on blind multi-date sample):** Power floor met AND **all six** hold:
  1. $\text{Gain}_{\text{LODO}} > 0$ AND $\text{MSE}_{\text{eq}}(M_1) < \text{MSE}_{\text{eq}}(M_{\text{zero}})$;
  2. Date-bootstrap 95% CI lower bound of $\text{Gain}_{\text{LODO}} > 0$ AND positive gain on a strict majority of dates with $\ge 5$ windows;
  3. Within-date circular-shift upper-tail $p_{\text{shift}} < 0.025$;
  4. $\text{Gain}_{\text{past}} > \text{Gain}_{\text{future}}$ on matched past+future-$A$ windows;
  5. Shifted-cluster decoy false windows $< 5\%$ of real scored windows;
  6. Leave-any-one-date-out jackknife minimum gain $> 0$.
- **Retired / Null (Adequately powered negative result):** Power floor met AND any Pass criterion fails (specifically $\text{Gain}_{\text{LODO}} \le 0$, fails to beat persistence, future-$A$ placebo ties or beats past-$A$, or $p_{\text{shift}} \ge 0.05$ with upper 95% CI below $+2\%$ relative MSE saving).

## 7. Independent verification requirement

Before downloading or scoring any reserved test file, we commit both:
1. The primary pipeline (`experiments/bmh_3d_pace.py`), and
2. A completely independent zero-shared-code checker (`experiments/bmh_3d_pace_check.py`) using `scipy.optimize.least_squares` (TRF) instead of custom Gauss-Newton and independent SVD ridge regression, verifying every localized whale count, every scored window `(t0, d_AB, y, delta_A)`, decoy counts, and LODO MSE statistics.
