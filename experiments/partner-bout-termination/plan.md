# Pre-Registered Plan: Does a Partner's Call Predict Focal Bout Termination?

- **Experiment directory:** `experiments/partner-bout-termination/`
- **Branch:** `research/partner-bout-termination`
- **Status:** Frozen pre-registration (committed prior to writing or running `score.py` or inspecting real-data termination rates)

## 1. Scientific Question

In Dominica DTAG exchanges (`S19A`), when a focal whale (`Focal == 1`) is actively vocalizing in a bout and receives a non-focal partner coda (`Focal == 0`) within `0 < lag <= 10 s` after its own coda `i` (and before focal's next coda `i+1` or silence), does the partner's call predict whether the focal whale stops calling?

Specifically, controlling for `(Date, Tag)` fixed effects and focal bout position (`pos_in_bout`) so natural bout-end decay cannot confound the signal, we test two pre-registered partner-call predictors:

1. **Partner duration (`ln_dur_partner`):** `ln(Duration_partner)` — do longer/slower partner calls precede focal bout termination?
2. **Partner coda-type match (`type_match`):** `1` if `type_partner == type_focal`, `0` if the partner switches coda type — does a partner matching or switching coda type predict focal bout termination?

## 2. Pinned Inputs and Checksums

External files are stored outside the repository under `$DATA_DIR` (never committed):

| Source ID | Relative Path under `$DATA_DIR` | SHA-256 | Role |
| --- | --- | --- | --- |
| `S19A` | `$DATA_DIR/S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Primary Dominica DTAG coda table |
| `S01` | `$DATA_DIR/S01/sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Jointly aligned table for `tools/no_answer.py` null-world generation |
| `S01` | `$DATA_DIR/S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | Metadata table for `tools/no_answer.py` null-world generation |

Repository-local dependency:
- `tools/coda-pairs.csv` (cross-tag duplicate coda pairs for `S19A`, T-3074).
- `tools/no_answer.py` (null-world generator).

## 3. Deduplication and Event Construction

### 3.1 Single-tag duplicate removal
On each `Tag`, retain rows with valid finite `TsTo`, `Duration > 0`, and `Focal` in `{0, 1}`. Sort rows on each `Tag` by `(TsTo, original_row_index)`. Remove any subsequent row `b` that is a single-tag duplicate of the immediately preceding retained row `a` on the same `Tag`: `|TsTo_b - TsTo_a| <= 0.15 s`, identical `nClicks`, and all available positive inter-click intervals `ICI1..ICI_{min(nClicks-1, 40)}` matching within `<= 0.005 s` (or identical `(TsTo, Duration, nClicks)`).

### 3.2 Cross-tag duplicate exclusion (`tools/coda-pairs.csv`)
From `tools/coda-pairs.csv` (`table == "S19A"`), apply the repository `second` rule (`tools/coda_pairs.py`): within each connected component of cross-tag duplicate lines, keep the first line without a `click_twice` flag (falling back to the earliest line if all are flagged) and mark all other lines in the component as `cross_tag_second`.

To apply the exact same exclusion across `tools/no_answer.py` null worlds (where moved non-focal rows shift CSV line numbers while focal rows retain their exact `Tag`, `TsTo`, `Duration`, and `nClicks`), map each focal row in `cross_tag_second` on real `S19A` to its immutable key `(Tag, round(TsTo, 4), round(Duration, 6), nClicks)`.

Per `tools/coda-pairs.md`, each tag's full timeline (focal bout sequence and non-focal partner arrivals heard on that tag) is constructed before excluding focal events whose focal coda belongs to `cross_tag_second`, so every physical focal coda is counted at most once while preserving what each listener tag heard. (A sensitivity check also drops all `cross_tag_second` rows prior to timeline construction.)

### 3.3 Focal bouts, partner window, outcome, and predictors
For each `Tag`:
- Let `F = [f_1, f_2, ..., f_m]` be the `Focal == 1` codas sorted by `TsTo`, and `P` be the `Focal == 0` codas sorted by `TsTo`.
- **Termination outcome (`stop`):** For focal coda `f_i` at onset `t_i` and next focal coda `f_{i+1}` at onset `t_{next}` (`+inf` if `i == m`), define:
  - `stop_i = 1` if `t_{next} - t_i > T_stop` (including `i == m`),
  - `stop_i = 0` if `t_{next} - t_i <= T_stop`.
  - Primary threshold: `T_stop = 30.0 s`. Pre-registered sensitivities: `T_stop = 15.0 s` and `T_stop = 60.0 s`.
- **Focal bout position (`pos_in_bout`):** Reset `pos_in_bout = 1` at `i == 1` or whenever `t_i - t_{i-1} > T_stop`; otherwise `pos_in_bout = pos_in_bout_{i-1} + 1`.
- **Received partner call:** Find all `p in P` on the same `Tag` with `0 < (t_p - t_i) <= 10.0 s` and `t_p < t_{next}`. If one or more exist, select the earliest such partner coda `p` (minimum positive `lag = t_p - t_i`, breaking ties by original row order). Exclude focal codas with no such partner coda, and exclude focal codas marked `cross_tag_second`.
- **Predictors:**
  - `ln_dur_partner = ln(Duration_p)` (requires `Duration_p > 0`).
  - `type_match = 1` if `type(p) == type(f_i)` else `0`, using `guy_coda_type` (stripped, non-empty, excluding `"NA"`/`"Noise"`). Sensitivity: `decision_tree_coda_type`.

## 4. Statistical Model and Inference

### 4.1 Primary estimand (Fixed-Effects Linear Probability Model, FE-OLS)
For each predictor `X in {ln_dur_partner, type_match}` separately, fit the `(Date, Tag)` fixed-effects linear probability model:

```text
stop_i = alpha_{Date, Tag} + beta * X_i + gamma_1 * ln(pos_in_bout_i) + gamma_2 * (ln(pos_in_bout_i))^2 + eps_i
```

Fixed effects `alpha_{Date, Tag}` are absorbed exactly via within-`(Date, Tag)` demeaning (Frisch-Waugh-Lovell). Strata with `< 2` events contribute zero within-stratum variance. The estimand is the slope `beta` (change in focal termination probability per unit `ln(Duration_partner)`, or termination probability difference for `type_match = 1` vs `0`).

### 4.2 Uncertainty, permutation p-value, and LODO stability
All resampling uses deterministic PRNG seeds (Python stdlib `random.Random`):
1. **Date-cluster bootstrap 95% CI:** Draw `B = 1000` bootstrap samples of unique `Date` clusters with replacement, refitting the full FE-OLS model on every draw (giving each sampled cluster draw a distinct `(draw_slot, Date, Tag)` fixed-effect key). The 95% CI is the `[2.5%, 97.5%]` empirical percentile interval. Passes iff `ci_low > 0` or `ci_high < 0`.
2. **Within-`(Date, Tag)` permutation p-value:** Permute `X` uniformly at random within each `(Date, Tag)` stratum `P = 1000` times (holding `stop` and bout-position covariates fixed) and refit `beta_perm` on each permutation. Two-sided `p = (1 + #{|beta_perm| >= |beta_obs|}) / (P + 1)`. Bonferroni threshold across the 2 primary predictors: `p < 0.025`.
3. **Leave-One-Date-Out (LODO) sign stability:** Refit `beta_{-d}` dropping each unique `Date` `d` in turn. Passes iff `beta_{-d} * beta_obs > 0` for all dates `d`.

### 4.3 Secondary sensitivity checks (diagnostic, not used to rescue a failed primary gate)
- Termination thresholds `T_stop = 15.0 s` and `T_stop = 60.0 s`.
- Alternative coda-type column `decision_tree_coda_type` for `type_match`.
- Additional controls: `+ ln(Duration_focal) + lag` in FE-OLS.
- Logistic regression (ridge-stabilized IRLS, `lambda = 1e-4`, with `(Date, Tag)` indicators and `ln(pos_in_bout)`, `(ln(pos_in_bout))^2`).
- Pre-timeline cross-tag deduplication (dropping all `cross_tag_second` rows before timeline construction).

## 5. Pre-Calibration on 40 `tools/no_answer.py` Null Worlds

**Before unblinding on real `S19A`**, generate 40 null worlds outside the repository (in a temporary directory such as `/tmp/partner_bout_termination_nulls`):
- 20 `--world turned` tables (`turned01`..`turned20`), where non-focal voices are circularly shifted within their own exchange.
- 20 `--world family` tables (`family01`..`family20`), where non-focal voices are swapped with voices from other exchanges of the same social unit.

Run the exact same primary pipeline and real-data pass gate (bootstrap 95% CI excluding 0, permutation `p < 0.025`, LODO same sign) on every null world.

- **Null calibration gate per predictor:** False-alarm count must be `<= 2 / 20` in `turned` AND `<= 2 / 20` in `family`.

## 6. Pre-Registered Verdict Rule

- **`SUPPORTED_PARTNER_TERMINATION`**: At least one of the two pre-registered primary predictors (`ln_dur_partner` or `type_match`) passes BOTH:
  1. The real-data gate (date-cluster bootstrap 95% CI excludes 0, within-`(Date, Tag)` permutation `p < 0.025`, and LODO same sign across all dates), AND
  2. The 40-world null calibration gate (`<= 2 / 20` false alarms in `turned` AND `<= 2 / 20` false alarms in `family`).
- **`NULL_OR_NO_ANSWER_ARTIFACT`**: Neither predictor satisfies both the real-data gate and the 40-world null calibration gate.
