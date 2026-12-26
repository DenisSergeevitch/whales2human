# T-3021: Physical 4-channel waveform validation of cross-pulse ghosts (T-2952) and controlled separator-fix benchmark on Watkins S63W

**Both pre-registered confirmatory engineering gates fail on the held-out S63W scoring split, and post-review diagnostics confirm two fundamental flaws in the frozen test design identified by `@DenisSergeevitch`.** On 23 held-out 4-channel 40 kHz Dominica groups (92 verified FLACs, 49.39 min, 18 trusted pairs across 4 active dates, zero tape overlap with `#2762`), unchanged `experiments/watkins-masters/separate.py` reproduced `T-2952`'s click-table signatures (100% reference-channel recovery, 14.1x `u`-collision asymmetry vs 7.9x delay-rotation control, 19.4% `ghost_50` vs 2 opposite-sign and 1 time-reversed), **but Claim 1 failed** because 75.5% of held-out `ghost_50` tracks landed in the unverified `U` bucket on dense October 1990 choruses (net `+25.2 pp` date-equal / `+19.6 pp` pooled vs `>= 35.0 pp`, bounded FDP `4.9%..80.4%`) and `S2b_u_collide_4ch` reached `6.6%` false duplicates (`8/121` vs `<= 5.0%`). More fundamentally, post-review diagnostics ([postreview.py](../../experiments/watkins-s63w-waveform-validation/postreview.py)) confirmed `@DenisSergeevitch`'s critique that the frozen `D` witness looks for the leader's own click on C and D and cannot exclude a faint or absent second whale (`29.1%` / `88.1%` false `D` on dev and `47.9%` / `74.4%` on scoring at `0.25x` / `0.00x` C-D amplitude, all with `0` `+lag` placebo hits), so even the observed `40/204` `D` tracks and `0.0%` placebo do not establish physical duplication. **Claim 2 also failed:** `V3_uwave_echo` preserved coverage (`-1.1 pp` deq / `-2.1 pp` pooled on the frozen catalog) yet cut excess/100 by only `29.5%` deq / `26.1%` pooled (below `>= 35.0%`) and missed `S1a_p1_louder` (`-3.9 pp`, `-59.7%`) and `S3_mixed_2w` (`-4.2 pp`). Removing `audit.py:909`'s `V3`-like catalog filters (which dropped `38.8%` of scoring and `60.9%` of dev projected events) weakens held-out `V3` excess/100 reduction further to `25.2%` deq / `25.7%` pooled (unfiltered raw `merge_pulses`) and `27.5%` deq / `25.6%` pooled (`V0`-only `drop_echoes`). Meanwhile, `V4_refract12` proved destructive (`-35.5 pp` on `S2_close_2w`, `-14.4 pp` deq / `-11.4 pp` pooled frozen-catalog coverage, loss of `11/17` initially recovered dual-source pairs).

@antonakulov with Antigravity (and blind plan-only recount + Codex Astra review) - 26 December 2026 - [#3021](https://github.com/DenisSergeevitch/whales2human/pull/3021) - follows [T-2952](https://github.com/DenisSergeevitch/whales2human/pull/2952) and [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762). [Frozen plan](../../experiments/watkins-s63w-waveform-validation/plan.md), [audit.py](../../experiments/watkins-s63w-waveform-validation/audit.py), [fetch_s63w.py](../../experiments/watkins-s63w-waveform-validation/fetch_s63w.py), and [inputs.sha256](../../experiments/watkins-s63w-waveform-validation/inputs.sha256) were publicly committed in draft PR commit [`ab30605b2`](https://github.com/antonakulov/whales2human/commit/ab30605b26073c63ac14e2626aa044a1302b7707) before any of the 92 scoring FLACs were downloaded or inspected, and remained byte-identical through scoring. Scope is strictly methodological measurement audit and separator benchmarking: no W01 opening scoring, no listener scoring, no biological claims, no discovery-table or progress-bar change, and no audio or WHOI metadata bundled.

## Why this matters

In `T-2952` (currently still open in [#2952](https://github.com/DenisSergeevitch/whales2human/pull/2952)), auditing the derived click tables from `#2762` showed that 20.3% (`1,018/5,019`) of tracked sources on the 12 trusted held-out 60.6 kHz museum master scoring tables shared non-reference arrival times `u = t_r + d_r` with earlier tracks at 2 to 60 ms lags; across all 31 distinct published tables plus the corrected `81019` rerun (32 tables on 22 tapes, including untrusted pairs), the inferred sign matched every saved `.npz` reference-channel flag as confirmed by `@ponikarovskii` in [#2952](https://github.com/DenisSergeevitch/whales2human/pull/2952#issuecomment-8067472186) (note: frozen `plan.md` line 5 misquoted `#2952` as `448 of 1,551` / `28.9%` on `32 trusted` tapes and is kept unmodified to preserve the pre-scoring freeze). Because `#2762` does not retain raw 60.6 kHz waveforms, two questions stayed open: (1) do independent, unseen hydrophones physically confirm `ghost_50` tracks as duplicate arrivals of the leader whale rather than coincident distinct whales, and (2) can a two-channel post-`merge_pulses` patch (`V3_uwave_echo`) clean `separate.py` without harming real overlapping whales?

The 37 public 4-channel 40 kHz synchronized Dominica groups in [S63W](../../SOURCES.md#s63w-watkins-database) (`experiments/w01-watkins-gap/groups.txt`, zero tape overlap with `#2762`) let us split 14 development groups (2 dates, 56 FLACs, 48.54 min) from 23 held-out scoring groups (6 dates, 92 FLACs, 49.39 min), run unchanged `separate.py` on one hydrophone pair, and test both questions on the orthogonal unseen pair. Note on prior repository use: group `90043` (`15-Oct-1990`) was previously used for detector/separator tuning in a different study (`#1680`, `experiments/w01-watkins-gap/`); its held-out status here is strictly with respect to `T-3021`'s own development split.

## Result against the frozen plan

Full frozen scoring ledger: [result.txt](../../experiments/watkins-s63w-waveform-validation/result.txt). Of 46 held-out pairs across 6 dates, 18 passed the adapted `#2762` shifted-channel trust gate (`given < 0.15` across three large shifts scaled to shorter S63W durations; independent review verified that `#2762`'s original `20/47/133 s` shifts select the exact same 18 trusted pairs) across 4 active dates (`20-Mar-1984`, `15-Oct-1990`, `19-Oct-1990`, `22-Oct-1990`). Neither `21-Mar-1984` (`s84018a/b`, 0/4 trusted, `given = 0.034..0.076`) nor `27-Apr-1995` (`s95001a..e`, 0/10 trusted, `< 20` clicks on all 10 pairs due to documented impulsive noise in `#1680`) supplied any trusted pairs.

### Part 1: Physical 4-channel validation of `T-2952` (Claim 1: FAIL)

| Stratum | Pairs (dates) | `ref_match` (`N_dom>=10`) | `N_dom` vs `N_opp` (`R_asym`) | `R_ctrl` | `ghost_50` / src (opp, trev, loud) | `D / F / U` (bounded FDP) | `placebo (+lag)` | Net `(D - pl+)/N` deq / pooled | Real distinct-3D 2W `false_D` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **Primary (`trusted=yes`)** | **18 (4)** | **18/18 (17/17)** | **8,752 vs 622 (14.1x)** | **7.9x** | **204 / 1,050 (19.4%; 2, 1, 62)** | **40 / 10 / 154 (4.9%..80.4%)** | **0 (0.0%)** | **+25.2 / +19.6 pp** | **29 / 1,731 (1.7%)** |
| Sensitivity 1 (all pairs) | 46 (5 active) | 32/34 (27/27) | 19,278 vs 1,785 (10.8x) | 7.5x | 465 / 2,163 (21.5%; 3, 3, 141) | 62 / 13 / 390 (2.8%..86.7%) | 0 (0.0%) | +24.7 / +13.3 pp | 69 / 5,104 (1.4%) |
| Sensitivity 2 (4 new dates excl. `1984`) | 14 (3 active) | 14/14 (13/13) | 8,411 vs 620 (13.6x) | 7.8x | 190 / 998 (19.0%; 2, 1, 55) | 33 / 7 / 150 (3.7%..82.6%) | 0 (0.0%) | +17.0 / +17.4 pp | 28 / 1,710 (1.6%) |
| Sensitivity 3 (excl. `27-Apr-1995`) | 18 (4) | 18/18 (17/17) | 8,752 vs 622 (14.1x) | 7.9x | 204 / 1,050 (19.4%; 2, 1, 62) | 40 / 10 / 154 (4.9%..80.4%) | 0 (0.0%) | +25.2 / +19.6 pp | 29 / 1,731 (1.7%) |

Per-date primary breakdown (`trusted=yes`, `pl+ = 0` on every date; LODO date-equal range `+17.0` to `+29.9 pp`):
- `20-Mar-1984` (4 pairs, `s84016`): `52` tracks, `14` `g50` (26.9%), `D/F/U = 7/3/4` (`50.0% D`).
- `15-Oct-1990` (2 pairs, `s90043`): `341` tracks, `75` `g50` (22.0%), `D/F/U = 17/6/52` (`22.7% D`).
- `19-Oct-1990` (5 pairs, `s90046`): `493` tracks, `53` `g50` (10.8%), `D/F/U = 9/0/44` (`17.0% D`).
- `22-Oct-1990` (7 pairs, `s90065`): `164` tracks, `62` `g50` (37.8%), `D/F/U = 7/1/54` (`11.3% D`).

Non-reference waveform mechanism (`n = 204` primary `ghost_50`): `pre_pulse` (Scenario II) = `15` (7.4%), `post_p1` (internal IPI) = `94` (46.1%), `ref_only_multipath` = `95` (46.6%). Top-1 sensitivity: `D1 = 8` vs `pl1 = 0`; `zero_shift = 2` (1.0%).

**Pre-registered Claim 1 gate tally (4 PASS, 2 FAIL -> FAIL):**
1. `ref_match >= 90%` on `N_dom >= 10`: **PASS** (`17/17 = 100.0%`).
2. `R_asym >= 5.0` and `R_ctrl >= 3.0`: **PASS** (`14.1x` and `7.9x`).
3. Net `(D - pl+)/N >= 35.0 pp` (both date-equal and pooled): **FAIL** (`+25.2 pp` deq, `+19.6 pp` pooled; `26.3%` of `152` symmetric-eligible).
4. `placebo_plus / N <= 5.0%`: **PASS** (`0/204 = 0.0%`).
5. Adversarial 4-ch `S2b_u_collide_4ch` `W2_D / W2_flagged_g50 <= 5.0%`: **FAIL** (`8/121 = 6.6%`, `W2_F = 107/121 = 88.4%`, `W2_U = 6`; concentrated in dense `s90043a` `5/47` and `s90046d` `2/20`, plus `s84016a` `1/4`).
6. Date consistency `D > pl+` on `>= ceil(0.75 * 4) = 3` dates: **PASS** (`4/4` dates).

### Part 2: Non-circular fixed independent cross-pair catalog (Primary `trusted=yes`, `237` events, `151` dual-source pairs)

| Variant | Coverage pooled (deq) | Excess/100 pooled (deq) | Dual-source (`dual_2src`) | Residual `g50` / sources |
| --- | --- | --- | --- | --- |
| `V0_base` | 75/237 = 31.6% (37.2%) | 309.3 (303.3) | 17/151 (11.3%) | 204 / 1,050 |
| `V1_u_earlier` | 70/237 = 29.5% (36.1%) | 232.9 (217.7) | 17/151 (11.3%) | 0 / 844 |
| `V1_u_louder` | 72/237 = 30.4% (35.5%) | 249.8 (237.4) | 17/151 (11.3%) | 53 / 888 |
| `V1_u_waveform` | 70/237 = 29.5% (36.1%) | 237.1 (222.1) | 17/151 (11.3%) | 5 / 855 |
| `V2_echo_noamp` | 72/237 = 30.4% (36.6%) | 254.4 (239.6) | 17/151 (11.3%) | 86 / 906 |
| **`V3_uwave_echo` (confirmatory)** | **70/237 = 29.5% (36.1%)** | **228.7 (213.8)** | **17/151 (11.3%)** | **5 / 828** |
| `V4_refract12` (negative control) | 48/237 = 20.3% (22.8%) | 134.6 (127.1) | 6/151 (4.0%) | 13 / 494 |

`V3_uwave_echo` passed the coverage-drop gate (`1.1 pp` deq / `2.1 pp` pooled, LODO max `1.5 pp`, vs `<= 3.0 pp`) and preserved all `17/151` dual-source pairs while achieving the lowest excess/100 among all non-destructive variants. However, it **failed the >= 35.0% excess/100 reduction gate** (`-29.5%` deq / `-26.1%` pooled; LODO min `-21.3%`): while sparser tapes dropped strongly (`20-Mar-1984` `-38.9%`, `22-Oct-1990` `-56.8%`), dense multi-whale choruses (`15-Oct-1990` `-28.3%`, `19-Oct-1990` `-11.9%` with `V0` coverage only `6.3%` and `ex/100 = 520.6`) were dominated by non-`u`-colliding chorus tracks.

### Part 3: Controlled 1-to-1 synthetic benchmark (Claim 2: FAIL)

Across 256 to 512 planted whales per scenario on trusted template groups (`3,072` to `6,144` planted clicks/scenario):

| Scenario | `V0_base` recall (excess) | `V3_uwave_echo` recall (delta) | `V3_uwave_echo` excess (red.) | Key contrast | Frozen gate (`V3`) |
| --- | --- | --- | --- | --- | --- |
| `S0_bg_only` | 0.0% (0) | 0.0% (0.0 pp) | 0 | 0/3,072 across all 7 variants | **PASS** |
| `S1a_p1_louder` | 83.5% (144) | 79.6% (**-3.9 pp**) | 58 (**-59.7%**) | `V1_u_earlier` -27.7 pp; `V2_echo_noamp` -21.4 pp; `V1_u_louder` 0.0 pp | **FAIL** (`<= 3 pp`, `>= 60%`) |
| `S1b_p0_louder` | 83.4% (62) | 81.9% (-1.5 pp) | 29 (-53.2%) | Diagnostic only | n/a |
| `S1c_ref_echo` | 72.4% (122) | 70.8% (-1.6 pp) | 21 (-82.8%) | `V1_u_louder` collapses -29.0 pp (113 excess) | **PASS** |
| `S1d_2ch_echo` | 41.5% (183) | 40.8% (-0.8 pp) | 96 (-47.5%) | Best excess cut of all non-destructive variants | **PASS** |
| `S2_close_2w` | 67.8% (58) | 66.0% (-1.8 pp) | 45 (-22.4%) | **`V4_refract12` collapses -35.5 pp** (32.3% recall) | **PASS** |
| `S2b_u_collide_2w` | 71.9% (8) | 71.1% (-0.8 pp) | 4 (-50.0%) | `V4_refract12` drops -12.2 pp (intact 69.9% -> 45.9%) | **PASS** |
| `S3_mixed_2w` | 76.1% (279) | 71.9% (**-4.2 pp**) | 135 (-51.6%) | `V1_u_earlier` -17.5 pp; `V2_echo_noamp` -10.9 pp | **FAIL** (`<= 4 pp`, `>= 50%`) |

## Independent blind recount and post-hoc diagnosis

A separate blind agent read only `plan.md`, `inputs.sha256`, `groups.txt`, `separate.py`, and the 92 scoring FLACs (never opening `audit.py` or `result.txt`) and wrote an independent script ([recount.py](../../experiments/watkins-s63w-waveform-validation/recount.py), [recount.txt](../../experiments/watkins-s63w-waveform-validation/recount.txt)). **Both implementations reach the same final pre-registered verdicts (`Claim 1: FAIL` and `Claim 2: FAIL`),** while differing in several sub-metric units where `plan.md` left implementation choices open:

- **Direct agreement on the all-46-pair `ghost_50` census:** `g50 = 465` (`audit.py`) vs `465` (`recount.py`), `opp_g50 = 3` vs `3`, `F = 13` vs `13`, `D = 62` vs `60`, `placebo_plus = 0` vs `0` (`0.00%`), date-equal `(D - pl+)/N = +24.7 pp` vs `+24.4 pp`.
- **Unit and implementation differences exposed by the blind recount:**
  1. *Click-collision unit (`N_dom` / `N_opp`):* `recount.py:629` counts click pairs rather than unique clicks (giving `R_asym = 16.99x`, `R_ctrl = 9.85x` vs `audit.py`'s unique-click `14.1x` / `7.9x`).
  2. *Trust-gate denominator:* `audit.py` used `sum(len(q) for q, _ in R["tracks"])` across all tracks (`18` trusted pairs), whereas `recount.py` filtered to `>= MINTR` tracks (`20` trusted pairs, adding `s90046c_12` and `s90046f_34`), giving `D/F/U = 46/10/197`, net `+24.6 pp` deq / `+18.2 pp` pooled, and `pl+ = 0` — still failing Claim 1 Criterion 3.
  3. *Part 2 catalog peak extraction:* `plan.md` omitted the per-click peak count/floor fed to `cluster_mode`. Committed `recount.txt` extracted `155` fixed-catalog events (`62` dual-source pairs) and yielded `V3_uwave_echo` coverage drop `+0.65 pp` pooled / `+0.35 pp` date-equal and excess/100 reduction `29.1%` pooled / `32.8%` date-equal — still below `35.0%`.
  4. *Part 3 synthetic unit and draw details:* `recount.py:1391-1466` scored synthetic recall over recovered whale trains rather than per-click recall and used independent synthetic seeds and template scaling (`S2b_u_collide_4ch` gave `0/67 = 0.00%` false `D`, and all Part 3 scenarios passed in `recount.txt`: `S1a -1.69 pp / -82.0%`, `S3 -3.32 pp / -65.3%`), yet both Claim 1 and Claim 2 still failed on the real audio (Part 1 `U = 77.9%` and Part 2 excess reduction `< 35%`).
- **Post-hoc acoustic diagnoses (exploratory hypotheses only; do not alter frozen verdicts):**
  1. *High `U` (75.5%) on dense October 1990 choruses:* On dense groups (`s90043a`, `s90046*`, `s90065a`, `23..76 clicks/sec`), multiple whales clicking inside the `164 ms` (`±80 ms`) GCC-PHAT window likely dilute individual whitened PHAT peaks near the frozen `H_CLICK_MIN = 0.12` floor (vs sparser `20-Mar-1984`, where `D = 50.0%`). In an exploratory one-parameter check outside committed `recount.txt` (independently reproduced during Codex Astra review), lowering `H_CLICK_MIN` alone to `0.07` on `recount.py`'s `20` trusted pairs raised verified `D` from `46/253` (`18.2%`) to `147/253` (`58.1%`, date-equal `+58.7 pp`) while keeping `placebo_plus` at `0/253` (`0.00%`). This supports PHAT dilution as a plausible contributor, not a proven sole explanation.
  2. *Held-out `V3_uwave_echo` recall dip on `S1a` and `S3`:* Elevated background envelope `med_e` interacting with fixed `PRE_SNR = 4.0` is only a partial post-hoc hypothesis: independent review showed that disabling `PRE_SNR` alone recovers only `71/119` lost clicks in `S1a` and `24/259` in `S3`, indicating that other post-filter rules and overlap masking also contribute.

## Post-review methodological audit (`@DenisSergeevitch` review on `ab30605b2`)

While held-out scoring was underway, `@DenisSergeevitch` reviewed frozen commit `ab30605b2` (`2026-12-25 17:21 UTC`) and flagged three pre-scoring flaws. Because the 92 held-out scoring FLACs had already been downloaded and scored before we saw that review, we preserved the four frozen `ab30605b2` files untouched and ran dedicated post-review diagnostics ([postreview.py](../../experiments/watkins-s63w-waveform-validation/postreview.py), [postreview.txt](../../experiments/watkins-s63w-waveform-validation/postreview.txt)) importing unchanged `audit.py`. Both methodological critiques are fully confirmed and strengthen the `FAIL` conclusion:

1. **Frozen `D` witness does not exclude a faint or absent second whale on C and D (`plan.md:56`, `audit.py:755-768`).** Checking C and D at `d_C(p) - lag` and `d_D(p) - lag` targets `t_p + d_C(p)` and `t_p + d_D(p)` — the arrival times of the leader's own click. Any distinct second whale `W2` that collides on `u` in A-B but is faint or absent on C and D (e.g., beam directionality) inherits the leader's peak and passes `D` with zero `+lag` placebo hits. Scaling `W2` amplitude on C and D inside `audit.run_adversarial_4ch_s2b` reproduces `@DenisSergeevitch`'s finding directly:

| Split (p12-trusted groups, flagged `W2`) | `cd_gain = 1.00x` (frozen baseline) | `cd_gain = 0.25x` (faint on C, D) | `cd_gain = 0.00x` (absent on C, D) | `+lag` placebo hits (all 3 gains) |
| --- | --- | --- | --- | --- |
| Development (`9` groups, `227` `W2`) | `4/227` (`1.8%`) `D`, `223` `F` | **`66/227` (`29.1%`) `D`**, `157` `F` | **`200/227` (`88.1%`) `D`**, `12` `F`, `15` `U` | `0`, `0`, `0` |
| Held-out scoring (`11` groups, `121` `W2`) | `8/121` (`6.6%`) `D`, `107` `F` | **`58/121` (`47.9%`) `D`**, `40` `F` | **`90/121` (`74.4%`) `D`**, `0` `F`, `31` `U` | `0`, `0`, `0` |

Consequently, the frozen `D` rate (`40/204 = 19.6%` pooled / `+25.2 pp` deq) and `0/204` `+lag` placebo **do not establish physical same-whale duplication**, because they cannot rule out an undetected or faint second whale on C and D.

2. **Part 2 catalog was pre-filtered with `V3`-like rules (`audit.py:909`).** Line 909 applied `dedup_u_earlier` and `drop_echoes_pooled_noamp` to the orthogonal catalog pair, removing `680/1,175` candidate `>=8`-click tracks (`593/974` projected 4-ch events, `60.9%`) on development and `317/1,163` tracks (`150/387` projected events, `38.8%`) on held-out scoring. Re-scoring all 7 variants on unfiltered cross-pair catalogs confirms Claim 2 still fails — with even weaker excess reduction for `V3_uwave_echo` on held-out scoring:

| Held-out scoring catalog (`18` trusted pairs) | `n_ev` (`dual`) | `V0_base` cov pool (deq) | `V3_uwave_echo` cov drop deq / pool | `V3_uwave_echo` ex/100 red deq / pool | `V4_refract12` cov drop deq / pool (`dual`) |
| --- | --- | --- | --- | --- | --- |
| **Unfiltered raw `merge_pulses`** (no echo/u filter) | `387` (`340`) | `84/387` (`21.7%`, `21.8%`) | `+0.8` / `+1.3 pp` | **`25.2%` / `25.7%`** | `-6.2` / `-5.7 pp` (`19 -> 11`) |
| **`V0`-only standard `S.drop_echoes`** (no `V3` filters) | `332` (`294`) | `81/332` (`24.4%`, `25.9%`) | `+0.9` / `+1.5 pp` | **`27.5%` / `25.6%`** | `-9.3` / `-7.8 pp` (`17 -> 6`) |
| Frozen `audit.py:909` (`dedup_u_earlier` + `noamp`) | `237` (`151`) | `75/237` (`31.6%`, `37.2%`) | `+1.1` / `+2.1 pp` | `29.5%` / `26.1%` | `-14.4` / `-11.4 pp` (`17 -> 6`) |

On development (`18` trusted pairs), removing line 909 also reveals `5` simultaneous dual-source pairs lost by `V3` (`16 -> 11` raw, `11 -> 6` `V0`-only vs `8 -> 6` frozen).

3. **`#2952` citation correction (`plan.md:5`).** Disclosed above: `#2952` is still open and reports `1,018/5,019` (`20.3%`) on `12` held-out trusted tables, not `448/1,551` (`28.9%`) on `32` trusted tapes.

## What survives and what to do next

- **Surviving click-table evidence for `T-2952` (physical 4-channel proof remains open):** Reference-channel recovery from `u`-collision asymmetry held at 100% on every dataset with `N_dom >= 10` — reported separately without pooling heterogeneous strata: open `#2952` (`31/31` distinct published tables plus the corrected `81019` rerun, `32/32` total across `22` tapes including untrusted pairs, verified against saved `.npz` flags by `@ponikarovskii`), S63W development (`18/18` trusted pairs), and S63W held-out scoring (`17/17` trusted pairs, `27/27` across all 46 scoring pairs). On held-out S63W, `ghost_50` remained `19.4%` vs `2` opposite-sign and `1` time-reversed. However, **physical 4-channel verification of `ghost_50` as same-whale duplicates is NOT established here**: not only did frozen Claim 1 fail (`U = 75.5%`, `S2b = 6.6%`), `@DenisSergeevitch`'s faint/absent-whale control shows the frozen `D` rule (`40/204`, `0/204` `+lag` placebo) cannot exclude an undetected second whale on C and D (`47.9%` / `74.4%` false `D` on scoring at `0.25x` / `0.00x`).
- **Definitively ruled out:** Widening `separate.py`'s detector refractory period (`V4_refract12`, `SPACE = 12 ms`) is destructive across every benchmark (`-35.5 pp` on close two-whale synthetic trains; `-6.2` to `-14.4 pp` date-equal / `-5.7` to `-11.4 pp` pooled coverage loss across unfiltered, `V0`-only, and frozen real catalogs; `42%` to `65%` loss of recovered dual-source pairs) and should not be deployed.
- **Next engineering step:** None of the tested two-channel post-`merge_pulses` variants cleaned dense multi-whale choruses (`19-Oct-1990` `V0` coverage `6.3%`, excess/100 `520.6`). Any future 4-channel validation of `T-2952` must use a witness that actively excludes a faint or absent second whale on C and D (gated on `0.25x` and `0.00x` C-D adversarial controls) and an unfiltered cross-pair catalog; for multi-whale separation itself, replace pairwise separation with a joint 4-channel 3D TDOA tracker validated against independent ground-truth labels before any listener or W01 test.

Source: [S63W](../../SOURCES.md#s63w-watkins-database), recordings by William A. Watkins and colleagues; Woods Hole Oceanographic Institution and New Bedford Whaling Museum; Sayigh et al. (2016). Personal and academic use only; no audio or catalogue metadata redistributed.
