# T-2634 · Does a foraging sperm whale's click-pace change predict a neighbour's next pace?

**Verdict:** **Gulf of Mexico SHRU: `INCONCLUSIVE` (underpowered, `r >= +0.10` already excluded on Stage 2 CI)** · **Atlantic `ADEON` dense `BLE` cross-ocean check (reused recordings): `FAIL` (`r = +0.00962`, 95% CI `[−0.02229, +0.04118]`)** · Track: `T-2634` · Owner: `@QuiltyVal` · PR: [#2634](https://github.com/DenisSergeevitch/whales2human/pull/2634) · Date: 2026-12-24.

![T-2634 summary of Gulf of Mexico SHRU and Atlantic ADEON dense BLE results](../../experiments/shru-pace/results.png)

## One-sentence takeaway

Across **75 continuous Gulf of Mexico 4-channel vertical-array recordings** (`286.3 h`, two seasons, two sites 49 km apart) and **16 dense reused Atlantic `BLE` 4-channel lander recordings** (`2,507` echo-vetoed pairs), a foraging sperm whale's minute-to-minute click-pace change `Δ log ICI_A(t−1→t)` did **not** forecast a simultaneously clicking neighbour's next pace `Δ log ICI_B(t→t+1)` beyond `B`'s own history, circular shifts, or anti-causal controls — Atlantic `BLE` decisively fails (`r = +0.00962 [−0.02229, +0.04118]`, `p_shift = 0.475`, future `A` stronger than past `A`), while Gulf SHRU remains formally underpowered by date count (`Stage 1`: `4` rows / `1` date; `Stage 2`: `134` rows / `3` dates, `2 ≥ 5`) even though its 95% CI (`[−0.02193, +0.05969]`) already excludes `+0.10`.

## Question & frozen design

Parent tracks: [T01](dive-intention.md), [T-1522](../../discoveries/group-keeps-course.md), [T-1060](../failed/adeon-3d-listener.md), [T-339](../failed/buzz-copy.md).

- **Plan commits (frozen before reading any holdout audio):**
  - Stage 1 plan & 59-file SHRU manifest: `c86b9a017` ([plan.md](../../experiments/shru-pace/plan.md), [files.csv](../../experiments/shru-pace/files.csv), [atlantic_files.csv](../../experiments/shru-pace/atlantic_files.csv)).
  - Stage 1 `INCONCLUSIVE` results + Stage 2 frozen addendum & manifests (pushed before downloading any Stage 2 audio): `101e0a298` ([stage2_files.csv](../../experiments/shru-pace/stage2_files.csv), [atlantic_dense_files.csv](../../experiments/shru-pace/atlantic_dense_files.csv)).
- **Hypothesis (Stage 4 · `LISTENER`):** When foraging sperm whale `A` changes its clicking pace (`Δ log ICI_A(t−1→t)`), pauses, or accelerates (`≤ −0.15`), does a simultaneously clicking whale `B` at a distinct vertical elevation (`|Δ sin θ| ≥ 0.06`, echo-vetoed) shift its next-minute click pace (`Δ log ICI_B(t→t+1)`, with a `+5 s` propagation guard covering 7.5 km at `1,500 m/s`) or steer vertically toward `A`, beyond `B`'s own prior pace, trend, elevation, vertical velocity, circular shifts, anti-causal controls, and 49-km cross-mooring same-UTC-minute decoys?
- **Closest prior work:** [T-1254](../../discoveries/shared-course.md), [T-1257](../../discoveries/shared-depth.md), and [T-1522](../../discoveries/group-keeps-course.md) found shared course/depth on Atlantic `ADEON` without testing click-pace changes; [T-1060](../failed/adeon-3d-listener.md) and [T-1152](adeon-onsets.md) examined 9-min `ADEON` clips for 3-click speedups/pauses; [T-339](../failed/buzz-copy.md) showed symmetric time-reversal cancels buzz-copy claims on Norway tags; [T-1812](../failed/gulf-receiver.md) checked 292 s of `SHRU_2018_0709_083719.flac` (excluded here ±1 d); open `#1978`, `#2022`, `#2061`, `#2388` tested related pace/depth coupling on `ADEON` and Gulf of Maine.
- **No discovery changed:** `README.md` discovery table and `assets/progress.json` are untouched.

## Summary of all panels

| Panel | Region / Source | Role | Files | Hours | Eligible `P1` rows (`dates`, `≥5`) | `P1` pooled `r` (95% cluster CI) | `LODO ΔMSE` (`M0−M1`) | `p_shift` | Verdict |
| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Gulf Stage 1** (`P1+P2+P3`) | WHOI/BOEM `SHRU` 2018–19 (`S2634G`) | Unscreened holdout (first file/day) | 52 (+1 dev, +6 cross) | 225.2 (total 59) | `4` (`1` d, `0 ≥ 5`) | `null` | `null` | `null` | **`INCONCLUSIVE`** (underpowered) |
| **Gulf Stage 2** (`stage2_canyon2018`) | `SHRU_2018_Canyon` (`SRHGOM`-screened `train ≥ 3`) | Disjoint presence-screened holdout | 16 | 61.1 | `134` (`3` d, `2 ≥ 5`) | `+0.02529` `[−0.02193, +0.05969]` | `−0.000136` | `0.353` | **`INCONCLUSIVE`** (underpowered; CI excludes `+0.10`) |
| **Gulf pooled** (`Stage 2 + P1`) | `SHRU_2018_Canyon` | Post-score sensitivity | 30 | 114.5 | `138` (`4` d) | `+0.02387` | `−0.000349` | — | Sensitivity only |
| **Atlantic Panel A** (`atlantic_files.csv`) | `ADEON` `BLE/WIL/JAX` (reused `T-1152`) | Cross-ocean pilot (no echo veto) | 12 | 1.8 | `447` (`3` d) | `+0.05690` `[−0.16950, +0.08496]` | `−0.000129` | — | Underpowered pilot |
| **Atlantic Dense `BLE`** (`atlantic_dense_files.csv`) | `ADEON4` `AMAR705` (reused `T-1254`) | High-power cross-ocean check (`36` echo-vetoed pairs) | 16 | 2.4 | **`2,507` (`16` d, `13 ≥ 5`)** | **`+0.00962` `[−0.02229, +0.04118]`** | **`−0.000010`** | **`0.475`** | **`FAIL`** (excludes `+0.05` & `+0.10`) |

All Atlantic `ADEON` panels reuse calibrated recordings from `T-1152` / `T-1254` for a **new** 30-s `Δ log ICI` endpoint (+3 s guard band, `≥ 15°` 3D bearing separation) and are explicitly **not** unseen holdouts.

## Stage 1 Gulf of Mexico `SHRU` QC & outcome (preserved untouched)

59 continuous FLACs (`225.2 h`, `59/59` GCS MD5 verified, raw audio deleted immediately after extraction; [qc-summary.json](../../experiments/shru-pace/qc-summary.json), [summary.json](../../experiments/shru-pace/summary.json)):

| Panel | Files | Hours | Coherent clicks | Median `rms` (max) | Passing tracks | Echo-vetoed pairs | Minute rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `dev` (`2018-07-07`, `#1062`) | 1 | 3.8 | 17,681 | `0.3606` (`0.3606`) ms | 28 | 2 | 173 |
| `panel1_canyon2018` | 14 | 53.4 | 48,656 | `0.3697` (`0.4829`) ms | 15 | 1 | 131 |
| `panel2_canyon2019` | 16 | 61.1 | 17,959 | `0.3313` (`0.6627`) ms | 7 | 0 | 49 |
| `panel3_slope2019` (≥3 d from `panel2`) | 16 | 61.1 | 5,065 | `0.4964` (`0.6262`) ms | 1 | 0 | 3 |
| `cross_slope2019` (49 km simultaneous) | 6 | 22.9 | 4,491 | `0.5698` (`0.6302`) ms | 0 | 0 | 0 |
| `panel4_slope2018` (`Ch3` −20 dB caveat) | 6 | 22.8 | 22,114 | `0.3652` (`0.4164`) ms | 5 | 0 | 68 |

All 4 eligible holdout `P1` rows came from a single file (`panel1_canyon2018`, `2018-09-19`). Unscreened `00–04 UTC` sampling rarely captured two simultaneous foraging sperm whales.

## Stage 2 Gulf of Mexico `SHRU` (`SRHGOM`-screened, `stage2_canyon2018`)

Selecting 16 disjoint `SHRU_2018_Canyon` dates (`≥ 2 d` spacing, zero overlap with Stage 1, `2018-05-22/23` playback, `2018-07-07` dev, or `2018-07-09` `#1812`) via independent presence metadata (`experiments/gulf-codas-minutes.csv`, `SRHGOM` Rockhopper S6 ~10 km away, `train ≥ 3`) boosted yield **33×**: `16/16` MD5 verified, `61.1 h`, `149,188` coherent clicks, `rms_med = 0.3843 ms` (`max 0.4848 ms`), `154` passing tracks, `9` echo-vetoed pairs, `901` minute rows, and `134` eligible `P1` rows across 3 dates (`2018-07-03`: `n = 12, r = −0.0180`; `2018-07-11`: `n = 4`; `2018-09-17`: `n = 118, r = +0.0588`).

- **Primary `P1`:** `pooled_r = +0.02529` (95% cluster-bootstrap CI `[−0.02193, +0.05969]`), `eq_date_r = +0.02041`.
- **LODO `M1` vs `M0`:** `MSE(M0) = 0.0330637`, `MSE(M1) = 0.0331998`, **`ΔMSE = −0.000136`** (`eq_date ΔMSE = −0.000053`).
- **Circular shift (999 perms):** `p_shift = 0.353`, null `N(+0.01755, 0.08122)`, `q95 = +0.18233`.
- **Time-reversal control:** `r_fwd = +0.02529` (`n = 134`) vs `r_rev = +0.08429` (`n = 103`, `diff = −0.059`).
- **Other-date decoy:** `n = 46`, `r = +0.0851` (higher than real within-file pairs).
- **Surface-reflection-free (`sin_el ≤ 0.0`):** `n = 14`, `r = −0.19695` (`eq_date_r = +0.07081`).
- **Low-airgun-only:** `n = 20`, `r = +0.01675`. **Separation:** `≥ 0.10` (`n = 82`, `r = −0.01175`), `≥ 0.15` (`n = 72`, `r = +0.00228`).
- **Secondary `P2` (vertical steering):** `r_speedup_toward_A = −0.07765` (CI `[−0.13002, +0.39949]`), `r_above_B = −0.11097`, `r_below_B = +0.014`, mooring-tilt diagnostic `r_tilt_d_el_A_vs_B = −0.08022`.
- **Secondary `P3` (discrete):** after `A` pauses (`n = 33`), `B` pause rate `0.0%` vs `0.0%` ordinary, `Δ log ICI_B = −0.02067` vs `+0.00702`; after `A` accelerates (`n = 18`), `Δ log ICI_B = −0.00256` vs `+0.00859`.
- **Secondary `P4` (baseline):** contemporaneous `ici_r = +0.01834` (`[−0.598, +0.0476]`), `el_r = −0.10511` (`[−0.4653, +0.0538]`).
- **Counterexamples / nuances flagged transparently:**
  1. Matched `fwd_vs_fut` (`n = 100`) gave `r_fwd = +0.07088`, `r_fut = −0.09213`, `diff = +0.16301` (`[+0.15993, +0.20482]`), driven by a single date (`2018-09-17`, where `r_fut` swung negative while `r_fwd` remained modest; `p_shift = 0.353`, `r_rev = +0.08429`, `other_date_decoy = +0.0851`, and `LODO ΔMSE` was negative).
  2. `LODO M2` (`M0 + level_A + d_ici_A`) showed `ΔMSE = +0.0035391` (`p1_level_a = −0.08811`). Fold inspection shows this is a 2-date extrapolation artifact on `2018-09-17` (`mse0 = 0.03629` vs `y_var = 0.00444`, training on only 16 rows across 2 dates with different mean pace `−0.476` vs `−0.801`); **within** `2018-09-17` (`n = 118`), `r(level_A) = −0.0292`, and on Atlantic dense `BLE` (`n = 2,507`), `r(level_A) = +0.05199` (opposite sign, reflecting shared slow pace `P4 ici_r = +0.0551`).

## Atlantic `ADEON` cross-ocean dense `BLE` check (`FAIL`)

Across 16 distinct `BLE` `AMAR705` dates (`2020-01-26` to `2020-07-04`, zero overlap with `atlantic_files.csv`, `36` echo-vetoed pairs removed, `2,507` eligible `P1` rows, `13` dates `≥ 5`; [atlantic-dense-summary.json](../../experiments/shru-pace/atlantic-dense-summary.json)):

- **Primary `P1`:** `pooled_r = +0.00962` (95% CI `[−0.02229, +0.04118]`), `eq_date_r = +0.02438` (`7` positive, `6` negative across 13 dates `≥ 8` rows).
- **LODO `M1` vs `M0`:** `MSE(M0) = 0.0222496`, `MSE(M1) = 0.0222600`, **`ΔMSE = −0.0000104`**.
- **Anti-causal future `A` (matched `n = 1,748`):** `r_fwd = −0.00499`, **`r_fut = +0.03362`**, `diff = −0.03861` (future `A` beat past `A`).
- **Circular shift (999 perms):** `p_shift = 0.475`, null `N(+0.00836, 0.02215)`, `q95 = +0.04701`.
- **Drop top-2 dates** (`BLE:2020-05-03`, `BLE:2020-06-09`): `n = 1,720`, `r = +0.01798` (`[−0.02573, +0.05690]`).
- **`P4` contemporaneous pace baseline:** `ici_r = +0.0551`.
- Notably, the 3-date `T-1152` pilot (`atlantic-summary.json`, `n = 447`, `r = +0.0569`, `r_fwd = +0.0824` vs `r_fut = −0.0713`) vanished completely when scaled to 16 dates with echo vetoing — a textbook illustration of small-date-count variance.

## Validation, bugs caught, and independent checks

- **Synthetic `--self-test` (`score.py`):** Planted one-way copy `0.35` recovered `pooled_r = +0.2325` (`[0.19783, 0.26374]`, `0→1 = +0.4593`, `1→0 = +0.0080`). Null shared AR(1) drift (`P4 ici_r = +0.683`) gave `pooled_r = +0.04775` (`[0.0136, 0.08572]`) and `time_rev diff = +0.00296` (`[−0.00149, +0.00773]`), confirming the `T-339` pooled role-swap identity before holdout scoring.
- **`ffmpeg -ac 4` channel-remapping bug caught & fixed (Stage 1):** 43/59 SHRU FLACs failed `libsndfile` decode; an initial `ffmpeg -ac 4` fallback remixed `quad` layout and zeroed `Ch3`. Removing `-ac 4` matches `soundfile` bit-exactly (`max_abs_diff = 0.00e+00`) and recovered 8,134 clicks on `SHRU_2018_0525_003349.flac` (`rms = 0.4829 ms`, staggered placebo `99.58%` collapse, `0` tracks).
- **Periodic `Ch3 +1.037 s` placebo pitfall:** Shifting only `Ch3` by `1.037 s` (`~2×` sperm whale ICI) left `1–2` false periodic tracks on dense recordings (`dev`, `panel2`, `stage2_canyon2018`). Non-periodic staggered shifts `[0.413, 1.197, 2.731] s` collapsed `97.86–100.00%` of coherent clicks with **`0` passing tracks across all 6 checks** (`dev`, `P1`, `P2`, `P3`, `P4`, `S2`).
- **Independent zero-shared-code verification (`check.py`, QR orthogonalization + augmented SVD ridge):**
  - Stage 1 Gulf `SHRU`: `VERIFY: PASS (max_abs_diff=0.00e+00)`
  - Stage 2 Gulf `SHRU`: `VERIFY: PASS (max_abs_diff=3.56e-06)`
  - Atlantic Panel A (`T-1152`): `ATLANTIC VERIFY: PASS (max_abs_diff=3.05e-06)`
  - Atlantic Dense `BLE`: `ATLANTIC VERIFY: PASS (max_abs_diff=3.20e-06)`

## Limitations & next decisive test

- **Limited active date count in Gulf `SHRU`:** Even with `SRHGOM` presence screening, `SHRU_2018_Canyon` yielded only `3` dates with simultaneous foraging pairs (`118/134` rows on `2018-09-17`), and the 49-km `cross_slope2019` decoy panel had `0` simultaneous pairs.
- **No horizontal azimuth or range on vertical arrays:** Single-mooring 1D vertical arrays separate whales by `sin θ` only; same-elevation neighbours are merged or rejected, and `B`'s distance from `A` is unknown (so weak short-range interactions `< 1 km` could be diluted).
- **Linear minute-scale endpoint:** This tests linear `30 s` / `60 s` click-pace changes (`Δ log ICI`). Brief sub-second click-by-click exchanges, coda responses, or buzz-specific cues are outside this endpoint.
- **Next decisive test:** Scale presence-screened Gulf `SHRU` across **all** `SRHGOM`-flagged multi-whale hours in 2018 (plus any multi-mooring `SHRU` / `Rockhopper` overlap with ≥ 10 active dates) **or** move directly to synchronized multi-whale tags / 3D arrays with verified range `< 1 km` and click-by-click arrival timing.
