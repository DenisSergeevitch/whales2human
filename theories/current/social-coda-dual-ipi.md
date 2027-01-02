# `< 3.74 ms` Social-Coda Dual-Path IPI & Bridge to `T-2994`

27 December 2026 · `@rskvazh` · `Stage 1 · HEAR` (Track B.2) · Verdict: **`UNDERPOWERED`** (primary blind `< 3.74 ms` social cohort: `0` direct-cohort / `0` echo-clear tracks in both Stratum A and Stratum A+B after excluding `1` duty-cycled block whose HARP UTC drifted into a blocked date; `0 / 11` Stratum C single-call bridge verifications; no discovery or progress check changed).

- **Frozen pre-scoring plan:** [experiments/social-coda-dual-ipi/plan.md](../../experiments/social-coda-dual-ipi/plan.md)
- **Replay & data tables:** [experiments/social-coda-dual-ipi/README.md](../../experiments/social-coda-dual-ipi/README.md) · [`results.json`](../../experiments/social-coda-dual-ipi/results/results.json) · [`tracks.tsv`](../../experiments/social-coda-dual-ipi/results/tracks.tsv) · [`bridge_calls.tsv`](../../experiments/social-coda-dual-ipi/results/bridge_calls.tsv) · [`processed.tsv`](../../experiments/social-coda-dual-ipi/results/processed.tsv) · [`schedule.tsv.gz`](../../experiments/social-coda-dual-ipi/schedule.tsv.gz)
- **Sources:** NOAA PIFSC [`SPIPAN200`](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality) (25 Pacific `200 kHz` HARP deployments) and [`S2873D`](../../SOURCES.md#s2873d-dclde-2018-recordings) (3 `DCLDE 2018` `200 kHz` HF deployments).

## 1. Question & Pre-Registered Design

Following PR `#3412` (where `@crimeacs` showed hard-bottom seabed bounces at `~2.0–3.2 ms` contaminate shallow direct clicks on USWTR Onslow Bay and shift upward on the surface echo) and PR `#3794` (moving-source single-pulse seabed-bounce bound `G(d, R, r)`), this study tested two pre-registered questions before opening any blind test audio:

1. **Primary blind question (Track B.2):** On deep seafloor `200 kHz` HARPs (`z_h >= 500 m`, `dt >= 35 ms`) outside prior IPI / second-pulse files and dates, does a dedicated short-window (`1–90 s`, `ICI < 0.30 s` permitted) coda-plus-echo tracker recover `< 3.74 ms` social-coda IPIs that agree across **all four** chronological disjoint halves (`D1`, `D2`, `E1`, `E2`) within `0.15 ms`, while rejecting both stationary seabed shifts and PR `#3794` moving-source seabed bounces?
2. **Exploratory bridge to `T-2994` ("One whale or two?", Stratum C — not pooled into A/B):** On three reused `T-2994` recordings holding deep level-caller exchanges (`enc 32`, `enc 33`, `enc 51`, `143–227 ms` surface echo), can single-coda dual-path coherent cepstrum (`min_cuts = 5`) verify individual call IPIs and separate simultaneous callers differing by `>= 0.30 ms`?

### Strict Split, Controls, Post-Hoc Audit Fixes & Independent Verification

- **DEV-only calibration (excluded from all blind counts):** `PHR_A_04_110618_095000.x.flac` (`z_h = 540 m`, `h_bot = 10 m`).
- **Pre-scoring freeze & overlap disclosure:** `schedule.tsv.gz` (`4,923` rows: `A = 2,700` across 16 deployments, `B = 2,220` across 12 deployments, `C = 3`) was frozen before any blind audio access, excluding listed 200 kHz whale files/stretches (`T-2994`, `T-3086`, `T-3247`, `T-3250`, `T-2959`, `T-2639` `seabed-echo.csv`, `T-2220` `weber-openwhale`), listed 10 kHz PIPAN event UTC dates (`T-2639`, `T-2636`, `quake-silence`), and `peak-spacing` / `bin-origin` objects. Multi-day 10 kHz cadence/echo scans on some PIPAN deployments and `T-2176`'s unverified fastscan on `DCLDE 2018` (zero IPI measured) are disclosed in [plan.md](../../experiments/social-coda-dual-ipi/plan.md).
- **Duty-cycled `block_utc` overlap audit (post-hoc disclosure & exclusion):** Because duty-cycled HARP `.x.flac` files can span weeks, filename start dates alone are insufficient. Auditing decoded `block_utc` across all `291` raw A+B tracks found **1** violating block: `PHR_A_02_100511_041700.x.flac` block 9 (`tracks.tsv` row 234, `B:social`), whose filename date is `2010-05-11` but whose `block_utc` is `2010-06-01T00:30:00Z` (`1` day before `who-calls-next/stretches.csv:2450`, `20100602_071115`). Both `score.py` and `check.py` now derive track dates/weeks from `block_utc`, exclude this block (`n_excluded_block_utc_overlap = 1`, leaving `360` clean tracks and `63` clean A+B social tracks), and `pipeline.py` skips blocked `block_utc` dates on replay.
- **Exact stationary seabed geometry (post-hoc upgrade):** The pre-registered linear approximation `d + (2 * h / z_h) * dt` overestimates stationary seabed echo lag by `~0.8 ms` at large `dt` (`>= 250 ms`) and leaves gaps between discrete height endpoints (`{10, 20} m` for DCLDE; `{10, 14.5} m` for `phr_b_*`). After blind review, `score.py`, `check.py`, and `pipeline.py` were upgraded to the exact stationary seabed-reflection echo-lag interval over `h in [h_lo, h_hi]` (verified in `test_2` at `dt = 274.5 ms` and `h = 15 m`). On the blind data, **0** clear-echo tracks changed classification and the frozen `UNDERPOWERED` verdict is unchanged (caveat: the stored A/B `e*_shift_d*_q` fuzzy-echo probe columns in `tracks.tsv` were extracted under the frozen linear formula, so 3 `echo_unclear` tracks with `dt >= 276 ms` — `tracks.tsv` rows 18, 24, 25 at `dt = 276.1, 526.6, 504.3 ms` — did not have their fuzzy probe re-extracted at the exact-geometry lag).
- **Fail-closed execution & independent recount:** `pipeline.py` completed with **0 errors** across `4,920` Stage-A 30 s range screens and **0 errors** across `120` Stage-B/C full `.x.flac` downloads (`361` raw / `360` post-exclusion tracks, `11` Stratum C bridge calls). Independent pure-stdlib 42-digit `Decimal` verifier [`check.py`](../../experiments/social-coda-dual-ipi/check.py) returned **`CHECK PASS (0 mismatches)`** against [`score.py`](../../experiments/social-coda-dual-ipi/score.py) (note: `score.py` and `check.py` implement the same specification independently in float vs 42-digit `Decimal`).

## 2. Primary Blind Results (`UNDERPOWERED`)

| Metric | Stratum A (`social`, `< 3.74 ms`) | Stratum A+B (`social`, `< 3.74 ms`) | Stratum A+B (`all` classes, `< 3.74 ms`) | Stratum A+B (`foraging`, `>= 3.74 ms`) |
| --- | ---: | ---: | ---: | ---: |
| Stage-A files screened (`errs = 0`) | 2,700 (392 pass, 287 fast) | 4,920 (499 pass, 342 fast) | 4,920 | 4,920 |
| Stage-B full files processed (`errs = 0`) | 60 (14 deployments) | 117 (26 deployments) | 117 | 117 |
| Clean tracks in class (`1` `PHR_A_02` block excluded) | 17 | 63 | 290 | 100 |
| Direct cohort (`min(d1_q, d2_q) >= 2.0`) | **0** | **0** | 11 (`6 foraging`, `5 mixed`) | 8 |
| `n_e_clear` (`matched + shifted + disagreed`) | **0** | **0** | 2 | 3 |
| `matched_4h` | **0** | **0** | 0 | 1 |
| `shifted_seabed` (frozen linear & post-hoc exact) | **0** | **0** | 0 | 0 |
| `disagreed_other` | **0** | **0** | 2 | 2 |
| `partial_agree` (1 clear echo half agrees) | **0** | **0** | 4 | 1 |
| `echo_unclear` | **0** | **0** | 5 | 4 |
| Co-reported `T-3412` 2-half (`compat_2h`) | 0 / 0 | 0 / 0 | 11 / 14 (78.6%) | 4 / 9 (44.4%) |
| Quiet-window noise control (`tested_4h / clear / match`) | 10 / 0 / 0 | 27 / 0 / 0 | — | — |
| **Pre-registered verdict** | **`UNDERPOWERED`** | **`UNDERPOWERED`** | *(secondary diagnostic)* | *(secondary diagnostic)* |

- **Primary verdict (`UNDERPOWERED` on both Stratum A and Stratum A+B):** Both strata had `n_e_clear = 0 < 10` (and `n_dates = 0 < 4`), triggering the pre-registered `UNDERPOWERED` gate without relaxing any threshold.
- **Diagnostic breakdown of the `63` clean `social` tracks (`fast_gap_frac >= 0.25`):** Across all `63` clean A+B social tracks (`36` in `kauai_a_05`, `7` in `phr_a_02`, `5` each in `tinian_a_07` and `wake_s_03`, `2` each in `palmyra_ns_09`, `ladd_d_03`, `phr_b_12`, and `1` each in `palmyra_ns_07`, `gofmx-dt_08`, `wake_s_05`, `saipan_a_03`), **not a single track** cleared `min(d1_q, d2_q) >= 2.0` (`max(min(d1_q, d2_q)) = 1.709`, edge-pinned at `2.200 ms`). Two non-exclusive hypotheses remain open: (i) dense-click false arrival-time pairing inside the `±1.5 ms` growth gate (`32 / 36` `kauai_a_05` social tracks had `rough_ms >= 0.5 ms`, near random-pair roughness, even though synthetic isolated rapid codas without echoes produce `0` tracks in `test_9`); and (ii) overlapping callers in the same depth band mixing inside a single `90 s` Hough track and smearing the coherent cepstrum.

## 3. Secondary Pre-Registered Diagnostics (`direct_only_ab`, `compat_2h`, and `all_low`)

Across **all** A+B track classes (`foraging` + `mixed` + `social`), secondary readouts show high `< 3.74 ms` echo agreement, **strongly concentrated in a single deployment (`ladd_d_03`)**:

1. **`direct_only_ab` (`@crimeacs q >= 1.5` audit, `< 3.74 ms`):** `21` direct pairs across `ladd_d_03`, `palmyra_ns_07`, `saipan_a_03`, and `phr_b_11`; `15` had clear echoes (`q >= 1.5`), of which **`14 / 15` (`93.3%`) agreed within `0.15 ms`** and **`0 / 15` shifted to the exact-geometry seabed-bounce interval**. Concentration caveat: **`14 / 15`** clear-echo tracks came from `ladd_d_03` (`11` from a single file, `Ladd_D_03_090529_084230.x.flac`), and **`1 / 15`** came from `phr_b_11`.
2. **`compat_2h` (`T-3412`-compatible 2-half readout, `< 3.74 ms`):** **`11 / 14` (`78.6%`)** matched within `0.15 ms` across `ladd_d_03` (`10 / 11` on `2009-05-29` and `2009-07-08`), `phr_b_11` (`1 / 2` on `2017-10-08` and `2017-11-18`), and `phr_a_01` (`0 / 1` on `2010-02-15`).
3. **Why `stratum_ab_all_low` had `0 / 11` `matched_4h` (all `11 / 11` from `ladd_d_03`, across `3` dates):**
   - Cutting `<= 90 s` tracks into 4 halves left `4 / 11` `partial_agree` (3 halves `q >= 2.0` agreeing within `0.12 ms`, 4th half `q = 1.03–1.74`) and `5 / 11` `echo_unclear` (including `Ladd_D_03_090529_084230` blk 5, `dt = 504.3 ms`, where exact seabed echo lag is `9.96 ms`, `E = (4.30:1.02, 4.54:1.37)` remains unresolved).
   - The `2 / 11` `disagreed_other` rows (`Ladd_D_03_090529_084230` foraging) missed the `0.15 ms` 4-half spread cutoff by `0.01–0.05 ms`, nowhere near the exact stationary seabed lag (`7.56–7.69 ms`):
     - `dt = 275.38 ms` (exact seabed echo `7.56 ms`): `D = (3.32:3.48, 3.38:5.08)`, `E = (3.22:6.17, 3.18:4.65)` (spread `0.200 ms`, PR `#3794` excluded at nominal and `20 m/s` stress).
     - `dt = 303.07 ms` (exact seabed echo `7.69 ms`): `D = (3.02:5.91, 3.04:3.29)`, `E = (3.18:2.37, 3.06:1.80)` (spread `0.160 ms`, PR `#3794` excluded at nominal and stress).
   - In Stratum B (`PHR_B_11_171118_033230`, `mixed`, `z_h = 590 m`, `dt = 224.73 ms`, exact seabed echo `9.7–13.3 ms` over `h in [10, 14.5] m`), all four halves landed at `D = (3.14:2.88, 3.18:1.71)`, `E = (3.16:4.98, 3.14:2.12)` (spread `0.040 ms`, PR `#3794` excluded at nominal and stress), missing the direct cohort only because `d2_q = 1.71 < 2.0`.

## 4. Stratum C — Exploratory Bridge to `T-2994` ("One Whale or Two?")

- **Exact-click single-call bridge extractor (`bridge_calls.tsv`, revised post-review):** After blind review flagged that the initial `1.5 s` window admitted bystander clicks (`n_dir_clean > n_coda_clicks`), `extract_bridge_calls` was updated to use each call's exact click times (`start` + `gaps` from `experiments/who-calls-next/calls.csv`, `5–8` clicks per coda) snapped 1-to-1 within `±5 ms` and paired strictly disjointly with surface echoes at `echo_ms ± 4 ms`, then re-run on the 3 exploratory Stratum C files (`0` errors).
- **Result (`0 / 11` verified dual-path calls):**
  - **`3 / 11`** calls (`enc32` `854.0570`, `892.7896`, `900.8727 s`) yielded only `3`, `2`, and `0` snapped direct clicks (`< 5` even before echo pairing), and **`7 / 11`** additional calls fell to `2–4` pairs after disjoint surface-echo pairing (`10 / 11` total below the `5`-pair coherent-cepstrum floor).
  - The **`1 / 11`** call reaching `5` pairs (`enc32_20200603_0558`, `t = 906.9058 s`, 7-click coda) gave `dir_ipi = 5.520 ms (q = 1.129)` and `echo_ipi = 3.740 ms (q = 1.294)` — neither path cleared `q >= 2.0`.
- **Conclusion:** On these `11` `5–8`-click deep level codas, single-coda coherent cepstrum with a `5`-pair minimum fails due to both direct-click snapping misses (`3 / 11`) and insufficient paired echo cuts (`7 / 11`; `0 / 11` verified).
- **Exploratory background-track observation (not counted toward any blind verdict):** The full-file `<= 90 s` tracker on Stratum C file `PHR_B_16_240315_144230.x.flac` (`enc 51`) recovered two distinct IPI clusters across the recording:
  - In `blk 0` (`14:42:30Z`), simultaneous tracks at different delays: `foraging` `matched_4h` at `3.66–3.76 ms` (`dt = 181.7 ms`) alongside `mixed`/`foraging` direct-cohort tracks at `2.54–2.64 ms` (`dt = 115.9–126.8 ms`, `echo_unclear`).
  - Later in `blk 3–5`, `matched_4h` tracks at `3.70–3.78 ms` (`dt = 171.4–180.8 ms`), and in `blk 6–7` (overlapping the `enc 51` `2073–2184 s` exchange window) at `dt = 154.4–161.9 ms`: a `foraging` track at `D = (3.76, 3.80)` (`dt = 158.9 ms`, `echo_unclear`) followed `22 s` later by `social` tracks at `D = (2.58:7.69, 2.60:3.00), E = (2.62:3.14, 2.66:1.25)` (`dt = 154.4 ms`, `partial_agree`) and `D = (2.52, 2.56)` (`dt = 161.9 ms`, `echo_unclear`). This suggests multi-caller presence in the recording while leaving individual-coda attribution unresolved.

## 5. What Would Settle This Next

1. **For `< 3.74 ms` dual-path IPI on single deep HARPs (`Stage 1 · HEAR`):**
   - Test longer (`>= 180–300 s`) isolated foraging/mixed tracks (so each chronological half holds `>= 40–80` clean echo cuts for 4-half `q >= 2.0`), add density-normalized arrival-time false-pairing controls, enforce `block_utc` overlap checks prior to scoring, and lift the `6 files/deployment` cap on unused deep deployments.
2. **For `T-2994` ("One whale or two?"):**
   - Replace multi-click single-coda coherent cepstrum (`10 / 11` below `5` paired clicks) with single-click waveform/cross-correlation IPI validated on multi-tag ground truth, or multi-hydrophone bearing/TDOA caller separation.
