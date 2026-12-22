# T-1064 · 3D TDOA localization and 35-date blind pace-coupling test on WhaleSonic bottom hydrophones

[T02](shared-rhythm.md) · [F01](../failed/rapid-invitation.md) · [#1064](https://github.com/DenisSergeevitch/whales2human/pull/1064) · `@dreamdes7` · 2026-12-22

**Inconclusive (underpowered; negative point estimate and 95% CI under the frozen tracker settings).** Across **35 strictly blind independent calendar dates** (`70` ten-minute 7-channel 200 kHz FLAC files = 11 h 40 min of raw audio; zero files overlapping [`#29`](array-pace.md), [`#70`](bottom-pressure.md), or development dates), our clock-corrected `BMH-7` 3D TDOA pipeline recovered **67 independently 3D-localized sperm whales** across 24 dates and **104 scored 10-second recipient windows across 9 independent dates** (7 dates not analyzed in `#29`, `#70` or `#1030`; two of them, `2023-11-26` and `2023-11-27`, were used in `#414`'s pilot), with **0 false windows** on the Shifted-Cluster Decoy Control across all 70 files (`1` decoy whale, `0` decoy windows).

Adding a neighbor's 3D-propagated pace shift $\Delta_A$ (`M1`) **worsened** equal-date leave-one-date-out (LODO) Ridge MSE relative to the recipient's own prior clicking history (`M0`): **`0.051460 → 0.054547`** (`Gain = −0.003087`, `−6.00%`; date-bootstrap 95% CI `[−0.006157, −0.000270]`; leave-one-date-out jackknife `[−0.003794, −0.002062]`; within-date circular-shift `p = 0.9920`). On the matched subset where caller $A$ remained audible after $B$'s outcome ended (`48` windows, `7` dates), the **reverse-time future-$A$ placebo (`+0.002196`) slightly beat past-$A$ (`+0.002123`)**. However, per the [frozen pre-registered power floor](../../experiments/bmh-3d-pace-plan.md#6-pre-registered-verdict-rules), this sample landed at `9` scored dates (short of the `10`-date floor), and our pre-registered **Synthetic Positive Control** proved that high natural 10-second click-rate variance ($\text{MSE}_{M_0} = 0.0515$, $\sigma \approx 0.23$ log-ICI) yields only **4% power at $\beta = 0.20$** and **22% power at $\beta = 0.30$**. The hypothesis therefore remains **inconclusive**: this sample can rule out neither small nor large coupling, while establishing a validated, 0%-decoy-window 3D localization workflow that breaks the 7-date DSWP ceiling on the 52-day [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic) archive.

**Read this as a retrospective forecast.** Click tracks and 3D positions are built from the whole ten-minute file, including clicks after $t_0$. Only the pace features ($\Delta_A$, $\Delta_B^{\text{prev}}$, $\ln\operatorname{ICI}_B$, IQR) are restricted to time before $t_0$. The set of scored windows also depends on the solver and on the sound speed (see sections 5 and 6).

## 1. Methodological validation: SoundTrap clock-residual correction (`2.3×–8.4×` 3D gain)

The consolidated 200 kHz bottom-hydrophone FLACs in [S09](../../SOURCES.md#s09-whalesonic) apply a single global quadratic clock polynomial across all 52 days (`2023-11-21` to `2024-01-11`), leaving up to **`±12.8 ms` nonlinear temperature-driven clock residuals** (`~19 m` equivalent range bias per sensor). Using the 11–24 field synchronization timestamps published in `bottom_hydrophones.yaml` (bounded by bucket syncs on `2023-11-20` and `2024-01-12`), we interpolate the exact residual $\text{res}_u = t_{\text{UTC}} - (t_{\text{ref}} + c_2 \Delta s^2 + c_1 \Delta s + c_0)$ piecewise-linearly to each file's UTC midpoint and apply $t_{\text{true}} = t_{\text{FLAC}} + \text{corr}_h$.

Validation on the **three explicitly excluded calibration/development dates** (`2023-12-28`, `2023-12-24`, `2023-12-19` — never scored in blind metrics):

### Three-site GPS speaker ground truth (`2023-12-28`, 4.1 km aperture)

| Site & UTC emission | Channels | Raw FLAC 3D (2D) err | Raw RMS | `+CORR` 3D (2D) err | `+CORR` RMS | Improvement |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Site C (`17:15:27`) | 7 ch | `66.9 m` (`62.3 m`) | `3.24 ms` | **`8.0 m`** (`7.8 m`) | **`1.15 ms`** | **8.4×** |
| Site A (`17:40:02`) | 7 ch | `32.3 m` (`11.3 m`) | `3.11 ms` | **`6.4 m`** (`4.8 m`) | **`1.48 ms`** | **5.0×** |
| Site B (`18:05:02`, excl. multipath C) | 6 ch | `10.2 m` (`9.2 m`) | `9.26 ms` | **`4.4 m`** (**`0.8 m`**) | **`5.22 ms`** | **2.3× (11.5× 2D)** |

All three speaker positions were `65–333 m` from the nearest hydrophone (figure from review). The `4.4–8.0 m` errors are accuracy near the array. They do not show the accuracy for the distant whales scored here (scored pair distances `705 m` to `13,085 m`).

- **11-sensor live-whale cross-array check (`2023-12-24 23:10`):** BMH-only 3D localization of a live sperm whale (`A1–A3, B1–B3`, deep `C` occluded by bathymetry) predicted the three unseen `< 1 µs` GPS-buoy TDOAs (`Rec-B, C, D − Rec-A` from simultaneous `2023-12-24--23-05-40--01-02-52.hdf5`) to **`0.53 ms` RMS** (`+0.85, −0.11, +0.34 ms`).
- **Excluded development anti-aliasing decoy check:** `2023-12-19--22-00-00` gave `5` real whales / `8` windows vs **`0` decoy whales / `0` decoy windows**; `2023-12-24--23-10-00` gave `4` real whales / `2` windows vs **`0` decoy whales / `0` decoy windows**.

## 2. Blind 35-date sample yield and assignment controls

All 70 reserved FLAC files (pinned in [`bmh-3d-pace.sha256`](../../experiments/bmh-3d-pace.sha256) prior to downloading any test audio) passed exact SHA-256 verification (`70/70 OK`).

| Subset | Files (Dates) | 3D whales (Dates) | Scored windows (Dates) | Decoy whales | Decoy windows |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Cohort A** (SW-logged excursions) | 34 (17 d) | 22 (9 d) | 30 (3 d) | 0 | **0** |
| **Cohort B** (calendar-blind `01:00`/`21:00` UTC) | 36 (18 d) | 45 (15 d) | 74 (6 d) | 1 | **0** |
| **Total blind reserved set** | **70 (35 d)** | **67 (24 d)** | **104 (9 d)** | **1** | **0** |

- **Cohort A selection as actually applied (added after review):** The 17 dates and 34 file slots were fixed in the plan commit (`5f4c27e1`) and in `COHORT_A_DATES` before any reserved audio was opened, so the outcome could not have driven them. The written rule in plan section 3 does not rebuild that list: `12-14`, `12-18` and `01-02` start before `excursion_start + 5 min`; `12-11`, `01-01` and `01-04` use two non-consecutive files; and `2023-12-21` is left out although `recording_overview.xlsx` logs "Isolated sperm whale clicks" there, the same wording accepted for `12-10` and `01-08`. The frozen list, not the written rule, defines Cohort A.
- **Cohort B novelty (qualified after review):** The 18 Cohort B dates were not used in development, Cohort A, `#29`, `#70` or `#1030`. Two of them, `2023-11-26` and `2023-11-27`, were already used in `#414`'s pilot (four bottom-hydrophone recordings, `stroke-reversal.md`), so "brand-new" in the plan holds only relative to those earlier PRs. Both dates are among the 9 scored dates.
- **Channel quality:** Of the 67 localized whales, **38 (56.7%) were overdetermined 5–7 channel solutions** (`7` seven-channel, median RMS `2.50 ms`; `11` six-channel, `3.34 ms`; `20` five-channel, `2.83 ms`), plus `29` four-channel solutions strictly anchored on deep `C` (`1.74 ms`).
- **Polar-night yield discovery:** Calendar-blind polar-night slots (`01:00` and `21:00` UTC, zero survey boat noise) yielded **2.0× more 3D whales** and **2.5× more scored pairs** than daytime/boat-excursion slots logged in `recording_overview.xlsx`.
- **Decoy Control:** Across all 70 files (11 h 40 min), circularly shifting clusters (`A +7.3 s`, `C +19.1 s`, `B +13.7 s` mod `600 s`) produced only **1 single decoy whale** (in dense `2023-11-24--01-00-00.flac`, `33,098` clicks, `0` real whales) and **0 decoy windows (`0.0%`)**.
- **3D pair geometry:** Scored inter-whale distances spanned **`705 m` to `13,085 m`** (median `3,103 m`, travel time `0.48–8.90 s`).

## 3. Primary blind LODO forecast results

Forecast unit: non-overlapping 10-second anchors $t_0$, recipient target $y = \operatorname{clip}(\ln(\operatorname{ICI}_B([t_0+2,t_0+12))/\operatorname{ICI}_B([t_0-10,t_0))), -0.5, 0.5)$, caller cue $\Delta_A$ evaluated at **true 3D sound arrival** $t_{\text{hear}} = t_{\text{emit}}(A) + d_{AB}/1471.0$. Baseline `M0` uses only $B$'s own prior pace shift, current $\ln\operatorname{ICI}_B$, and rhythmic IQR; `M1` adds $\Delta_A$. Ridge $\lambda = 10.0$ fitted strictly on training dates.

| Date | Cohort | Novel | Windows | Persistence (`0`) | `M0` (B history) | `M1` (`M0 + Δ_A`) | Gain (`M0 − M1`) | Fixed `+0.10 Δ_A` | Opp `−0.10 Δ_A` |
| --- | :---: | :---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2023-11-26` | B | Yes | 14 | 0.019958 | 0.012019 | 0.012274 | −0.000255 | 0.019452 | 0.021535 |
| `2023-11-27` | B | Yes | 8 | 0.012219 | 0.007975 | 0.007755 | +0.000220 | 0.011847 | 0.013773 |
| `2023-11-29` | B | Yes | 6 | 0.127533 | 0.100516 | 0.110041 | −0.009525 | 0.144965 | 0.112714 |
| `2023-11-30` | A | Yes | 3 | 0.085262 | 0.056971 | 0.063978 | −0.007007 | 0.098253 | 0.074144 |
| `2023-12-07` | A | No (`#29` buoy) | 4 | 0.078445 | 0.047626 | 0.050107 | −0.002480 | 0.078281 | 0.079141 |
| `2023-12-08` | B | Yes | 6 | 0.087816 | 0.107790 | 0.105219 | +0.002571 | 0.080004 | 0.098301 |
| `2023-12-15` | A | No (`#29` dev) | 23 | 0.071920 | 0.047631 | 0.047748 | −0.000116 | 0.067240 | 0.078068 |
| `2024-01-06` | B | Yes | 38 | 0.072086 | 0.051473 | 0.051375 | +0.000098 | 0.072216 | 0.073438 |
| `2024-01-07` | B | Yes | 2 | 0.038138 | 0.031137 | 0.042424 | −0.011286 | 0.056233 | 0.023584 |
| **Equal-date mean** | **All** | **7/9 novel** | **104** | **0.065931** | **0.051460** | **0.054547** | **−0.003087 (−6.00%)** | **0.069832** | **0.063855** |
| **Pooled mean** | **All** | **7/9 novel** | **104** | — | **0.047664** | **0.048587** | **−0.000923 (−1.94%)** | — | — |

"Novel" means not analyzed in `#29`, `#70` or `#1030`. `2023-11-26` and `2023-11-27` were used in `#414`'s pilot.

- **Recipient self-dynamics dominate:** `M0` reduced equal-date MSE by **22.0%** over persistence (`0.065931 → 0.051460`), driven by strong 10-second mean reversion (`corr(y, Δ_B_prev) = −0.290`).
- **Uncertainty & permutation controls:**
  - Date-level cluster bootstrap (2,000 draws): 95% CI for equal-date gain **`[−0.006157, −0.000270]`** (`[−12.9%, −0.4%]`).
  - Leave-one-date-out jackknife: **`[−0.003794, −0.002062]`** (negative after dropping any single date).
  - Positive on only `3/9` dates (`2/6` dates with `≥ 5` windows).
  - Within-date circular-shift permutation (999 draws, seed `20261222`): upper-tail **`p = 0.9920`**.
  - Zero-learning fixed directional rule `+0.10 Δ_A` (`0.069832`) lost to both persistence (`0.065931`) and the opposite sign `−0.10 Δ_A` (`0.063855`).
- **Reverse-time future-$A$ placebo:** On the `48` matched windows (`7` dates) where caller $A$ also clicked across `[t0+12, t0+32)` strictly after $B$'s outcome ended, future-$A$ (`+0.002196`) slightly **beat** past-$A$ (`+0.002123`).
- **Individual counterexamples:**
  - `2023-11-29--21-00-00.flac`, `t0 = 300 s`, `A#11 (4ch) → B#0 (5ch)` at `d = 12,235 m`: $A$ sped up sharply ($\Delta_A = -0.500$) while $B$ slowed maximally ($y = +0.500$, following $\Delta_B^{\text{prev}} = -0.335$).
  - `2023-11-29--21-00-00.flac`, `t0 = 350 s`, `B#0 (5ch) → A#11 (4ch)` at `d = 12,235 m`: again opposite sign ($\Delta_A = -0.500$, $y = +0.500$).
  - `2023-12-08--21-00-00.flac`, `t0 = 370 s`, `A#8 (6ch) → B#18 (7ch)` at `d = 1,685 m`: $A$ slowed maximally ($\Delta_A = +0.500$) while $B$ stayed flat ($y = +0.008$).

## 4. Synthetic positive control power calibration

Following [`#89`](../failed/positive-control.md) and [`#140`](../../experiments/listener-sensitivity.md), we calibrated statistical power directly on the extracted 104-window, 9-date design matrix (`50` Monte Carlo draws per $\beta$, permuting real `M0` residuals within date and injecting $y_{\text{syn}} = \hat{y}_{M_0} + \epsilon_{\text{perm}} + \beta\,\Delta_A$):

| Injected coupling $\beta$ | Mean LODO gain | Empirical pass power | Interpretation |
| ---: | ---: | ---: | --- |
| `0.10` | `−0.000316` | **0%** | Indistinguishable from noise at `n = 104` / `9` dates |
| `0.20` | `+0.002512` | **4%** | Below pre-registered `80%` floor → verdict **Inconclusive** |
| `0.30` | `+0.007129` | **22%** | High natural 10-second variance ($\sigma \approx 0.23$) masks moderate effects |

This calibration explains why our frozen verdict engine returned **Inconclusive (underpowered)**. Power is only `22%` even at $\beta = 0.30$, and the 95% CI describes forecast gain, not $\beta$, so this sample does not rule out large coupling any more than small coupling.

## 5. Pre-registered sensitivities and secondary axes

All pre-registered sensitivities except one small 4-date subset remained negative:

| Analysis | Windows (Dates) | `M0` MSE | `M1` MSE | Gain (`M0 − M1`) | `p_shift` | Partial $r$ |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary (`λ = 10`, `c = 1471.0`) | 104 (9 d) | 0.051460 | 0.054547 | −0.003087 (−6.00%) | 0.9920 | +0.102 |
| Ridge `λ = 1` / `λ = 100` | 104 (9 d) | 0.052394 / 0.052782 | 0.055794 / 0.054550 | −0.003400 / −0.001768 | 0.991 / 0.996 | +0.116 / +0.061 |
| Strictly novel 26 dates only | 77 (7 d) | 0.051661 | 0.053888 | −0.002227 (−4.31%) | 0.9240 | +0.016 |
| Cohort A (SW-logged) / Cohort B (blind) | 30 (3 d) / 74 (6 d) | 0.065615 / 0.051725 | 0.073576 / 0.054551 | −0.007961 / −0.002826 | 0.938 / 0.934 | −0.026 / +0.047 |
| Sound speed `1469.1` / `1474.0 m/s` | 129 (9 d) / 138 (8 d) | 0.041788 / 0.050309 | 0.043315 / 0.051640 | −0.001528 / −0.001331 | 0.890 / 0.850 | −0.037 / +0.037 |
| Zero travel-time (`d_AB = 0`) | 102 (10 d) | 0.086534 | 0.089055 | −0.002521 (−2.91%) | 0.5820 | −0.019 |
| Most-clicks caller (vs closest) | 104 (9 d) | 0.051460 | 0.052864 | −0.001404 (−2.73%) | 0.9120 | +0.011 |
| **Overdetermined `≥ 5 ch` pairs only** *(sensitivity)* | 61 (4 d) | 0.067097 | 0.061819 | +0.005277 (+7.86%) | 0.0450 | +0.250 |
| **Secondary 1:** Near `d_AB ≤ 3 km` / Far `> 3 km` | 45 (5 d) / 59 (7 d) | 0.043542 / 0.057058 | 0.044585 / 0.062273 | −0.001042 / −0.005214 | — | +0.214 / +0.004 |

- **Post-hoc diagnostic audit of the `≥ 5 ch` and `≤ 3 km` subsets (do not promote):** Examining the 4 dates in `overdetermined_ge5ch` shows the positive partial correlation is driven predominantly by one date (`2023-12-15`, `n = 23`, median `d_AB = 801 m`, `corr(y, Δ_A) = +0.403`), on which **future-$A$ also correlated positively (`corr(y, Δ_A_fut) = +0.289`, `n = 9`)** — consistent with symmetric shared-foraging co-variation between nearby whales rather than unidirectional acoustic response. The other three `≥ 5 ch` dates had near-zero raw correlations (`+0.089`, `+0.061`, `+0.046`).
- **Secondary 2 (Pause/halt coupling):** Across `171` eligible windows (`10` dates), recipient $B$ went silent in `[t0+2, t0+15)` after `1/8` (`12.5%`) caller halts vs `5/163` (`3.1%`) caller continuations — only `8` halt events total, far too sparse to score, and subject to directional beam turns rather than true vocal cessation.

## 6. Independent verification and claim limits

- **Zero-shared-code independent checker ([`bmh_3d_pace_check.py`](../../experiments/bmh_3d_pace_check.py)):** Implemented with `scipy.optimize.least_squares` (Trust-Region Reflective) instead of custom damped Gauss-Newton and independent SVD Ridge regression instead of normal equations.
  - Verified exact primary LODO MSE (`M0`, `M1`, `Gain`) on the primary 104-window table to **`< 10⁻¹⁰`**.
  - Independently running its TRF 3D solver across all 70 blind files recovered `77` whales and **`149` windows** (TRF converged below `5.5 ms` RMS on 10 curved far-field tracks where 25-iteration Gauss-Newton stopped slightly above `5.5 ms`), still produced **`0` decoy windows** (`2` decoy whales), and confirmed the exact same negative LODO direction (**`M0 = 0.061817 → M1 = 0.063214`, `Gain = −0.001396`**, vs persistence `0.077486`).
- **Plan section 7 was not fully met (added after review):** The plan promised that the checker would verify every scored window. It did not. It reproduced the LODO MSE on the primary's own 104-row table, but its own tracker found `149` windows, and small sound-speed changes in the primary gave `129` (`1469.1 m/s`) and `138` (`1474.0 m/s`). The scored window set depends on the solver and on the sound speed.
- **Tracker settings the plan text left open (pinned after review from the frozen code, commit `57c6a57f`):**
  - *Match score `z`:* in `match_train_to_channel`, `z = (C − E) / sqrt(max(E, 1))`, where `C` is the largest count in three adjacent `8 ms` lag bins after slope correction and `E = 3 × (all candidate pairs / number of bins)`, the count a uniform background would put in three bins. Here `z` is this score, not the depth coordinate.
  - *Remote coincidence tolerance:* a remote click is matched when it lies within `±7 ms` of the predicted lag.
  - *Lag step:* `8 ms` histogram bins, scanned as three-bin sums, at slopes `−2, −1, 0, +1, +2 ms/s`.
  - *`3×3` smoothing of the local delay histogram:* a sum, not a mean (`uniform_filter(..., size=3, mode="constant") × 9`), with the `≥ 8.5` mode threshold applied to that sum.
  - An independent recount from the plan text alone, with other readings of these four points, found `116` windows on `7` dates and an equal-date gain of `+0.000375` (`+0.70%`, CI `[−0.000297, +0.001073]`). A negative CI therefore holds only under the settings above. The Inconclusive verdict holds either way.
- **Deterministic replay:** Re-running `experiments/bmh_3d_pace.py --score-cache` reproduced all 70 files, 104 windows, 999 permutations, 2,000 bootstraps, and power calibrations bit-for-bit (`0` diff).
- **Claim limits:** (1) Under our pre-registered floor, this result is **inconclusive** (power `4%` at $\beta = 0.20$ and `22%` at $\beta = 0.30$); it neither excludes large coupling nor shows that sperm whales never coordinate clicking pace. It is a retrospective forecast, because tracks and positions use clicks after $t_0$. (2) Acoustic clicks on bottom hydrophones cannot verify individual animal identity across files or exclude beam-turn dropouts; Cohort B lacks visual species confirmation (mitigated by `ICI ∈ [0.35, 2.20] s` and comparison against species-logged Cohort A). (3) **Actionable next test:** We sampled only `0.93%` (`70 / 7,488`) of the 52-day `BottomHydrophones` archive. Scanning 4–6 quiet polar-night files per date across all 52 days — focused on overdetermined `≥ 5`-channel pairs within `≤ 3 km` — can yield `300–500+` windows across `20–30` independent dates, reaching `≥ 80%` power at $\beta = 0.20$ and decisively separating symmetric shared foraging (`future-A`) from true causal response (`past-A`).

See [plan](../../experiments/bmh-3d-pace-plan.md), [manifest](../../experiments/bmh-3d-pace.sha256), [primary pipeline](../../experiments/bmh_3d_pace.py), [independent checker](../../experiments/bmh_3d_pace_check.py), and [replay instructions](../../experiments/README.md#bmh-7-3d-tdoa-and-35-date-blind-pace-test).
