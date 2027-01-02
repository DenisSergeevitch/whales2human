# Exploratory Audit of Monterey 2026 (#5612): Hydrophone-3 `8.5 to 9.0 ms` IPI Anomaly and 1,898 Slow Click Trains

**Scope:** Exploratory secondary audit on 100% local repository tables from [#5612](../monterey-2026/README.md) and historical baselines from [#4622](../monterey-lengths/README.md) and [#4610](../monterey-sizes/README.md), executed strictly under the frozen plan committed before scoring in [`plan.md`](plan.md).
**Reproducibility:** Pure Python stdlib via [`analyze.py`](analyze.py) (with `--no-write` and `--self-test`), independently verified across 100% of data lines in [`summary.txt`](summary.txt) by [`recount.py`](recount.py) (zero shared imports).

---

## Executive Summary

| Track | Pre-Specified Question | Verdict (Frozen Plan Rules) | Headline Evidence | Key Epistemic Limit / Caveat |
| --- | --- | --- | --- | --- |
| **Track 1 (Module B)** | Hydrophone-3 `8.5 to 9.0 ms` IPI anomaly: biological concentration vs persistent H3 hardware/calibration shift | **`BIOLOGICAL_CONCENTRATION_CONSISTENT`** (`D1=LOCALIZED`, `D2=PASS`, `D3=NO_GLOBAL_SHIFT`, `D4=CLEAN`) | `82.9%` of large IPIs in `[8.5, 9.0] ms` during `H3_anom` vs `43.5%` in `H3_other` (`+39.4 pp`, 95% CI `+22.2 to +55.7 pp`, `p = 0.0005`); `H3_other` matches `H2_2023_2024` (`44.2%`, `p = 0.954`); `174/228` (`76.3%`) third-pulse-confirmed H3 trains lie in `[8.5, 9.0] ms`; only `1/111` (`0.90%`) in H3 quiet control; `[8.5, 9.0]` collapsed to `14.4%` (`17/118`) in Mar-Aug 2026 and rebounded in Sep-Oct 2026 (`86.3%`, `82/95`). | Tables alone cannot bench-calibrate H3 gain/ADC or rule out a two-wall cavity echo. H3 whale-day rate outside `H3_anom` (`52.1%`) remains `+6.3 pp` above `H2_2023_2024` (`45.8%`, overlapping CIs). |
| **Track 2 (Module C)** | Quantitative audit of the 1,898 slow echolocation click trains (`pace 1.1 to 2.5 s`, NOT `3 to 8 s` social clangs) | `C-V1`: **`GENUINE_SLOW_TRAINS`**; `C-V2a`: **`SUMMER_ENRICHED`**; `C-V2b`: **`NO_CLEAR_DIEL_DIFFERENCE`**; `C-V3`: **`LARGE_MALE_ASSOCIATED`**; `C-V4a`: **`CO_OCCURS_WITH_HUNTING`**; `C-V4b`: **`PRECEDES_REGULAR`** (see H2/H3 caveat) | `1,898/1,898` exact 1-to-1 join to `trains.csv.gz`; only `10/1,898` (`0.53%`) missed-click screened; `+20.6 pp` higher share in summer (`p = 0.0005`); `21.8%` large-IPI rate (`+11.1 pp` over fast trains) with `58.7%` vs `36.0%` same-day IPI match to regular trains (`p = 0.0005`); `50.3%` within 30 min of regular hunting (`+38.7 pp` over week shifts, `+28.2 pp` over within-day circular shifts, both `p = 0.001`, confirmed on exact-complete `trains <= 24` days). | Pooled directional ordering (`asym = +5.74 pp`, `p = 0.001`; `393` following-only vs `284` preceding-only) is **driven by Hydrophone 3** (`+8.17 pp`, `p = 0.001`, `n = 1,408`) and **does not appear on Hydrophone 2 (2023-2024)** (`-1.22 pp`, `p = 0.744`, `n = 490`). Do not extrapolate as a universal foraging sequence without checking 2015-2022 and raw audio. |

---

## 1. Module A: Fail-Closed Baseline Reproduction and Known-Faults Cross-Check

All 12 local input files passed SHA-256 verification before any CSV was parsed, and every published baseline count from [#5612](../monterey-2026/README.md) and [#4622](../monterey-lengths/README.md) reproduced exactly (`summary.txt`, `[MODULE_A_BASELINE_AND_FAULTS]`):

- **[`every-day.csv`](../monterey-2026/every-day.csv):** `4,141` dates (`2015-08-01` to `2026-12-01`): `3,799` counted, `329` no file, `13` not counted, `0` counted in the `2024-08-08` to `2025-04-09` hydrophone gap. Among counted days: `1,842` with whales (`1,275` row+train, `1,954` neither, `567` row-only, `3` train-only). In 2023 to 2026: `1,159` counted days, `630` whale days, `17,199` trains matching `new-pace.csv` identically date-by-date. October 2025 to January 2026: `115/123` (`93.5%`) whale days.
- **[`trains.csv.gz`](../monterey-2026/trains.csv.gz) and [`monterey-lengths/trains.csv`](../monterey-lengths/trains.csv):** `#5612` holds `8,376` trains (`583` days, `2,150` with spacing, `1,260` large `>= 7.0 ms` on `306` days in `64` stay clusters; 2023 to 2026 subset `6,819` trains on `454` days, `5,377` loud `>= 16`, `1,763` spaced, `473` winter + `574` summer = `1,047` large). `#4622` holds `6,840` trains (`733` large on `183` days) with **0 overlapping dates** against `#5612`, giving `15,216` combined fetched trains across Hydrophones 1, 2, and 3.
- **[`slow-trains.csv`](../monterey-2026/slow-trains.csv):** `1,898` rows on `305` days (`1,341` in summer on `169` days; `4` with `half > 0.5`, `6` with `thirds > 0.5`, `10` total missed-click screened, `4` in summer). Every single row (`1,898/1,898`) matches 1-to-1 with a unique train in `trains.csv.gz` (2023 to 2026), and `trains.csv.gz` (2023 to 2026) contains exactly `1,898` rows with `pace_s >= 1.1 s`. Historical baselines: `463` rows in [`between-trains.csv`](../monterey-sizes/between-trains.csv) (2015 to 2018) and `841` in [`monterey-lengths/slow-trains.csv`](../monterey-lengths/slow-trains.csv) (2019 to 2022).
- **Controls and [`tools/known-faults.csv`](../../tools/known-faults.csv):** Quiet controls match `beside-quiet.txt` (`H2`: `151` loud stretches on `82` days, `0` large; `H3`: `111` on `59` days, `2` large). Published third-pulse summaries match (`H2`: `60` trains / `22` days, `2 * IPI = 1.01`, `334/1,000`; `H3`: `228` trains / `79` days, `2 * IPI = 1.04`, `0/1,000`). Scanning `tools/known-faults.csv` yields exactly `2` Monterey/MARS entries (`monterey-16k-clock` and `mars-sun-height`) and **0 documented Hydrophone-3 calibration or IPI faults**; this audit uses minute/hour adjacency windows (`600 to 3,600 s`) unaffected by 1-second 16 kHz file offsets and computes solar elevation at true MBARI MARS coordinates (`36.7128 N, 122.1869 W`).

---

## 2. Module B: Diagnostics of the Hydrophone-3 `8.5 to 9.0 ms` IPI Anomaly

### 2.1 Cross-Hydrophone Distribution and Sharp Temporal Localization (B1)

| Period / Window | Large Trains (`>= 7.0 ms`) | In `[8.5, 9.0] ms` | Share `[8.5, 9.0]` (Train-Wt, 95% Week CI) | Share `[8.5, 9.0]` (Day-Wt) | Median Large IPI (IQR), ms | Small `< 7.0 ms` Median (IQR), ms |
| --- | ---: | ---: | --- | ---: | --- | --- |
| `H1` (`2015-08..2017-06`) | 379 | 113 | `29.8%` (`18.9 to 42.4%`) | `26.7%` | `8.077` (`0.646`) | `3.148` (`2.091`) |
| `H2` (`2017-06..2024-08`) | 798 | 308 | `38.6%` (`30.0 to 47.9%`) | `39.0%` | `8.443` (`0.802`) | `2.939` (`2.210`) |
| `H2_2023_2024` (`our scan`) | 231 | 102 | `44.2%` (`28.7 to 60.5%`) | `43.8%` | `8.575` (`0.844`) | `3.126` (`2.209`) |
| `H3` (all `2025-04..2026-12`) | 816 | 525 | `64.3%` (`53.4 to 73.7%`) | `62.8%` | `8.710` (`0.853`) | `3.153` (`2.759`) |
| `H3_pre` (`2025-04..2025-08`) | 101 | 38 | `37.6%` (`0.0 to 58.9%`) | `32.3%` | `8.070` (`0.844`) | `3.204` (`2.993`) |
| **`H3_anom` (`2025-09..2026-02`)** | **432** | **358** | **`82.9%` (`73.4 to 89.2%`)** | **`82.3%`** | **`8.790` (`0.250`)** | **`3.016` (`2.657`)** |
| `H3_post` (`2026-03..2026-12`) | 283 | 129 | `45.6%` (`29.8 to 62.7%`) | `44.5%` | `8.469` (`1.054`) | `3.289` (`2.960`) |
| **`H3_other` (`H3_pre U H3_post`)** | **384** | **167** | **`43.5%` (`29.3 to 57.2%`)** | **`41.7%`** | **`8.284` (`1.037`)** | **`3.234` (`2.953`)** |

Four findings strongly separate a localized biological concentration from a persistent Hydrophone-3 hardware or ADC calibration shift:

1. **Zero persistent H3 baseline shift outside `H3_anom`:** `H3_other` (`43.5%`, median `8.284 ms`) is statistically indistinguishable from detector-matched `H2_2023_2024` (`44.2%`, median `8.575 ms`): difference `-0.67 pp` (95% CI `-21.3 to +19.6 pp`, week-permutation `p = 0.9540`), median difference `-0.2906 ms` (CI `-0.6968 to +0.4488 ms`, `p = 0.6092`). Both `H3_pre` (`37.6%`, `p = 0.732`) and `H3_post` (`45.6%`, `p = 0.915`) match `H2_2023_2024`, and `H3_other` matches full `H2` (`+4.9 pp`, `p = 0.620`).
2. **Sharp temporal localization and dispersion collapse in `H3_anom`:** Comparing `H3_anom` against `H3_other` (`0` split boundary ISO weeks) yields **`+39.4 pp`** (95% CI `+22.2 to +55.7 pp`, `p = 0.000500`, `0/2,000` exceedances; day-weighted `+40.6 pp`), median shift `+0.5066 ms` (`p = 0.001999`), and a **76% collapse in large-IPI IQR** from `1.037 ms` in `H3_other` to `0.250 ms` in `H3_anom`. Meanwhile, small spacings (`< 7.0 ms`) show **no upward shift** (`H2_2023_2024: 3.126 ms`, `H3_pre: 3.204 ms`, `H3_anom: 3.016 ms`, `H3_post: 3.289 ms`), contradicting a multiplicative ADC clock error.
3. **Vanishing in spring-summer 2026 and autumn recurrence across years:** Monthly profiles (`B1_MONTH`) reveal that on Hydrophone 3 between **March and August 2026**, `[8.5, 9.0] ms` collapsed to **`17/118` (`14.4%`)** (`0/11` Mar, `5/7` Apr, `0/8` May, `10/69 = 14.5%` Jun, `1/14 = 7.1%` Jul, `1/9 = 11.1%` Aug; medians `7.59 to 7.94 ms`), before **rebounding in September-October 2026 (`26/27 = 96.3%` and `56/68 = 82.4%`, medians `8.79` and `8.76 ms`)**, mirroring September-October 2025 (`90.0%` and `91.2%`) and recalling an earlier wave on **Hydrophone 2** in June-September 2023 (`44/45 = 97.8%` in June 2023, `12/13` in July-September 2023).
4. **Same-day coexistence and natural within-band spread:** On multi-train days with at least one `[8.5, 9.0] ms` train, another large spacing `> 0.30 ms` away occurred on the same day in **`31.6%` (`25/79`)** of `H3_anom` days and **`46.5%` (`20/43`)** of `H3_other` days (comparable to `H2`: `31.3%`, `25/80`), showing H3 did not clamp all detections to one delay. Dispersion inside `[8.5, 9.0] ms` is nearly identical across `H3_anom` (`SD = 0.123 ms`, `IQR = 0.200 ms`, peak bin `8.8 to 8.9 ms`), `H3_other` (`SD = 0.113 ms`, peak `8.8 to 8.9 ms`), and `H2_2023_2024` (`SD = 0.121 ms`, peak `8.8 to 8.9 ms`). Monthly medians drifted slightly upward inside `H3_anom` (`8.72 ms` Sep 2025 to `8.87 ms` Jan 2026), consistent with either slow drift of one male or turnover among several ~16.5 to 17.0 m males.

### 2.2 Third-Pulse Selection Reconstruction and Quiet-Control Audit (B2)

- **Exact reconstruction of `lengths.py` `best()` (`B2_PULSES_RECON`):** Reapplying `spacing >= 7.0 ms`, `loud >= 25`, `>= 3` trains within `0.15 ms` on the same day, top 3 loudest per day reproduces [`pulses-second.txt`](../monterey-2026/pulses-second.txt) (`60` trains / `22` days) and [`pulses-third.txt`](../monterey-2026/pulses-third.txt) (`228` trains / `79` days) exactly. Of the `228` H3 trains where `#5612` confirmed a third pulse at `2 * IPI` (`1.04`, `0/1,000` permutation exceedances), **`174/228` (`76.3%`)** fall inside `[8.5, 9.0] ms` (`134/147 = 91.2%` of the `H3_anom` subset). A single-bounce seabed or frame reflection does not generate a `2 * IPI` third pulse (though a two-wall cavity echo cannot be ruled out from tables alone).
- **Quiet loud-sound control (`B2_QUIET`):** In [`quiet-from-2025.csv`](../monterey-2026/quiet-from-2025.csv), only **`1/111` (`0.90%`)** loud non-train stretches fell in `[8.5, 9.0] ms` (`2025-06-26: 8.818 ms`, outside `H3_anom`; the only other large stretch was `2026-05-26: 9.768 ms`), versus **`13.68%` (`525/3,839`)** of loud H3 click trains (15x lower). In [`quiet-until-2024.csv`](../monterey-2026/quiet-until-2024.csv) (H2), `0/151` (`0.00%`) were large.

### 2.3 Covariate Independence: Noise, Clock Beats, Loudness, Pace, and Diel Cycle (B3)

- **Ambient noise:** Daily median `noise` is virtually flat across deployments (`H2_2023_2024: 88.12 dB`, `H3_pre: 86.64 dB`, `H3_anom: 87.55 dB`, `H3_post: 88.68 dB`). On H3, `rho(noise, day_share_85_90) = -0.063` (95% CI `-0.199 to +0.091`) and inside `H3_anom` `-0.009` (`-0.170 to +0.155`); quieter vs noisier day halves differ by only `+5.8 pp` (`-7.1 to +18.3 pp`). One nuance noted transparently: within `H3_anom`, `rho(noise, day_median_large_ipi) = +0.259` (CI `+0.077 to +0.447`), reflecting slightly higher ambient noise in December 2025 to February 2026 when the monthly median rose from `8.72` to `8.87 ms`, while the `[8.5, 9.0] ms` share itself showed zero noise correlation (`-0.009`).
- **Clock-beat interference:** `0/178` counted days in `H3_anom` had `rows_on_a_clock > 0` (`1/587` across all of H3, with `0` large trains on that day), eliminating machine-clock contamination.
- **Click loudness and pace:** On H3, `[8.5, 9.0] ms` share is *higher* in high-SNR trains (`loud >= 25`: `67.9%` on H3, `85.2%` in `H3_anom`) than in `16 to 24` loud-click trains (`55.3%` and `75.5%`), and rises monotonically with slower click pace across both `H3` (`fast 45.5%`, `middle 46.4%`, `reg_slow 62.3%`, `slow 85.3%`), `H3_other` (`28.1%`, `22.3%`, `40.9%`, `75.8%`), and `H2_2023_2024` (`0.0%`, `31.4%`, `40.9%`, `64.7%`).
- **Diel timing:** `[8.5, 9.0] ms` trains show modest circular concentration (`R_diel = 0.247` in `H3_anom`, `0.194` in `H3_other`, comparable to `0.298` on `H2_2023_2024`) and span all four Pacific Standard Time 6-hour quadrants (`47, 113, 119, 79` in `H3_anom`), inconsistent with a fixed-hour scheduled instrument ping.

### 2.4 Sensitivity of `#5612` Conclusions Without `H3_anom` (B4)

| `#5612` Result | With `H3_anom` (`full`) | Without `H3_anom` | `H3_other` Alone | Takeaway |
| --- | --- | --- | --- | --- |
| Whale-day presence (H3) | `62.7%` (`368/587`, CI `55.5 to 70.0%`) | `52.1%` (`213/409`, CI `44.4 to 60.6%`) | `52.1%` (`H3_pre 53.7%`, `H3_post 51.3%`) | Drops near `H1` (`50.2%`) and overlaps `H2_2023_2024` (`45.8%`, CI `40.4 to 51.3%`), though a modest H3 detection-range gain remains unexcluded. |
| Winter/summer pace ratio (all 2023-2026) | `0.9059` (`0.818 to 1.001`, `1,946/2,000 < 1`) | `0.8947` (`0.804 to 0.997`, `1,958/2,000 < 1`) | `H3: 0.9098` (was `0.9318`) | Slightly stronger without `H3_anom`; pooled within-hydrophone stays `0.9261` (was `0.9326`). |
| Within-day large-IPI agreement (`alike_015`) | Winter `59.2%` vs `30.6%`; Summer `59.5%` vs `27.5%` (`p = 0.0005`) | Winter `58.4%` vs `20.8%`; Summer `59.6%` vs `24.0%` (`p = 0.0005`) | Winter `52.6%` vs `17.1%`; Summer `52.9%` vs `21.5%` (`p = 0.0005`) | Completely intact without `H3_anom`; chance baseline drops sharply when `H3_anom` is removed. |
| Fast vs slow large-IPI relative rate | `0.517` (`0.337 to 0.710`); `33.4% <= 0.8 s` | `0.478` (`0.232 to 0.726`); `34.1% <= 0.8 s` | `0.801` (`0.424 to 1.366`); `35.2% <= 0.8 s` | Overall `#5612` pace-size rule remains intact without `H3_anom`. |
| Stay `10 to 400 d` background `alike_015` | **`25.1%`** (`18,047` day-pairs; `40.1%` inside `H3_anom`) | **`17.4%`** (`5,565` day-pairs; `11yr: 17.3%`) | **`16.5%`** (matches `H2_2023_2024: 16.3%`) | **`H3_anom` directly caused the inflated 25% background agreement in `#5612`!** |
| Stay `6-18 h` / `48-120 h` MLE (`p`) and excess `alike_015` | `p = 52%` / `38%`; excess `+24.7 pp` / `+16.9 pp` | `p = 53%` / `30%`; excess `+32.1 pp` / `+18.8 pp` (`11yr`: `p = 62%` / `21%`) | `p = 43%` / `22%`; excess `+24.4 pp` / `+13.2 pp` | Removing `H3_anom` restores short-lag excess (`+32.1 pp`) and lowers `p_48_120`, though multi-day `ex_48_120` remains `> 0` (reflecting the autumn 2026 recurrence). |

---

## 3. Module C: Quantitative Audit of the 1,898 Slow Click Trains (`slow-trains.csv`)

### 3.1 Identity, Completeness, Tempo, and Missed-Click Purity (C1 and C2 -> `GENUINE_SLOW_TRAINS`)

- **Operational scope:** The `1,898` rows of [`slow-trains.csv`](../monterey-2026/slow-trains.csv) are **slow echolocation/usual-click trains (`pace 1.100 to 2.363 s`, median `1.369 s`, IQR `1.232 to 1.545 s`, median `26` gaps / `27` clicks, median duration `37.91 s`, median `23` loud clicks)**, matching historical MBARI slow trains closely (`2015-2018` median `1.342 s`; `2019-2022` median `1.360 s`). They are distinct from `3 to 8 s` social slow clicks (clangs).
- **Subsampling & boundaries:** Because `trains.csv.gz` and `slow-trains.csv` sample at most 24 evenly-ordered trains per day, **`469/1,898` (`24.7%`, `128` days)** fall on exact-complete days (`trains <= 24`, zero subsampling loss) and `1,429` (`177` days) fall on capped days (`trains > 24`). Near UTC midnight: `20` start `< 600 s`, `21` end `> 85,800 s`, and `0` exceed `86,400 s`.
- **Missed-click purity:** Only `10/1,898` (`0.53%`; `4` on H2, `6` on H3) meet the missed-click screen (`half > 0.5` or `thirds > 0.5`), leaving `1,888` clean trains. Median `half = 0.0000` and median `thirds = 0.0000` in every slow pace band (`1.1-1.3`, `1.3-1.6`, `1.6-2.0`, `2.0-2.5 s`; `q90 half = 0.050`, `q90 thirds = 0.000`), and rank correlations with pace are negligible (`rho(pace, half) = +0.024`, CI `-0.020 to +0.068`; `rho(pace, thirds) = +0.078`, CI `+0.026 to +0.127`, dropping to `+0.051`, CI `-0.003 to +0.098` on `clean_1888`). Note transparently that `5/77` (`6.5%`) trains in the slowest `2.0 to 2.5 s` bin triggered the missed-click screen; excluding all `10` leaves every C2 to C6 estimate virtually unchanged.

### 3.2 Seasonal and Diel Rhythms (C3 -> `SUMMER_ENRICHED`, `NO_CLEAR_DIEL_DIFFERENCE`)

- **Strong summer enrichment on both hydrophones:** Slow trains make up **`37.7%` (`1,341/3,556`)** of fetched summer trains vs **`17.1%` (`557/3,263`)** in winter: **`+20.6 pp`** (95% CI `+13.3 to +27.9 pp`, week-permutation `p = 0.000500`, `0/2,000`; day-weighted `+17.7 pp`). This holds independently on **`H2_2023_2024`** (`39.5%` vs `8.7%`, `+30.7 pp`, `p = 0.000500`) and **`H3`** (`37.1%` vs `22.2%`, `+14.9 pp`, `p = 0.0040`), and remains positive in `H3_no_anom` (`+11.0 pp`, CI `+0.2 to +22.5 pp`, `p = 0.102`) and `complete_le24` (`+10.1 pp`, CI `+0.3 to +20.5 pp`, `p = 0.053`). Calendar-month shares peak in **June (`37.8%`), July (`40.4%`), September (`52.6%`), and October (`37.6%`)** versus January to May (`9.6 to 15.4%`).
- **No diel separation from regular trains:** Night share (`solar altitude < 0 deg` at `36.7128 N, 122.1869 W`) is `36.6%` for slow trains vs `37.9%` for regular trains (`-1.3 pp`, CI `-7.0 to +4.4 pp`, `p = 0.580`; mixed days `-1.4 pp`, `p = 0.691`), with matching circular concentrations (`R_diel = 0.184` vs `0.189`).

### 3.3 Whale Size / IPI Identity and Same-Day Continuity (C4 -> `LARGE_MALE_ASSOCIATED`)

- **Large-male enrichment:** Among loud slow trains (`n = 1,528`), **`21.8%` (`333/1,528`)** yield large spacings (`>= 7.0 ms`), more than double fast trains `< 0.6 s` (`10.7%`, `60/563`, diff **`+11.1 pp`**, CI `+6.9 to +15.1 pp`) and slightly above `reg_slow` `0.8 to 1.1 s` (`19.6%`, diff `+2.2 pp`, CI `-1.2 to +5.4 pp`). Strikingly, **`81.1%` (`270/333`)** of large-IPI slow trains fall in `[8.5, 9.0] ms` (both on H3 `85.3%` and on H2 `64.7%`, and `75.8%` in `H3_other`). Within large-IPI slow trains, `pace` and `spacing_ms` do not correlate strongly (`rho = +0.074`, CI `-0.061 to +0.209`, `p = 0.167`).
- **Same-day IPI matching with regular hunting trains:** Across `113` days having both a large-IPI slow train and a large-IPI regular train (`< 1.1 s`), **`58.7%`** of `(slow, regular)` pairs agree within `0.15 ms` vs **`36.0%`** under the hydrophone-and-season-stratified day-shuffle null (excess **`+22.7 pp`**, `p = 0.000500`). This excess is even larger outside `H3_anom` (`59.1%` vs `30.0%`, `+29.0 pp`, `p = 0.000500`) and on **`H2_2023_2024` alone (`74.9%` vs `27.3%`, `+47.6 pp`, `p = 0.000500`)**. Thus `1.1 to 2.5 s` slow trains are produced largely by the same large males that click at `< 1.1 s` on the same day.

### 3.4 Temporal Adjacency and Preceding-vs-Following Ordering (C5 and C6)

Of `305` slow-train days, `285` (`93.4%`) are mixed days containing **`95.9%` (`1,821/1,898`)** of all slow trains (only `20` slow-only days with `77` trains). Across all `1,898` slow trains, only `2` strict time overlaps with regular trains occur (`0` for `pace < 0.8 s`), and `25` trains at `W = 1,800 s` gain adjacency solely via a cross-midnight neighbor on a contiguous counted day.

| Stratum (Horizon `W`) | `n` | Any Adj (`<= W`) | Excess vs 8-Lag Week Shift (95% CI, `p_wk_perm`) | Mixed-Day Circular Excess (`p_circ`) | `br / fo / po / iso` | `asym_tw = P(next) - P(prev)` (95% CI, `p_sf`) | `asym_dw` (`p_sf_dw`) |
| --- | ---: | ---: | --- | --- | --- | --- | --- |
| **`all_1898` (`1800 s`, primary)** | **1,898** | **`50.3%`** | **`+38.7 pp`** (`+34.5 to +43.4`, `p=0.001`) | **`+28.2 pp`** (`p=0.001`) | `277 / 393 / 284 / 944` | **`+5.74 pp`** (`+2.54 to +8.70`, `p=0.0010`) | **`+6.18 pp`** (`p=0.0030`) |
| `all_1898` (`600 s`) | 1,898 | `30.2%` | `+24.8 pp` (`+21.0 to +29.3`, `p=0.001`) | `+20.2 pp` (`p=0.001`) | `100 / 278 / 196 / 1324` | `+4.32 pp` (`+1.76 to +6.93`, `p=0.0010`) | `+3.44 pp` (`p=0.0995`) |
| `all_1898` (`3600 s`) | 1,898 | `66.1%` | `+48.8 pp` (`+43.8 to +54.1`, `p=0.001`) | `+33.4 pp` (`p=0.001`) | `548 / 396 / 311 / 643` | `+4.48 pp` (`+1.05 to +7.77`, `p=0.0120`) | `+3.25 pp` (`p=0.1564`) |
| **`complete_le24` (`1800 s`)** | **469** | **`46.9%`** | **`+41.2 pp`** (`+34.9 to +47.5`, `p=0.001`) | **`+38.7 pp`** (`p=0.001`) | `67 / 91 / 62 / 249` | **`+6.18 pp`** (`+0.22 to +12.37`, `p=0.0585`) | `+5.24 pp` (`p=0.1524`) |
| `clean_1888` (`1800 s`) | 1,888 | `50.1%` | `+38.5 pp` (`+34.3 to +43.4`, `p=0.001`) | `+28.0 pp` (`p=0.001`) | `272 / 391 / 283 / 942` | `+5.72 pp` (`+2.89 to +8.76`, `p=0.0005`) | `+6.09 pp` (`p=0.0015`) |
| `reg_lt08` (`1800 s`) | 1,898 | `25.9%` | `+19.2 pp` (`+15.5 to +23.4`, `p=0.001`) | `+15.5 pp` (`p=0.001`) | `65 / 243 / 184 / 1406` | `+3.11 pp` (`+0.38 to +5.78`, `p=0.0310`) | `+4.06 pp` (`p=0.0270`) |
| `no_cross_midnight` (`1800 s`) | 1,898 | `48.9%` | n/a | n/a | `270 / 384 / 275 / 969` | `+5.74 pp` (`+2.89 to +8.68`, `p=0.0005`) | `+6.64 pp` (`p=0.0010`) |
| **`H2_2023_2024` (`1800 s`)** | **490** | **`46.9%`** | **`+42.2 pp`** (`+33.4 to +55.0`, `p=0.001`) | **`+26.9 pp`** (`p=0.001`) | `62 / 81 / 87 / 260` | **`-1.22 pp`** (`-6.51 to +5.62`, `p=0.7436`) | `+3.94 pp` (`p=0.3753`) |
| **`H3` (`1800 s`)** | **1,408** | **`51.4%`** | **`+37.5 pp`** (`+32.7 to +42.4`, `p=0.001`) | **`+28.7 pp`** (`p=0.001`) | `215 / 312 / 197 / 684` | **`+8.17 pp`** (`+5.28 to +11.05`, `p=0.0010`) | **`+7.08 pp`** (`p=0.0020`) |
| `summer` (`1800 s`) | 1,341 | `45.8%` | `+36.3 pp` (`+31.5 to +41.9`, `p=0.001`) | `+23.9 pp` (`p=0.001`) | `143 / 265 / 206 / 727` | `+4.40 pp` (`+0.49 to +8.34`, `p=0.0505`) | `+4.70 pp` (`p=0.0825`) |
| `winter` (`1800 s`) | 557 | `61.0%` | `+44.6 pp` (`+38.4 to +51.9`, `p=0.001`) | `+38.2 pp` (`p=0.001`) | `134 / 128 / 78 / 217` | `+8.98 pp` (`+4.83 to +13.77`, `p=0.0010`) | `+8.02 pp` (`p=0.0155`) |

- **Co-occurrence (`CO_OCCURS_WITH_HUNTING`) is completely robust:** Both visit-level co-occurrence (`+38.7 pp` over 8-lag week shifts, `p = 0.001`) and minute-scale local clustering within mixed days (`+28.2 pp` over within-day circular shifts, `p = 0.001`) hold strongly in every single stratum, including exact-complete days (`trains <= 24`: `+41.2 pp` and `+38.7 pp`, both `p = 0.001`; only `25` of `469` complete-day slow trains sit within `1,800 s` of a capped neighbor day) and both hydrophones (`H2`: `+42.2 pp` / `+26.9 pp`; `H3`: `+37.5 pp` / `+28.7 pp`).
- **Adjacent pace and IPI continuity (`C6_TRANSITION`):** Nearest preceding and following regular trains have nearly identical adult-male median paces (`0.868 s` and `0.871 s`). Among adjacent (`<= 1,800 s`) large-IPI `(slow, regular)` pairs (`85` pairs across `40` days), **`64.7%`** agree within `0.15 ms` (CI `51.9 to 76.0%`), significantly exceeding the hydrophone-season shuffle null (`41.8%`, `p = 0.000500`) and `+10.7 pp` above non-adjacent same-day pairs (`54.0%`, CI `46.9 to 60.9%`, diff CI `-2.4 to +22.5 pp`).
- **Important qualification on `PRECEDES_REGULAR`:** Under the frozen pooled rule, `C-V4b` triggers `PRECEDES_REGULAR` (`asym_tw = +5.74 pp`, `p = 0.0010`; `asym_dw = +6.18 pp`, `p = 0.0030`; `nearest_next_sh = 56.6%`, same positive direction at `600 s`, `3,600 s`, `clean_1888`, `reg_lt08`, `no_cross_midnight`, `complete_le24`, `summer`, and `winter`). **However, hydrophone stratification shows that this asymmetry is concentrated on Hydrophone 3 (`+8.17 pp`, `p = 0.0010`, `n = 1,408`) and does not replicate in `H2_2023_2024` (`-1.22 pp`, `p = 0.744`, `n = 490`; day-weighted `+3.94 pp`, `p = 0.375`).** Accordingly, slow-before-regular ordering should be treated as an exploratory H3-concentrated lead (requiring historical 2015-2022 replication and raw-waveform verification), not a confirmed universal behavioral sequence.

---

## 4. Exact Replay Commands

```sh
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 nice -n 10 python3 -I -B experiments/monterey-2026-audit/analyze.py --self-test
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 nice -n 10 python3 -I -B experiments/monterey-2026-audit/analyze.py --no-write
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 nice -n 10 python3 -I -B experiments/monterey-2026-audit/recount.py --self-test
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 nice -n 10 python3 -I -B experiments/monterey-2026-audit/recount.py
```

---

## 5. Recommended Follow-Up Tests

1. **Historical `2015 to 2022` directional adjacency check (`monterey-lengths/trains.csv`):** Test whether `pace >= 1.1 s` slow trains precede `< 1.1 s` regular trains on H1 (`2015 to 2017`) and H2 (`2017 to 2022`) to resolve whether the `+8.2 pp` H3 asymmetry is a recurring Monterey pattern or specific to the 2025-2026 large-male cohort.
2. **Raw-waveform & calibration audit of the two autumn `[8.5, 9.0] ms` waves (`2025-09..2026-02` and `2026-09..10`):** Inspect 256 kHz MBARI MARS audio and deployment-3 hydrophone calibration metadata to test whether the `8.72 -> 8.87 ms` drift represents a single returning male vs multiple ~16.5 to 17.0 m males and to bound any H3 detection-range difference relative to H2.
