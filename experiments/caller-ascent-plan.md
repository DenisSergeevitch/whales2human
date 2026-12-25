# Frozen Plan · Regular-click deceleration and ascent onset across six non-Dominica populations

Owner: `@meowfield` · Branch: `research/g09-caller-fresh-dates` · Track: `[NEW]` (will update to `T-<PR#>` once draft PR opens) · Related: [W02](dive.md) (caller benchmark, exploratory Dominica, weakened on later dates), [T-1176](../theories/failed/last-buzz.md) (buzz sound -> last buzz of dive, failed), [T-590](../theories/current/tempo-pause.md) & open `#1400` (buzz rate -> post-buzz pause; **disjoint outcome and cue**), open `#1387` (hunt buzz rate -> next hunt depth; **disjoint outcome**), [T-378](../theories/failed/slow-ascent.md) (other male's slow click -> listener depth; **disjoint: listener vs caller**).

**Status: FROZEN BEFORE downloading `S429C/clall.txt` or viewing any outcome in `S429C` or `S744A`.** Only metadata (`ListOfTagsUsed.txt` tag counts/locations/years/sexes, `S429C` header line, `S744A` Zenodo file list and `.m` helper scripts, and `SOURCES.md` checksums) were inspected prior to this commit.

## 1. Scientific question and Stage 3 scope

Does a sperm whale's **own** regular-click deceleration or interval variability during deep foraging predict its **own** upcoming **ascent onset** (leaving the foraging layer by at least 100 m within 240 s) **better than** its own prior kinematics (depth, depth relative to dive max, multi-window vertical velocity, vertical acceleration proxy, depth variability, and time-in-dive)?

- **Acoustic distinction:** Regular search-click inter-click intervals (`ICI` in `[0.20, 2.50] s`), strictly excluding fast buzz clicks (`< 0.20 s`) and long gaps (`> 2.50 s`) so tags that omit buzz clicks cannot turn omitted buzzes into fake pauses.
- **Secondary communicative-call check (`S_slow`):** On male tags (`Norway`, `Kaikoura`, `Delaware`, `sex in {'M', 'PM'}`), separately test whether `>= 2` intervals in `[3.0, 10.0] s` during the preceding 60 s (candidate slow clicks per Oliveira et al. 2013, [S378O](../SOURCES.md#s378o-male-slow-clicks)) predict ascent onset beyond kinematics, explicitly flagging potential omitted-buzz confounding.
- **Stage 3 progress-bar scope:** Regular echolocation clicks are biosonar vocalizations, not social codas. We state this distinction upfront: if the test fails or is inconclusive, `assets/progress.json` stays unchanged at Stage 3 = `1/4`. Even if regular-click deceleration passes `HELD` and `TRANSFERRED`, any Stage 3 bar claim rests on maintainer review of whether biosonar counts toward Stage 3 ("Tie a call to what the caller itself does next"); the male slow-click secondary test addresses a communicative call directly if sufficiently supported.
- **Prediction time `t0`:** Emission time of the caller's latest regular click within `[t_grid - 5.0, t_grid]` on a non-overlapping 240 s grid inside each deep dive (`z >= 250 m`). Zero information strictly after `t0` enters any feature or standardization.
- **Caller and recipient:** Same tagged whale (no listener claim, no communication-between-whales claim).
- **Behavior and horizon:** `y_ascent = 1` iff the caller leaves its current layer by at least 100 m (`z_end <= z0 - 100.0 m`) over `(t0, t0 + 240 s]`.
- **Unit of comparison:** Disjoint 240 s decision windows inside dives, clustered and equally weighted by **recording date (`tag[:8]`)** so concurrent tags deployed on the same date (`sw02_254a/b/c`, etc.) never split across train/test or count as independent dates.
- **Expected direction:** Positive slope on `log_ici_shift` and `ici_slope_60` (decelerating / lengthening regular click intervals precede ascent onset); positive equal-date log-loss gain `Delta_LL = LL(K) - LL(K+V) > 0`.

## 2. Competing explanations

| Explanation | Prediction | How this design tests it |
| --- | --- | --- |
| **`H_voc` (caller vocal cue precedes ascent)** | Regular-click deceleration / shift in `[t0-180, t0]` improves out-of-sample `y_ascent` log loss over kinematics, holds on held-out GoM dates, transfers zero-shot to independent populations, beats `K_quad`, beats cyclic shift and stale `V(w-1)`, and persists on `S_level`. | Primary & secondary gates below. |
| **`H_kin` (already turning / oxygen budget / nonlinear kinematics)** | Any raw vocal correlation disappears once `K` or nonlinear `K_quad` enters, or vanishes under `S_level` (`vz_30 >= -0.10` and `vz_15 >= -0.10 m/s`), or fails on `S744A` continuous pressure. | `K`, `K_quad`, `S_level`, and `S744A` 25 Hz check. |
| **`H_auto` (slow dive-cycle autocorrelation)** | Vocal shift carries no timing specificity relative to within-dive cyclic rotation or stale `V(w-1)` from 4 min earlier. | `1,999`-draw within-dive cyclic rotation null + fresh `V(w)` vs stale `V(w-1)` contrast. |
| **`H_censor` (click-stream cessation artifact)** | Silent ascents bias `S429C` outcomes because `z` is only sampled at clicks. | Confirmed ascent-into-silence rule + worst-case censoring bounds (all censored = 0 vs all = 1) + `S744A` continuous 25 Hz pressure check. |
| **`H_posture` (pitch/roll/prey-echo confounding)** | `S429C` lacks pitch, roll, heading, and prey echoes; whale may already be pitching upward before ICI slows. | Explicitly disclosed as limitation of `S429C`; checked where continuous depth and prey-echo tracks exist on `S744A` (`sw17_196a`, CC0). |

## 3. Sources, overlap audit, and exact splits

Pinned SHA-256 hashes are recorded in `experiments/caller-ascent-archives.sha256` (zero raw data, click times, or depths redistributed; `S429C` has no stated license and is analyzed locally only).

### Source 1: `S429C` (Marques et al., 2024 supplement; 118 clean tags in `ListOfTagsUsed.txt`)
- Exclude all 32 tags not listed in `ListOfTagsUsed.txt` (removes exposed Norway tags, `sw19_241a/b`, and double-tagged `sw19_248a/b`).
- Use `sw16_134ad` (Dominica) and `sw16_134a` (Norway) per `SOURCES.md`.
- Known clock-skip exclusions (`SOURCES.md`): drop any window whose `[t0 - 200, t0 + 270]` intersects `t >= 6420 s` on `sw15_091a` or `[16100, 16600] s` on `sw15_078c`.
- **Splits (zero shared tags or dates):**
  - **`GoM_train` (fit ONCE, never refit):** Gulf of Mexico 2001-2002 (`13` dates, `18` tags, `88` reported dives: `sw01_200` to `sw02_254`).
  - **`GoM_held` (`HELD` test, 1-year gap):** Gulf of Mexico 2003 (`7` dates, `8` tags, `55` reported dives: `sw03_156` to `sw03_173`).
  - **Primary non-Dominica `TRANSFERRED` panels (zero-shot, frozen `GoM_train` model):**
    1. `Azores` (`27` dates, `30` tags, `335` reported dives)
    2. `Norway` (`9` dates, `9` tags, `166` reported dives)
    3. `Mediterranean` (`4` dates, `8` tags, `50` reported dives)
    4. `Kaikoura` (`5` dates, `6` tags, `25` reported dives)
    5. `Delaware` (`5` dates, `7` tags, `20` reported dives)
  - **Separate comparison panel (excluded from non-Dominica transfer headline):**
    6. `Dominica` (`19` dates, `32` tags, `229` reported dives; dates previously spent on coda studies, fresh only for this ascent-onset rule).

### Source 2: `S744A` (Tønnesen et al. 2020, Dryad `tqjq2bvwg` / Zenodo `3981161`, CC0; `sw17_196a`, Azores 2017)
- Disjoint in year/deployment from all `S429C` Azores tags (`pm10_*`, `sw18-21_*`).
- Evaluates the exact same frozen `GoM_train` model using **continuous 25 Hz pressure** (eliminating click-sampling censoring) and performs a leave-one-dive-out nested check adding `prey_echo_present_60s` from `sw17_196a_echo.mat` (and pitch/roll only if verified present in `sw17_196a_dive.mat` / `sw17_196a_data.mat`; never assumed).

## 4. Exact event construction

1. **Deduplicate and sort:** Within each tag, drop non-finite `(sss, z)` rows, sort ascending by `sss`, deduplicate exact equal `sss` keeping first (counts logged).
2. **Dive segmentation:** Start a new dive whenever consecutive clicks are separated by `> 120.0 s`. Drop the first segment of a tag if `sss[0] < 120.0` AND `z[0] > 100.0` (possible mid-dive tag-on). `t_dive_start` = first click of the segment; `t_deep_start` = first click with `z >= 250.0 m`.
3. **Non-overlapping decision grid:** Candidate `t_grid = t_deep_start + 180.0 + 240.0 * k` (`k = 0, 1, 2, ...`). Snap `t0` to latest click `<= t_grid`; require `t_grid - t0 <= 5.0 s`.
4. **Past-only eligibility (`t <= t0`):**
   - `z0 >= 250.0 m` and `t0 - t_dive_start >= 180.0 s`.
   - Reference click coverage for `vz_W` (`W in {15, 30, 60, 180}`): at least 1 click in `[t0 - W - 10, t0 - W + 10]` (pick click closest to `t0 - W`, tie-break earlier). Define `vz_W = (z0 - z(t_ref)) / (t0 - t_ref)` (m/s, positive = descending).
   - Regular-click ICI band `[0.20, 2.50] s` (from consecutive clicks `(t[i-1], t[i])` attributed to interval end `t[i]`): require `>= 5` in `[t0 - 20, t0]`, `>= 15` in `[t0 - 60, t0]`, and `>= 20` in `[t0 - 180, t0 - 20]`.
   - **Primary not-already-ascending guard:** `vz_30 >= -0.35 m/s`.
   - **Strict level sensitivity (`S_level`):** `vz_30 >= -0.10 m/s` AND `vz_15 >= -0.10 m/s`.
   - Known `S429C` skip exclusion as specified in Section 3.
5. **Outcome `y_ascent` in `(t0, t0 + 240 s]`:**
   - If `>= 1` click exists in `[t0 + 240, t0 + 270]`: let `z_end` be the depth of the earliest click in that bracket. `y_ascent = 1` iff `z_end <= z0 - 100.0`.
   - Else (no click in `[t0 + 240, t0 + 270]`): find the last click before the next `> 120 s` gap (or end of tag) inside `(t0, t0 + 240]`. If it exists and `z_last <= z0 - 100.0`, score `y_ascent = 1` (**confirmed ascent-into-silence**). Otherwise **censored** (excluded from primary, logged explicitly, bounded via all-0 and all-1 sensitivity).
   - On `S744A` (continuous 25 Hz pressure), read `z_end` directly at `t0 + 240.0 s` (zero click censoring; exclude only if dive record ends before `t0 + 240.0 s`).

## 5. Models and estimation (frozen)

All models are L2-regularized binary logistic regression (`lambda = 1.0`, unpenalized intercept, exact Newton-Raphson until `max|grad| < 1e-10`), standardized using **`GoM_train` means and population SDs** (zero-variance columns dropped). Probabilities are clipped to `[1e-6, 1 - 1e-6]` before computing log loss.

- **`K` (10 kinematic features):** `z0`, `z0_rel_max` (`z0 - max(z in dive up to t0)`), `vz_15`, `vz_30`, `vz_60`, `vz_180`, `dvz_15_60` (`vz_15 - vz_60`), `z_sd_60` (SD of click depths in `[t0 - 60, t0]`), `dive_elapsed_s` (`t0 - t_dive_start`), `log_deep_elapsed` (`ln(1 + t0 - t_deep_start)`).
- **`K_quad` (22 nonlinear kinematic features):** `K` + squares of all 10 features + `z0 * dive_elapsed_s` + `vz_60 * dive_elapsed_s`.
- **`K+V` (14 features):** `K` + 4 regular-click vocal features:
  1. `log_ici_med_20`: `ln(median(regular ICI in [t0 - 20, t0]))`
  2. `log_ici_shift`: `log_ici_med_20 - ln(median(regular ICI in [t0 - 180, t0 - 20]))`
  3. `ici_slope_60`: OLS slope of `ln(regular ICI)` vs `(t_i - t0) / 60.0` (per minute) in `[t0 - 60, t0]`
  4. `ici_iqr_60`: `Q75 - Q25` of `ln(regular ICI)` in `[t0 - 60, t0]`
- **`K_quad+V` (26 features):** `K_quad` + the same 4 vocal features.
- **`V_only` (4 features)** and **training constant `p_bar`** reported for context only.

## 6. Metrics, controls, and frozen verdict thresholds

- **Primary metric:** Equal-date mean binary log-loss improvement `Delta_LL = LL(K) - LL(K+V)` (positive = vocal cues beat kinematics).
- **Secondary diagnostics:** Event-pooled `Delta_LL`, equal-date Brier gain, AUROC, single-feature ablations (`K + f_j`), descriptive correlation `r(log_ici_shift, -vz_30)`, censoring bounds (all-0 / all-1), and `S_slow` male slow-click test.
- **Uncertainty:** Paired date-level cluster bootstrap (`2,000` draws, seed `20261222`) + leave-one-date-out min/max `Delta_LL`.
- **Within-dive cyclic rotation null (`1,999` draws, seed `20261222`):** Hold fitted `K+V` model and kinematics fixed; cyclically shift the 4-tuple `V` across eligible windows within each dive (dives with `>= 2` eligible windows). One-sided `p_rot = (1 + #{Delta_LL_rot >= Delta_LL_obs - 1e-12}) / 2000`.
- **Fresh vs stale placebo:** On consecutive eligible windows `(w-1, w)` in the same dive (`t_w - t_{w-1}` in `[220, 260] s`), compare `Delta_LL` using fresh `V(w)` vs stale `V(w-1)` (model fixed); require `Delta_fresh_minus_stale > 0`.

### Decision rules
1. **`HELD` (`GoM_held`):**
   - Support: `>= 100` eligible windows, `>= 20` positives, `>= 5` dates with both classes.
   - Pass ALL of: equal-date `Delta_LL >= +0.005` nats AND `>= 1.0%` of `LL(K)`; bootstrap 95% CI lower bound `> 0`; min leave-one-date-out `Delta_LL > 0`; `p_rot <= 0.05`; `Delta_LL(K_quad -> K_quad+V) > 0`; `S_level` `Delta_LL > 0`; `Delta_fresh_minus_stale > 0`.
2. **`TRANSFERRED` (5 non-Dominica transfer regions pooled, equal weight per date):**
   - Support: `>= 300` eligible windows, `>= 60` positives, `>= 3` regions with `>= 5` positives.
   - Pass ALL of: pooled equal-date `Delta_LL >= +0.005` nats AND `>= 1.0%` of `LL(K)`; bootstrap 95% CI lower bound `> 0`; `p_rot <= 0.05`; positive `Delta_LL` in `>= 3/5` regions including **both `Azores` AND `Norway`**; `Delta_LL(K_quad -> K_quad+V) > 0`; `S_level` `Delta_LL > 0`; `Delta_fresh_minus_stale > 0`.
3. **`FAILED`:** Support met and either `Delta_LL <= 0`, OR bootstrap 95% CI upper bound `< +0.005`, OR `K_quad` / `S_level` / `p_rot` / stale control contradicts `H_voc` (with `Delta_LL_quad <= 0` or `S_level <= 0` or `p_rot > 0.05` or `Delta_fresh_minus_stale <= 0`).
4. **`INCONCLUSIVE`:** Support below minimum, or positive `Delta_LL` passing `K_quad`/`S_level`/`p_rot`/`stale` but with CI straddling 0 and upper bound `>= +0.005` (or failing only the 1% / +0.005 effect-size floor while CI > 0).
5. **No tuning or threshold changes after scoring.** Any follow-up check after seeing results must be clearly labeled post hoc.
