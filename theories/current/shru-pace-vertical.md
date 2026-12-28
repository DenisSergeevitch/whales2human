# T-2634 · Does a foraging sperm whale's click-pace change predict a neighbour's next pace?

**Verdict (corrected after scoring, 2026-12-25):** **Gulf of Mexico SHRU: `INCONCLUSIVE` (underpowered: 1 date ≥ 5 rows, 102 rows; 97/102 from one date — does NOT exclude `+0.10`)** · **Atlantic `ADEON` dense `BLE` cross-ocean check (reused recordings): `FAIL` (`r = −0.00199`, 95% CI `[−0.03900, +0.03056]`, `n = 1,862`)** · Track: `T-2634` · Owner: `@QuiltyVal` · PR: [#2634](https://github.com/DenisSergeevitch/whales2human/pull/2634).

> **Post-scoring correction (2026-12-25, caught in PR `#2634` review by `@DenisSergeevitch`):** The initial scored commit (`876884ddf`) read row `m`'s guarded columns (`g_*`) instead of row `m + 1`'s, so 55/60 s (SHRU) and 27/30 s (ADEON) of the target overlapped the baseline minute. All tables and verdicts below use the **corrected next-window target** (`row m+1`'s `g_*`: `[t0+5, t0+65)` for SHRU, `[t0+3, t0+33)` for ADEON) and corrected anti-causal future `A` (`m+2 − m+1`). Pre-correction figures are preserved in the comparison table for auditability. See [plan.md §8](../../experiments/shru-pace/plan.md#8-post-scoring-correction--rule-alignment-2026-12-25).

![T-2634 corrected next-window results for Gulf of Mexico SHRU and Atlantic ADEON dense BLE](../../experiments/shru-pace/results.png)

## One-sentence takeaway

With the target window corrected to the true next window (`m+1` / `b+1` after the propagation guard), **Atlantic dense `BLE` (`16` reused `AMAR705` dates, `1,862` echo-vetoed pairs) decisively fails** (`r = −0.00199 [−0.03900, +0.03056]`, `LODO ΔMSE = −0.000079`, `p_shift = 0.435`, `fwd = +0.00328` vs `fut = −0.00377`), while **Gulf of Mexico `SHRU` stays formally `INCONCLUSIVE` and severely underpowered** (`Stage 1`: `2` rows / `1` date; `Stage 2`: `102` rows / `3` dates with **`97/102` on `2018-09-17`**, pooled `r = +0.23708` driven by between-date mean shift vs single-date `r = +0.0977` and strict `≥ 15 min` shift `p_shift_strict15 = 1.0`).

## Question & frozen design

Parent tracks: [T01](dive-intention.md), [T-1522](../../discoveries/group-keeps-course.md), [T-1060](../failed/adeon-3d-listener.md), [T-339](../failed/buzz-copy.md).

- **Plan commits (frozen before reading any holdout audio):**
  - Stage 1 plan & 59-file SHRU manifest: `c86b9a017` ([plan.md](../../experiments/shru-pace/plan.md), [files.csv](../../experiments/shru-pace/files.csv), [atlantic_files.csv](../../experiments/shru-pace/atlantic_files.csv)).
  - Stage 1 results + Stage 2 frozen addendum & manifests (pushed before downloading Stage 2 audio): `101e0a298` ([stage2_files.csv](../../experiments/shru-pace/stage2_files.csv), [atlantic_dense_files.csv](../../experiments/shru-pace/atlantic_dense_files.csv)).
  - Post-scoring correction (`m+1` / `b+1` target, rule alignment, single primary statistic **pooled partial `r` with cluster-bootstrap 95% CI**, explicit `+0.10` and `≥ 97%` staggered-placebo thresholds, short-track shift-span disclosure): [plan.md §8](../../experiments/shru-pace/plan.md#8-post-scoring-correction--rule-alignment-2026-12-25).
- **Hypothesis (Stage 4 · `LISTENER`):** When foraging sperm whale `A` changes its clicking pace (`Δ log ICI_A(m−1→m)`), pauses, or accelerates (`≤ −0.15`), does a simultaneously clicking whale `B` at a distinct elevation (`|Δ sin θ| ≥ 0.06`, echo-vetoed) shift its next-window click pace (`Δ log ICI_B(m→m+1+guard)`) or steer vertically toward `A`, beyond `B`'s own prior pace, trend, elevation, vertical velocity, circular shifts, anti-causal controls, and 49-km cross-mooring decoys?
- **Closest prior work:** [T-1254](../../discoveries/shared-course.md), [T-1257](../../discoveries/shared-depth.md), [T-1522](../../discoveries/group-keeps-course.md), [T-1060](../failed/adeon-3d-listener.md), [T-1152](adeon-onsets.md), [T-339](../failed/buzz-copy.md), [T-1812](../failed/gulf-receiver.md), and open `#1978`, `#2022`, `#2061`, `#2388`.
- **No discovery changed:** `README.md` discovery table and `assets/progress.json` are untouched.

## Summary of all panels (corrected next-window `m+1` / `b+1` + pre-correction audit)

| Panel | Role | Files | Corrected `n` (`dates`, `≥5`) | **Corrected `P1` pooled `r` (95% cluster CI)** | `LODO ΔMSE` (`M0−M1`) | `p_shift` | Pre-correction `n`, `r` (`876884ddf`) | Verdict |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Gulf Stage 1** (`P1+P2+P3`) | Unscreened holdout (first file/day) | 52 (+1 dev, +6 cross) | `2` (`1` d, `0 ≥ 5`) | `null` | `null` | `null` | `4`, `null` | **`INCONCLUSIVE`** (underpowered) |
| **Gulf Stage 2** (`stage2_canyon2018`) | Disjoint `SRHGOM`-screened holdout | 16 | `102` (`3` d, `1 ≥ 5`) | **`+0.23708`** *(no valid CI: 97/102 on 1 d; single-date `r = +0.0977`)* | `+0.02071` *(5/102 rows; 2018-09-17 skipped)* | `0.001` *(77/102 `<30 min`; strict `≥15 min` `p=1.0`)* | `134`, `+0.02529` | **`INCONCLUSIVE`** (underpowered; does **not** exclude `+0.10`) |
| **Gulf pooled** (`Stage 2 + P1`) | Post-score sensitivity | 30 | `104` (`4` d) | `+0.21652` | `+0.00676` *(7/104 rows; 2018-09-17 skipped)* | — | `138`, `+0.02387` | Sensitivity only |
| **Atlantic Panel A** (`atlantic_files.csv`) | Reused `T-1152` pilot (no echo veto) | 12 | `346` (`3` d, `3 ≥ 5`) | `+0.05907` `[+0.03300, +0.07922]` | `+0.00063` | `0.055` *(≤8.5 min)* | `447`, `+0.05690` | Underpowered pilot |
| **Atlantic Dense `BLE`** (`atlantic_dense_files.csv`) | Reused `AMAR705` dense check (`36` echo-vetoed pairs) | 16 | **`1,862` (`16` d, `13 ≥ 5`)** | **`−0.00199` `[−0.03900, +0.03056]`** | **`−0.000079`** | **`0.435`** *(≤8.5 min)* | `2,507`, `+0.00962` | **`FAIL`** (excludes `+0.05` & `+0.10`) |

All Atlantic `ADEON` panels reuse calibrated recordings from `T-1152` / `T-1254` for a **new** 30-s `Δ log ICI` endpoint (`+3 s` guard band, `≥ 15°` 3D bearing separation) and are explicitly **not** unseen holdouts.

## Stage 1 Gulf of Mexico `SHRU` QC & outcome

59 continuous FLACs (`225.2 h`, `59/59` GCS MD5 verified, raw audio deleted immediately after extraction; [qc-summary.json](../../experiments/shru-pace/qc-summary.json), [summary.json](../../experiments/shru-pace/summary.json)):

| Panel | Files | Hours | Coherent clicks | Median `rms` (max) | Passing tracks | Echo-vetoed pairs | Minute rows |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `dev` (`2018-07-07`, `#1062`) | 1 | 3.8 | 17,681 | `0.3606` (`0.3606`) ms | 28 | 2 | 173 |
| `panel1_canyon2018` | 14 | 53.4 | 48,656 | `0.3697` (`0.4829`) ms | 15 | 1 | 131 |
| `panel2_canyon2019` | 16 | 61.1 | 17,959 | `0.3313` (`0.6627`) ms | 7 | 0 | 49 |
| `panel3_slope2019` (≥3 d from `panel2`) | 16 | 61.1 | 5,065 | `0.4964` (`0.6262`) ms | 1 | 0 | 3 |
| `cross_slope2019` (49 km simultaneous) | 6 | 22.9 | 4,491 | `0.5698` (`0.6302`) ms | 0 | 0 | 0 |
| `panel4_slope2018` (`Ch3` −20 dB caveat) | 6 | 22.8 | 22,114 | `0.3652` (`0.4164`) ms | 5 | 0 | 68 |

After correcting to row `m+1`, only **`2` eligible `P1` rows on `1` date (`2018-09-19`)** survive across `panel1 + panel2 + panel3` (`cross_mooring` = `0` rows).

## Stage 2 Gulf of Mexico `SHRU` (corrected, `stage2_canyon2018`)

16 disjoint `SHRU_2018_Canyon` files (`61.1 h`, `16/16` MD5 verified, screened independently via `SRHGOM` Rockhopper S6 `train ≥ 3`, `149,188` coherent clicks, `rms_med = 0.3843 ms`, `154` passing tracks, `9` echo-vetoed pairs, `901` minute rows; [stage2-summary.json](../../experiments/shru-pace/stage2-summary.json)):

- **Corrected eligible counts:** `102` rows across `3` dates (`2018-07-03`: `n = 3`; `2018-07-11`: `n = 2`; **`2018-09-17`: `n = 97`** — only **`1` date `≥ 5` rows**, far short of the `≥ 6` dates and `≥ 200` rows required).
- **Verdict:** **`INCONCLUSIVE` (underpowered)**. We do **not** treat the 3-date bootstrap interval (`[+0.09774, +0.34227]`, resampling 1 dominant date + 5 rows from 2 other dates) as valid or as excluding `+0.10`.
- **Why pooled `r = +0.23708` is NOT convincing listening evidence:**
  - Within the single active date (`2018-09-17`, `n = 97`), `r = +0.0977` — less than half the pooled value (the jump to `+0.23708` comes from the 5 rows on `2018-07-03` and `2018-07-11`).
  - **Matched `fwd_vs_fut`** (`n = 67`, all `2018-09-17`): **`r_fwd = −0.06125` vs `r_fut = −0.05347` (`diff = −0.00778`)**.
  - **Circular-shift span caveat:** Plan §5 calls for `≥ 15 min` shifts, but **`77/102` rows** come from `A` tracks spanning `< 30 min`. All-rows `p_shift = 0.001` (`null N(−0.02514, 0.05098)`), whereas restricting to the `25/102` rows that actually support `≥ 15 min` shifts gives **`p_shift_strict15 = 1.0`**.
  - **Other-date decoy:** `n = 35`, `r = +0.13142`.
  - **Time-reversal control:** `r_fwd = +0.23708` (`n = 102`) vs `r_rev = +0.08429` (`n = 103`, `diff = +0.15279`, CI `[−0.01216, +0.23644]` includes `0`).
  - **Separation sensitivity:** `≥ 0.10` (`n = 65`, `r = +0.24664`, single-date `eq_date_r = +0.03657`), `≥ 0.15` (`n = 62`, all `2018-09-17`, `r = +0.03526`).
  - **Secondary checks:** `LODO M1 ΔMSE = +0.02071` (`MSE0 = 0.19525` vs `MSE1 = 0.17453`, **scored over only `5` of `102` rows** — `2018-07-03` and `2018-07-11` — because `score.py` line 216 / `check.py` line 139 skip any fold with `< 8` training rows, so the 97-row date `2018-09-17` was **never scored**); `LODO M2 ΔMSE = +0.05069` (same `5/102` scored rows, `2018-09-17` skipped; `p1_level_a = +0.33509`, same 3-date caveat); `sin_el ≤ 0.0` (`n = 10`, `r = +0.82557`, `eq_date_r = −0.05558`); `low_airgun` (`n = 6`, `null`).
  - **`P2` vertical steering:** `r_speedup_toward_A = +0.05079` (`[−0.00938, +1.00]`), `r_above_B = +0.04657`, `r_below_B = +0.05748`, `r_tilt_d_el_A_vs_B = −0.07709`.
  - **`P3` discrete:** after `A` pauses (`n = 33`), `B` pause rate `18.18%` vs `20.00%` ordinary (`Δ log ICI_B = +0.03134` vs `+0.00012`); after `A` accelerates (`n = 8`), `Δ log ICI_B = −0.03427` vs `+0.00324`.
  - **`P4` baseline:** `ici_r = +0.03675`, `el_r = −0.18203`.

## Atlantic `ADEON` cross-ocean dense `BLE` check (corrected, `FAIL`)

Across 16 distinct reused `BLE` `AMAR705` dates (`2020-01-26` to `2020-07-04`, zero overlap with `atlantic_files.csv`, `36` echo-vetoed pairs removed; [atlantic-dense-summary.json](../../experiments/shru-pace/atlantic-dense-summary.json)):

- **Eligible counts:** **`1,862` rows across `16` dates (`13` dates `≥ 5` rows)**.
- **Primary `P1` (corrected next 30-s window `b+1` + `3 s` guard):** **`pooled_r = −0.00199` (95% cluster-bootstrap CI `[−0.03900, +0.03056]`)**, `eq_date_r = −0.01562`. Strictly excludes both `+0.05` and `+0.10`.
- **LODO `M1` vs `M0`:** `MSE(M0) = 0.0981196`, `MSE(M1) = 0.0981985`, **`ΔMSE = −0.0000789`**.
- **Anti-causal future `A` (matched `n = 1,019`):** `r_fwd = +0.00328` vs `r_fut = −0.00377` (`diff = +0.00705`).
- **Circular shift (999 perms):** `p_shift = 0.435`, null `N(−0.00389, 0.02214)`, `q95 = +0.03422`. **Span note:** 9-min `ADEON` files have `max_track_span_min = 8.5 min` and cannot support plan §5's `15 min` shifts; shifts use `[L//4, L−L//4]` 30-s bins within each track.
- **Drop top-2 dates** (`BLE:2020-06-08`, `BLE:2020-06-09`): `n = 1,254`, **`r = −0.00952` (`[−0.05575, +0.02853]`)**.
- **`P4` contemporaneous pace baseline:** `ici_r = +0.04479`.
- **Atlantic Panel A (`T-1152`, 3 dates, no echo veto, `n = 346`):** `r = +0.05907` (`[+0.03300, +0.07922]`), `p_shift = 0.055`, `fwd = +0.11786` vs `fut = −0.04605` (`n = 215`). Again, the small 3-date pilot vanished across 16 echo-vetoed dates.

## Validation, bugs caught, and independent checks

- **Target-window off-by-one bug caught in review (`2026-12-25`):** Caught by `@DenisSergeevitch` on `#2634`; fixed in `score.py`, `atlantic_check.py`, and `check.py`, with clarifying docstrings in `extract.py` and a permanent click-level `extract.summarize_minutes` test in `score.py --self-test`:
  - Planted next-minute copy: `n = 608`, `dir 0→1 = +0.9053`, `1→0 = +0.0305`.
  - Same-minute jump leak trap: `n = 608`, `partial_r = −0.0071`.
- **`ffmpeg -ac 4` channel-remapping bug caught in Stage 1:** Removing `-ac 4` matches `soundfile` bit-exactly (`max_abs_diff = 0.00e+00`).
- **Staggered vs periodic placebo:** Non-periodic `[0.413, 1.197, 2.731] s` shifts collapsed `97.86–100.00%` of coherent clicks with **`0` passing tracks across all 6 checks** (`dev`, `P1`, `P2`, `P3`, `P4`, `S2`), whereas periodic `Ch3 +1.037 s` (`~2×` ICI) left `1–2` false tracks in dense audio.
- **Independent zero-shared-code verification (`check.py`, QR orthogonalization + augmented SVD ridge):**
  - Stage 1 Gulf `SHRU`: `VERIFY: PASS (max_abs_diff=0.00e+00)`
  - Stage 2 Gulf `SHRU`: `VERIFY: PASS (max_abs_diff=4.61e-06)`
  - Atlantic Panel A (`T-1152`): `ATLANTIC VERIFY: PASS (max_abs_diff=3.63e-06)`
  - Atlantic Dense `BLE`: `ATLANTIC VERIFY: PASS (max_abs_diff=4.18e-06)`

## Limitations & next decisive test

- **Gulf `SHRU` remains severely underpowered** (`1` date `≥ 5` rows in Stage 2; `0` in Stage 1; `0` rows on 49-km `cross_slope2019`), and `77/102` Stage 2 rows come from tracks spanning `< 30 min`.
- **Atlantic `ADEON` 9-min clips** cap tracks at `8.5 min` (cannot apply `15 min` shifts) and lack independent caller range `< 1 km`.
- **Linear window-scale endpoint only:** brief sub-second click-by-click exchanges, codas, and buzz-specific cues remain untested by this design.
- **Next decisive test:** Screen **all** `SRHGOM`-flagged multi-whale `SHRU_2018` hours (targeting `≥ 10` active dates with `≥ 30 min` track spans so strict `≥ 15 min` shifts apply) **or** use synchronized multi-whale tags / 3D arrays with verified range `< 1 km`.
