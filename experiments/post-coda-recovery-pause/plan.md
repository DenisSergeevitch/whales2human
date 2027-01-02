# Pre-Registered Plan: Post-Coda Recovery Pause vs. Preceding Coda Duration and Click Count (`S19A` & `S01`)

**Track:** W7-6 (`research/post-coda-recovery-pause`)  
**Owner:** `@lebedevilya`  
**Date:** 2027-01-02  
**Status:** Frozen pre-registration (committed alone before writing or running `score.py`)

---

## 1. Scientific Question, Scope, and Framing

### Research Question
Within same-caller / same-annotation-role coda bouts (`0 < gap_after <= 20 s`), does a longer preceding coda (`ln(Duration_t)`) or a higher click count (`nClicks_t`) predict a **longer subsequent silence** (`ln(gap_after_t)`) before the same annotation role's next coda (`t + 1`), AFTER controlling for:
1. `(Date, Tag)` (in `S19A`) or `(Date, Tag)` / `(REC, Whale)` (in `S01`) fixed effects,
2. local bout tempo (`ln(gap_before_t)`), and
3. coda type (`CodaType_t` = `guy_coda_type` in `S19A`)?

### Scope & Explicit Limitations (Stage 2 Within-Voice Timing)
1. **Table-level annotation roles, not verified biological identities:** `Focal == 1` in `S19A` and `Whale` in `S01` are treated strictly as table-level annotation role labels, not independently verified biological caller identities (`coda-loudness-label`, `coda-two-wearers`, `coda-numbers-restart`).
2. **Stage 2 within-voice timing only:** This study examines within-role inter-coda timing only and makes **zero** listener-response, acoustic-arrival, or semantic claims.
3. **Reused Dominica archive:** `S19A` and `S01` share ~96% of Dominica 2014–2016 codas. `S01` serves strictly as a cross-catalogue consistency check (covering both `Whale == 1` and all `Whale` annotation roles), not an independent biological replication. Neither `README.md` nor `assets/progress.json` is modified by this study.
4. **Strongest competing explanations:**
   - **Local bout tempo autocorrelation:** Slow vs. fast bouts within a session induce correlation between `gap_before_t` and `gap_after_t`; controlling for `ln(gap_before_t)` isolates the incremental predictive power of `Duration_t` and `nClicks_t`.
   - **Coda-type mixture:** Different coda types (e.g., short `5R1` vs. long `10i`) occur at characteristic paces; within-`(Date, Tag, CodaType_t)` fixed effects separate between-type mixture from within-type recovery scaling.
   - **Turn-taking / partner interleaving:** When another whale (`Focal == 0`) calls between `t` and `t + 1`, `gap_after_t` includes partner-turn time rather than pure self-recovery. We explicitly test a `NO_INTERVENING_PARTNER` sensitivity excluding pairs where a `Focal == 0` coda overlaps `(offset_t, onset_{t+1})`.
   - **Cross-tag duplicate credit & row faults:** Simultaneous tag pairs (`tools/coda-pairs.csv`, including 51 dual-focal pairs), `sw106a` post-tag-off rows (`TsTo >= 30,625 s`), and joined/doubled-click rows (`experiments/s19a-rows/rows.csv`) can distort durations, counts, and sample weights.

---

## 2. Pinned Inputs and Known-Faults Audit

All external CSVs reside outside Git (`--data-dir`) and are SHA-256 verified before any calculation.

| Source | File | Expected SHA-256 | Role |
| --- | --- | --- | --- |
| `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Primary (`3,933` rows, `23` tags, `14` canonical dates) |
| `S01` | `S01/sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Cross-catalogue consistency (`3,840` rows, `219` `REC`s) |
| Repo tool | `tools/coda-pairs.csv` | Repo-pinned | Cross-tag duplicate registry (`#3074`) |
| Repo list | `experiments/s19a-rows/rows.csv` | Repo-pinned | `S19A` click-twice & joined-coda row inventory (`#4592`) |

### Known Faults Checked (`tools/known-faults.csv`)
- `coda-two-dates`: Hebrew month names in `S19A` `Date` normalized to ISO `YYYY-MM-DD`; hard `1-tag-to-1-day` assertion (`23` tags -> `14` dates).
- `coda-after-tag-off` (`tools/s06.py:31`): `sw106a` tag off at `30,625 s` -> exclude all `sw106a` rows with `TsTo >= 30625.0` in both `S19A` and `S01`.
- `s19a-133b-focal`: `sw133b` has empty `Focal` in all `157` rows -> naturally excluded by `Focal == 1.0`.
- `coda-second-tag` & `coda-two-wearers` (`tools/coda-pairs.csv`): `454` second-tag lines in `S19A` (`457` in `S01` dialogues), including `51` dual-focal pairs (`Focal == 1` on both tags). Handled via pre-registered `keep_one_dual_focal` primary + `drop_both` + `drop_all_second_tag` sensitivities.
- `coda-borders-inside-recording` & `coda-numbers-restart`: In `S19A`, sequences are formed strictly within `(Date, Tag, Bout)` so gaps never bridge across `Bout` conversation borders. In `S01`, sequences are formed strictly within `(REC, Whale)` (never following `Whale` across `REC`), with a sensitivity excluding the `4` multi-conversation recordings (`sw061b002`, `sw061b003`, `sw061b004`, `sw100b003`).
- `s06-skipped-seconds`: `sw091a` (`11.23 s` jump at `6,432 s`) and `sw078c` (`9-17 s` jump at `16,346 s`) -> tested in `S19A_NO_SKIP_TAGS` sensitivity.
- `s19a-click-twice` & `s19a-joined-codas`: `76` rows listed in `experiments/s19a-rows/rows.csv` -> tested in `S19A_CLEAN_ROWS` sensitivity.
- `dialogue-133a-clock`: Subtract `7446.3355 s` from `TsTo` for `REC.startswith("sw133a")` in `S01`.
- `dialogue-extra-gap`, `dialogue-lost-clicks`, `s01-click-twice`: `S01` line `3514` (`ICI5 = 6.95`), lines `52, 129`, and `11` doubled-click lines (`110, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219`) -> tested in `S01_CLEAN_FAULTS` sensitivity.
- `coda-surface-gap`, `coda-loudness-label`, `coda-shared-click`: Acknowledged as structural annotation caveats (`Focal` behaves like loudness on audio-checked tags; surface periods < 2 m miss calls).

---

## 3. Exact Eligibility, Sequencing, and Deduplication Rules

### 3.1 `S19A` Parsing and Normalization
1. Normalize `Date` by stripping whitespace, replacing Hebrew month strings (`ינואר`->`01`, `פברואר`->`02`, `מרץ`->`03`, `אפריל`->`04`, `אפר`->`04`, `מאי`->`05`, `יוני`->`06`, `יולי`->`07`, `אוגוסט`->`08`, `ספטמבר`->`09`, `אוקטובר`->`10`, `נובמבר`->`11`, `דצמבר`->`12`) and `/`->`-`, parsing `DD-MM-YYYY` or `YYYY-MM-DD`, and validating via `datetime.date.fromisoformat`.
2. **Hard `1-tag-to-1-day` assertion:** Verify across all `3,933` rows that each distinct `Tag` maps to exactly `1` canonical ISO `Date`, and there are exactly `14` canonical ISO dates across `23` tags.
3. **Tag-off screen:** Drop any row with `Tag == "sw106a"` and `TsTo >= 30625.0`.
4. **Row validity:** Require finite `TsTo >= 0`, finite `Duration > 0.0`, integer-valued `nClicks >= 2`, non-empty `Bout`, and `Focal` in `{"1.0", "0.0"}`.
5. **Classified coda type (`CodaType_t`):** `ctype = (guy_coda_type or "").strip()`. Classified iff `ctype.lower()` is not in `{"", "noise", "-noise", "i", "na", "#n/a"}` and does not end with `"-noise"`.

### 3.2 `S19A` Sequence Construction and Deduplication
1. Group surviving `Focal == 1.0` rows by `(Date, Tag, Bout)` and sort ascending by `(TsTo, csv_line)`.
2. For each interior coda `t` (`1 <= idx <= len(bout) - 2`) with predecessor `t - 1` and successor `t + 1`:
   - `gap_before_t = TsTo_t - (TsTo_{t-1} + Duration_{t-1})`
   - `gap_after_t = TsTo_{t+1} - (TsTo_t + Duration_t)`
   - Require `0.0 < gap_before_t <= 20.0` AND `0.0 < gap_after_t <= 20.0`.
3. **Cross-tag deduplication masks (applied AFTER adjacency computation so we never bridge across removed codas):**
   Let `pairs_s19a` be the rows of `tools/coda-pairs.csv` with `table == "S19A"`. For each pair `(line, other_line)`, `behind = int(click_twice)` if non-empty else `max(line, other_line)`.
   - `dual_focal_pairs`: pairs in `pairs_s19a` where BOTH `line` and `other_line` have `Focal == "1.0"` (`51` pairs).
   - `dual_behind_lines`: `{behind(p) for p in dual_focal_pairs}` (`51` lines).
   - `dual_all_lines`: `{p["line"] for p in dual_focal_pairs} | {p["other_line"] for p in dual_focal_pairs}` (`102` lines).
   - `all_second_lines`: `{behind(p) for p in pairs_s19a}` (`454` lines).
   - **`S19A_PRIMARY` (`keep_one_dual_focal`):** Exclude observation `t` iff `t.csv_line in dual_behind_lines`.
   - **`S19A_DROP_BOTH`:** Exclude observation `t` iff `t.csv_line in dual_all_lines`.
   - **`S19A_DROP_ALL_SECOND_TAG`:** Exclude observation `t` iff `t.csv_line in all_second_lines` (and also exclude `Focal == 0` rows in `all_second_lines` for partner-intervening checks).
4. **Additional pre-registered `S19A` sensitivities (all built atop `S19A_PRIMARY`):**
   - **`S19A_NO_INTERVENING_PARTNER`:** Exclude observation `t` if any valid `Focal == 0.0` coda `p` in the same `(Date, Tag, Bout)` intersects `(TsTo_t + Duration_t, TsTo_{t+1})`, i.e., `TsTo_p + Duration_p > TsTo_t + Duration_t` AND `TsTo_p < TsTo_{t+1}`.
   - **`S19A_CLEAN_ROWS`:** Exclude observation `t` if any of `{t-1, t, t+1}` has `csv_line` in the `76` rows of `experiments/s19a-rows/rows.csv`.
   - **`S19A_NO_SKIP_TAGS`:** Exclude tags `sw091a` and `sw078c`.
   - **`S19A_CAP_10S`:** Tighten gap cap to `0.0 < gap_before_t <= 10.0` and `0.0 < gap_after_t <= 10.0`.
   - **`S19A_NO_PREV_CAP`:** Include ALL consecutive pairs `(t, t+1)` in `(Date, Tag, Bout)` with `0.0 < gap_after_t <= 20.0` (including bout-initial codas) and fit `ln(gap_after_t) ~ beta * x_t + FE(Date, Tag)` without `ln(gap_before_t)`.

### 3.3 `S01` (`sperm-whale-dialogues.csv`) Parsing and Variants
1. Map `Tag = REC[:6]` to canonical ISO `Date` using the verified `1-tag-to-1-day` map from `S19A` (asserting all `S01` tags exist in the map).
2. Exclude `REC.startswith("sw106a")` rows with `TsTo >= 30625.0`. Subtract `7446.3355 s` from `TsTo` for `REC.startswith("sw133a")`.
3. Require finite `Duration > 0.0`, integer `nClicks >= 2`, non-empty `REC`, non-empty `Whale`.
4. Group rows by `(REC, Whale)`, sort ascending by `(TsTo, csv_line)`, compute consecutive `0.0 < gap_before_t <= 20.0` and `0.0 < gap_after_t <= 20.0`.
5. Deduplicate using `tools/coda-pairs.csv` (`table == "dialogues"`):
   - **`S01_WHALE1`:** Restrict to `Whale == "1"`, drop `t` in `dual_whale1_behind_lines` (`51` pairs), use `FE(Date, Tag)`.
   - **`S01_ALL_WHALES`:** Include all `Whale` labels, drop `t` in `all_second_lines("dialogues")` (`457` lines), use `FE(REC, Whale)` (respecting `coda-numbers-restart`), clustering bootstrap & LODO by canonical `Date`.
   - **`S01_CLEAN_REC`:** On `S01_ALL_WHALES`, exclude multi-conversation recordings `{"sw061b002", "sw061b003", "sw061b004", "sw100b003"}` and `S01` fault lines `{52, 110, 129, 471, 556, 1085, 1408, 1671, 1672, 1685, 2641, 2744, 3219, 3514}`.

---

## 4. Statistical Models, Inference, and LODO Specification

### 4.1 Fixed-Effects OLS (Frisch-Waugh-Lovell)
For each analysis variant, drop any FE stratum `s` with `< 2` observations (`MIN_STRATUM_N = 2`). Demean `y_t = ln(gap_after_t)`, `g_t = ln(gap_before_t)`, and `x_t` (`ln(Duration_t)` or `float(nClicks_t)`) within each stratum `s` to obtain zero-mean residuals `y~`, `g~`, `x~`:
- **`M1_DUR`:** `y~ ~ beta_dur * x_dur~ + beta_prev * g~` with `FE(Date, Tag)` (or `FE(REC, Whale)` in `S01_ALL_WHALES`).
- **`M1_CLK`:** `y~ ~ beta_clk * x_clk~ + beta_prev * g~` with `FE(Date, Tag)` (or `FE(REC, Whale)` in `S01_ALL_WHALES`).
- **`M2_DUR_TYPE` (`S19A`):** `y~ ~ beta_dur_type * x_dur~ + beta_prev * g~` restricted to classified `CodaType_t`, with `FE(Date, Tag, CodaType_t)`.
- **`M2_CLK_TYPE` (`S19A`):** `y~ ~ beta_clk_type * x_clk~ + beta_prev * g~` restricted to classified `CodaType_t`, with `FE(Date, Tag, CodaType_t)`.
- **Diagnostic `M3_JOINT` (`S19A`):** Joint `3 x 3` FE-OLS `y~ ~ beta_dur_j * x_dur~ + beta_clk_j * x_clk~ + beta_prev_j * g~` under both `FE(Date, Tag)` and `FE(Date, Tag, CodaType_t)`.

Analytical `2 x 2` FWL solution:
`Sxx = sum(x~^2)`, `Sgg = sum(g~^2)`, `Sxg = sum(x~ * g~)`, `Sxy = sum(x~ * y~)`, `Sgy = sum(g~ * y~)`, `det = Sxx * Sgg - Sxg^2`. If `det <= 1e-12`, abstain (`beta = 0.0`); else `beta = (Sgg * Sxy - Sxg * Sgy) / det`, `beta_prev = (Sxx * Sgy - Sxg * Sxy) / det`.

### 4.2 Uncertainty, Permutation, and LODO
1. **Date-cluster refit bootstrap (`B = 2,000`, `random.Random(20270102)`):**
   Let `D` be the sorted list of canonical ISO dates with `>= 1` qualifying stratum (`n_s >= 2`). On each draw `b = 1..2000`, sample `|D|` dates with replacement from `D`, assign each draw copy `k` its own FE key `(k, stratum_key)`, and refit FE-OLS from scratch. Compute 2.5th and 97.5th percentiles via linear interpolation (`idx = p * (B - 1)`).
2. **Freedman-Lane within-session residual permutation (`P = 2,000`, `random.Random(20270103)`):**
   Fit reduced model `M0` on the demeaned variables (`beta_prev0 = Sgy / Sgg`, `y_hat0 = beta_prev0 * g~`, `e0 = y~ - y_hat0`). On each draw `p = 1..2000`, randomly permute `e0` **within each FE stratum `s`**, set `y_star = y_hat0 + e0_perm`, and refit `M1` (`beta^{(p)}`). Compute:
   - Positive one-sided `p_perm_pos = (1 + count(beta^{(p)} >= beta_obs)) / (P + 1)`
   - Two-sided `p_perm_two = (1 + count(|beta^{(p)}| >= |beta_obs|)) / (P + 1)`.
3. **Leave-One-Date-Out (LODO) `Delta_MSE`:**
   For each canonical date `d in D`:
   - Fit `M0` (`beta_prev0_{-d}`) and `M1` (`beta_{-d}, beta_prev_{-d}`) on all qualifying strata with `date != d`.
   - On the held-out strata of date `d` (within-stratum demeaned), compute `MSE_0(d) = mean((y~_i - beta_prev0_{-d} * g~_i)^2)`, `MSE_1(d) = mean((y~_i - beta_{-d} * x~_i - beta_prev_{-d} * g~_i)^2)`, and `Delta_MSE(d) = MSE_0(d) - MSE_1(d)` (positive = predictor reduces out-of-sample MSE).
   - Report pooled LODO `Delta_MSE` (observation-weighted across all held-out dates), equal-date mean `Delta_MSE_date_mean`, `dates_won / |D|`, `[lodo_beta_min, lodo_beta_max]`, and sign preservation across all `d in D`.

---

## 5. Pre-Registered Verdict Gates

Verdict is **`RECOVERY_PAUSE_SUPPORTED`** -> destination [`theories/current/post-coda-recovery-pause.md`](../../theories/current/post-coda-recovery-pause.md) if and only if **ALL** six criteria below hold on **at least one** primary predictor (`M1_DUR`: `ln(Duration_t)` OR `M1_CLK`: `nClicks_t`) on `S19A_PRIMARY`:
1. **Primary effect & uncertainty:** `beta > 0`, date-cluster bootstrap (`B = 2,000`) 95% CI strictly `> 0` (`ci_low > 0`), and Freedman-Lane permutation `p_perm_pos < 0.0125` (Bonferroni `0.025 / 2` across the two primary predictors).
2. **LODO generalization:** Pooled LODO `Delta_MSE > 0`, equal-date mean `Delta_MSE_date_mean > 0`, and `beta_{-d} > 0` in `14/14` LODO drops.
3. **Within-`CodaType_t` persistence:** In the corresponding within-`(Date, Tag, CodaType_t)` model (`M2_DUR_TYPE` or `M2_CLK_TYPE`), `beta_type > 0`, bootstrap 95% CI strictly `> 0`, and `p_perm_pos < 0.025`.
4. **Duplicate & row-fault robustness:** `beta > 0` and `p_perm_pos < 0.05` hold under `S19A_DROP_BOTH`, `S19A_DROP_ALL_SECOND_TAG`, and `S19A_CLEAN_ROWS`.
5. **Self-recovery without intervening partner:** Under `S19A_NO_INTERVENING_PARTNER`, `beta > 0` and `p_perm_pos < 0.05`.
6. **Cross-catalogue consistency (`S01`):** On `S01_WHALE1` (and `S01_ALL_WHALES`), the corresponding predictor retains `beta > 0` and `p_perm_pos < 0.05`.

Otherwise, verdict is **`NULL_OR_CONFOUNDED`** -> destination [`theories/failed/post-coda-recovery-pause.md`](../../theories/failed/post-coda-recovery-pause.md).
