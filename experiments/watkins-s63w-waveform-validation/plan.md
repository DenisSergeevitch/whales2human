# Plan: Physical 4-Channel Waveform Validation of Cross-Pulse Ghosts (T-2952) and Controlled Separator-Fix Benchmark on Watkins S63W

## 1. Scope and Hypothesis

In `T-2952` (`PR #2952`), an audit of the click tables produced by `experiments/watkins-masters/separate.py` (`#2762`) found that 448 of 1,551 tracked sources (`28.9%`) on the 32 trusted 60.6 kHz museum master tapes shared non-reference-channel arrival times `u = t_r + d_r` with earlier tracks at lags of `2` to `60 ms`, and that 100% of hidden reference-channel flags (`32/32`) could be recovered from the asymmetry of `u`-collisions. Because `#2762` retains only single-pair derived click tables and not the raw 60.6 kHz waveforms, `T-2952` could not directly verify on an independent physical hydrophone pair whether those `ghost_50` tracks correspond to duplicate arrivals of the leader whale rather than coincident distinct whales, nor could it benchmark candidate fixes to `separate.py` against ground-truth waveforms.

This experiment resolves both open questions on the 37 public 4-channel 40 kHz synchronized Dominica recordings in **S63W** (`experiments/w01-watkins-gap/groups.txt`, `#1680`), which have **zero tape overlap** with `#2762`'s 22 museum master tapes:

- **Part 1 (Physical 4-channel validation of `T-2952`):** Run `#2762`'s unchanged `separate.py` on hydrophone pair `(1, 2)` and independently on pair `(3, 4)`, then test every `ghost_50` track on the **unseen orthogonal hydrophone pair** `(C, D)` that `separate.py` never observed, using symmetric 3D `d_CD`-conservation (`D / F / U`), leave-one-out (LOO) leader delay estimation, symmetric `-lag / 0 / +lag` windows, direct `C->D` waveform coherence, a matched real distinct-3D 2-whale control, and a 4-channel adversarial `S2b_u_collide_4ch` control.
- **Part 2 (Non-circular real-audio separator benchmark):** Compare seven separator variants (`V0_base` through `V4_refract12`) on a **fixed, independent cross-pair event catalog** derived strictly from the orthogonal pair `(C, D)` without running any tested variant on the evaluated pair.
- **Part 3 (Controlled 1-to-1 synthetic benchmark):** Inject known multi-pulse clicks, reference echoes, phase-inverted two-channel reflections, and overlapping two-whale trains into real S63W recordings (`S0_bg_only` through `S3_mixed_2w`) and score all seven variants under strict 1-to-1 track-to-whale matching.

**Scope boundary:** Methodological measurement audit and separator benchmark only. No W01 opening-pattern scoring, no listener scoring, no biological claims, and no progress-bar update. Audio files and WHOI catalogue metadata remain strictly outside git under WHOI personal/academic terms.

## 2. Dataset Split, Independence, and Blinding

All 148 pinned 40 kHz FLAC files (37 four-channel groups) are checksummed in `experiments/watkins-s63w-waveform-validation/inputs.sha256` (identical SHA-256 hashes to `#1680`'s `experiments/w01-watkins-gap/inputs.sha256`) and grouped by `experiments/w01-watkins-gap/groups.txt`:

- **Development split (14 groups, 7 tapes, 2 dates, 56 FLACs, 48.54 min):** `d90007a`, `d90007b`, `d90008a`, `d90008b`, `d90008c`, `d90009a`, `d90009b`, `d90010a`, `d90010b`, `d90010c`, `d90011a` (`02-Apr-1990`) and `o90033a`, `o90039a`, `o90039b` (`14-Oct-1990`). Used exclusively to design, calibrate, and verify `audit.py` before freezing.
- **Held-out scoring split (23 groups, 6 tapes, 6 dates, 92 FLACs, ~49.4 min):** `s84016a..b` (`20-Mar-1984`, tape `84016`), `s84018a..b` (`21-Mar-1984`, tape `84018`), `s90043a` (`15-Oct-1990`, tape `90043`), `s90046a..f` (`19-Oct-1990`, tape `90046`), `s90065a..g` (`22-Oct-1990`, tape `90065`), and `s95001a..e` (`27-Apr-1995`, tape `95001`). **Zero scoring files were downloaded, inspected, or scored prior to committing and pushing this frozen plan, `audit.py`, `fetch_s63w.py`, and `inputs.sha256` in a public draft PR.**

**Audio decoding:** Every FLAC is SHA-256 verified before reading, decoded as mono float64 scaled by `32768.0`, trimmed to the shortest channel length in the 4-channel group, and processed at nominal `FS = 40000` Hz (ignoring the erroneous `43900` Hz header on development file `90039002.flac`).

**Trust gate (`#2762` exact rule):** Evaluated once on unchanged `V0_base` before comparing variants, using raw `X_pair[1]` rolled by `shifts = [max(5, round(f * dur_s)) for f in (0.17, 0.37, 0.61)]` seconds and passed through unchanged `separate.separate()`. A pair is `trusted=yes` iff `real >= 0.10` and `real >= 3.0 * chance`, where `real` is tracked clicks divided by total reference detections.

**Stratification and sensitivity reporting (all pre-registered):**
1. **Primary stratum:** `trusted=yes` scoring pairs, aggregated with **date-equal weighting** across dates having non-zero denominators, reported alongside pooled counts and Leave-One-Date-Out (LODO) ranges.
2. **Sensitivity 1:** All scoring pairs (including `trusted=no`).
3. **Sensitivity 2:** The 4 scoring dates completely disjoint from `#2762` (excluding `20-Mar-1984` and `21-Mar-1984`, where `#2762` used different master tapes `84015` and `84017`).
4. **Sensitivity 3:** Excluding `27-Apr-1995` (tape `95001`, documented in `#1680` as having impulsive noise on two channels).

## 3. Exact Methods and Frozen Parameters

All fractional count thresholds use `math.ceil` (integer ceiling). All constants are frozen in `audit.py`:

- `FS = 40000`, `U_TOL_COLL_S = 0.0006`, `U_TOL_GHOST_S = 0.0008`, `LAG_MIN_S = 0.002`, `LAG_MAX_S = 0.060`.
- `MAXLAG_4CH = 0.080`, `SYM_LO_S = 0.00025`, `SYM_HI_S = 0.079`, `COH_MIN = 0.25`.
- `Z_LDR_MIN = 6.0`, `Z_F_MIN = 8.0`, `HC_F_MIN = 0.075`, `DCD_DIFF_S = 0.0015`, `MASK_HW_S = 0.0018`, `HIT_HW_S = 0.0010`, `H_CLICK_MIN = 0.12`.
- `PRE_THR = 0.45`, `PRE_SNR = 4.0`.
- Unchanged `separate.py` constants (`MINTR = 5`, `BAND = (2000, 15000)`, `TPRE = 0.001`, `TPOST = 0.003`, `ZERO = 0.00015`, `ECHO = 0.060`, `SPACE = 0.003`).

### 3.1 Part 1: Physical 4-Channel Witness (`classify_3d_sym`)

For each hydrophone pair `pidx` in `((0, 1), (2, 3))` with unseen orthogonal pair `oidx = (C, D)`, run unchanged `separate.py` on `pidx`, convert tracks with `len >= MINTR` into the canonical `(t, d_signed, sid, lvl_dB)` table (where `d_signed = -d_raw if ref == 1 else d_raw`), and compute exact `T-2952` quantities: `N_plus`, `N_minus`, `dom_sign = +1 if N_plus >= N_minus else -1`, `inferred_ref = 0 if dom_sign == +1 else 1`, `N_dom`, `N_opp`, 3-step delay-rotation control `N_ctrl`, `ghost_50`, opposite-sign `ghost_50`, true time-reversal `ghost_50`, primary leader `p` (modal leader, tie broken by smallest source ID), and louder-trailer count (`median(lvl[g]) > median(lvl[p])`).

For every `ghost_50` track `g` with primary leader `p`:

1. **Non-reference waveform mechanism decomposition:** Compute Teager-Kaiser envelope `env_nr` on the non-reference channel of `pidx`. For each matched click `(ig, ip)` with `lag = t[ig] - t[ip]` in `[2, 60] ms` and `|u[ig] - u[ip]| <= 0.8 ms`, measure peak `env_nr` in `±1.0 ms` windows at `u[ip]` (`e0`), `u[ip] - lag` (`ep`), and `u[ip] + lag` (`eq`). Classify track `g` by median ratios: `pre_pulse` (Scenario II) if `med(ep/e0) >= 0.35` and `med(ep/e0) > med(eq/e0)`; else `post_p1` (internal IPI) if `med(eq/e0) >= 0.35`; else `ref_only_multipath`.
2. **Full GCC-PHAT curves on unseen `(C, D)`:** Compute per-click GCC-PHAT curves `curC` (`r_ch -> C`) and `curD` (`r_ch -> D`) over `[-0.080, +0.080] s` with `[-ZERO, +ZERO]` zeroed out. Direct waveform coherence `pair_coh(C, D, t_C, t_D)` is the maximum normalized cross-correlation magnitude between a `[-1, +3] ms` template on `C` at `t_C` and `D` searched within `±0.5 ms` of `t_D`.
3. **Mutually exclusive `D / F / U` classification (`D + F + U == N`):**
   - Estimate leader `p`'s dominant stacked GCC-PHAT peaks `(mc_p, md_p)` (`d_CD(p) = md_p - mc_p`). If either peak has robust `z < 6.0` (using median + `1.4826 * MAD`) or `< 3` valid clicks, assign **`U`**.
   - **Step 1 (`F` checked first via 3D `d_CD` conservation):** A single physical whale shifted in reference time (`p0 -> p1` or `p0 -> ref_echo`) shifts `m_C` and `m_D` identically, conserving `d_CD = m_D - m_C`. Two distinct whales violate `d_CD` conservation. Classify `g` as **`F` (distinct second 3D whale)** if any of three symmetric checks produces a stacked top-1 peak pair `(mc*, md*)` with `z >= 8.0` and mean GCC height `>= 0.075` on both `C` and `D`, `|(md* - mc*) - d_CD_ref| > 1.5 ms`, and median direct `pair_coh(C, D) >= 0.25` across up to 24 evenly sampled clicks:
     - (1a) Unmasked `g` top-1 vs `d_CD(p)`;
     - (1b) Masked `g` (zeroing `±1.8 ms` around `mc_p - lag`, `mc_p` on `C` and `md_p - lag`, `md_p` on `D`) vs `d_CD(p)`;
     - (1c) Symmetric mirror: if unmasked `g` has `z >= 6.0` on both `C` and `D`, masked `p` (zeroing `±1.8 ms` around `mc_g + lag`, `mc_g` on `C` and `md_g + lag`, `md_g` on `D`) vs `d_CD(g)`.
   - **Step 2 (`D` via LOO symmetric `-lag` lock):** For each matched click `(ig, lag)`, recompute leader `(mc_l, md_l)` using only leader clicks outside `t[ig] ± 60 ms` (strict LOO, requiring `>= 3` clicks). Keep clicks where all six target lags `mc_l + s`, `md_l + s` for `s in {-lag, 0, +lag}` lie strictly inside `[0.25 ms, 79 ms]` (`sym_window_ok`). A click hits target `(tc, td)` iff `curC[ig]` and `curD[ig]` both reach `>= 0.12` within `±1.0 ms` of `(tc, td)` AND `pair_coh(C, D, t[ig] + tc, t[ig] + td) >= 0.25`. Let `m_sym` be the symmetric-eligible click count; if `m_sym >= 3` and `h_lock(-lag) >= ceil(0.50 * m_sym)` while `h_plus(+lag) < ceil(0.50 * m_sym)`, classify as **`D`**; otherwise **`U`**.
   - **Diagnostics recorded alongside `D / F / U`:** Bounded false-discovery range `[F/N, (F+U)/N]`, symmetric placebo rate `placebo(+lag)` (`h_plus >= ceil(0.50 * m_sym)`), zero-shift lock rate (`h_zero >= ceil(0.50 * m_sym)`), and top-1 peak sensitivity (`D_top1` vs `placebo_top1`, additionally requiring `argmax` of `curC[ig]` and `curD[ig]` to lie within `±1.0 ms` of target).
4. **Controls run through the exact same `classify_3d_sym` function:**
   - **Real distinct-3D overlapping non-`g50` 2-whale control:** All pairs `(ldr, trl)` of non-`g50` tracks with `|Delta d_12| >= 2.0 ms`, `>= 3` click pairs at `2 <= lag <= 60 ms` with `|Delta u| > 0.8 ms`, and unmasked `|d_CD(trl) - d_CD(ldr)| > 1.5 ms` (`z >= 6.0` on both `C` and `D`). All overlapping non-`g50` pairs are also printed for transparency.
   - **4-channel adversarial `S2b_u_collide_4ch` control:** On every group where pair `(1, 2)` is trusted and yields `>= 2` clean 2 ms click templates, inject pairs of distinct 12-click whales `(W1, W2)` every `4.5 s` with distinct templates, deliberate `u`-collision (`d12_2 = d12_1 - lag`), `> 3 ms` separation from pre-existing background tracks, distinct 3D `(C, D)` delays (`|Delta d_CD| >= 8 ms`), alternating louder-leader (`W1 = 1.5x`, `W2 = 1.0x`, `±0.65 ms` linear lag drift) and louder-trailer (`W1 = 1.0x`, `W2 = 1.25x`). Score every planted `W2` flagged as `g50` by unchanged `V0_base` through `classify_3d_sym`.

### 3.2 Part 2: Non-Circular Fixed Independent Cross-Pair Catalog

For each evaluated pair `eval_pidx` with reference channel `eval_ref`, build a fixed event catalog strictly from the orthogonal pair `cat_pidx`: run `separate.py`'s front-end on `cat_pidx`, deduplicate `cat_pidx` on its own channels using `dedup_u_earlier` + `drop_echoes_pooled_noamp`, keep tracks with `>= 8` clicks, find their consistent delays `(m0, m1)` to raw channels `(e0, e1)` of `eval_pidx` via `cluster_mode` (`tol = 1.0 ms`, `min_frac = 0.40`), and retain events with median direct `pair_coh(e0, e1) >= 0.25`.

Evaluate all seven separator variants on the **exact same fixed catalog**:
- **1-to-1 Coverage (`matched / n_ev`):** Greedy maximum-hit 1-to-1 matching requiring `|d_track - d_ev| <= 1.2 ms` and `>= max(4, ceil(0.50 * n_ev_clicks))` clicks within `±2.0 ms`.
- **Excess/100 (`100 * excess / n_ev`):** Unmatched `>= MINTR` tracks having `>= 5` clicks inside `[t0 - 0.02, t1 + 0.06] s` of any catalog event.
- **Simultaneous dual-source retention (`dual_both / dual_tot`):** Overlapping catalog event pairs with `|Delta d_signed| >= 2.0 ms` where both events are matched.

### 3.3 Separator Variants (`V0..V4`)

All variants `V0..V3` share the exact same `separate.py` front-end (`detect`, `buzz`, `delays`, `label`, `rescue`, `merge_pulses`) and differ only in post-`merge_pulses` cleanup:

- **`V0_base`:** Unchanged `separate.drop_echoes`.
- **`V1_u_earlier`:** Causal earlier-wins `u`-dedup (`tol_u = 0.8 ms`, `lag in [2, 60] ms`, `>= ceil(50%)` clicks) + `separate.drop_echoes`.
- **`V1_u_louder`:** Louder-wins `u`-dedup (descending median amplitude) + `separate.drop_echoes`.
- **`V1_u_waveform`:** Waveform-aware `u`-dedup (`dedup_u_waveform`, inspecting `env_nr` at `u - lag` vs `u + lag` with `pre_thr = 0.45, pre_snr = 4.0` to identify Scenario II `p1 > p0` pairs and drop the weaker earlier `p0->p1` cross-track, otherwise dropping the trailing ghost, followed by a pooled-leader pass) + `separate.drop_echoes`.
- **`V2_echo_noamp`:** Amplitude-free pooled `drop_echoes_pooled_noamp` (`>= ceil(60%)` clicks trailing any other `>= MINTR` track at fixed lag within `±0.6 ms` up to `60 ms`), without `u`-dedup.
- **`V3_uwave_echo` (SINGLE CONFIRMATORY CANDIDATE):** `dedup_u_waveform` + `drop_echoes_pooled_noamp`.
- **`V4_refract12` (NEGATIVE CONTROL):** Unchanged `separate.py` with detector refractory period widened from `SPACE = 0.003 s` to `0.012 s`.

### 3.4 Part 3: Controlled 1-to-1 Synthetic Benchmark

On every group where pair `(1, 2)` is trusted and yields templates, inject 12-click trains every `4.5 s` using deterministic seeds `gid_seed * 1000 + SCEN_SEEDS[scen]` (`gid_seed = int(sha256(gid)[:8], 16) % 100000`) across 8 scenarios: `S0_bg_only` (zero injection), `S1a_p1_louder` (`p1 = 1.3x p0`), `S1b_p0_louder` (`p0 = 1.3x, p1 = 0.85x`), `S1c_ref_echo` (`0.7..1.3x` ref-channel echo), `S1d_2ch_echo` (phase-inverted `-1` two-channel reflection with `|Delta u| > 0.8 ms`), `S2_close_2w` (two whales `4..10.5 ms` apart), `S2b_u_collide_2w` (two independent-rhythm whales crossing `u_nr`), and `S3_mixed_2w` (two simultaneous multi-pulse whales). Score every variant with strict 1-to-1 matching (`score_planted_1to1`: at most one track matches one planted whale; extra tracks even at `d_true` count as excess).

## 4. Development Split Baseline (14 Groups, 56 Verified FLACs, 18 Trusted Pairs)

Recorded prior to downloading or viewing any scoring audio (`audit.py --role development --workers 4`):

- **Part 1 (18 trusted pairs, 2 dates, 1,000 tracks):** `ref_match = 18/18` (`100.0%`), `N_dom = 6,591` vs `N_opp = 161` (`40.9x`) vs rotation control `862.7` (`7.6x`), `ghost_50 = 266/1,000` (`26.6%`) vs `0` opposite-sign and `0` true time-reversal, louder trailers `32/266` (`12.0%`).
  - Mutually exclusive `D/F/U`: `D = 159/266` (`59.8%` of all `ghost_50`; `74.3%` of `214` symmetric-eligible), `F = 33/266` (`12.4%`), `U = 74/266` (`27.8%`), bounded FDP `12.4% .. 40.2%`, symmetric placebo `+lag = 0/266` (`0.0%`), top-1 `D1 = 66` vs `pl1 = 0`.
  - Date-equal-weighted net `(D - pl+)/N = +53.6 pp` (`02-Apr-1990 = 65.7%`, `14-Oct-1990 = 41.5%`, both `pl+ = 0`).
  - Non-ref mechanism (`n = 266`): `pre_pulse = 7` (`2.6%`), `post_p1 = 132` (`49.6%`), `ref_only_multipath = 127` (`47.7%`).
  - Controls: 4-ch adversarial `S2b_u_collide_4ch` false `D = 4/227` (`1.8%`), true 2nd-whale `F = 223/227` (`98.2%`), `U = 0`; real distinct-3D non-`g50` 2-whale control false `D = 6/97` (`6.2%`), `F = 54/97` (`55.7%`).
- **Part 2 (Fixed catalog, 381 events):** `V0_base` coverage `52.8%` (`deq 56.0%`), excess/100 `157.7` (`deq 147.9`), `g50_resid = 266/1,000`. Confirmatory `V3_uwave_echo` coverage `51.2%` (`deq 54.6%`, drop `1.4 pp` deq / `1.6 pp` pooled), excess/100 `91.3` (`deq 84.2`, `-43.1%` deq / `-42.1%` pooled), `g50_resid = 0/713`.
- **Part 3 (Synthetic suite, 482 to 964 planted whales/scenario):** `S0_bg_only` = `0/5,784` (`0.0%`, `0` excess) for all 7 variants. `V3_uwave_echo` achieves recall drop `<= 2.0 pp` on every scenario while cutting excess by `-84.0%` (`S1a`), `-97.3%` (`S1c`), `-49.2%` (`S1d`), and `-74.6%` (`S3`). By contrast, `V1_u_earlier` collapses `-36.3 pp` on `S1a`, `V1_u_louder` collapses `-42.0 pp` on `S1c`, `V2_echo_noamp` collapses `-28.1 pp` on `S1a`, and negative control `V4_refract12` collapses `-45.2 pp` on `S2_close_2w`.

## 5. Pre-Registered Pass / Fail / Inconclusive Criteria (Held-Out Scoring Split)

Evaluated once on the **primary scoring stratum** (`role=scoring`, `trusted=yes` pairs):

### Claim 1: Physical 4-Channel Validation of `T-2952`
- **INCONCLUSIVE** if `tot_g50 == 0`, no date has `g50 > 0`, no pair has `N_dom >= 10`, or `S2b_u_collide_4ch` has `0` `W2_flagged_g50` tracks.
- **PASS** iff ALL six conditions hold simultaneously:
  1. `ref_match >= 90.0%` on trusted pairs with `N_dom >= 10`.
  2. Pooled asymmetry `N_dom / max(1, N_opp) >= 5.0` AND `N_dom / max(1.0, N_ctrl) >= 3.0`.
  3. Net duplicate advantage `(D - placebo_plus) / N >= 35.0 pp` on BOTH date-equal-weighted mean AND pooled counts.
  4. Symmetric placebo rate `placebo_plus / N <= 5.0%`.
  5. Adversarial 4-channel control `S2b_u_collide_4ch` false-`D` rate `W2_D / W2_flagged_g50 <= 5.0%`.
  6. Date consistency: `D > placebo_plus` on at least `ceil(0.75 * n_dates_with_g50)` scoring dates.
- **FAIL** otherwise.

### Claim 2: Confirmatory Separator Fix (`V3_uwave_echo` vs `V0_base`)
- **INCONCLUSIVE** if the fixed cross-pair catalog has `0` events or the synthetic suite has `0` trusted template groups.
- **PASS** iff ALL conditions hold simultaneously for `V3_uwave_echo` (with all other variants reported for diagnostic comparison only):
  1. **Part 2 real-audio catalog:** Coverage drop `<= 3.0 pp` vs `V0_base` AND Excess/100 reduction `>= 35.0%` vs `V0_base`, on BOTH date-equal-weighted and pooled metrics.
  2. **Part 3 `S0_bg_only`:** Recall `<= 0.5%` and excess `<= 2` tracks.
  3. **Part 3 ghost-rejection scenarios:**
     - `S1a_p1_louder`: recall drop `<= 3.0 pp` AND excess reduction `>= 60.0%`.
     - `S1c_ref_echo`: recall drop `<= 3.0 pp` AND excess reduction `>= 75.0%`.
     - `S1d_2ch_echo`: recall drop `<= 3.0 pp` AND excess reduction `>= 35.0%`.
     - `S3_mixed_2w`: recall drop `<= 4.0 pp` AND excess reduction `>= 50.0%`.
  4. **Part 3 two-whale preservation scenarios:**
     - `S2_close_2w`: recall drop `<= 4.0 pp`.
     - `S2b_u_collide_2w`: recall drop `<= 3.0 pp`.
- **FAIL** otherwise. Negative control `V4_refract12` is expected to fail `S2_close_2w` by `>= 15 pp` recall loss, confirming that the benchmark catches destructive over-filtering.

## 6. Execution and Verification Plan

1. Commit and push only `plan.md`, `audit.py`, `fetch_s63w.py`, and `inputs.sha256` on branch `watkins-s63w-waveform-validation` into a public draft PR (`[NEW]`) before touching any scoring audio.
2. Fetch the 92 scoring FLACs outside the repository with `fetch_s63w.py --role scoring`, verifying all 92 SHA-256 digests.
3. Run frozen `audit.py --role scoring --workers 4` once unchanged, saving the full stdout ledger to `result.txt` (with no local paths).
4. Commission an independent blind recount (`recount.py` -> `recount.txt`) written strictly from `plan.md`, `inputs.sha256`, and the scoring FLACs without inspecting `audit.py` or `result.txt`.
5. Record the final outcome honestly (promoting to `theories/current/` if confirmatory criteria pass, or `theories/failed/` if they fail), update project ledgers, run `tools/check_pr_hygiene.py` and `tools/check_replays.py`, and complete an independent adversarial review before marking the PR ready.
