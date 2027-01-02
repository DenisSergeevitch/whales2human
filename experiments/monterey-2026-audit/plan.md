# Exploratory Audit Plan: Monterey 2026 (#5612) Hydrophone-3 IPI Anomaly and 1,898 Slow Click Trains

**Status:** Exploratory secondary audit on published local tables (frozen before any new scoring; never claims confirmation on independent recordings).
**Parent result:** [#5612](../monterey-2026/README.md) (`experiments/monterey-2026/`), plus historical MBARI MARS baseline tables from [#4622](../monterey-lengths/README.md) and [#4610](../monterey-sizes/README.md).
**Data policy:** 100% local repository files (< 1 MiB each), zero audio downloads, zero new binary artifacts, pure Python standard library.

---

## 1. Scientific Questions and Prior Context

In [#5612](../monterey-2026/README.md), four counts were run on MBARI MARS recordings off Monterey, California (890 to 891 m depth, 36.7128 N, 122.1869 W) through 1 December 2026. Two open empirical puzzles emerged directly from those published tables:

1. **Hydrophone-3 `8.5 to 9.0 ms` IPI concentration:** In the same-male persistence test ([`stay.txt`](../monterey-2026/stay.txt)), 6 to 18 hour and 48 to 120 hour agreement dropped to 52% and 38% (neither rule held), while the 10 to 400 day background agreement within `0.15 ms` rose from 15% in 2015 and 2017 to 2022 ([`monterey-stay/plan.md`](../monterey-stay/plan.md)) to 25%. The post-count note in [#5612](../monterey-2026/README.md) flagged that from September 2025 to February 2026 on Hydrophone 3, most large inter-pulse intervals (IPIs, `>= 7.0 ms`) clustered in `8.5 to 9.0 ms`, and October 2025 to January 2026 had whales on 115 of 123 counted days (90 to 97% per month).
   - **Competing hypotheses to distinguish within tabular limits:**
     - **H-Bio (biological concentration / resident male or narrow size cohort):** The `8.5 to 9.0 ms` concentration is temporally localized to the September 2025 to February 2026 window (`H3_anom`), does not appear in non-train loud-sound controls on Hydrophone 3, exhibits the published third pulse at `2 * IPI`, leaves Hydrophone 3 outside `H3_anom` (`H3_other`) comparable to Hydrophone 2, coexists with other large IPIs on the same days, and is not explained by daily ambient noise, clock-like machine interference, or a fixed UTC schedule.
     - **H-Hw (persistent hardware, sensitivity, calibration, or multipath echo shift on Hydrophone 3):** A hydrophone-3 sampling/clock drift, resonant/multipath reflection, or persistent detector-coupling shift creates an elevated `8.5 to 9.0 ms` share or upward IPI shift across all Hydrophone 3 months (`H3_pre`, `H3_anom`, `H3_post`), or leaks into non-train loud sounds, or lacks a third pulse, or scales systematically with noise/clock-beat covariates.
   - **Epistemic boundary:** Local summary tables (`every-day.csv`, `trains.csv.gz`, `quiet-*.csv`, `pulses-*.txt`) cannot inspect raw waveforms or bench-calibrate the ADC clock or hydrophone sensitivity. This audit strictly classifies whether the tabular evidence matches H-Bio, H-Hw, or a mixed pattern, without claiming waveform-level proof.

2. **Quantitative structure of the 1,898 slow click trains (`slow-trains.csv`):** In [#5612](../monterey-2026/README.md), [`slow-trains.csv`](../monterey-2026/slow-trains.csv) lists 1,898 trains from 2023 to 2026 screened for missed clicks in [`between.txt`](../monterey-2026/between.txt).
   - **Critical operational distinction:** As defined in [`experiments/monterey-sizes/between.py`](../monterey-sizes/between.py), `slow-trains.csv` is the subset of the daily sampled trains (`<= 24` trains/day from `monterey_pace.py`, 20 or more clicks with inter-click interval `0.35 to 2.5 s`) having median click pace `>= 1.1 s` (up to `2.5 s`). These are **slow echolocation/usual-click trains (`1.1 to 2.5 s`)**, NOT classical social slow clicks / clangs (`3 to 8 s` ICI, which `monterey_pace.py` excludes).
   - **Questions audited:** (i) exact 1-to-1 reconciliation with `trains.csv.gz` and subsampling completeness (`trains <= 24` vs capped days); (ii) tempo, gap-count, duration, and sub-threshold missed-click energy (`half`, `thirds`) structure; (iii) seasonal, hydrophone, and diel (UTC and local solar) rhythms relative to regular trains (`pace < 1.1 s`); (iv) whale size (IPI) association and same-day IPI matching with regular trains; (v) temporal adjacency to regular hunting trains (preceding vs following vs bracketed vs isolated) under calendar week-shift, week-permutation, within-day circular-shift, and week-clustered time-reversal controls.

### What Was Already Seen Before Freezing This Plan

Only published documentation, scripts, summary `.txt` outputs, CSV headers (`head -n 5`), and file SHA-256 digests were read prior to committing this plan:
- [`experiments/monterey-2026/README.md`](../monterey-2026/README.md), [`plan.md`](../monterey-2026/plan.md), `*.py`, and `*.txt` outputs (`every-day.txt`, `replay.txt`, `rules.txt`, `lengths.txt`, `beside-*.txt`, `between.txt`, `stay.txt`, `pace.txt`, `months.txt`, `pulses-second.txt`, `pulses-third.txt`).
- [`experiments/monterey-lengths/README.md`](../monterey-lengths/README.md), [`lengths.py`](../monterey-lengths/lengths.py), [`experiments/monterey-stay/plan.md`](../monterey-stay/plan.md), [`stay.py`](../monterey-stay/stay.py), [`experiments/monterey-sizes/README.md`](../monterey-sizes/README.md), [`pace.py`](../monterey-sizes/pace.py), [`between.py`](../monterey-sizes/between.py).
- [`tools/known-faults.csv`](../../tools/known-faults.csv) and [`SOURCES.md`](../../SOURCES.md) (`S470M`, `S470O`).
- No new distributions, correlations, adjacency statistics, or sub-window breakdowns were computed on any CSV before this plan was committed.

---

## 2. Pinned Local Inputs and SHA-256 Gate

Both `analyze.py` and the independent verifier `recount.py` MUST verify all 12 SHA-256 digests before parsing the first CSV byte, failing closed (non-zero exit) on any mismatch:

| # | Relative Path | Role | Expected SHA-256 |
| --- | --- | --- | --- |
| 1 | [`experiments/monterey-2026/every-day.csv`](../monterey-2026/every-day.csv) | 4,141-day UTC calendar (2015-08-01 to 2026-12-01) | `fef70a2881d5cf0f61ce3abfd4bd528c416b1289a5a7263f5e7087aca0002791` |
| 2 | [`experiments/monterey-2026/trains.csv.gz`](../monterey-2026/trains.csv.gz) | 8,376 trains (2016 and 2023-2026) | `f482a951e7bbd2c3b047cad85bfb8a320041eac5e6d6804faa8989d6334df384` |
| 3 | [`experiments/monterey-2026/slow-trains.csv`](../monterey-2026/slow-trains.csv) | 1,898 slow trains (2023-2026, `pace >= 1.1 s`) | `68145bc763c33743ce13c83b2a6a457f2a827be34e498c0ae9c2fb9d8dc491a3` |
| 4 | [`experiments/monterey-2026/new-pace.csv`](../monterey-2026/new-pace.csv) | 1,159 daily train counts and paces (2023-2026) | `0277f315d4e27a2925d132bfa02a8780bef6b6c75baeb6b226ea71fab5f23323` |
| 5 | [`experiments/monterey-2026/quiet-until-2024.csv`](../monterey-2026/quiet-until-2024.csv) | Non-train loud-sound control, H2 (2023-2024) | `1a20c12d095f83dbb52810bb92f0f869f1d1280b02e2678fa604f9fe836a2d38` |
| 6 | [`experiments/monterey-2026/quiet-from-2025.csv`](../monterey-2026/quiet-from-2025.csv) | Non-train loud-sound control, H3 (2025-2026) | `d6f24ed29b112509373b415524b81ab4846516199b1144ea8d2adeb89358b780` |
| 7 | [`experiments/monterey-2026/pulses-second.txt`](../monterey-2026/pulses-second.txt) | Published 3rd-pulse test, H2 (2023-2024) | `1f5b6e2525622a17e90f6b94b6f73cc39f42536e30a797439bf14d6f17d9aa7a` |
| 8 | [`experiments/monterey-2026/pulses-third.txt`](../monterey-2026/pulses-third.txt) | Published 3rd-pulse test, H3 (2025-2026) | `4c51adc4042a0c4dae72475b214d13ea9fbf7e59f64f314002f2348550a2bd0f` |
| 9 | [`experiments/monterey-lengths/trains.csv`](../monterey-lengths/trains.csv) | 6,840 historical trains (2015, 2017-2022) | `23ad383728d0dc0d590af8a6d2b113b57b768659aeb6c701d195af9348875628` |
| 10 | [`experiments/monterey-lengths/slow-trains.csv`](../monterey-lengths/slow-trains.csv) | 841 historical slow trains (2019-2022, H2) | `abab5c6aa633f5050542e9819a1023105394e18988bad6759ef844c8aa1c717d` |
| 11 | [`experiments/monterey-sizes/between-trains.csv`](../monterey-sizes/between-trains.csv) | 463 historical slow trains (2015-2018, H1/H2) | `1bbfa54921a871f460996c36871d7fd95f02e85b1e61fcc24ca0e97f0ea2bd31` |
| 12 | [`tools/known-faults.csv`](../../tools/known-faults.csv) | Repository-wide data-fault ledger | `5623f18ec56dea2cff0082851dd6a1e25cb30c48bc6730cbcb64ba75ce413361` |

---

## 3. Operational Definitions, Conventions, and Shared Primitives

### 3.1 Hydrophone Periods and Sub-Windows (Inclusive UTC Dates)

From [`every_day.py`](../monterey-2026/every_day.py) and MBARI MARS deployment records:
- **H1 (Hydrophone 1):** `2015-08-01` to `2017-06-12`. Combined across `monterey-lengths/trains.csv` (2015, 2017H1) and `monterey-2026/trains.csv.gz` (2016). `H1_2016` (`2016-01-01` to `2016-12-31`, `#5612` alone) is also reported separately.
- **H2 (Hydrophone 2):** `2017-06-13` to `2024-08-07`. Combined across `monterey-lengths/trains.csv` (2017H2-2022) and `monterey-2026/trains.csv.gz` (2023-2024). `H2_2023_2024` (`2023-01-01` to `2024-08-07`, `#5612` `our scan` pipeline with daily `noise`) is also reported separately as the detector-matched comparison for H3.
- **Gap (no hydrophone on seafloor):** `2024-08-08` to `2025-04-09` (`0` counted days).
- **H3 (Hydrophone 3):** `2025-04-10` to `2026-12-01` (all `our scan` from `#5612`), partitioned into three disjoint windows:
  - **`H3_pre`:** `2025-04-10` to `2025-08-31`
  - **`H3_anom`:** `2025-09-01` to `2026-02-28` (published 6-month anomaly window)
  - **`H3_post`:** `2026-03-01` to `2026-12-01`
  - **`H3_other`:** `H3_pre U H3_post` (all H3 dates outside `H3_anom`).

### 3.2 Season, IPI, Pace, and Diel Definitions

- **Seasons:** `winter` = calendar months `{11, 12, 1, 2, 3, 4}`; `summer` = `{5, 6, 7, 8, 9, 10}` (exact `#5612` / `#4610` definition).
- **IPI bands (`spacing_ms`):**
  - `loud`: `loud_clicks >= 16`
  - `spaced`: `spacing_ms` non-empty
  - `small`: `spacing_ms < 7.0`
  - `large`: `spacing_ms >= 7.0` (adult male band)
  - **`B_anom` (target band):** `8.5 <= spacing_ms <= 9.0` (closed interval `[8.5, 9.0] ms`)
  - Fine large-IPI bins: `[7.0, 7.5)`, `[7.5, 8.0)`, `[8.0, 8.5)`, `[8.5, 9.0]`, `(9.0, 9.5]`, `(9.5, inf)`.
- **Pace bands (`pace_s`):**
  - `fast`: `pace_s < 0.6`
  - `middle`: `0.6 <= pace_s <= 0.8`
  - `reg_slow`: `0.8 < pace_s < 1.1`
  - `slow` (slow-trains target): `pace_s >= 1.1` (regular hunting trains `R` = `pace_s < 1.1`; slow trains `S` = `pace_s >= 1.1`).
  - Fine slow-train pace bands: `[1.1, 1.3)`, `[1.3, 1.6)`, `[1.6, 2.0)`, `[2.0, 2.5]`.
- **Diel solar elevation (respecting `known-faults.csv` row `mars-sun-height`):**
  - Computed at true MBARI MARS coordinates `lat = 36.7128 N`, `lon = -122.1869 E` (`122.1869 W`) from each train's UTC midpoint `t_mid = 0.5 * (begin_s + end_s)` and calendar date using the NOAA Spencer solar declination and equation of time:
    - `gamma = 2*pi / days_in_year * (doy - 1 + (utc_h - 12)/24)`
    - `eqtime = 229.18 * (0.000075 + 0.001868*cos(gamma) - 0.032077*sin(gamma) - 0.014615*cos(2*gamma) - 0.040849*sin(2*gamma))`
    - `decl = 0.006918 - 0.399912*cos(gamma) + 0.070257*sin(gamma) - 0.006758*cos(2*gamma) + 0.000907*sin(2*gamma) - 0.002697*cos(3*gamma) + 0.00148*sin(3*gamma)`
    - `tst = (utc_h * 60 + eqtime + 4 * lon) mod 1440`, `ha = radians(tst/4 - 180)`
    - `alt_deg = degrees(asin(clamp(sin(lat)*sin(decl) + cos(lat)*cos(decl)*cos(ha), -1, 1)))`
    - `night = (alt_deg < 0.0)`, `day = (alt_deg >= 0.0)`.
  - Fixed Pacific Standard Time (`UTC-8`) 6-hour blocks: `pst_h = (utc_h - 8) mod 24` in `[0,6)`, `[6,12)`, `[12,18)`, `[18,24)`.
  - Circular resultant length `R_diel = sqrt(mean(cos(2*pi*utc_h/24))^2 + mean(sin(2*pi*utc_h/24))^2)`.

### 3.3 Statistical Primitives, Clustering, and Deterministic Seeds

- **Quantiles:** R-type-7 linear interpolation (`idx = p * (n - 1)`). `median = Q50`, `IQR = Q75 - Q25`, 95% CI = `(Q025, Q975)`.
- **Spearman rank correlation:** Midrank ties, Pearson correlation on ranks (`NA` if `n < 3` or zero variance).
- **Clustered uncertainty (no independent votes for neighboring trains in the same hour or day):**
  - Primary cluster unit: **ISO week** `YYYY-Www` (`date.isocalendar()[:2]`).
  - For two-period contrasts where a calendar boundary splits an ISO week (e.g., `H3_anom` vs `H3_other`, or `summer` vs `winter`), cluster blocks are **period-clipped ISO weeks** `(group, YYYY-Www)` (each block contains contiguous days of one group only, at most 7 days; the exact number of split boundary weeks is logged).
  - Resampling draw rule: for a sorted block list of length `K`, draw `[blocks[rng.randrange(K)] for _ in range(K)]` with replacement. For two-group contrasts, draw group A blocks and group B blocks independently in each replicate.
  - **Day-equal-weighted metrics** are reported alongside **train-weighted metrics** wherever train counts vary across days; every day with `>= 1` qualifying train receives equal weight `1.0` in day-weighted summaries, with uncertainty still clustered at the ISO-week level.
  - **Permutation p-values:** Always use the exact finite-sample formula `p = (exceed + 1) / (P + 1)` with tolerance `1e-12` (strictly positive, never zero). Two-sided tests compare `abs(stat_perm) >= abs(stat_obs) - 1e-12`; one-sided upper tests (e.g., same-day agreement above shuffle null, circular-shift proximity above null) compare `stat_perm >= stat_obs - 1e-12`.
- **Pinned deterministic `random.Random` seeds:**
  - `SEED_B1_BOOT = 260101` (`B = 2000`), `SEED_B1_PERM = 260102` (`P = 2000`)
  - `SEED_B3_BOOT = 260103` (`B = 2000`)
  - `SEED_B4_LEN  = 260104` (`P = 2000`, `B = 2000`)
  - `SEED_B4_STAY = 260105` (`B = 2000`)
  - `SEED_C2_BOOT = 260201` (`B = 2000`)
  - `SEED_C3_BOOT = 260202` (`B = 2000`, `P = 2000`)
  - `SEED_C4_BOOT = 260203` (`B = 2000`, `P = 2000`)
  - `SEED_C5_NULL = 260204` (`B = 2000`, `P_week_perm = 1000`, `P_circ = 1000`, `P_signflip = 2000`)
  - `SEED_C6_BOOT = 260205` (`B = 2000`, `P = 2000`)

---

## 4. Audit Modules

### Module A: Fail-Closed Baseline Reproduction and Known-Faults Cross-Check

Executed strictly BEFORE Modules B and C; any baseline mismatch exits non-zero:
1. Verify all 12 SHA-256 checksums.
2. Reproduce `#5612` `every-day.csv` counts: `4,141` dates (`3,799` counted, `329` no file, `13` not counted); among counted days, `1,842` with `whales == 1`, `1,275` row+train, `1,954` neither, `567` row-only, `3` train-only; `2023-2026` subset `1,159` counted days, `630` with `whales == 1`, `17,199` total `trains` matching `new-pace.csv` identically date-by-date; `2025-10` to `2026-01` `115/123` whale days; `0` counted days in the `2024-08-08..2025-04-09` hydrophone gap.
3. Reproduce `#5612` `trains.csv.gz` counts: `8,376` trains on `583` dates, `2,150` with spacing, `1,260` with `spacing_ms >= 7.0` on `306` dates (`64` clusters separated by `> 5` days); `2023-2026` subset `6,819` trains on `454` dates, `5,377` loud (`>= 16`), `1,763` with spacing, `1,047` large (`473` winter + `574` summer).
4. Reproduce `#4622` `monterey-lengths/trains.csv` counts: `6,840` trains, `733` large on `183` dates, `0` overlapping dates with `monterey-2026/trains.csv.gz`.
5. Reproduce `#5612` `slow-trains.csv` counts: `1,898` rows on `305` dates, `1,341` in summer on `169` dates; `4` with `half > 0.5`, `6` with `thirds > 0.5`, `10` meeting `(half > 0.5) or (thirds > 0.5)` (`4` in summer). Verify exact 1-to-1 matching of all `1,898` rows to `trains.csv.gz` (`2023-2026`) by `(date, |begin - begin_s| <= 0.002, |end - end_s| <= 0.002)`, and log exact count of `trains.csv.gz` (`2023-2026`) rows with `pace_s >= 1.1` vs `1,898`.
6. Reproduce `quiet-until-2024.csv` (`151` stretches `>= 16` loud sounds on `82` days, `0` large) and `quiet-from-2025.csv` (`111` stretches on `59` days, `2` large), and parse `pulses-second.txt` (`60` trains, `22` days, `2*IPI = 1.01`, `334/1000`) and `pulses-third.txt` (`228` trains, `79` days, `2*IPI = 1.04`, `0/1000`).
7. Cross-check `tools/known-faults.csv` for all rows matching `S470M`, `S470O`, `MARS`, `MBARI`, or `monterey` (case-insensitive): verify exact fault IDs (`monterey-16k-clock`, `mars-sun-height`), confirm zero documented H3 IPI/ADC faults, and record how each fault is respected (`monterey-16k-clock` -> minute/hour adjacency bins rather than sub-second cross-file alignment; `mars-sun-height` -> true longitude `122.1869 W`).

### Module B: Hydrophone-3 `8.5 to 9.0 ms` IPI Anomaly Diagnostics

- **B1. Cross-hydrophone and within-H3 IPI distributions (`H1`, `H1_2016`, `H2`, `H2_2023_2024`, `H3`, `H3_pre`, `H3_anom`, `H3_post`, `H3_other`):**
  - Counts of fetched, loud, spaced, small (`< 7.0`), large (`>= 7.0`), and `B_anom` (`[8.5, 9.0]`) trains, active days, and ISO weeks.
  - `share_85_90_of_large` (both train-weighted and day-equal-weighted, with ISO-week-clustered 95% CI), `median_large_ms`, `iqr_large_ms`, `q10`, `q25`, `q75`, `q90`, and 6-bin large-IPI histogram (`[7.0,7.5)`, `[7.5,8.0)`, `[8.0,8.5)`, `[8.5,9.0]`, `(9.0,9.5]`, `>9.5`).
  - `small` spacing check (`< 7.0 ms`): share of spaced trains and median/IQR across H1, H2, `H2_2023_2024`, `H3_pre`, `H3_anom`, `H3_post`, `H3_other` (tests for a multiplicative ADC/clock shift).
  - Formal period contrasts with period-clipped ISO-week-clustered bootstrap 95% CI (`B = 2000`) and two-sided week-permutation p-value (`P = 2000`):
    - `H3_anom - H3_other` (temporal localization inside H3)
    - `H3_other - H2_2023_2024` and `H3_other - H2` (persistent baseline shift on H3 outside `H3_anom`)
    - `H3_pre - H2_2023_2024` and `H3_post - H2_2023_2024` (pre-anomaly vs post-anomaly H3 baseline)
    - `H3 - H2_2023_2024` and `H3 - H2` (overall H3 vs H2).
  - Complete month-by-month profile of H3 (`2025-04` to `2026-12`) and `H2_2023_2024` (`2023-01` to `2024-08`): counted days, whale-day share, fetched trains, large-IPI trains, `share_85_90_of_large`, median large IPI, median daily `noise`.
  - Within-day coexistence and fine spread inside `B_anom`: on days with `>= 2` large trains and `>= 1` train in `[8.5, 9.0] ms`, fraction of days also showing a large train `> 0.30 ms` away from the day's `[8.5, 9.0]` median; fine `0.1 ms` peak bin and SD/IQR of trains strictly inside `[8.5, 9.0] ms` for `H3_anom`, `H3_other`, and `H2`.

- **B2. Third-pulse selection reconstruction and quiet-control audit:**
  - Reconstruct `lengths.py`'s `best()` selection (`spacing_ms >= 7.0`, `loud_clicks >= 25`, `>= 3` trains on the same day within `0.15 ms`, top 3 loudest per day) locally from `trains.csv.gz` for `H2_2023_2024` and `H3`, verify exact match to `pulses-second.txt` (`60` trains, `22` days) and `pulses-third.txt` (`228` trains, `79` days), and compute the exact fraction of those `228` third-pulse-confirmed H3 trains falling in `[8.5, 9.0] ms` and in `H3_anom`.
  - Audit `quiet-until-2024.csv` and `quiet-from-2025.csv` (`loud_sounds >= 16`): counts with any spacing, `>= 7.0 ms`, and specifically `[8.5, 9.0] ms`, split by `whales == 0` vs `whales == 1` and by `H3_anom` vs `H3_other`, compared against H3 loud-train `[8.5, 9.0] ms` rate.

- **B3. Covariate dependence within `H2_2023_2024`, `H3`, `H3_anom`, `H3_other`:**
  - **Pace:** `share_large_of_loud`, `share_85_90_of_large`, and `median_large_ms` across `fast`, `middle`, `reg_slow`, `slow`, plus Spearman `rho(pace_s, spacing_ms)` among large-IPI trains (ISO-week-clustered 95% CI).
  - **Ambient noise (`every-day.csv` `noise`):** Median/IQR of daily `noise` across `H2_2023_2024`, `H3_pre`, `H3_anom`, `H3_post`; day-level noise contrast between days with `[8.5, 9.0]` large trains vs days with only non-`[8.5, 9.0]` large trains; day-level Spearman `rho(noise, day_median_large_ipi)` and `rho(noise, day_share_85_90)` and quieter-vs-noisier median split (ISO-week-clustered 95% CI).
  - **Clock-beat interference (`every-day.csv` `rows_on_a_clock`, `minutes_with_a_clock`):** Fraction of days with `rows_on_a_clock > 0`, and `share_85_90_of_large` on `rows_on_a_clock == 0` vs `> 0` days inside `H3`, `H3_anom`, `H3_other`.
  - **Click loudness (`loud_clicks`):** `share_85_90_of_large` and `median_large_ms` for `16 <= loud_clicks <= 24` vs `loud_clicks >= 25`, plus Spearman `rho(loud_clicks, spacing_ms)` among large trains.
  - **Diel cycle:** Day (`alt_deg >= 0`) vs Night (`alt_deg < 0`) contrast in `share_85_90_of_large` and `median_large_ms` (ISO-week-clustered 95% CI), PST 6-hour quadrant distribution, and circular concentration `R_diel` of `[8.5, 9.0]` trains vs non-`[8.5, 9.0]` large trains.

- **B4. Stability of `#5612` findings WITHOUT `H3_anom` (`2025-09-01` to `2026-02-28`):**
  1. **Whale-day presence (`every-day.csv`):** Counted days and whale-day share in H1, H2, `H2_2023_2024`, `H3_all`, `H3_anom`, `H3_other`, `H3_pre`, `H3_post` (with ISO-week-clustered 95% CI).
  2. **Winter vs summer pace (`new-pace.csv`):** Exact `#5612` visit geometric-mean ratio (`winter / summer`) for all 2023-2026, within-hydrophone pooled, H2 alone, H3 alone, both WITH `H3_anom` and WITHOUT `H3_anom` (reported both rebuilding visits after removing `H3_anom` dates and excluding visits intersecting `H3_anom`).
  3. **Lengths (`trains.csv.gz`, 2023-2026):** Exact within-day large-IPI agreement (`alike_015`, day-mean) vs hydrophone-and-season-stratified permutation null (`P = 2000`), winter-minus-summer visit median IPI, and fast-vs-slow large-IPI relative rate (`< 0.6 s` vs `> 0.8 s`) + `% <= 0.8 s` (visit-clustered bootstrap `B = 2000`), WITH and WITHOUT `H3_anom`, and on `H3_other` alone.
  4. **Same-male persistence (`stay.py` exact mixture MLE + cluster-bootstrap `alike_015` / `excess_015`):**
     - Exact `stay.py` point MLE `(p_hat, sigma_hat)`, day-pair count, `alike_015`, and `excess_015 = alike_015(lag) - alike_015(10-400 d)` for lags `6-18 h`, `48-120 h`, and `10-400 d` (with `> 5`-day cluster-bootstrap 95% CIs, `B = 2000`) across:
       - `full_5612` (reproducing `stay.txt`'s `52%` and `38%`),
       - `no_h3_anom_5612` (`#5612` minus `H3_anom`),
       - `H2_2023_2024`, `H3_all`, `H3_anom`, `H3_other`,
       - `full_11yr` (`#4622 + #5612` combined) and `full_11yr_no_h3_anom`.

### Module C: Quantitative Audit of the 1,898 Slow Click Trains (`slow-trains.csv`)

- **C1. Exact reconciliation, missed-click screen, subsampling, and midnight boundaries:**
  - 1-to-1 match to `trains.csv.gz` (`2023-2026`), count of `pace_s >= 1.1` in `trains.csv.gz` vs `1,898`, count of missed-click-screened trains (`10`, split by H2/H3 and summer/winter), count on exact-complete days (`every-day.csv` `trains <= 24`) vs capped days (`trains > 24`), and count near UTC midnight (`begin < 600`, `end > 85800`, `end > 86400`).
- **C2. Tempo, duration, gap-count, and sub-threshold missed-click energy (`half`, `thirds`):**
  - Distribution (`min, Q10, Q25, Q50, Q75, Q90, max, mean`) of `pace`, `gaps`, `duration_s = end - begin`, `loud_clicks`, `half`, `thirds` across all `1,898` trains, clean `1,888` trains, `H2_2023_2024`, `H3`, and historical `2015-2018` (`between-trains.csv`) + `2019-2022` (`monterey-lengths/slow-trains.csv`).
  - Fine pace-band counts (`[1.1,1.3)`, `[1.3,1.6)`, `[1.6,2.0)`, `[2.0,2.5]`) and median `half` / `thirds` per band, plus Spearman `rho(pace, half)` and `rho(pace, thirds)` with ISO-week-clustered 95% CI (`B = 2000`, all `1,898` and clean `1,888`).
- **C3. Seasonal, hydrophone, and diel rhythms (slow `pace >= 1.1 s` vs regular `pace < 1.1 s`):**
  - Slow-train share of all fetched `2023-2026` trains (train-weighted and day-equal-weighted) in Summer vs Winter across all `2023-2026`, `H2_2023_2024`, `H3`, `H3_no_anom`, and `trains <= 24` exact-complete days, with period-clipped ISO-week-clustered 95% CI (`B = 2000`) and two-sided week-permutation p-value (`P = 2000`).
  - All-12-month slow-train profile and hydrophone-window profile (`H2_2023_2024`, `H3_pre`, `H3_anom`, `H3_post`).
  - Diel comparison (`night` solar altitude `< 0`, PST 6-hour quadrants, circular `R_diel`) of slow vs regular trains overall and matched on mixed days containing both types, with ISO-week-clustered 95% CI (`B = 2000`) and week-clustered permutation p-value (`P = 2000`).
- **C4. IPI (whale size) vs tempo inside slow trains and same-day matching with regular trains:**
  - Rates of `loud >= 16`, `spaced`, `large (>= 7.0 ms)`, `B_anom ([8.5, 9.0] ms)`, and `small (< 7.0 ms)` among slow trains vs `fast`, `middle`, `reg_slow` regular trains across `2023-2026`, `H2_2023_2024`, `H3`, `H3_anom`, `H3_other`, and clean `1,888` slow trains, with ISO-week-clustered 95% CIs on `large_share(slow) - large_share(fast)` and `large_share(slow) - large_share(reg_slow)`.
  - Within large-IPI slow trains: Spearman `rho(pace_s, spacing_ms)` and median IPI across `[1.1,1.3)`, `[1.3,1.6)`, `[1.6,2.5]` (ISO-week-clustered 95% CI and two-sided week-permutation `P = 2000`).
  - **Same-day slow-vs-regular IPI agreement:** On days having both `>= 1` large-IPI slow train and `>= 1` large-IPI regular train, day-equal-weighted mean fraction of `(slow, regular)` pairs agreeing within `0.15 ms`, compared against a hydrophone-and-season-stratified day-shuffle null (`P = 2000`, permuting slow-train days relative to regular-train days within `(hydrophone, season)`).
- **C5. Temporal adjacency of slow trains to regular hunting trains (`pace < 1.1 s`) with strict null controls:**
  - Continuous UTC timeline across contiguous `sound == "counted"` days (no bridging across missing/uncounted days; exact overlap count and cross-midnight neighbor count reported explicitly).
  - Primary horizon `W = 1800 s` (`30 min`), plus sensitivity horizons `W = 600 s` (`10 min`) and `W = 3600 s` (`60 min`).
  - Four mutually exclusive states (`bracketed`, `following_only` [slow precedes regular], `preceding_only` [slow follows regular], `isolated`), plus `any_adj_W`, `has_prev_W`, `has_next_W`, directional margin `asym_margin_W = mean(has_next_W) - mean(has_prev_W)` (both train-weighted and day-equal-weighted), `nearest_side_next_share_W`, and day-level `slow_only` vs `mixed` day counts.
  - **Null 1 (Calendar Week-Shift + Week-Permutation Control):**
    - 8-lag week-shift null `k in {-28, -21, -14, -7, +7, +14, +21, +28}` days: for each slow train on day `D` and lag `k`, if target day `D + k` is a counted day on the same hydrophone, align `S` on day `D` against `R` on day `D + k` (plus contiguous counted `D + k - 1`, `D + k + 1` for midnight continuity) shifted by `-k * 86400 s`. Compute `obs_matched_any_adj_W - mean_shift_any_adj_W` with ISO-week-clustered 95% CI (`B = 2000`).
    - Stratified ISO-week permutation null (`P = 1000`): permute ISO-week assignments of `R` days within `(hydrophone, season)` keeping exact weekday and time-of-day, yielding exact one-sided upper `p_week_perm`.
  - **Null 2a (Within-Day Circular-Shift Control on Mixed Days):**
    - On mixed days containing both `S` and `R`, shift all `R` trains on each mixed day `D` circularly mod `86400 s` by an independent uniform offset `u_D in [0, 86400)` (`P = 1000` replicates, computing circular within-day distance `<= W`), testing minute-scale local clustering beyond daily activity rates.
  - **Null 2b (ISO-Week-Clustered Time-Reversal Sign-Flip Test for Preceding vs Following Asymmetry):**
    - Flip the sign of each ISO week's sum of `(has_next_W - has_prev_W)` independently with probability 0.5 (`P = 2000` Rademacher draws), giving an exact autocorrelation-proof two-sided `p_signflip`, alongside ISO-week-clustered bootstrap 95% CI (`B = 2000`).
  - **Mandatory sensitivity strata for C5 (`W = 1800 s`):** (1) exact-complete days only (`trains <= 24`, requiring adjacent days also counted and `<= 24` for cross-midnight links), (2) clean slow trains (`1,888`, excluding the `10` missed-click-screened trains), (3) regular trains restricted to `pace < 0.8 s`, (4) excluding cross-midnight links, (5) `H2_2023_2024` vs `H3`, and (6) Summer vs Winter.
- **C6. Adjacent pace transitions and same-whale IPI continuity:**
  - For slow trains with an adjacent regular train within `1800 s`: median `pace_s` of the nearest preceding vs nearest following regular train, and IPI agreement (`|IPI_slow - IPI_reg| < 0.15 ms`) among adjacent (`<= 1800 s`) large-IPI `(slow, regular)` pairs compared against non-adjacent same-day (`> 1800 s`) pairs and hydrophone-season shuffled pairs (`B = 2000`, `P = 2000`).

---

## 5. Frozen Verdict Criteria

### Track 1: Hydrophone-3 `8.5 to 9.0 ms` IPI Anomaly (`Module B`)

Five diagnostic gates:
- **D1 (Temporal localization vs persistence on H3):**
  - `LOCALIZED`: train-weighted `share_85_90(H3_anom) - share_85_90(H3_other) >= +0.15` (with day-equal-weighted difference also `> 0`), train-weighted ISO-week-clustered 95% CI strictly `> 0`, and two-sided week-permutation `p < 0.05`.
  - `PERSISTENT_H3`: train-weighted `share_85_90(H3_other) >= 0.40` AND train-weighted `share_85_90(H3_other) - share_85_90(H2) >= +0.15` (ISO-week-clustered 95% CI strictly `> 0`), while `H3_anom - H3_other` fails `LOCALIZED`.
  - `NEITHER` otherwise.
- **D2 (Artifact absence in quiet control + 3rd pulse):** `PASS` if `quiet-from-2025.csv` `[8.5, 9.0] ms` rate among `>= 16`-loud stretches is `<= 0.05` AND `pulses-third.txt` confirms a third pulse (`2 * IPI` exceedance `<= 5/1000`); `FAIL` otherwise.
- **D3 (No uniform H3 baseline IPI shift):**
  - `NO_GLOBAL_SHIFT`: `|median_large(H3_other) - median_large(H2_2023_2024)| < 0.30 ms` (or ISO-week-clustered 95% CI spans `0`) AND `share_85_90(H3_anom) < 0.90`.
  - `GLOBAL_SHIFT`: `median_large(H3_other) - median_large(H2_2023_2024) >= +0.30 ms` (95% CI strictly `> 0`) AND both `H3_pre` and `H3_post` show median large IPI `>= +0.30 ms` above `H2_2023_2024`.
  - `PARTIAL_OR_UNRESOLVED` otherwise.
- **D4 (Covariate independence):** `CLEAN` if `|rho(noise, day_share_85_90)| < 0.30` (or 95% CI spans `0`) on H3 AND `share_85_90(H3_anom, rows_on_a_clock == 0)` stays within `0.05` of overall `share_85_90(H3_anom)`; `CONFOUNDED` otherwise.
- **D5 (`#5612` stability without `H3_anom`):** Descriptive stability vector reporting exact changes in whale-day rate, pace ratio, lengths agreement, and stay background/contrast when `H3_anom` is removed.

**Verdict assignment:**
- `BIOLOGICAL_CONCENTRATION_CONSISTENT` iff `D1 == LOCALIZED`, `D2 == PASS`, `D3 == NO_GLOBAL_SHIFT`, and `D4 == CLEAN`.
- `HARDWARE_OR_PERSISTENT_SHIFT_CONSISTENT` iff `D1 == PERSISTENT_H3` OR `D2 == FAIL` OR `D3 == GLOBAL_SHIFT`.
- `MIXED_OR_INCONCLUSIVE` otherwise (e.g., partial localization alongside a persistent H3 baseline shift, or covariate confounding).

### Track 2: Audit of the 1,898 Slow Click Trains (`Module C`)

- **C-V1 (Missed-click purity):** `GENUINE_SLOW_TRAINS` iff missed-click screen rate `< 0.02` AND median `half <= 0.05` and median `thirds <= 0.05` in every fine slow pace band (`[1.1,1.3)`, `[1.3,1.6)`, `[1.6,2.0)`, `[2.0,2.5]`) AND neither `rho(pace, half)` nor `rho(pace, thirds)` exceeds `+0.25` with 95% CI strictly `> 0`; else `PARTIALLY_CONTAMINATED`.
- **C-V2a (Seasonality):** `SUMMER_ENRICHED` iff train-weighted `slow_share(summer) - slow_share(winter) > 0` with ISO-week-clustered 95% CI strictly `> 0`, week-permutation `p < 0.05`, and same positive sign in both `H2_2023_2024` and `H3`; `WINTER_ENRICHED` if strictly reversed; else `NO_CLEAR_SEASONALITY`.
- **C-V2b (Diel rhythm):** `DIEL_DIFFERS` iff `|night_share(slow) - night_share(regular)| >= 0.05` with ISO-week-clustered 95% CI excluding `0` and `p < 0.05`; else `NO_CLEAR_DIEL_DIFFERENCE`.
- **C-V3 (Size/IPI identity):** `LARGE_MALE_ASSOCIATED` iff `large_share(slow) - large_share(fast) > 0` with 95% CI strictly `> 0` AND same-day `(slow, regular)` large-IPI `< 0.15 ms` agreement exceeds the hydrophone-and-season day-shuffle null by `>= +0.10` with `p < 0.05`; else `DISTINCT_OR_UNRESOLVED`.
- **C-V4a (Temporal co-occurrence at `W = 1800 s`):** `CO_OCCURS_WITH_HUNTING` iff observed `any_adj_1800` exceeds the 8-lag week-shift null (ISO-week-clustered 95% CI strictly `> 0`) AND `p_week_perm < 0.05` AND mixed-day `any_adj_1800` exceeds the within-day circular-shift null (`p_circ < 0.05`) AND both excesses remain positive on `trains <= 24` exact-complete days; `VISIT_LEVEL_ONLY` if observed `any_adj_1800` exceeds the 8-lag week-shift null (95% CI strictly `> 0`) and `p_week_perm < 0.05` but fails the within-day circular-shift criterion; else `ISOLATED_OR_NULL`.
- **C-V4b (Directional ordering at `W = 1800 s`):** `PRECEDES_REGULAR` iff `asym_margin_1800 > 0` with week-clustered 95% CI strictly `> 0`, week-level time-reversal `p < 0.05`, and positive sign on `trains <= 24` exact-complete days; `FOLLOWS_REGULAR` if strictly `< 0` under the same three criteria; else `SYMMETRIC_NO_DIRECTIONAL_ORDER`.

---

## 6. Planned Deliverables and Verification Protocol (Commit C2)

After committing this plan alone as commit C1, commit C2 will add:
- `analyze.py`: Pure-stdlib implementation supporting `--no-write` (recomputes and checks zero diff against `summary.txt`) and `--self-test` (genuine synthetic end-to-end validation of SHA-256 gate, IPI shift vs localization detection, solar elevation, exact `stay.py` MLE parity, and slow-train adjacency/nulls).
- `recount.py`: Completely independent pure-stdlib verifier (zero imports from `analyze.py`, distinct implementation, genuine synthetic `--self-test`) verifying 100% of every non-comment/non-header data line in `summary.txt` (0 skipped, 0 mismatches).
- `summary.txt`: Complete machine-checked numerical output table.
- `results.md`: Concise scientific report strictly bounded by the tabular evidence and matching every number in `summary.txt`.
- Commit-integrity invariant: `git diff C1..C2 -- experiments/monterey-2026-audit/plan.md` must be `0` bytes.
