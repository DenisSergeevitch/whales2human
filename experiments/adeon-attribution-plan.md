# Loudness-free 3D-DOA ground-truth benchmark of single-hydrophone click attribution on ADEON bottom landers

Stage 1 (`HEAR`) · pre-registered frozen plan · 2026-12-22

## Question and motivation

Single-hydrophone passive acoustic recordings remain the primary source of sperm whale (*Physeter macrocephalus*) click and coda datasets, yet attributing overlapping clicks to individual whales from one channel alone is notoriously error-prone (reaching ~26% error on overlapping trains even with multi-sensor aids; Berkenbaum et al. 2026 in [LITERATURE.md](../LITERATURE.md), and prior loudness/identity failures in [#182](https://github.com/DenisSergeevitch/whales2human/pull/182)/[#1167](https://github.com/DenisSergeevitch/whales2human/pull/1167) and [#751](https://github.com/DenisSergeevitch/whales2human/pull/751)). Evaluating single-hydrophone attribution against human-annotated or amplitude-assisted labels is circular whenever loudness or rhythm helped construct the reference labels.

In merged [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060) ([adeon-3d-listener.md](../theories/failed/adeon-3d-listener.md)), we calibrated four operational 4-channel bottom-lander deployments (`ADEON3` and `ADEON4` at Blake Escarpment `BLE` and Savannah Deep `SAV`; sources [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [SADEONP](../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata)) and extracted confirmed direct-path sperm whale (`SW`) 3D direction-of-arrival (DOA) tracks using **purely 4-channel sub-sample TDOA geometry** — completely free of click amplitude/loudness, inter-click-interval (ICI) rhythm, click-level spectral matching, or inter-pulse interval (IPI).

This Stage 1 `HEAR` study repurposes those already-downloaded, already-pinned ADEON recordings (`0` new audio bytes downloaded, `0` untouched ADEON dates opened) to test two concrete empirical questions using mono top-mast channel `Ch1` (`index 0`) evaluated against orthogonal 3D-DOA spatial ground truth:

1. **Primary pre-registered hypothesis (`M_ICI_AMP` vs `M_ICI`):** Within simultaneous multi-whale foraging overlaps (`>= 2` confirmed `SW` direct-path tracks separated by `>= 15°` in 3D DOA within `±10 s`), does adding single-hydrophone `Ch1` click amplitude difference (`M_ICI_AMP`) reliably reduce out-of-sample leave-one-date-out (LODO) click-pair attribution balanced error rate (`BER`) compared with causal mono-`Ch1` click-train rhythm continuity alone (`M_ICI`), i.e., `ΔBER_AMP = mean_d[BER(M_ICI, d) − BER(M_ICI_AMP, d)] >= +0.050`?
2. **Secondary pre-registered readouts (error floor, spectral shape, `16 kHz` IPI limit, and causal streaming):**
   - Does adding strictly gain-invariant `Ch1` spectral-shape similarity (`0.5–7.8 kHz` and `2.0–7.5 kHz`) plus `16 kHz` IPI (`M_ALL`) reduce `BER` further beyond `M_ICI_AMP` (`ΔBER_SPEC = BER(M_ICI_AMP) − BER(M_ALL)`)?
   - What is the irreducible single-hydrophone balanced error floor `BER(M_ALL)` across independent dates (and does `M_IPI_16K` remain near chance / high error due to `62.5 µs` sampling)?
   - In a causal streaming single-hydrophone click-train tracker (`ICI`, `AMP`, `ICI_AMP`, `ICI_AMP_SPEC`), what click-level purity, completeness, F1, 1-to-1 Hungarian accuracy, Adjusted Rand Index (`ARI`), switch rate, and false-split rate are achieved against 3D-DOA ground truth?

## Prior inspection, data reuse disclosure, and split discipline

- **Zero new downloads and zero untouched dates opened:** Every FLAC evaluated here is pinned in [experiments/adeon-listener.sha256](adeon-listener.sha256) from merged [#1060](https://github.com/DenisSergeevitch/whales2human/pull/1060):
  - **Development split (`3` UTC dates, `7` nine-minute FLACs, spent in `#1060` and used here for feature/model/tracker design and variance calibration):** `2019-04-16` (`BLE`, `amar384`, 3 FLACs), `2019-11-02` (`BLE`, `amar384`, 2 FLACs), and `2019-07-31` (`SAV`, `amar509`, 2 FLACs).
  - **Frozen evaluation split (`26` independent UTC dates, `26` nine-minute FLACs: `13 BLE + 13 SAV` across `ADEON3` `amar384`/`amar509` and `ADEON4` `amar705`/`amar679`):** identical to `HOLDOUT_MANIFEST` in [experiments/adeon_listener.py](adeon_listener.py) (`dbfd89e8`, unmodified).
- **Transparent reuse disclosure (`AGENTS.md` compliance):** The `26` evaluation FLACs are **reused** from `#1060` (not newly opened dates): `#1060` previously ran 4-channel 3D-DOA calibration, tracking, and species filtering on them for a separate Stage 4 behavioral-bend question (so the approximate multi-whale date count `~16` is already on record in [adeon-3d-listener.md](../theories/failed/adeon-3d-listener.md)). **Zero single-hydrophone attribution features, pair classifiers, streaming trackers, or attribution error rates were computed or inspected on ANY of the `26` evaluation FLACs prior to freezing this plan (Commit #1) and the scorer script (Commit #2).** All feature definitions, model hyperparameters, streaming weights, eligibility floors, and verdict gates below were frozen exclusively from the `3` development dates (`7` FLACs).
- **Inherited `#1060` screening caveats (disclosed upfront with mandatory sensitivities):**
  1. `2019-04-30` and `2019-05-01` (`ADEON3 SAV`) are `14` hours apart (`< 24 h`); a mandatory sensitivity check drops `2019-05-01`.
  2. As disclosed in `#1060`, `ADEON4_2019-10_SAV.csv` lacks a `ValidatedSeismic` column (`8` evaluation dates: `2020-01-12`, `2020-04-02`, `2020-04-12`, `2020-05-03`, `2020-05-16`, `2020-06-22`, `2020-09-28`, `2020-11-02`), so those `8` dates were never screened for seismic noise; a mandatory sensitivity check excludes all `ADEON4 SAV` dates.

## Ground-truth 3D-DOA extraction and orthogonal invariance (`#1127`)

Ground-truth direct-path `SW` tracks are extracted by importing and invoking the exact, unmodified post-review `#1060` pipeline ([experiments/adeon_listener.py](adeon_listener.py), commit `dbfd89e8`):
1. Verify every FLAC against [experiments/adeon-listener.sha256](adeon-listener.sha256) (`--sha256` required for `--eval`).
2. `preprocess_bandpass_env` (4th-order zero-phase Butterworth `2.0–7.5 kHz` + Hilbert envelope), `detect_coherent_clicks` (`Ch1` trigger `>= 8 dB`, 4-ch coherence `min_SNR >= 6 dB`, `EnvR >= 0.70`, `WavR >= 0.45`, 4-triangle `clos <= 30 µs`, `|tau_phat − tau_wav| <= 80 µs`, `max |tau_phat| <= 0.55 ms`).
3. Per-deployment 6-DOF orthogonal-triad calibration (`calibrate_deployment_geometry`, `strict=True`: unique `Ch3` corner `CV < 6%`, 3-arm leg `CV < 6%`, `L_eff ∈ [0.44, 0.56] m`, inter-arm angles `∈ [80°, 100°]`, `tau_13` upper-hemisphere lock `p95 >= +0.10 ms` and `p95 + p05 >= +0.05 ms`).
4. `invert_3d_phys_clicks` (`||u|| ∈ [0.88, 1.12]`, 6-pair fit `RMS <= 25 µs`), causal 3D tracking `track_whales_3d` (`max_dt = 10.0 s`, `max_ang = 6.5°`, `>= 20` clicks, no 30-s stitcher), non-chaining multipath collapse with post-clustering multipath guard `cluster_whales_no_chaining`, and uniform-track full-band species filter `classify_track_species == "SW"`.

**Exact mathematical response to merged [#1127](https://github.com/DenisSergeevitch/whales2human/pull/1127) (`theories/failed/coda-1127.md`):**
- `#1127` showed that on a symmetric regular tetrahedron with unknown directions, all `6` pairwise channel swaps leave centered TDOA norms tied. Operational `ADEON3`/`ADEON4` bottom landers carry a **right-angle orthogonal triad** (`Ch3` corner `(0,0,0)`, `Ch1` `+Z` top mast, `Ch2`/`Ch4` orthogonal horizontal arms `+X/+Y`), which breaks tetrahedral vertex symmetry: only the true corner (`Ch3`) has three equal orthogonal legs (`L, L, L`; arm-tip corners have legs `L, √2 L, √2 L`, giving elevated dispersion), and `tau_13` upper-hemisphere asymmetry uniquely identifies `Ch1` as the upward water-column mast.
- **Full $O(3)$ invariance:** Any orthogonal transformation $Q \in O(3)$ (arbitrary 3D rotation, reflection, unknown lander tilt, or signed coordinate-axis permutation) is an isometry of $\mathbb{S}^2$: $(Q u_i) \cdot (Q u_j) = u_i \cdot u_j$, so every pairwise 3D angular separation $\arccos(u_i \cdot u_j)$ and the entire causal 3D tracker `track_whales_3d` (which depends only on `ang_dist_deg(u, u_ema)` and `t_s`) are strictly invariant (`0.0` change in exact arithmetic).
- **Horizontal $O(2)$ invariance of full ground truth:** Once `Ch3` (corner) and `Ch1` (`+Z` mast) are locked, the remaining physical symmetry is the horizontal orthogonal group $O(2)$ (unknown lander compass heading rotation around `+Z` composed with horizontal-arm swap `Ch2 <-> Ch4`, i.e., reflection `(u_x, u_y, u_z) -> (u_y, u_x, u_z)`). Every element of $O(2)$ preserves `u_z` (hence `el_deg`), preserves `az_diff_deg`, preserves `ang_dist_deg`, and therefore leaves `cluster_whales_no_chaining` and **100% of ground-truth click-pair labels identically invariant** (`0` changed pairs; verified end-to-end from raw 4-channel waveforms in `--selftest`). Note that unknown lander tilt (rotating `+Z` itself) is unmeasured on ADEON landers and can shift `el_deg`/`az_diff_deg` inside `cluster_whales_no_chaining`, while leaving pairwise 3D angles and `track_whales_3d` strictly $O(3)$-invariant.

## Unit, overlap definition, and click-pair eligibility

- **Independent statistical unit:** One UTC calendar date `d`. All primary and secondary hypothesis tests, `95%` Student-t confidence intervals, LODO cross-validation folds, and single-date leverage checks operate at the whole-date level (never treating correlated clicks or click pairs as independent trials).
- **Simultaneous multi-whale overlap window:** Within a file, collect all clicks belonging to confirmed `SW` direct-path tracks (`all_sw`, sorted by `t_s`). Precompute all track-level multipath links `mp_pairs = {(a, b): check_multipath_link(phys, tr_a, tr_b) == True}`. A click `c` in `all_sw` lies inside an active multi-whale overlap window iff there exists at least one click `c'` in `all_sw` with `|t(c') − t(c)| <= 10.0 s`, `whale(c') != whale(c)`, `(whale(c), whale(c')) ∉ mp_pairs`, and instantaneous 3D separation `ang_dist_deg(u(c), u(c')) >= 15.0°`.
- **Eligible ordered click pairs `(i, j)` (`t_i < t_j`):** Take all ordered pairs of overlap clicks `(i, j)` within the same file satisfying `dt = t_j − t_i ∈ [0.05 s, 2.50 s]`.
  - Label `y = 1` (`same-whale`) if `whale(i) == whale(j)`.
  - Label `y = 0` (`different-whale`) if `whale(i) != whale(j)`, `(whale(i), whale(j)) ∉ mp_pairs`, AND `ang_dist_deg(u_i, u_j) >= 15.0°`. Exclude any different-track pair with `ang_dist_deg(u_i, u_j) < 15.0°` or `check_multipath_link == True` (logged explicitly under exclusions).
- **Minimum pairs per scored date (guard against sparse-date leverage, Lesson #1 of `#1060`):** A UTC date `d` is eligible for primary/LODO scoring iff it contributes **`>= 50` same-whale pairs AND `>= 50` different-whale pairs** (`>= 100` total eligible pairs). Every excluded date and its exact click/pair counts are logged transparently without replacement.

## Mono `Ch1` feature sets (strictly label-free, zero 4-ch info)

All single-hydrophone features are extracted purely from mono `Ch1` (`x_raw[:, 0]`, `x_bp[:, 0]`, `env[:, 0]`) and mono click timestamps — **zero ground-truth track labels, zero 4-channel TDOAs, and zero overlap-boundary flags** enter any feature.

1. **`M_ICI` (`13` strictly causal timestamp-only features, using ONLY timestamps `<= t_j`):**
   - Primary click stream `stream_ts`: all confirmed direct-path `SW` click times in the file (`all_sw`, sorted from `t = 0`), giving `M_ICI` an optimistic echo-free click stream (conservative anti-strawman primary comparison; realistic uncleaned raw mono-`Ch1` triggers `>= 8 dB` are tested in a mandatory sensitivity check).
   - Run the deterministic causal `ICI`-only streaming tracker (defined below) sequentially across the full file `stream_ts` from `t = 0` to obtain each click's causal track ID `ici_tr[k]` and normalized ICI prediction residual `ici_err[k] ∈ [0, 0.5]`.
   - For ordered pair `(i, j)` with `dt = t_j − t_i`:
     1. `dt`, `log(dt)`, `|log(dt) − log(0.55)|`, `1[0.30 <= dt <= 1.30]`.
     2. `n_between = #{k: t_i < stream_ts[k] < t_j}`, `log1p(n_between)`.
     3. `exp_between = dt × local_rate`, where `local_rate = max(#{k: t_i − 5.0 <= stream_ts[k] <= t_i}, 1) / 5.0`.
     4. Backward fundamental phase errors `e1, e2`: `e_m = min(min_{t < t_i − 0.01} |t − (t_i − m·dt)| / dt, 0.5)` for `m = 1, 2`.
     5. Poisson-adjusted causal comb-filter support (`best_comb_err`, `best_comb_excess`): across candidate periods `P = dt / k` for `k ∈ {1, 2, 3}` with `P ∈ [0.15, 1.80] s`, evaluate `4` strictly backward taps `t_i − m·P` (`m = 1..4`) plus `k − 1` strictly causal interior taps `t_i + m·P` (`m = 1..k−1`, `< t_j`). With relative tolerance `tol = 0.12`, compute hit fraction minus exact local Poisson random-hit expectation `1 − exp(−2 · tol · P · local_rate)` (`best_comb_excess` = max over valid `k`, default `-1.0`) and minimum mean phase error (`best_comb_err`, default `0.5`).
     6. `same_ici_tr = 1[ici_tr[i] == ici_tr[j]]` and `ici_err[j]`.
2. **`M_AMP` (`2` pure pairwise loudness-difference features, invariant to constant gain offset):**
   - On `Ch1` `2.0–7.5 kHz` bandpass window `±4.0 ms` (`±64` samples around click `c`): `amp_pk_db = 20 log10(max(env0[c−64:c+64]) + 1e−12)` and `amp_rms_db = 10 log10(mean(x_bp0[c−64:c+64]^2) + 1e−24)`.
   - Pair features: `|amp_pk_db[j] − amp_pk_db[i]|` and `|amp_rms_db[j] − amp_rms_db[i]|`.
3. **`M_ICI_AMP` (`15` features — primary focal model vs `M_ICI`):** concatenation `[M_ICI, M_AMP]`.
4. **`M_SPEC` (`5` strictly gain-invariant pairwise spectral-shape features, `0.0` change under scalar waveform scaling `x -> αx`):**
   - Extract `±4.0 ms` (`128`-sample) raw `Ch1` window centered at `c`, subtract its mean, apply a `128`-sample Hanning window, and compute `256`-point `rfft` power `PSD(f)`.
   - Over full band `500–7800 Hz` (`12` equal-width sub-bands) and in-band click band `2000–7500 Hz` (`10` equal-width sub-bands), normalize `PSD` to unit sum within the band, take `10 log10(mean_subband + 1e−12)`, and subtract each click's own mean across sub-bands (`spec_full`, `spec_bp`, strictly zero-mean and gain-invariant). Compute normalized in-band spectral centroid `cent_bp` (kHz).
   - Pair features: `cos_dist(spec_full)`, `L2(spec_full)`, `cos_dist(spec_bp)`, `L2(spec_bp)`, `|cent_bp[j] − cent_bp[i]|`.
5. **`M_IPI_16K` (`2` strictly gain-invariant `16 kHz` pairwise IPI-difference features — zero marginal prominence features):**
   - On `±12.0 ms` (`384`-sample) `Ch1` bandpass window (`x_bp0`, `env0`), normalize to zero-mean unit L2 norm. Compute Hilbert-envelope autocorrelation peak lag in `[1.5 ms, 8.0 ms]` (`ipi_env_ms`) and `1024`-point power-cepstrum peak lag in `[1.5 ms, 8.0 ms]` (`ipi_cep_ms`).
   - Pair features: `|ipi_env_ms[j] − ipi_env_ms[i]|` and `|ipi_cep_ms[j] − ipi_cep_ms[i]|`. Expected weak/high-BER performance at `16 kHz` (`62.5 µs` sample quantization, `8 kHz` Nyquist).
6. **`M_ALL` (`22` features):** concatenation `[M_ICI, M_AMP, M_SPEC, M_IPI_16K]`.

## Out-of-sample LODO classifier, metrics, and inference

- **Strict LODO fitting (zero leakage across dates):** For each eligible held-out date `d_test`, fit an L2-regularized logistic regression (`reg = 1.0`, standardized features with `mu, sd` computed strictly on training dates `d != d_test`, exact Newton-IRLS to `1e−7` max step / max `30` iterations). Training weights give every training date equal total weight and equal class weight (`0.5 / n_same`, `0.5 / n_diff`) within each training date so the fixed decision threshold `p >= 0.5` directly targets balanced error rate (`BER`). No threshold tuning or hyperparameter search is performed on held-out dates.
- **Primary score & focal comparison:**
  - For each model `M` and held-out date `d`: `BER(M, d) = 0.5 · (FPR_d + FNR_d)` at fixed `p >= 0.5`.
  - Primary contrast: `ΔBER_d = BER(M_ICI, d) − BER(M_ICI_AMP, d)` (`> 0` means adding amplitude reduces error).
  - Equal-date summary across `N` eligible dates: `ΔBER_hat = mean_d(ΔBER_d)`, sample `SD`, `SE = SD / sqrt(N)`, exact **`95%` Student-t CI** (`ΔBER_hat ± t_{0.975, N−1} · SE`), two-sided **whole-date sign-flip `p_date`** (exact enumeration over all `2^N` sign vectors for `N <= 18`; deterministic `9,999`-draw Monte Carlo seed `43` for `N > 18`), LODO deletion min/max of `ΔBER_hat`, and max single-date leverage `max_d(ΔBER_d · sign(ΔBER_hat)) / |sum_d ΔBER_d|`.
- **Secondary probabilistic metrics (equal-date mean + `95%` t-CI):** exact ROC-AUC (tie-averaged ranks), balanced Brier score `0.5 · [mean((p−1)^2 | y=1) + mean(p^2 | y=0)]`, and balanced log-loss `0.5 · [mean(−log p | y=1) + mean(−log(1−p) | y=0)]` (`p` clipped to `[1e−6, 1−1e−6]`).
- **Pre-registered precision rule:** Exact `95%` Student-t CIs are reported for `ΔBER_AMP`, `ΔBER_SPEC`, and absolute `BER` floors of every model; we never claim to exclude any effect size lying inside the realized `95%` CI.

## Secondary streaming causal mono click-train tracker benchmark

To test end-to-end single-hydrophone pipeline performance beyond pairwise scoring, run four deterministic causal streaming trackers (`ICI`, `AMP`, `ICI_AMP`, `ICI_AMP_SPEC`) sequentially over each file's full `all_sw` click stream from `t = 0` (zero overlap-boundary leakage, zero ground-truth labels), using `max_gap_s = 10.0 s` (matching `#1060`'s 3D tracking horizon) and identical bounded Huber-style convex cost threshold `max_cost = 1.50`:
- Component costs (each capped at `2.5` to prevent single-click buzz/gap outliers from fragmenting multi-cue tracks):
  - `c_ici`: using track `ici_ema` (initialized on first link `dt ∈ [0.012, 1.80] s`, updated with `0.75/0.25` EMA on regular clicks `dt >= 0.10 s` using nearest integer harmonic `m ∈ {1..6}` or `0.65/0.35` on buzzes `dt < 0.10 s`), `min(rel_err / 0.30 + 0.10 · log1p(m − 1), 2.5)` (or `min(rel_err / 0.45, 2.5)` when `dt < 0.08 s` and `ici_ema < 0.12 s`; initial track link `0.70` for `dt ∈ [0.25, 1.50] s`, `1.05` for `dt ∈ [0.012, 3.00] s`, `1.80` otherwise).
  - `c_amp = min(|amp_pk_db − amp_ema| / 5.0 + 0.05 · log1p(dt), 2.5)` (`0.75/0.25` EMA).
  - `c_spec = min(||spec_bp − spec_ema||_2 / 14.0 + 0.05 · log1p(dt), 2.5)` (`0.75/0.25` EMA).
- Convex combinations (weights sum to `1.0`):
  - `ICI`: `c_ici`
  - `AMP`: `c_amp`
  - `ICI_AMP`: `0.35 · c_ici + 0.65 · c_amp`
  - `ICI_AMP_SPEC`: `0.20 · c_ici + 0.35 · c_amp + 0.45 · c_spec`
- Score predicted tracks strictly on the file's overlap clicks (averaged within each date, then equally across eligible dates): **Purity**, **Completeness**, **F1** (`2·P·C/(P+C)`), **1-to-1 Hungarian accuracy**, **Adjusted Rand Index (`ARI`)**, **within-track Switch rate**, and **False-split rate**.

## Mandatory controls, sensitivities, and power calibration

1. **Control 1 — Synthetic Zero-Circularity Cross-Date Same-Deployment Superposition:** From distinct UTC dates within the **same physical deployment/hydrophone** (`amar384`, `amar705`, `amar509`, `amar679` — eliminating hardware/site confounds), select one donor `SW` track per date (the track with the largest number of isolated high-SNR clicks having `min_snr_db >= 12 dB` and no other coherent 4-ch click within `±20 ms`, requiring `>= 80` such clicks), pair consecutive donor dates deterministically without reuse (`(d0, d1), (d2, d3), ...` within each deployment), align both trains to `t = 2.0 s` over `min(span_A, span_B, 240.0 s)`, extract `±16 ms` (`512`-sample) Tukey-tapered (`α = 0.375`, flat across `±10 ms`) real `Ch1` click snippets preserving exact relative click timestamps, and superpose both real click trains onto a single shared real quiet ambient noise bed (up to `6` quietest `2.0 s` blocks from Donor A's file, `100 ms` linear cross-fade; removing `< 12 ms` collisions). Run in BOTH **`natural_snr`** (true received amplitudes) and **`equalized_snr`** (scaling Donor B so median `Ch1` peak amplitude matches Donor A to `0.0 dB`). Score with strictly out-of-sample LODO weights trained on real dates `∉ {Date A, Date B}` and run all four streaming trackers. This establishes 100% mathematically exact speaker ground truth with zero 3D-tracker circularity.
2. **Control 2 — Strict Angular Separation & Multipath-Free Check:** Compare `sep >= 25.0°` vs primary `sep >= 15.0°` (all pairs require `check_multipath_link == False`).
3. **Control 3 — SNR Stratification & Regular-Click / Acoustic-Mechanism Checks:** Evaluate out-of-sample LODO probabilities on `SNR >= 6 dB` (all), `SNR >= 12 dB`, `SNR >= 18 dB`, **regular foraging clicks only (`no-buzz`, both clicks having local within-whale ICI `>= 0.20 s`)**, **raw mono-`Ch1` stream sensitivity** (computing `M_ICI` on ALL `Ch1` `>= 8 dB` triggers including multipath echoes), **amplitude-matched pairs (`|Δpk_dB| <= 2.0 dB`)**, **same-elevation pairs (`|Δel| < 2.0°`, `|Δaz| >= 20°` for diff pairs — testing flat-seabed elevation comb filtering)**, **in-band `2.0–7.5 kHz` spectral subset**, **drop `2019-05-01`**, **exclude `ADEON4 SAV`**, and **station (`BLE` vs `SAV`) / deployment (`ADEON3` vs `ADEON4`) splits**.
4. **Control 4 — Within-Date Click-Label Permutation Null (`K = 999`, deterministic seed `42`):** Within each file `f` of eligible date `d`, randomly permute whale IDs across the overlap clicks `999` times (recomputing exact pair labels `y_perm(i, j)` on the fixed pair graph while holding fixed out-of-sample predicted probabilities, computing `BER_perm(f)` per file and taking the pair-weighted mean across files on multi-file dev dates — identical to within-date on every 1-file evaluation date — to avoid multi-file Simpson's paradox) to verify that all models collapse to `BER ≈ 0.500` and `ΔBER ≈ 0.000`.
5. **Control 5 — Dev-Calibrated Power & Precision (`--power-check`):** On the `3` dev dates (`7` FLACs), LODO `ΔBER_AMP = BER(M_ICI) − BER(M_ICI_AMP)` was `+0.0967`, `+0.2381`, and `+0.1141` (`mean = +0.1496`, `SD = 0.0771`, `df = 2`). At `N = 16` expected eligible evaluation dates (`df = 15`), a date-level `SD = 0.0771` implies `SE = 0.0193`, expected `95%` Student-t CI half-width `±0.0411`, and **`80%`-power MDE `≈ 0.0573`** (`0.0677` at `N = 12`; `0.0537` at `N = 18`). Effects smaller than `~0.06` cannot be reliably detected or excluded at `N = 16`.

## Unambiguous verdict rules (`PASS` / `FAIL` / `INCONCLUSIVE`)

- **Coverage & null-calibration gate:** `>= 10` eligible evaluation dates (`>= 4` on `BLE` AND `>= 4` on `SAV`), `>= 5,000` total eligible click pairs (`>= 1,000` same AND `>= 1,000` diff), 6-DOF geometry calibration passing on every deployment with eligible dates, AND within-date click-label permutation null (`K = 999`) collapsing both `M_ICI` and `M_ICI_AMP` within `|null_BER − 0.50| <= 0.02`. Otherwise **`INCONCLUSIVE (coverage or null-calibration gap)`**.
- **`PASS` (Primary hypothesis supported: Ch1 amplitude substantially reduces single-hydrophone click-pair attribution error beyond causal ICI rhythm):** Coverage gate passes AND ALL of:
  1. `ΔBER_AMP >= +0.050` (`>= 5.0` percentage points BER reduction),
  2. Two-sided whole-date sign-flip `p_date <= 0.05` AND exact `95%` Student-t CI strictly above `0.0`,
  3. Same positive direction (`> 0`) on BOTH stations (`BLE` and `SAV`) AND BOTH deployments (`ADEON3` and `ADEON4`),
  4. Leave-one-date-out deletion of any single date keeps `ΔBER_AMP > 0`, max single-date leverage `<= 35%`, AND dropping `2019-05-01` keeps `ΔBER_AMP > 0`,
  5. Strict `>= 25°`, `SNR >= 12 dB`, and `no-buzz` (`ICI >= 0.20 s`) sensitivity subsets ALL remain `> 0`,
  6. Synthetic zero-circularity cross-date `natural_snr` control achieves mean `ΔBER_AMP > 0`.
- **`FAIL`:** Coverage gate passes AND (`ΔBER_AMP < +0.050` OR `p_date > 0.05`).
- **`INCONCLUSIVE`:** Coverage gate fails, OR primary effect/p-value pass (`ΔBER_AMP >= +0.050` and `p_date <= 0.05`) while stability (`> 35%` leverage or LODO sign flip), station/deployment consistency, sensitivity subsets, or synthetic zero-circularity control fail.

## Scope and claim limits

- **Foraging clicks at `16 kHz` ≠ social codas:** ADEON deep bottom landers record deep-foraging echolocation clicks (`16 kHz`, `8 kHz` Nyquist) at `1–4 km` range (`790–900 m` depth), not close-range surface social codas recorded at `48–96 kHz`. Results do not directly generalize to high-sample-rate coda IPI attribution (where `>= 96 kHz` resolves sub-pulse structure far more accurately than `16 kHz`) or near-field tag recordings.
- **Selection-floor and offline-filtering caveats:** Ground-truth direct-path clicks inherit `#1060`'s 4-channel `min_SNR >= 6 dB` coherence floor (audited via `>= 12 dB` and `>= 18 dB` stratification) and `#1060`'s zero-phase Butterworth `sosfiltfilt` bandpass preprocessing (making this a conditional retrospective benchmark rather than a sample-by-sample causal online filter).
- **Progress-bar scope:** Evaluating single-hydrophone attribution limits on deep-foraging clicks informs Stage 1 (`HEAR`) methodology and error floors, and does **not** settle Stage 1 `HEAR` (`assets/progress.json` stays unchanged).

## Replay commands

Run from the repository root with Python 3.12, NumPy, SciPy, and SoundFile, with external ADEON FLAC audio kept outside the checkout (`$D` pointing to the directory verified by `experiments/adeon-listener.sha256`):

```sh
python3 -I experiments/adeon_attribution.py --selftest
python3 -I experiments/adeon_attribution.py --power-check
python3 -I experiments/adeon_attribution.py --dev "$D" --sha256 experiments/adeon-listener.sha256 --details
python3 -I experiments/adeon_attribution.py --eval "$D" --sha256 experiments/adeon-listener.sha256 --details
```
