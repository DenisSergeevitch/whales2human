# Plan · T261227-c510 (v2): Coda-Stacked Log-Envelope + Coherent Cepstrum IPI Bridge to `T-2994`

28 December 2026 · `@rskvazh` · Pre-registered before opening any `unopened_in_task` `T-2994` `.x.flac` audio (v1 `experiments/single-click-ipi-bridge/` is preserved untouched verbatim as the archived baseline for side-by-side comparison).

## 1. Motivation from v1, Prior Repo Measurements, & Epistemic Separation

In v1 (`experiments/single-click-ipi-bridge`, commit `de6789c107`), strict per-click evaluation on `enc 32`, `enc 33`, and `enc 51` returned `0/11` `verified_dual` (`3/3` exchanges `unresolved`) with `LIMITED_POWER` (`two_whales_sep = 6/40`). Five defects were diagnosed from v1's outputs:
1. **No coda-level coherent stacking:** evaluating each echo click alone failed `xcheck_fail` (`23/76`) and yielded `15%` synthetic 2-whale power, even though all 23 target calls retain `>= 3` clean direct and `>= 3` clean echo clicks under the widened `[-14, +24] ms` guard (`43.1673` and `24.6944` sit at `3 D / 3 E`; `2073.0827` and `2181.0738` at `5/3` and `4/3`; remaining 19 calls at `>= 4 D / >= 4 E`).
2. **Lag truncation at `10.5 ms`:** `PHR_B` mooring height reaches `14.5 m` (`experiments/seabed-copy/region.py:13`), producing surface-echo seabed bounces up to `19.3 ms`. For `enc 32` direct lags `5.43–5.48 ms` (`dt = 226 ms`) and `1668.1332` `6.26 ms` (`dt = 305 ms`), the predicted seabed echo intervals (`[8.69, 10.87]` and `[10.04, 12.90]` ms) exceeded v1's `10.5 ms` cutoff.
3. **Half-rectified DC bias & `1.0 ms` sub-multiple floor:** `clip(env - noise, 0)` carried a `~0.25` DC floor, triggering false `IPI/2` / `IPI/3` drops down to `1.0–1.5 ms` on `16` echo clicks (`enc 32` `5.43 -> 2.75 ms`, `enc 33` `2.20 -> 1.38 ms`).
4. **Linear envelope AC loss on off-axis weak `P1`:** in `enc 51`, `26–36 dB` clicks peaked consistently at `2.48–2.68 ms` with `ac_r = 0.08–0.19 < 0.20`.
5. **Click-level quiet-window noise control failure (`8/75 = 10.7%`):** v1's single-click quiet offsets hit uncatalogued real whale clicks and failed its `~0%` target. v2 replaces it with a matched call-level stacked D+E control (disjoint quiet offsets checked against obstacles on BOTH `qt` and `qt + echo_ms`) backed by a **binding stratum invalidation gate** (`n_noise_verified_dual > 0` invalidates all exchange verdicts in that stratum).

**Disclosure of prior repo measurements (`experiments/echo-tells-who`):**
All 8 `PHR_B` files (`23/23` targets) were previously analyzed on the **direct path only** (`<= 6.4 ms`, `1.9–5.0 ms` search, zero surface-echo dual-path verification) in `experiments/echo-tells-who/{known-read.csv,test-read.csv,test-cepstrum-read.csv}`. Therefore Stratum 2 is **NOT** a repository-blind holdout — it is `unopened_in_task` (audio never opened by this task before pre-scoring gate PASS). `eval_t2994.py` loads `echo-tells-who`'s published `spacing` and `hump_at_twice` directly from those CSVs and reports `d_minus_etw_ms` to test which direct-only spacings survive dual-path D+E verification vs reveal seabed shifts (notably where `hump_at_twice < 1.0`).

**Strict stratum separation & exact T-2994 exchange definition (`experiments/deep-callers/aside.py:14,42`):**
`in_exchange` is computed programmatically from T-2994's rule: `eye == "call"`, same known `way` (`level` or `down`), consecutive calls within `NEAR = 120.0 s` and `|delta_echo| <= SAME = 12.0 ms`:
- **Stratum 1 — `exploratory_reanalysis` (3 previously opened files, all 3 T-2994 `level` exchanges from `aside.txt`):**
  - `enc32_20200603_0558`: 4 `level` exchange calls (`834.7672, 854.0570, 892.7896, 906.9058`; `in_exchange = 1`) + 2 non-exchange diagnostics (`900.8727` `cannot_tell`/`"not, after the count"` and `1668.1332` `+761 s/+79 ms`; `in_exchange = 0`).
  - `enc33_20200607_2146`: 2 `level` exchange calls (`15.3206, 24.6944`; `in_exchange = 1`).
  - `enc51_20240315_1517`: 4 `level` exchange calls (`2073.0827, 2074.7542, 2181.0738, 2184.3944`; `in_exchange = 1`).
- **Stratum 2 — `unopened_in_task` (5 files NOT opened in this task before gate PASS):**
  - **1 close diving exchange (`in_exchange = 1`, `role = "diving_exchange"`, NOT `level`):** `enc35_20200623_0246` (`2232.5510, 2236.0277`; `delta_t = 3.5 s`, `delta_echo = 3.3 ms`, both `down`; plus `1919.2159` `-313 s` as `in_exchange = 0`).
  - **8 same-encounter non-exchange deep calls (`in_exchange = 0`, `role = "encounter_non_exchange"` — NO exchange verdict):** `enc34_20200611_2238` (`delta_t = 1641 s`, `delta_echo = 43.5 ms`), `enc34_20200611_2316` (`delta_t = 3.7 s`, `delta_echo = 22.8 ms`), `enc35_20200623_0323` (`delta_t = 111.5 s`, `delta_echo = 73.9 ms`), `enc55_20240626_2112` (`delta_t = 562 s`, `delta_echo = 62.1 ms`). Evaluated strictly for dual-path D+E verification and cross-check vs `echo-tells-who`.

## 2. Pre-Scoring Validation (`validate.py`, Zero `T-2994` Audio)

- **Real stereo tag audio (`S07` + `S19A`, `sw061b`, 218 matched stereo `120 kHz` views, CC BY 4.0, SHA-256 `17b37605...`):** Single stereo DTAG (not two simultaneous whales). Wearer (`Focal=1`, 0% table error per `T-748`) scores view accuracy, gross error (`> 5%`), stereo ch0-vs-ch1 agreement (`<= 0.15 ms`), and **unfiltered** same-whale pairwise false-split rate across ALL confident `Focal=1` views (no `<= 0.10 ms` subset filtering). Known tradeoff vs v1: v2's coherent cepstrum increases `Focal=1` wearer median abs error (`0.0617 ms`, `4/101` gross vs v1's `0.0224 ms`, `2/96`) due to a `-0.06..-0.15 ms` spectral-phase offset on the tag wearer's back. `Focal=0` (`54/110` confident, `50/50 = 100%` stereo agreement, median abs error `0.0392 ms`, `11/54` gross disagreements against `S19A` where `T-748` documented `22.5%` table error) still exhibits a `-0.07..-0.19 ms` negative offset on `sw061b001_7071`'s `~2.6 ms` views.
- **Synthetic `PHR_B` 12-condition suite (`200 kHz`, fresh holdout seed `20261232`, `40` trials/condition):**
  *(Disclosure: pre-freeze dev seeds `20261228`, `20261230`, and `20261231` were used before freezing this plan — to design `log1p`-envelope + tight-window cepstrum, fix high-SNR reverb-tail detrending, amplitude-matched `sqrt(q_norm)` scoring, `3+2` spliced-coda LOO prominence, and Round-1 review alignment (`SEARCH_ECHO_S = 0.006`, zero oracle echo times). Final validation runs on fresh unseen holdout seed `20261232`.)*
  - **Identical code path to `eval_t2994.py`:** `process_call_stack` has no oracle echo-time parameter; `validate.py` always passes noisy nominal `dt_nom = dt_ms + U(-3.5, +3.5)` ms (matching real `T-2994` offsets such as `2184.3944` at `-3.9 ms`) plus per-click echo jitter (`0.15 ms`).
  - **Realistic SNR stratification:** real v1 non-collision `T-2994` clicks spanned `24–47 dB` direct and `10.0–31.3 dB` echo (`4` clicks in `10.0–12.8 dB`). Because `argmax` over a `±6 ms` search window has a `8.55–10.80 dB` pure-noise floor (`noise_only` measured `med_e_snr1_db`), `MIN_CLICK_SNR_DB = 6.0` does not filter noise echo windows. `two_whales_sep` (direct `U(16, 30)` dB) reports power by measured `min_pair_e_snr_db` (`< 12 dB`: `5/15`; `12–18 dB`: `15/20 = 75%`; `>= 18 dB`: `5/5 = 100%`), while `low_snr_two_whales` (`12–16 dB` direct, measured `min_pair_e_snr_db` `8.40–11.54 dB`, `med_e_snr1_db` `8.90–12.17 dB`) yields `0/40` — giving `5/55 (9.1%)` combined power below `12 dB` echo SNR. Dedicated `offaxis_weak_p1` (`P1 = 0.15 * P0`, `22–34 dB`) also runs.
  - Includes **`large_lag_seabed`** (`l_d ~ U(5.4, 6.5)` ms at `dt in {226, 305} ms`, `h_bot = 14.5 m` -> echo bounce at `10.8–13.5 ms`) and physical `20 m/s` `single_moving_bottom`.
- **Blocking Safety Gates (any failure -> `FAILED`, blocks `eval_t2994.py` with exit 1):**
  - `s07_wearer_gross_le_5pct`, `s07_same_whale_split_le_5pct` (unfiltered across ALL confident `Focal=1` pairs)
  - `synth_single_clean_false_split_eq_0` (requiring `n_ex_resolved >= 15` so 1-sided 95% upper bound `<= 0.181`)
  - `synth_single_seabed_fp_le_5pct`, `synth_large_lag_seabed_fp_le_5pct`, `synth_single_moving_bottom_fp_le_5pct`, `synth_noise_fp_eq_0`
- **Power Indicators (`VALIDATED` if both hold alongside all safety gates, else `LIMITED_POWER`):**
  - `synth_two_whales_uncond_ge_50pct` (`>= 20/40`) and `synth_two_whales_cond_ge_75pct` (`>= 75%` among pairs where both calls have `>= 3` collision-free D and E clicks).

## 3. Exact Frozen Method & Constants (`stack_estimator.py`)

- **Filtering:** 4th-order Butterworth `sosfiltfilt`, primary `(1500.0, 15000.0)` Hz (capped at `0.45 * fs`); non-gating secondary diagnostic `(2000.0, 20000.0)` Hz.
- **Widened collision guard (`[-14.0, +24.0] ms`):** Covers both `[-14, -7] ms` noise window and `[-6, +22] ms` envelope / `[-2, +22] ms` wide seabed-probe windows. Obstacles = ALL catalog direct clicks in the file PLUS ALL same-call expected surface echoes (`t_j + echo_ms`), ignoring only exact own mark within `1e-5 s` (checked at both mark and refined anchor). Known limitation: echoes of neighboring companion codas have unknown `echo_ms` and remain absent from obstacles.
- **Per-click features (`extract_click_cut`, `snr_db >= 6.0` dB):**
  - Anchor `p = argmax(|hilbert(seg)|)` in `±2 ms` (D) or `±6 ms` (E, `SEARCH_ECHO_S = 0.006`, safely inside `PAD_S = 0.036`). Noise = `median(env[-14..-7 ms])`.
  - Log-compressed zero-mean envelope AC: `e_log = log1p(clip(env[-6..+22 ms] - noise, 0) / max(noise, 0.05 * peak))`, `e0 = e_log - mean(e_log)`, normalized autocorrelation resampled onto `LAG_GRID = 1.00..20.50 ms` (`step = 0.02 ms`), minus `median(ac_g)` -> `ac_exc`.
  - Tight cepstrum cut `seg[-6..+12 ms] * hanning` (for `[1.80, 10.00] ms` IPI estimation) and wide cut `seg[-2..+22 ms] * hanning` (for diagnostic `10–20 ms` seabed-bounce probing).
- **Coda stacking (`stack_coda_path`, `N >= 3` clean clicks):**
  - `rb = gaussian(mean(ac_exc), 0.04 ms)`, locally detrended `rbar = rb - median_filter(rb, 4.0 ms)`.
  - Unit-RMS coherent complex cepstrum `z` (no radial cap), `h = |sum z|^2 / N`, `q_c = gaussian(h / max(median_filter(h, 4.0 ms), 1.0), 0.06 ms)`.
  - Joint amplitude-matched peak over `[1.80, 10.00] ms`: `argmax(max(rbar,0)/max(p75(max(rbar,0)), 0.015) + sqrt(max(q_c,0)/max(med(q_c), 1.0)))`.
  - Biological sub-multiple guard (`m = 2`, strictly `tau1 / 2 >= 1.80 ms`): switches to `tau1 / 2` iff `rbar_sub >= max(0.05, 0.55 * rbar_top)` AND `q_c_sub >= 0.45 * q_c_top`.
  - Rivals exclude `1x ± 0.35`, `2x ± 0.45`, `3x ± 0.55` ms (`AC_FLOOR = 0.025`, `CEP_FLOOR = 2.0`).
  - Leave-one-click-out jackknife stability: `loo_max_diff_ms <= 0.12 ms` AND `min_loo max(q_ac, q_cep) >= 1.5` across all `N` leave-one-out subsets (preventing `3+2` spliced-coda ties).
  - `"confident"` iff `1.84 < ipi < 9.96`, `jk_ok`, and (`q_ac >= 2.0 & ac_pk >= 0.04 & q_cep >= 1.1` OR `q_cep >= 2.0 & q_ac >= 1.3 & ac_pk >= 0.03` OR `q_ac >= 2.8 & ac_pk >= 0.07`).
- **Dual-path guard, `T-3794`, & diagnostic `20.5 ms` seabed probe:**
  - `verified_dual` is guarded strictly by `d_conf == "confident"`, `e_conf == "confident"`, and `|d_ipi - e_ipi| <= 0.15 ms` (plus `T-3794` dual `{10.0, 14.5} m` exclusion at the exchange level).
  - The `20.5 ms` stationary seabed probe (`exact_seabed_e_interval(d_ipi, echo_ms, z_h, 10.0, 14.5)`, 17 heights) is a **diagnostic classifier** that separates `shifted_seabed` from `direct_only_conf` / `disagreed_other` (testing whether non-matching calls like `enc 32`'s `5.45 ms` exhibit an echo bounce at `~10.85 ms` rather than merely losing SNR); it does not alter `verified_dual`.
  - `T-3794` dual `{10.0, 14.5} m` (`experiments/moving-bottom/score.py`) evaluated on disjoint chronological halves of clean clicks (`d1, d2, e1, e2`).
- **Exchange verdict (`exchange_verdict`) & binding noise gate:**
  - Applied ONLY to `in_exchange == 1` clusters meeting `NEAR = 120 s` / `SAME = 12 ms`. Strictly requires `status == "verified_dual"`, `d_jk_ok == 1`, `e_jk_ok == 1`, `t3794_nom_union_excl == 1`.
  - If `n_noise_verified_dual > 0` OR fewer than half of stratum calls have `n_quiet >= 3` usable quiet windows (`n_noise_usable < ceil(n_noise_calls / 2)`), `noise_control_passed = false` and EVERY exchange verdict in that stratum is forced to `invalidated_by_noise_control`.
  - Otherwise: `>= 2` eligible calls with `span >= 0.30 ms` -> `multi_caller`; `span <= 0.15 ms` -> `single_consistent` (non-unique); else `unresolved`.

## 4. Independent Verification (`check.py` & `test_offline.py`)
- `check.py` (Python 3 stdlib only, zero experiment imports) fails closed on missing `val_summary.json`, incomplete `t2994_*` files, missing targets/exchanges, tampered `dt_drift_ms`/`z_h`/`echo_ms`/`span_ms`/`gate_checks`/`echo_snr_bands`/`d_minus_etw_ms`, or un-invalidated noise-control failures, recomputing all 42-digit `Decimal` seabed intervals, `T-3794` bounds, click-lag counts, validation metrics, and exchange verdicts.
- `test_offline.py` verifies noisy-nominal-echo accuracy (`-3.5 ms` offset), weak `P1 = 0.15 * P0`, `5.45 -> 10.85 ms` `shifted_seabed` diagnostic detection, physical `3+2` spliced-coda jackknife rejection, `T-3794` & noise-invalidation gating, widened `[-14, +24] ms` self-echo guard, HARP fail-closed parsing, and 23-target `check.py` parity + mutation tests.
