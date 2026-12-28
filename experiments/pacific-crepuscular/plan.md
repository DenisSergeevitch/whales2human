# Pre-registered plan: Prospective North Pacific crepuscular (dawn + dusk) peak test (`BD`, `KS` & `S470O`)

- **Frozen before downloading `AllSites_HourlyBinaryData.csv` or scoring either cohort:** This plan, `score.py`, `check.py`, and `inputs.sha256` are committed and pushed in a Draft PR **before** downloading Dryad `AllSites_HourlyBinaryData.csv` or computing any crepuscular metric on either cohort.
- **Stage:** Stage 3 (passive-acoustic diel/twilight ecology; zero listener or communication claim).
- **Parent lead:** Post-scoring observation in [`T-2995`](../../theories/current/alaska-diel-solar.md) (`#2995`, 5 Gulf of Alaska HARPs `CB, PT, QN, KOA, AB`, `56.2°N–58.7°N`): symmetric crepuscular peaks at both sunrise (`+21.6%` vs `−4 h`) and sunset (`+23.3%` vs `+3 h`), shifting ~5–6 h between summer and winter, with winter midday dipping below dawn/dusk.

## 1. Relation to closest prior work & exposure audit

Zero acoustic recordings are shared with `T-2995` (5 Gulf of Alaska HARPs), `T-2802` (Gulf of Mexico), `T-2900` (Gulf sunset), or `T-2918` (Svalbard Arctic nocturnal `OR = 0.59`).
- **Cohort 1 (Primary — 100% unopened):** Western Aleutian / Bering Sea HARPs **`BD` (Buldir Island)** and **`KS` (Kiska Island)** from Dryad `S2672G` (`AllSites_HourlyBinaryData.csv`, SHA-256 `25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9`, CC0, Posdaljian et al. 2024 *PLOS ONE* 19(7): e0285068). Neither site was included in `experiments/killer-whale-visits/hourly/` or scored for diel/crepuscular timing in any prior PR.
- **Cohort 2 (Secondary — cross-basin mid-latitude test, partially exposed):** **MBARI MARS (`S470O`, `36.7125° N, −122.1869° W`, `891 m`, `2015–2022`, MIT)** (`clicks_soldeg.csv`, `recording_time.mat`). Transparent disclosure: `#2807` (`T-2807`) previously scored `S470O` on pre-sunrise (`−2.5..+2.5 h` around dawn, no Gulf hole, curved step); **sunset, midday, and the bimodal crepuscular peak contrast (`TW` vs `0.5*(NG + MD)` and `TW` vs `MD`) were never scored**.

## 2. Site coordinates (correcting Table 1 E/W header typo for `BD` and `KS`)

Posdaljian et al. (2024) Table 1 prints `Longitude (W)` in the column header for all sites, including `BD` (`175° 37.99'`, `175° 38.39'`) and `KS` (`178° 31.24'`). Both Buldir and Kiska Islands are in the **Eastern Hemisphere (East longitude)**, confirmed by Scripps/U.S. Navy monitoring reports:

| Cohort / Site | Dates (UTC) | Latitude (°N) | Longitude (°E) | Depth (m) | Note |
| --- | --- | ---: | ---: | ---: | --- |
| `BD` dep 1 | `< 2011-05-28` | `52.6333` | `+175.6332` | `783` | Continuous |
| `BD` dep 2 | `>= 2011-05-28` | `52.0760` | `+175.6398` | `777` | 5-on / 5-off duty cycle (~50%) |
| `KS` | all | `52.3168` | `+178.5207` | `1,092` | Continuous |
| `MARS` (`S470O`) | `2015–2022` | `36.7125` | `−122.1869` | `891` | Continuous (`effort >= 23.0 h`) |

## 3. QC, hourly metric, and solar regime partition

- **Clock & solar geometry:** NOAA / Meeus equations in `score.py`; completely independent Spencer (1971) / Duffie–Beckman equations in pure-stdlib `check.py`. Each UTC hour is evaluated at its midpoint (`t_start + 30 min`).
- **Cohort 1 (`BD`, `KS`):** Drop all rows belonging to any duplicated `(site, tbin)` (DST check). Keep hours with `Effort_Bin >= 6` and `Effort_Sec >= 1500` (accommodating `BD` dep 2's 50% duty cycle `1800 s / hr`; sensitivity `Effort_Sec == 3600`). Hourly metric: `y = Count_Bin / Effort_Bin` (fraction of 5-min bins with clicks, `[0, 1]`), binary `h = 1 if Count_Bin > 0 else 0`.
- **Cohort 2 (`MARS` `S470O`):** Keep full UTC recording days from `recording_time.mat` with `effort >= 23.0 h` (matching `#2807`, `>= 2015-08-01`). Aggregate click timestamps (`clicks_soldeg.csv`) into **12 × 5-min bins per UTC hour** (directly matching `S2672G`!), setting `y = (5-min bins with >= 1 click) / 12` and `h = 1 if any click in hour else 0`. Sensitivities: 10-min bins (6/hr) and all calendar days without `.mat` effort filtering.
- **Local solar day & horizon crossings:** `solar_day_int = floor((unix_mid + lon_deg * 240.0) / 86400.0)`. On each `(site, solar_day_int)`, compute exact daily geometric sunrise `t_sr` and sunset `t_ss` (`α = 0°` center, no refraction) using the analytical hour-angle formula at solar noon.
- **Three mutually exclusive regimes (by hour midpoint `t_mid`):**
  - **Twilight (`TW`):** `|t_mid − t_sr| <= 2.0 h` (**Dawn**) OR `|t_mid − t_ss| <= 2.0 h` (**Dusk**). Exclude any day where an hour satisfies both.
  - **Deep night (`NG`):** `α <= 0°` and not in `TW`.
  - **Midday (`MD`):** `α > 0°` and not in `TW`.
- **Qualifying day:** `>= 2` hours in **each** of `TW`, `NG`, and `MD`, plus `>= 1` hour in Dawn and `>= 1` hour in Dusk (for `C2`).

## 4. Endpoints, inference, and random seed

Fixed seed: `20261228`. Non-overlapping **7-day blocks** `(site, solar_day_int // 7)`; `10,000` block-bootstrap resamples for 95% CIs and `10,000` whole-block sign-flip permutations for two-sided `p_block`.

For daily regime means `(TW, NG, MD)` and `non_tw = 0.5 * (NG + MD)`:
- **`C1_vs_all` (Primary):** `rel_pct = 100 * (mean(TW) - mean(non_tw)) / (0.5 * (mean(TW) + mean(non_tw)))`. A monotonic night-to-day step cancels to `~0%`; a true crepuscular peak scores strongly positive.
- **`C1a_vs_night`:** `TW` vs `NG` (`rel_pct`, 95% CI, `p_block`).
- **`C1b_vs_midday`:** `TW` vs `MD` (`rel_pct`, 95% CI, `p_block`).
- **`C2_dawn` & `C2_dusk`:** Dawn vs `non_tw`, and Dusk vs `non_tw` separately.
- **`C3_diel`:** Standard sunlit (`α > 0°`) vs dark (`α <= 0°`) `rel_pct` + `#2918`-matched `OR_sun` & `OR_noon` (for direct latitudinal comparison beside `#2995` and `#2918`).
- **`C4_same_clock_hour`:** Within-day centered (`y − day_mean_y`) `TW` vs non-`TW` (and sunlit vs dark) strictly within the **same `(site, TST hour)`** (`>= 15` hours in each group per cell), removing both any fixed 24-hour clock curve and seasonal whale abundance (directly addressing the `#2995` Review #1 lesson!).
- **`C5_sensitivities`:** `±1.5 h` and `±3.0 h` twilight widths, elevation-defined twilight (`α ∈ [−12°, +12°]`), `BD` dep 1 vs dep 2, `BD` vs `KS`, `BD`/`KS` full-effort (`Effort_Sec == 3600`), `BD`/`KS` `clicks/active bin`, `MARS` pre/post `#1670` cutoff `2018-12-17`, `MARS` 10-min bins, and `MARS` all calendar days (no `.mat`).

## 5. Pre-registered verdict criteria (evaluated independently per cohort)

Effect-size bar: **`+10.0%`** on `C1_vs_all`.

- **`REPLICATED_CREPUSCULAR`:** `C1_vs_all` `rel_pct >= +10.0%`, 95% CI excludes `0`, `p_block < 0.01`, **BOTH** `C1a_vs_night` and `C1b_vs_midday` have 95% CIs strictly `> 0`, AND both `C2_dawn` and `C2_dusk` point estimates `> 0`.
- **`FAIL`:** `C1_vs_all` 95% CI upper bound `< +10.0%`, OR either `C1a_vs_night` or `C1b_vs_midday` 95% CI upper bound `<= 0.0%`.
- **`INCONCLUSIVE`:** Otherwise.

## 6. Independent verification tolerances (`check.py`, pure Python stdlib)

`check.py` shares zero code with `score.py` and uses independent Spencer (1971) / Duffie–Beckman solar equations (zero pre-registered tolerance widening):
- All 3 external input SHA-256 hashes exact.
- Cohort 1 raw row counts for `BD` and `KS`, duplicate dropped count: exact (`diff == 0`).
- Cohort 1 Spencer vs NOAA: `|diff_rel_pct| <= 0.75` pts (`C1`, `C1a`, `C1b`, `C3`), `|diff_OR| <= 0.02`.
- Cohort 2 (`MARS` all-days raw `clicks_soldeg.csv` Spencer vs NOAA all-days sensitivity): `|diff_rel_pct| <= 0.75` pts.
- Exact algebraic replay from exported `daily_aleutians.csv` and `daily_mars.csv`: `max_abs_diff < 1e-9`.
