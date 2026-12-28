# Pre-registered plan: Cross-ocean crepuscular (dawn + dusk) peak test (11 Atlantic HARPs & Monterey `S470O`)

- **Frozen before downloading Zenodo `10017459` or scoring either cohort:** This plan, `score.py`, `check.py`, and `inputs.sha256` are committed and pushed in Draft PR `#4577` **before** downloading the 5 Atlantic CSVs or computing any crepuscular metric on either cohort.
- **Pre-scoring amendment (2026-12-28, before downloading data or scoring):** Initial freeze commit `0cc888f47b` (`18:24:11 UTC`) targeted Western Aleutian HARPs `BD`/`KS` from Dryad `doi:10.5061/dryad.4tmpg4fg2`. Dryad blocked automated download (`HTTP 401 {"error":"Unauthorized, must have current bearer token"}` on API v2 and `HTTP 403` AWS WAF on `/downloads/file_stream/3230368`), and no public mirror exists. Prior to any scoring, Cohort 1 is replaced with **11 Western North Atlantic Scripps HARPs (`S2802W` / `S2854C`, Zenodo `10017459`, CC0 1.0, direct zero-auth download)**, adding a direct **nocturnal dolphin-masking control (`#2760`)**. Cohort 2 (`MARS` `S470O`) is unchanged.
- **Stage:** Stage 3 (passive-acoustic diel/twilight ecology; zero listener or communication claim).
- **Parent lead:** Post-scoring observation in [`T-2995`](https://github.com/DenisSergeevitch/whales2human/pull/2995) (`#2995`, 5 Gulf of Alaska HARPs `CB, PT, QN, KOA, AB`, `56.2°N–58.7°N`): symmetric crepuscular peaks at both sunrise (`+21.6%` vs `−4 h`) and sunset (`+23.3%` vs `+3 h`), with winter midday dipping below dawn/dusk.

## 1. Relation to closest prior work & exposure audit

Zero acoustic recordings are shared with `T-2995` (5 Gulf of Alaska HARPs), `T-2802` Gulf sites, `T-2900` (Gulf sunset), or `T-2918` (Svalbard Arctic nocturnal `OR = 0.59`).
- **Cohort 1 (Atlantic, 11 HARPs):** Cohen, Frasier, Baumann-Pickering & Hildebrand (2023), *MEPS* 720:1–24 (`doi:10.3354/meps14396`), Dryad `10.6076/D1WS32`, Zenodo [`10017459`](https://zenodo.org/records/10017459), **CC0 1.0** (`S2802W` / `S2854C`, May 2016 – April 2019, `750–1,210 m`, `1,095` days × `288` 5-min bins). Transparent disclosure: previously used in `#2802` (30-min pre-sunrise hole only), `#2854` (moonrise), `#2760` (dolphin masking), and `#2808` (UTC clock check via dolphins); **never** scored for bimodal crepuscular (dawn + dusk) peaks or twilight-vs-midday.
- **Cohort 2 (Pacific, Monterey):** MBARI MARS (`S470O`, `36.7125° N, −122.1869° W`, `891 m`, `2015–2022`, **MIT**). Transparent disclosure: `#2807` (`T-2807`) previously scored `S470O` on pre-sunrise (`−2.5..+2.5 h`); **sunset, midday, and bimodal crepuscular peak contrast were never scored**.

## 2. Site coordinates

- **Atlantic North (`6` sites, `HZ..NFC`):** `HZ (41.06, -66.35)`, `OC (40.23, -67.98)`, `NC (39.83, -69.98)`, `BC (39.19, -72.23)`, `WC (38.37, -73.37)`, `NFC (37.16, -74.47)`.
- **Atlantic South (`5` sites, `HAT..JAX`):** `HAT (35.30, -74.88)`, `GS (33.67, -76.00)`, `BP (32.11, -77.09)`, `BS (30.58, -77.39)`, `JAX (30.28, -80.22)`.
- **Pacific (`1` site):** `MARS (36.7125, -122.1869)`.

Coordinates match `experiments/moonrise/moonrise.py` (Atlantic) and `experiments/pacific-sunrise/score.py` (MARS).

## 3. QC, hourly metric, dolphin-masking control, and solar regime partition

- **Clock & solar geometry:** NOAA / Meeus equations in `score.py`; completely independent Spencer (1971) / Duffie–Beckman equations in pure-stdlib `check.py`. Each UTC hour is evaluated at its midpoint (`t_start + 30 min`).
- **Cohort 1 (Atlantic 11 HARPs):** Exact `1095 × 288 = 315,360`-row 5-minute UTC grid starting `2016-05-01 00:00:00 UTC` (column order `HZ..JAX`). Non-NaN = recorded 5-min bin; `count > 0` = sperm whale present. Aggregate 12 × 5-min bins into each UTC hour, keeping hours with `>= 6` recorded bins (`y = present_bins / recorded_bins`, `h = 1 if present_bins > 0 else 0`).
  - **Dolphin-free control (`C5_dolphin_free`):** Mask out any 5-min bin where ANY of the 4 delphinid tables (`ShortBeakedCommonDolphin`, `RissoGg1`, `RissoGg2`, `ShortFinnedPilotWhale`) has `> 0` clicks (keeping hours with `>= 6` remaining recorded dolphin-free 5-min bins). Directly checks whether nocturnal dolphin masking (`#2760`) artificially creates or alters any daytime/crepuscular pattern.
- **Cohort 2 (`MARS` `S470O`):** Full UTC recording days from `recording_time.mat` with `effort >= 23.0 h` (`>= 2015-08-01`). Aggregate click timestamps (`clicks_soldeg.csv`) into **12 × 5-min bins per UTC hour** (`y = (active 5-min bins) / 12`, `h = 1 if any click in hour else 0`). Sensitivities: 10-min bins (6/hr) and all calendar days without `.mat`.
- **Local solar day & horizon crossings:** `solar_day_int = floor((unix_mid + lon_deg * 240.0) / 86400.0)`. Compute exact daily geometric sunrise `t_sr` and sunset `t_ss` (`α = 0°`, no refraction) via the analytical hour-angle formula at solar noon.
- **Three mutually exclusive regimes (by hour midpoint `t_mid`):**
  - **Twilight (`TW`):** `|t_mid − t_sr| <= 2.0 h` (**Dawn**) OR `|t_mid − t_ss| <= 2.0 h` (**Dusk**). Exclude any day where an hour satisfies both.
  - **Deep night (`NG`):** `α <= 0°` and not in `TW`.
  - **Midday (`MD`):** `α > 0°` and not in `TW`.
- **Qualifying day:** `>= 2` hours in **each** of `TW`, `NG`, and `MD`, plus `>= 1` hour in Dawn and `>= 1` hour in Dusk.

## 4. Endpoints, inference, and random seed

Fixed seed: `20261228`. Non-overlapping **7-day blocks** `(site, solar_day_int // 7)`; `10,000` block-bootstrap resamples for 95% CIs and `10,000` whole-block sign-flip permutations for two-sided `p_block`.

For daily regime means `(TW, NG, MD)` and `non_tw = 0.5 * (NG + MD)`:
- **`C1_vs_all` (Primary):** `rel_pct = 100 * (mean(TW) - mean(non_tw)) / (0.5 * (mean(TW) + mean(non_tw)))`. Monotonic night-to-day steps cancel to `~0%`.
- **`C1a_vs_night`:** `TW` vs `NG` (`rel_pct`, 95% CI, `p_block`).
- **`C1b_vs_midday`:** `TW` vs `MD` (`rel_pct`, 95% CI, `p_block`).
- **`C2_dawn` & `C2_dusk`:** Dawn vs `non_tw` and Dusk vs `non_tw` separately.
- **`C3_diel`:** Standard sunlit (`α > 0°`) vs dark (`α <= 0°`) `rel_pct` + `#2918`-matched `OR_sun` & `OR_noon`.
- **`C4_same_clock_hour`:** Within-day centered (`y − day_mean_y`) `TW` vs non-`TW` (and sunlit vs dark) strictly within the **same `(site, TST hour)`** (`>= 15` hours in each group per cell), removing both any fixed 24-hour clock curve and seasonal abundance.
- **`C5_sensitivities`:** `±1.5 h` and `±3.0 h` twilight widths, elevation-defined twilight (`α ∈ [−12°, +12°]`), **Atlantic dolphin-free control**, Atlantic per-site (`11` sites) and North (`HZ..NFC`) vs South (`HAT..JAX`) split, `MARS` pre/post `#1670` cutoff `2018-12-17`, `MARS` 10-min bins, and `MARS` all calendar days (no `.mat`).

## 5. Pre-registered verdict criteria (evaluated independently per cohort)

Effect-size bar: **`+10.0%`** on `C1_vs_all`.

- **`REPLICATED_CREPUSCULAR`:** `C1_vs_all` `rel_pct >= +10.0%`, 95% CI excludes `0`, `p_block < 0.01`, **BOTH** `C1a_vs_night` and `C1b_vs_midday` have 95% CIs strictly `> 0`, AND **both** `C2_dawn` and `C2_dusk` have 95% CIs strictly `> 0`.
- **`FAIL`:** `C1_vs_all` 95% CI upper bound `< +10.0%`, OR either `C1a_vs_night` or `C1b_vs_midday` 95% CI upper bound `<= 0.0%`.
- **`INCONCLUSIVE`:** Otherwise.

## 6. Independent verification tolerances (`check.py`, pure Python stdlib)

Zero shared code, zero NumPy/SciPy; independent Spencer (1971) / Duffie–Beckman solar equations:
- All 7 external input SHA-256 hashes exact.
- Atlantic `SpermWhale_5minBin.csv` header (`HZ..JAX`) and grid row count (`315,360`) exact.
- Atlantic Spencer vs NOAA: `|diff_rel_pct| <= 0.75` pts (`C1`, `C1a`, `C1b`, `C3`), `|diff_OR| <= 0.02`.
- `MARS` all-days raw `clicks_soldeg.csv` Spencer vs NOAA all-days sensitivity: `|diff_rel_pct| <= 0.75` pts.
- Exact algebraic replay from exported `daily_atlantic_n.csv`, `daily_atlantic_s.csv`, and `daily_mars.csv`: `max_abs_diff < 1e-9`.
