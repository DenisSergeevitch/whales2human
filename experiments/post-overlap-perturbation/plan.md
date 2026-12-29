# Pre-Registered Plan: Post-Overlap Acoustic and Coda-Type Perturbation in Focal Sperm Whales (`S19A`)

**Status:** Frozen pre-registration (committed prior to writing or running `score.py` and prior to inspecting any real-data perturbation outcomes).
**Framing:** Exploratory reanalysis of familiar Dominica DTAG exchanges (`S19A`, 2014–2016; `S01` used solely as companion input to `tools/no_answer.py`). No discovery status or progress-bar criterion changes.

## 1. Scientific Question

In Dominica DTAG sperm whale exchanges (`S19A`), when a focal whale's (`Focal == 1.0`) coda `i` is **overlapped in time** by another (non-focal) whale's coda recorded on the same tag, does the focal whale's **immediately following coda `i+1`** within the same focal bout (`0 < gap <= 10.0 s`) exhibit:

1. **P1 (`Delta_tempo`):** a signed **tempo shift** `d_tempo = ln(Duration_{i+1}) - ln(Duration_i)` relative to matched non-overlapped focal codas in the same `(Date, Tag, CodaType_i)` stratum?
2. **P2 (`Delta_abs_tempo`):** an elevated **absolute tempo perturbation magnitude** `abs_tempo = |ln(Duration_{i+1}) - ln(Duration_i)|` relative to matched non-overlapped focal codas in the same `(Date, Tag, CodaType_i)` stratum?
3. **P3 (`Delta_switch`):** an elevated **coda-type switch rate** `switch = 1[CodaType_{i+1} != CodaType_i]` relative to matched non-overlapped focal codas in the same `(Date, Tag, CodaType_i)` stratum?

## 2. Inputs and Integrity Pins

All inputs reside outside the repository and are SHA-256 verified before scoring:

| Source | File | SHA-256 | Role |
| --- | --- | --- | --- |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Primary exchange table (3,933 rows, 23 tags, 18 dates) |
| `S01` | `sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Companion input to `tools/no_answer.py` only |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | Companion input to `tools/no_answer.py` only |
| Repo tool | `tools/coda-pairs.csv` | Repo-pinned | Two-tag duplicate list (`coda_pairs.second("S19A")`) |
| Repo tool | `tools/no_answer.py` | Repo-pinned | Null-world generator (`--world turned` and `--world family`) |

## 3. Deduplication, Overlap Definition, and Eligibility

1. **Two-tag deduplication (`tools/coda-pairs.csv`):**
   - Identify the 1-indexed line numbers in `coda_pairs.second("S19A")` (the second-tag copies of codas heard on two tags) and map them to their unique `codaNUM2018` identifiers on published `S19A` (verified 3,933 unique non-empty `codaNUM2018` values across 3,933 rows).
   - Mapping via `codaNUM2018` ensures identical deduplication on both real `S19A` and every `tools/no_answer.py` null-world table (whose row order changes when non-focal calls are moved).
   - Following `tools/coda-pairs.md`, **all rows on tag `T` are retained when detecting acoustic overlap on tag `T`**, and second-tag copies (`codaNUM2018` in the excluded set) are dropped when counting focal transitions `(i -> i+1)` so no focal coda is counted twice.
2. **Single-tag duplicate check:**
   - Within each `Tag`, check for pairs of rows with identical `Focal`, `Whale`, `nClicks`, `|TsTo_a - TsTo_b| < 0.05 s`, and `|Duration_a - Duration_b| < 0.05 s`. If any exist, log the exact count and drop the later row before constructing focal sequences.
3. **Timestamp-computed overlap definition:**
   - For each focal coda `i` (`Focal == "1.0"`) on `Tag = T` with interval `[TsTo_i, TsTo_i + Duration_i]`:
     `overlapped_i = 1` iff there exists at least one non-focal row `j` (`j != i`, `Focal_j != "1.0"`) on the **same `Tag = T`** whose interval satisfies:
     `TsTo_j < TsTo_i + Duration_i` AND `TsTo_j + Duration_j > TsTo_i`.
   - Recomputing overlap directly from `(TsTo, Duration)` guarantees identical treatment of real `S19A` and `tools/no_answer.py` null worlds (which move non-focal timestamps) and captures both leading and trailing acoustic overlaps symmetrically.
4. **Eligible focal transitions `(i -> i+1)`:**
   - Sort focal rows (`Focal == "1.0"`, `Duration > 0`) within each `(Date, Tag, Bout, Whale)` by `(TsTo, orig_index)`.
   - Pair consecutive focal codas `(i, i+1)` with inter-coda gap `gap = TsTo_{i+1} - (TsTo_i + Duration_i)` satisfying `0 < gap <= 10.0` seconds.
   - Require `Duration_i > 0`, `Duration_{i+1} > 0`, non-empty `CodaType_i` and `CodaType_{i+1}` (primary column: `guy_coda_type`), and `codaNUM2018_i` not in the `coda-pairs.csv` second-copy set.

## 4. Primary Estimands and Statistical Inference

1. **Stratification:** Group eligible focal transitions by `s = (Date, Tag, CodaType_i)`. Retain **informative strata** with `n_{s,1} >= 1` (overlapped) and `n_{s,0} >= 1` (non-overlapped).
2. **Pooled within-stratum contrast:**
   - For each informative stratum `s`, weight `w_s = (n_{s,1} * n_{s,0}) / (n_{s,1} + n_{s,0})`.
   - For outcome `Y in {d_tempo, abs_tempo, switch}`:
     `delta_s(Y) = mean(Y | s, overlapped=1) - mean(Y | s, overlapped=0)`
     `Delta(Y) = sum_s (w_s * delta_s(Y)) / sum_s w_s`.
3. **Date-cluster bootstrap 95% CIs (`B = 2000`, seed `20261228`):**
   - Resample `Date` clusters with replacement from all dates with at least one eligible focal transition, refitting stratum selection, weights `w_s`, and `Delta(Y)` from scratch on every draw.
   - Report percentile 95% CIs (`2.5%`, `97.5%`) and `valid_boot_draws`.
4. **Within-stratum permutation p-values (`R = 2000`, seed `20261229`):**
   - Independently within each informative `(Date, Tag, CodaType_i)` stratum `s`, randomly permute the `overlapped` indicator (preserving exact stratum sizes and overlap counts) and recompute `Delta(Y)`.
   - Two-sided `p_perm = (1 + count(|Delta_perm| >= |Delta_obs|)) / (R + 1)`.
   - Bonferroni-adjusted significance level across the 3 primary estimands: `alpha = 0.05 / 3 = 0.016667`.
5. **Leave-One-Date-Out (LODO) sensitivity:**
   - Drop each date present in the informative strata one at a time and recompute `P1`, `P2`, `P3`; report `[min_LODO, max_LODO]` and sign preservation.
6. **Pre-calibration on 20 `tools/no_answer.py` null worlds (per world family):**
   - Generate 20 `--world turned` tables (`turned01`–`turned20`) and 20 `--world family` tables (`family01`–`family20`) into `/tmp/post-overlap-nulls` (outside the repository).
   - Run the exact same scoring pipeline (timestamp overlap, `codaNUM2018` two-tag dedup, within-stratum contrast, date-cluster bootstrap CI, within-stratum permutation p-value) on all 40 null worlds BEFORE unblinding on real `S19A`.
   - A null world triggers a false alarm on estimand `k` iff `p_perm < 0.016667` AND its date-cluster bootstrap 95% CI excludes `0`.
   - **Calibration gate:** `<= 2/20` false alarms in `turned` worlds AND `<= 2/20` false alarms in `family` worlds.
7. **Secondary sensitivity checks (diagnostic, non-decisive):**
   - Re-run primary estimands using `decision_tree_coda_type` instead of `guy_coda_type`.
   - Re-run primary estimands under a tighter bout gap `0 < gap <= 5.0 s`.
   - Compare timestamp-computed overlap count against S19A's `overlap_pair` column on real data.

## 5. Pre-Registered Decision Rules and Destination

- **`SUPPORTED_PERTURBATION`** -> `theories/current/post-overlap-perturbation.md`:
  At least one of `P1`, `P2`, `P3` satisfies ALL FIVE conditions:
  1. Null-world calibration passes: `<= 2/20` false alarms in `turned` worlds AND `<= 2/20` false alarms in `family` worlds.
  2. Within-stratum permutation `p_perm < 0.016667` (Bonferroni across 3 primary tests).
  3. Date-cluster bootstrap 95% CI excludes `0`.
  4. Real-data `|Delta|` exceeds at least 19/20 (`<= 1/20` equal or greater) of `|Delta_null|` in `turned` worlds AND at least 19/20 in `family` worlds.
  5. LODO sign is preserved across all leave-one-date-out drops.
- **`NULL_OR_NO_ANSWER_ARTIFACT`** -> `theories/failed/post-overlap-perturbation.md`:
  Otherwise (no primary estimand satisfies all five conditions).
