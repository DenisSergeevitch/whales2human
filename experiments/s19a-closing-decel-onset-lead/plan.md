# Pre-registered Plan: Does Partner Closing Deceleration (`rho_end_A`) Predict Onset-to-Onset Latency Beyond Duration, Coda Type, and Local Bout Tempo in `S19A`?

- **Experiment slug:** `s19a-closing-decel-onset-lead`
- **Branch:** `research/s19a-closing-decel-onset-lead`
- **Owner:** `@hstlx` (with Gemini)
- **Parent / closest study:** [PR #4949 (`s19a-closing-decel-latency`)](https://github.com/DenisSergeevitch/whales2human/pull/4949) on `S19A`, which retired the primary post-call latency forecast (`rho_end_A` vs. `ln(gap_AB)`: `P1 = -0.07920`, `p = 0.313477`, `p_shift = 0.184080`, `U = 13` dates, `987` turns) but flagged an unplanned secondary onset-to-onset correlation (`G2`: `rho_end_A` vs. `ln(t_B_start - t_A_start)` = `-0.16967`, 95% CI `[-0.2900, -0.0623]`, exact sign-flip `p = 0.010254`, `11/2` neg/pos dates).
- **Shared encounters & exploratory status:** This study reuses the exact same 2014–2016 Dominica `S19A` recordings as PR #4949 and [T-4112](../../theories/failed/s19a-turn-response-latency-vs-partner-dur.md). Because it re-examines a secondary lead on spent dates to separate competing mechanisms, any positive outcome is **exploratory** (no translation progress-bar check passed; confirmation would require unseen post-2016 deployments), whereas a clean collapse after conditioning directly retires the `G2` lead.

## Competing Explanations & Goal

Because onset-to-onset interval decomposes algebraically as

$$\text{onset\_gap}_{AB} = t_{B,\text{start}} - t_{A,\text{start}} = \text{dur}_A + \text{gap}_{AB},$$

two explanations make sharply different predictions for PR #4949's `G2` lead (`-0.16967`):

1. **H1 (Cross-whale onset pacing / rhythm cue):** Partner `A`'s closing deceleration `rho_end_A` genuinely predicts an earlier onset of recipient `B`'s reply, so the negative correlation between `rho_end_A` and `Y = ln(onset_gap_AB)` survives after partialing out `A`'s duration `D = ln(dur_A)`, demeaning within `guy_coda_type`, and controlling for the bout's prior onset interval `T_prev = ln(t_A_start - t_prev_start)`, and exceeds both within-date shuffles and a future-turn placebo (`rho_end_{A_next}`).
2. **H0 (Mechanical duration / coda-type / bout-tempo artifact):** Because post-call `gap_AB` showed no reliable response to `rho_end_A` in PR #4949, the `G2` correlation arises mechanically from `dur_A` (e.g., shorter or decelerating coda types have smaller `dur_A + gap_AB` or cluster in faster bouts). Conditioning on `D = ln(dur_A)`, `guy_coda_type`, and `T_prev` collapses the partial correlation toward zero.

## Data, Input Pin & Schema Rules

- **Primary source:** `S19A` — Assayag, Gero, Paradise & Diamant (2026), Dominica Sperm Whale Project, `dswp-2014-2016-retagged-maor-2025.csv` (pinned SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`).
- **Cross-tag duplicate audit table:** `tools/coda-pairs.csv` (`table == "S19A"`).
- **Clock note (`T-4543`):** Seven `S19A` tags have whole-deployment 1-hour absolute clock offsets; all timing intervals in this study (`dur_A`, `gap_AB`, `onset_gap_AB`, `T_prev`) are differences between `TsTo` values inside the same single-tag `REC` and are strictly invariant to constant tag-level clock offsets.
- **Exact date normalization:** Convert `Date` strings to ISO `YYYY-MM-DD`, mapping Hebrew month tokens `מרץ` -> `03` and `מאי` -> `05` (collapsing the 18 raw strings into 14 calendar dates).
- **Exact tag-off filter (`T-4389`):** Exclude rows with `Tag == "sw106a"` and `float(TsTo) >= 30625.0` (verified exact `Tag` spelling in `S19A`; 59 rows).
- **Row validity:** Require finite `TsTo`, `nClicks >= 2`, non-empty `REC`, `Bout`, `Whale`, `guy_coda_type`, and all `k = nClicks - 1` intervals `ICI1..ICI{k}` finite and `> 0`. Define `dur = sum(ICI_1..k)`, `t_start = TsTo`, and `t_end = t_start + dur`.
- **One-view-per-date deduplication:** On each normalized ISO date, retain only the single `Tag` with the largest count of valid rows after the tag-off filter (tie-break: lexicographically smallest `Tag`). Verify against `tools/coda-pairs.csv` (`table == "S19A"`) that `0` cross-tag duplicate pairs remain in the retained rows.

## Unit of Analysis, Variables & Prediction Time

- **Turn extraction:** Within each `(Date, Tag, REC, Bout)`, sort valid rows by `(TsTo, original_csv_row_index)` (1-indexed CSV data row). Inspect consecutive pairs `(A, B) = (rows[i], rows[i+1])`.
- **Eligibility (primary turns, matching PR #4949):**
  1. Cross-caller: `Whale_A != Whale_B`.
  2. Non-overlapping within 5 s: `gap_AB = t_B_start - t_A_end` satisfies `0.0 < gap_AB <= 5.0`.
  3. Closing deceleration defined on `A`: `nClicks_A >= 4` (`k = nClicks_A - 1 >= 3`).
- **Variables (all predictors known by prediction time `t_A_end`, before `t_B_start`):**
  - `rho_end_A = ln(ICI_k / median(ICI_1..k-1))` (for even `k-1`, median is the arithmetic mean of the two middle sorted intervals).
  - `Y = ln(t_B_start - t_A_start)` (log onset-to-onset interval).
  - `D = ln(dur_A)` (log total duration of `A` from `sum(ICI_1..k)`).
  - `type_A = guy_coda_type` of `A`.
  - `T_prev = ln(t_A_start - t_prev_start)` when `i >= 1` and `0.0 < t_A_start - t_prev_start <= 10.0` (prior onset interval in the same `(REC, Bout)`).
- **Date-level aggregation:** Each normalized calendar date with `>= 5` eligible turns in an arm contributes one equal-weight correlation `r_d`. Require `U >= 6` qualifying dates.

## Pre-registered Arms & Controls

| Arm | Definition | Purpose |
| --- | --- | --- |
| **`P0`** | Within-date Pearson `r(rho_end_A, Y)` | Clean replication of PR #4949 `G2` with exact `sw106a` tag-off filter |
| **`P1` (Primary)** | Within-date partial Pearson `r(rho_end_A, Y | D)` via OLS residualization on `D = ln(dur_A)` | Tests whether onset lead survives removing mechanical `dur_A` coupling |
| **`G1`** | Within-date, within-`type_A` demeaned (types with `>= 2` turns on that date) partial `r(rho_end_A, Y | D, type_A)` | Controls for coda-type confounding + duration |
| **`G2`** | Subset with valid `T_prev` (`0 < dt_prev <= 10 s`): within-date partial `r(rho_end_A, Y | D, T_prev)` | Controls for local bout onset tempo + duration |
| **`G3`** | `P1` excluding `REC` starting with `"sw061b00"` | Sensitivity to dominant recording & `sw061b00` label-2 two-voice caveat |
| **`G4`** | `P1` restricted to `Focal_B == 1` (`float(Focal_B) == 1.0`) | Restricts to tag-wearer recipients |
| **`G5_past` vs `G5_future`** | Matched subset with next qualifying turn `A_next` in same `(REC, Bout)`: `r(rho_end_A, Y | D)` vs. `r(rho_end_{A_next}, Y | D)` | Future-turn temporal placebo |
| **`G6`** | Overlap-inclusive sensitivity: same as `P1` on `0.0 < onset_gap_AB <= 5.0` and `gap_AB <= 5.0` (including `gap_AB <= 0` where `B` begins before `A` ends) | Causal-timing check: if signal is equal or stronger when `ICI_last` has not yet occurred, it cannot be a post-closing acoustic cue |

- **Exact date sign-flip test:** Exact two-sided permutation `p`-value over all `2^U` sign flips of the `U` date-level values `r_d`: `p = count(|mean(s_d * r_d)| >= |mean(r_d)|) / 2^U`.
- **Within-date shuffle null (`P1`):** `200` within-date permutations (`random.Random(20261229)`) shuffling the residualized `rho_end_A | D` vector within each date against `Y | D`; report `null_mean_r`, `excess = obs - null`, and one-sided negative `p_shift_neg = (1 + count(null_r <= obs_r)) / 201`.
- **Uncertainty:** 95% percentile bootstrap CI over `2,000` date-cluster resamples (`random.Random(20261229)`), plus leave-one-date-out (LODO) min/max range.

## Pre-registered Decision Rule

Declare **`SUPPORTED`** (exploratory on reused `S19A`) **if and only if ALL** hold:
1. `U >= 6` qualifying dates on `P1`;
2. `P1` mean partial `r < 0`, exact two-sided sign-flip `p < 0.025`, and within-date shuffle `p_shift_neg < 0.025`;
3. `P1`, `G1`, `G2`, `G3`, and `G4` all have negative mean partial `r`, and `G1` has exact sign-flip `p < 0.05`;
4. `|G5_past| > |G5_future|`.

Declare **`INCONCLUSIVE`** if `U < 6` on `P1`. Otherwise declare **`NOT_SUPPORTED`** (retiring PR #4949's `G2` onset lead as a duration/type/tempo artifact on `S19A`).

## What could this study detect?

On the `U = 13` qualifying `S19A` dates (with ~970 turns and typical date-level correlation SD ~0.18, SE ~0.050), an exact two-sided sign-flip test at `alpha = 0.025` has ~80% power to detect a true cross-date mean partial correlation of `|r| >= 0.15` (comparable to PR #4949's unadjusted `G2 = -0.170`) and >95% power for `|r| >= 0.20`, while effects smaller than `|r| ~ 0.05–0.08` cannot be reliably distinguished from zero on 13 dates. Accordingly, a null result here cleanly rules out that PR #4949's `-0.170` onset lead represents a robust `|r| >= 0.15` duration-and-type-independent acoustic pacing cue on `S19A`, while leaving subtle (`|r| < 0.08`) or population-specific effects open for larger independent multi-tag datasets.

## Verification Plan

1. Primary implementation `experiments/s19a-closing-decel-onset-lead/score.py` outputs `results.json` and `output.txt`.
2. Standalone Python stdlib-only independent re-implementation `experiments/s19a-closing-decel-onset-lead/check.py` reads `s19a.csv` and `tools/coda-pairs.csv` from scratch, recomputes all counts, arms (`P0`, `P1`, `G1`–`G6`), exact sign-flip `p`-values, shuffle null, and LODO bounds, and asserts `max_abs_diff < 1e-10` against `results.json`, writing `recount.txt`.
