# Plan · T261227-c510: Single-Click Waveform/Envelope IPI Bridge to `T-2994`

28 December 2026 · `@rskvazh` · Pre-registered before opening any `T-2994` `.x.flac` audio (validation on `S07`/`S19A` and synthetic seabed-bounce mixtures runs before the pre-scoring gate; `T-2994` audio is opened only after `gate.py` and blind 3-lens `review.py` pass).

## 1. Question & Context

- **Acoustic distinction:** Per-click sperm whale inter-pulse interval (IPI, `2.00–10.00 ms`) extracted independently from each click's Hilbert-envelope autocorrelation (with `IPI/2` and `IPI/3` odd-tooth comb guards) and cross-checked per click against band-limited power cepstrum and envelope pulse-pair spacing — without requiring `>= 5–8` coherent clicks for a single cepstral average.
- **Why this task exists:** Open PR `#4172` (`T04`, not in this tree) reported coherent single-coda cepstra over `T-2994` deep level-caller exchanges (`enc 32`, `enc 33`, `enc 51`) returning `0/11` verified calls (`10/11` calls had `< 5` disjoint detected `(D, E)` pairs; `1/11` at `906.9058 s` had `dir_q = 1.129`, `echo_q = 1.294`). This branch tests whether single-click extraction around exact `experiments/who-calls-next/calls.csv` marks can resolve caller count.
- **Prediction / Claim (exploratory bridge to `T-2994`, "One whale or two?"):**
  1. Validated first on public `S07` + `S19A` stereo tag audio (`sw061b`, 2 March 2015) and synthetic `PHR_B` seabed-bounce mixtures (`200 kHz`, `z_h in {990, 1163} m`, `h_bot in {10.0, 14.5} m`, `dt in {143, 155, 165, 226} ms`), single-click waveform/envelope IPI achieves low gross-error and low false-split rates on single-whale codas while separating 2-whale exchanges differing by `>= 0.30 ms` and rejecting stationary seabed bounces.
  2. Applied to the 11 `T-2994` deep level-caller exchange calls (`enc 32`: 5, `enc 33`: 2, `enc 51`: 4) directly around exact `who-calls-next/calls.csv` click times (bypassing `T04`'s `±0.30 s` burst-mask/detector drop), it tests whether exchanges hold `>= 2` verified dual-path calls with divergent IPIs (`max - min >= 0.30 ms` -> `multi_caller`), consistent IPIs (`max - min <= 0.15 ms` -> `single_consistent`, non-unique), or remain `unresolved`.
- **Unit of comparison:** Primary units are (i) individual click (for single-click validation accuracy, cross-channel consistency, and within-call bimodality), (ii) single coda/call (`5–8` clicks; dual-path D-vs-E verification), and (iii) exchange (`enc 32`, `enc 33`, `enc 51`; caller-count classification). Do not treat correlated clicks inside one coda as independent animals.
- **Strongest competing explanations:**
  1. **Sub-multiple (`IPI/2`, `IPI/3`) and early-reflection errors (`T-748`):** A strong pulse halfway along the train or at `1.0–2.4 ms` fools both table peak-picking and envelope autocorrelation (`16.9%` non-wearer error in `T-748`).
  2. **Stationary hard-bottom seabed bounce (`@crimeacs` / PR `#3412` / `seabed-copy/region.py:13`):** `PHR_B` moorings produce bottom echoes up to `19.3 ms` (`14.5 m`) despite NOAA metadata listing `10 m`. A single-pulse click with a grazing bottom bounce mimics a `2–3.7 ms` IPI on direct arrivals and shifts upward on the surface echo.
  3. **Moving-source single-pulse seabed bounce (PR `#3794`):** Checked with `G(d, R, r)` Lipschitz feasibility (`experiments/moving-bottom/score.py`) at **both** `h_bot = 10.0 m` and `h_bot = 14.5 m` (nominal `V = 10 m/s, tol = 0.25 ms, pad = 0.01 s` and stress `V = 20 m/s, tol = 0.50 ms, pad = 2.01 s`). **Required** (`t3794_nom_union_excl == 1`) for every call entering `exchange_verdict`.
  4. **Overlapping companion clicks & same-coda surface echoes (`T-2524`, `calls.csv` collisions):** Neighboring codas overlap `enc 32` (`892.67 s`, `900.13 s`, `903.71 s`) and `enc 51` (`2182.76 s`), and a call's own surface echo (`t_j + echo_ms`) collides with later direct clicks (`[-10, +20] ms`, affecting 14 of 70 direct marks in `T-2994`). Both direct and echo windows check collisions against ALL catalog direct marks AND ALL same-call expected echo arrivals (ignoring only the exact own mark within `1e-5 s`).
  5. **IPI non-uniqueness (`@abarsegov`, PR `#3412`):** Matching IPIs across two calls (`<= 0.15 ms`) cannot prove one whale (two similar-sized whales can share an IPI); only *divergent* verified dual-path IPIs (`>= 0.30 ms`) support `>= 2` callers.
- **Prior inspection disclosure:** Before freezing this plan, we read `experiments/deep-callers/every-deep-caller.csv`, `experiments/deep-callers/every-call.csv`, `experiments/who-calls-next/calls.csv`, and `T04`'s derived `bridge_calls.tsv` and `tracks.tsv` summaries (PR `#4172`, `0/11` verified). Zero `T-2994` `.x.flac` raw audio files have been downloaded or opened before pre-scoring gate passage. Because `T-2994` exchanges were previously listed and examined in `T-2994`/`T04`, the `T-2994` evaluation is **exploratory** (not a confirmatory holdout).

## 2. Ground-Truth Validation Plan (Pre-Scoring, Zero `T-2994` Audio)

### A. Real Stereo Tag Audio: `S07` + `S19A` (`sw061b`, 2 March 2015)
- **Sources & pinned versions (zero raw audio committed):**
  - `S19A`: `dswp-2014-2016-retagged-maor-2025.csv` at commit `aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93`, verified SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (terms unclear, link only).
  - `S07`: WhAM stereo `120 kHz` WAV clips `1204.wav`–`1422.wav` from `orrp/DSWP` commit `a2e5d6dd02fc60343e1288c33314e14e8b7aa5be`, CC BY 4.0. Joined to `S19A` lines `2–219` via `audio_ipi.py`'s exact `sequence_map` (ordered by first appearance of `REC`, `Whale`, line; `Duration + 1 s` within `2` samples; `1` unmatched clip `1390.wav`).
- **Scope caveat (strict):** `sw061b` is a **single stereo DTAG** (NOT two simultaneous tags on two whales). `S04` (`sw140a/b` two-tag Drive clips) is skipped because public Google Drive terms are unclear and Drive downloads are unversioned. Per `T-748` (`theories/current/audio-ipi.md`), `S19A` wearer (`Focal == 1`) table IPIs have `0.0%` adjudicated error (`0–0.9%`), whereas non-wearer (`Focal == 0`) table IPIs have `22.5%` error (`17.0–29.5%`). Therefore:
  - **Primary real accuracy & false-split metrics** are scored on `Focal == 1` (single tagged whale, ch 0): click-level and call-level `|err|`, gross-error rate (`|est/true - 1| > 0.05`), within-coda false-split rate (`max - min >= 0.30 ms` among confident clicks), cross-coda false-split rate (all pairs of confident `Focal == 1` calls; true caller count = 1), and stereo ch 0 vs ch 1 click agreement (`<= 0.15 ms`).
  - `Focal == 0` metrics are reported **separately** as disagreement vs `S19A` (NOT labeled estimator error), plus coverage and stereo ch 0 vs ch 1 agreement.
  - **Real-audio 2-whale synthetic pairs:** pair two distinct `S07` calls whose single-click median IPIs are confident and agree with `S19A` within `0.10 ms`: (i) `same_whale` pairs (`Focal == 1` vs `Focal == 1`, expected `single_consistent`) and (ii) `diff_ipi` pairs (`|med_1 - med_2| >= 0.30 ms`, expected `multi_caller`).

### B. Synthetic `PHR_B` Seabed-Bounce Mixtures (`200 kHz`, Holdout Seed `20261229`, `40` Trials/Condition)
*(Disclosure: seed `20261228` was used before touching any `T-2994` audio to uncover and fix three bugs: harmonic/DC-baseline false hits in `check_seabed_shift`, missing `neighbor_collision` in `validate.py`, and missing self-echo obstacles on direct clicks. Final validation runs on fresh holdout seed `20261229` via shared `estimator.process_call_clicks`.)*
Parameter envelope matches `PHR_B` `T-2994` geometry: `sr = 200000`, `z_h in {990.0, 1163.0} m`, `h_bot in {10.0, 14.5} m`, `dt in {143.0, 155.0, 165.0, 226.0} ms`, `5–8` clicks/coda, ICIs `55–190 ms`, surface echo gain `-0.65` (phase-inverted + 1st-order low-pass `12 kHz` smear + `±0.05 ms` jitter). Nine conditions:
1. `single_clean`: 1 whale, `IPI ~ U(2.4, 7.5)` ms, SNR `12–25 dB` (paired with a second call from the same whale) -> accuracy, dual-path rate, false-split rate over **resolved** pairs (`n_ex_resolved`) with exact one-sided 95% Clopper-Pearson upper bound.
2. `single_pulse_seabed`: **single-pulse** click (NO true head IPI) + exact stationary hard-bottom seabed bounce (`h_bot in {10.0, 14.5} m`, `l_d ~ U(2.4, 7.5)` ms, bounce amp `0.60`, exact geometry echo lag `l_e > l_d`) -> seabed-shift flag rate & false-positive dual-path verification rate.
3. `real_ipi_plus_seabed`: true whale click (`IPI ~ U(2.4, 7.5)` ms) + weak grazing seabed bounce (`amp 0.35`, `l_d ~ U(2.2, 3.2)` ms, exact `l_e`) -> robustness & false-split rate.
4. `single_subpulse`: 1 whale + mid-pulse at `U(0.35, 0.65) * IPI` (`amp 0.25–0.50`) -> `IPI/2` gross-error rate & false-split rate.
5. `single_moving_bottom`: **single-pulse** click moving along a random `(r, z)` unit vector at physical `20 m/s` (`h_bot = 14.5 m`, exact per-click slant ranges `d, d_b, e, e_b`) -> checks whether physical `20 m/s` moving bottom fools single-click dual-path.
6. `two_whales_sep`: 2 adjacent calls at same `dt`, `IPI_1 ~ U(2.4, 6.0)` ms, `IPI_2 = IPI_1 + U(0.40, 2.00)` ms -> true-split rate (`multi_caller`), plus both whale-1 and whale-2 gross errors.
7. `two_whales_tight`: 2 adjacent calls at same `dt`, `ΔIPI ~ U(0.30, 0.45)` ms -> boundary true-split rate.
8. `single_bystander`: 1 whale + stray overlapping click at `U(2.0, 15.0)` ms (`amp 0.5–1.4` relative to main click on half of clicks, unknown to the catalog) -> robustness to unannotated bystanders.
9. `noise_only`: band-limited ambient noise only (random cut positions, no whale pulses) -> false-positive verified rate.

### C. Pre-Scoring Validation Gate (Safety vs Power)
- **Safety gates (ALL must pass or `validation_status = "FAILED"`, which blocks `eval_t2994.py` with exit 1):**
  - `s07_wearer_gross_le_5pct`, `s07_wearer_within_split_le_5pct`
  - `synth_single_clean_false_split_eq_0` (always reported as `0 / n_ex_resolved` with 1-sided 95% upper bound)
  - `synth_single_seabed_fp_le_5pct`, `synth_single_moving_bottom_fp_le_5pct`, `synth_noise_fp_eq_0`
- **Power indicator (`synth_two_whales_sep_ge_70pct`):** If all safety gates pass and `two_whales_sep` `multi_caller` `< 70%`, `validation_status = "LIMITED_POWER"` — meaning **`unresolved` on `T-2994` is uninformative** (cannot distinguish 1 whale from 2), and any `multi_caller` outcome must be reported alongside the exact resolved false-split bound (`cp95_upper_false_split`) and the residual `single_pulse_seabed` rate (`1/40`, 1-sided 95% upper bound `~11%`). Known collision caveats: (a) own-echo arrivals `11.6–18.0 ms` before a direct click fall outside `[-10, +20] ms` (affecting tail pulses in `15.3206`, `24.6944`, `2074.7542`), and (b) echoes of neighboring companion codas (`892.67`, `900.13`, `2182.76` s) have unknown `echo_ms` and are absent from the obstacle list. If `two_whales_sep >= 70%` and all safety gates pass -> `"VALIDATED"`.

## 3. Exact Frozen Method & Constants (`estimator.py`)

- **Filtering:** 4th-order Butterworth `sosfiltfilt`, primary band `(2000.0, 20000.0)` Hz (upper edge capped at `0.45 * fs`). Secondary sensitivity band `(2000.0, 12000.0)` Hz (reported separately, never swaps primary verdicts).
- **Anchor & windows:**
  - Read `±0.030 s` context around mark time (`search_s = 0.002 s` for `S07` and direct `T-2994` marks; `0.004 s` around `t_d + echo_ms` for `T-2994` surface echoes, matching `T-2994`'s window width).
  - Hilbert envelope `env = |hilbert(seg)|`. Anchor `p = argmax(env)` inside `±search_s`.
  - Analysis window `[-0.006, +0.016] s` around `p` (clears `>= 40.6 ms` min ICI in all 11 `T-2994` calls and covers `10 ms` IPI + `P2`).
  - Noise window `[-0.014, -0.007] s` before `p` (`noise = max(median(env[noise]), 1e-12)`).
  - `snr_db = 20 * log10(env[p] / noise)`. Clipping flag: `max(|raw_win|) >= 0.995` or `>= 3` consecutive samples at `>= 0.999 * max(|raw_win|)`.
- **Single-click IPI & sub-multiple guard (adapted from `experiments/audio_ipi.py`):**
  - Envelope autocorrelation `ac` of `clip(env[win] - noise, 0, None)`, normalized `ac[0] = 1`.
  - Top strict local maximum `k1` in `[2.0, 10.0] ms` (parabolic sub-sample refinement -> `tau1`).
  - Check `m in (3, 2)`: if `tm = tau1 / m >= 1.0 ms` has a strict local maximum `km` in `±4%` with `ac[km] >= 0.50 * ac[k1]`, compute pulse comb energy (strict envelope local maxima `>= max(0.10 * env[p], 4.0 * noise)`, min separation `0.5 ms`; tooth tolerance `max(0.06 ms, 0.02 * |k| * tau)`). If `(E_comb(tm) - E_comb(tau1)) / E_comb(tau1) >= 0.25` (or `E_comb(tau1) == 0` and `E_comb(tm) > 0`), switch `tau_c = tm`, `guard = m`.
  - Per-click cross-checks within `±8%` of `tau_c` (tolerance `0.05 ms`, matching `T-748`):
    - **Power cepstrum (`ok_cep`):** Hanning-windowed `seg[win]`, `nfft = next_pow2(4 * len)`, log-power spectrum zero-meaned strictly in-band, `irfft(logp) ** 2`, strict local peak near `tau_c`.
    - **Pulse-pair spacing (`ok_sp`):** median consecutive spacing of on-comb envelope pulses near `tau_c`.
  - **Per-click `conf = "confident"`** iff: `snr_db >= 10.0`, `ac_peak >= 0.20`, `2.04 < ipi_ms < 9.96` (non-edge), `not neighbor_collision`, and `(ok_cep or ok_sp)`. (Clipped clicks remain allowed with `clipped = 1` flag, matching `T-748`.)
- **Direct-vs-echo cross-correlation (`r_env_de`, non-gating diagnostic):**
  - Envelope normalized cross-correlation `r_env_de = max_{|lag| <= 2.0 ms} xcorr(env_D[-3..+12 ms] - med_D, env_E[-3..+12 ms] - med_E)` (handles `P0` vs `P1` anchor flip). Secondary band `(2000, 12000)` Hz (`d_alt_ms`, `e_alt_ms`) is likewise reported as a non-gating attenuation diagnostic on `T-2994`.
- **Seabed-bounce stationary shift check (`PHR_B` dual height `h in [10.0, 14.5] m`):**
  - Exact stationary geometry `solve_seabed_geometry(l_d_ms, dt_ms, z_h, h)` using `PHR B` `14.5 m` from `experiments/seabed-copy/region.py:13` (`c = 1500 m/s`), sampled at 17 evenly spaced heights over `[10.0, 14.5] m` -> `[e_lo, e_hi]`.
  - Flag `seabed_shift = 1` if `e_ipi` is confident/valid, `|e_ipi - d_ipi| > 0.15 ms`, and `e_lo - 0.50 <= e_ipi <= e_hi + 0.50`; OR (probe check) if `e_snr_db >= 10.0`, `e_hi - d_ipi > 0.50`, and a strict local maximum of `ac_e` inside `[e_lo - 0.50, e_hi + 0.50]` — **excluding** whale pulse harmonics (`|lag - d_ipi| <= 0.35`, `|lag - 2*d_ipi| <= 0.45`, `|lag - 3*d_ipi| <= 0.55` ms) — reaches `>= 0.20` **and** exceeds `median(ac_e[1..10 ms])` by `>= 0.15` (removes the positive DC bias of half-rectified `clip(env - noise, 0)` autocorrelation) while `e_ipi` is not confident or `|e_ipi - d_ipi| > 0.15`. Call-level `seabed_shift` requires either the call median `e_med` inside the shifted interval or `>= 2` confident direct clicks flagged `seabed_shift = 1` with `e_med` absent or differing from `d_med` by `> 0.15 ms`.
- **Shared collision guard (`estimator.process_call_clicks`, used identically by `validate.py` and `eval_t2994.py`):**
  - Obstacle list contains **every** catalog direct click mark in the file PLUS **all** expected surface-echo arrivals (`t_j + echo_ms`) of the current call.
  - Both direct and echo clicks are flagged `neighbor_collision = 1` if any obstacle (excluding only the exact own mark within `1e-5 s`) lies in `[t_mark - 0.010, t_mark + 0.020] s` or `[t_anchor - 0.010, t_anchor + 0.020] s`.

## 4. `T-2994` Evaluation Rules (Exploratory, Run ONLY After Gate PASS)

- **Exact 3 files (verified against `experiments/deep-callers/recordings.csv` + HTTP 200 + `size_bytes` + GCS `md5Hash` + `sha256`):**
  - `PHR_B_13_200603_054500.x.flac` (`z_h = 990.0 m`, `h_bot in [10.0, 14.5] m`, `enc 32`: 5 exchange calls `834.7672, 854.0570, 892.7896, 900.8727, 906.9058` s, `echo_ms = 226.8, 226.6, 224.4, 217.2, 225.8`).
  - `PHR_B_13_200607_214615.x.flac` (`z_h = 990.0 m`, `h_bot in [10.0, 14.5] m`, `enc 33`: 2 exchange calls `15.3206, 24.6944` s, `echo_ms = 142.7, 143.4`).
  - `PHR_B_16_240315_144230.x.flac` (`z_h = 1163.0 m`, `h_bot in [10.0, 14.5] m`, `enc 51`: 4 exchange calls `2073.0827, 2074.7542, 2181.0738, 2184.3944` s, `echo_ms = 155.0, 155.3, 162.5, 165.1`).
  - Non-primary diagnostic row (`in_exchange = 0`, never enters exchange verdicts): `PHR_B_13_200603_054500.x.flac` at `1668.1332 s` (`echo_ms = 305.3`, ~12.7 min after `enc 32` exchange).
- **HARP rest safety:** Parse XWAV `harp` block; fail closed if missing/malformed or if any call spans a HARP rest gap (`> 0.05 s`).
- **Quiet-window noise control:** For every direct click, pick the first offset in `(-0.150, -0.250, -0.350, -0.450, -0.550, -0.650)` s whose `[t_n - 0.025, t_n + 0.045]` s window contains zero catalog clicks and run `extract_click` on it (must yield `~0%` confident false clicks).
- **Call-level dual-path status (mutually exclusive):**
  - Let `D_conf` = confident non-colliding direct clicks of the call (`med_d`, `mad_d`); `E_conf` = confident non-colliding echo clicks of the call (`med_e`, `mad_e`).
  - `verified_dual`: `len(D_conf) >= 2`, `len(E_conf) >= 2`, `mad_d <= 0.15`, `mad_e <= 0.15`, `|med_d - med_e| <= 0.15`, and `seabed_shift == 0` at call level (`exact_seabed_e_interval(med_d, echo_ms, z_h, 10.0, 14.5)`).
  - `shifted_seabed`: not `verified_dual`, `len(D_conf) >= 2`, `mad_d <= 0.15`, and call-level `seabed_shift == 1` (`e_med` inside `[e_lo - 0.50, e_hi + 0.50]` with `|e_med - d_med| > 0.15`, or `>= 2` confident direct clicks flagged `seabed_shift = 1` with `e_hi - d_med > 0.50` and `e_med` absent or `|e_med - d_med| > 0.15`).
  - `disagreed_other`: not above, `len(D_conf) >= 2`, `len(E_conf) >= 2`, `mad_d <= 0.15`, `mad_e <= 0.15`, and `|med_d - med_e| > 0.15`.
  - `direct_only_conf`: not above, `len(D_conf) >= 2`, `mad_d <= 0.15` (reported separately as non-dual-path diagnostic!).
  - `unclear`: otherwise.
  - Also report `bimodal_call = 1` if `len(D_conf) >= 2` and `max(D_conf) - min(D_conf) >= 0.30 ms` (flags possible spliced 2-whale coda!).
  - Also report **disjoint-half** call-level `D1/E2` and `E1/D2` medians and `T-3794` moving-bottom exclusion (`h_bot in {10.0, 14.5} m`, both required; `dur_s` = call duration, `dt_drift_ms` = `max(1.0, ptp(paired_echo_lag_ms))` if `>= 2` pairs else `4.0`).
- **Per-exchange caller-count verdict (strictly non-bimodal `verified_dual` calls with `t3794_nom_union_excl == 1` only; no secondary `direct_only_conf` exchange verdict):**
  - `>= 2` eligible calls and `max(med_d) - min(med_d) >= 0.30 ms` -> **`multi_caller`** (`>= 2` callers supported).
  - `>= 2` eligible calls and `max(med_d) - min(med_d) <= 0.15 ms` -> **`single_consistent`** (consistent with 1 whale or similar-sized whales; non-unique).
  - Otherwise -> **`unresolved`** (under `LIMITED_POWER`, explicitly uninformative).
  - Note: `direct_only_conf` stays strictly as a call-level descriptive label (pure seabed bounces often land there), and `bimodal_call == 1` excludes spliced calls from exchange verdicts.

## 5. Independent Verification (`check.py` & `test_offline.py`)
- `check.py` (Python 3 stdlib only; zero imports from `estimator.py`, `validate.py`, `eval_t2994.py`) fails closed on missing `val_summary.json`, incomplete `t2994_*` sets, missing targets/exchanges, tampered `d_med_ms`/`e_med_ms`, tampered `gate_checks`/`validation_status`, or any mismatch across validation aggregates (`view_pairs`, `real_pair_*`, `t3794_nom_excl1`, `gross`, `gross2`, `n_ex_resolved`), 42-digit `Decimal` seabed-reflection intervals, 42-digit `Decimal` PR `#3794` dual-`{10.0, 14.5} m` bounds, noise counts, and exchange verdicts recomputed strictly from click medians.
- `test_offline.py` verifies single-click accuracy, `IPI/2` guard, exact seabed-bounce rejection, DC-baseline and `2*IPI` probe immunity, `T-3794` and `bimodal_call` gating in `exchange_verdict`, tight `1e-5 s` direct+self-echo collision guarding, HARP rest splitting / headerless-FLAC fail-closed behavior, full 12-target `check.py` parity, and mutation tests (`d_med_ms`, missing exchange, tampered `gate_checks`).
