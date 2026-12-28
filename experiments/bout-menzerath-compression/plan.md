# Pre-Registered Plan: Bout-Level Menzerath-Altmann Compression

**Status:** Frozen pre-registration (committed before writing or running `score.py`).  
**Framing:** Exploratory reanalysis of familiar public sperm whale coda catalogues (`S19A`, `S01`, `S782M`, `S03`). This is **not** an independent biological replication and does **not** alter any discovery-table row or progress bar.

## 1. Scientific Question

Controlling for coda type (or click count when coda type is absent) and canonical recording date, does individual coda duration (`ln Duration`, and secondary `ln mean_ICI`, where `mean_ICI = Duration / (nClicks - 1)`) compress as the containing **contiguous bout length** (`ln L_bout`, where a bout is a maximal sequence of codas separated by inter-coda gaps `<= T_bout` seconds) increases?

- **Negative slope (`beta < 0`):** bout-level Menzerath-Altmann compression (shorter/faster codas inside longer bouts).
- **Null (`beta ≈ 0`):** no detectable bout-level compression.
- **Positive slope (`beta > 0`):** bout-level expansion / anti-compression (longer/slower codas inside longer bouts).

Prior repo context: [T-1298](../../theories/current/longer-faster.md) tested click-count Menzerath's law (whether codas with more clicks have shorter ICIs) across `S01`, `S02`, and `S782M` and found group-dependent heterogeneity. [T-2680](../../theories/failed/coda-bout-tempo-drift.md) tested within-bout sequential tempo drift on `S19A` wearers. Neither tested whether **total bout length `L_bout`** predicts individual coda duration within `(Date, CodaType)`.

## 2. Input Catalogues, Pinned SHA-256 Hashes, and Schema Eligibility

Only column headers, non-outcome categorical domains, and file SHA-256 digests were inspected before freezing this plan. No durations, ICIs, or bout-length distributions were computed prior to this commit.

| Source ID | Filename (outside git, under `$WHALES_DATA_DIR`) | Pinned SHA-256 | Timestamps? | Role in This Study |
| :--- | :--- | :--- | :--- | :--- |
| `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Yes (`TsTo`, s) | **Primary timestamped within-whale cohort** (Dominica DTAG, `Focal == 1`, `guy_coda_type`, 23 tags, 14 canonical dates) |
| `S01` | `S01/sperm-whale-dialogues.csv` | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` | Yes (`TsTo`, s) | **Overlapping Dominica robustness check** (`Whale == 1`, `nClicks` strata; ~96% overlap with `S19A`, **not** an independent ocean) |
| `S782M` | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | **No** (`file`, `grpvar`, `codanum` only) | **Secondary non-timestamped coarse proxy** (Mediterranean `BAL` & `HEL`; recording-file coda count `L_file` within `(date, loc, file)`, **not** time-gap bouts) |
| `S03` | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | **No** (`date`, `codanum` only) | **Structurally ineligible** (lacks both timestamps and recording/file/bout IDs; any day-level count `L_day` is constant within `date` and identically zeroed by within-date demeaning) |

## 3. Hygiene, Deduplication, and Canonical Date Rules

All scripts verify the four pinned SHA-256 digests before analysis and fail closed on mismatch.

1. **Common coda-level validity floor** (matching `tools/corpus-hygiene.md`):
   - `nClicks >= 2` and `Duration > 0`.
   - All `nClicks - 1` active ICI columns are strictly positive and `>= 0.015 s` (`15 ms` hygiene floor; excludes sub-15 ms double-clicks / artifacts).
   - `|sum(active_ICIs) - Duration| <= 0.005 s` (`5 ms` consistency check).
2. **`S19A` (Dominica DTAG):**
   - **Canonical date normalization** (remediating known fault `coda-two-dates` / `#2793`): parse `Date` (`DD-MM-YYYY`), mapping Hebrew month strings `מרץ -> 03` and `מאי -> 05`, to ISO `YYYY-MM-DD` (14 canonical dates across 23 tags).
   - **Primary focal filter:** `Focal in {'1', '1.0'}` (automatically excludes `sw16_133b` where `Focal` is empty; known fault `s19a-133b-focal`).
   - **Cross-tag duplicate sensitivity (`S19A_DEDUP`):** on paired tag-days sharing `Tag[:-1]`, flag any pair of focal rows from two distinct tags with identical `nClicks` whose active ICIs all agree within `<= 0.002 s` (`2 ms`), and drop **both** copies (known fault `coda-two-wearers`).
   - **Primary coda-type stratum:** `guy_coda_type` (non-empty); sensitivities use `decision_tree_coda_type` and `nClicks`.
3. **`S01` (Dominica dialogues, overlapping check):**
   - Map `Tag = REC[:6]` (22 tags, all present in `S19A`) to the same 13 canonical ISO dates.
   - Primary filter: `Whale == '1'` (focal whale; avoids known fault `coda-numbers-restart` on `Whale >= 2`). Note that `sw16_133a` has a constant `+7446.3355 s` clock offset (`dialogue-133a-clock`), which leaves all within-tag inter-coda gaps unchanged.
   - Deduplicate exact `(Tag, TsTo, nClicks, active_ICIs)` duplicates if present.
   - Stratum: `(Date, nClicks)` (no `CodaType` column in `sperm-whale-dialogues.csv`).
4. **`S782M` (Mediterranean, coarse file-count proxy):**
   - Parse `date` (`M/D/YYYY`) to ISO `YYYY-MM-DD`.
   - Primary filter: `codacontam == 'clean'`.
   - **Exact-duplicate removal:** deduplicate rows on `(canonical_date, loc, nclicks, tuple(round(ici, 6) for active ICIs))` keeping the first occurrence (removes the 19 known exact-duplicate Balearic rows documented in `SOURCES.md` / `T-3183`).
   - Primary stratum: `(Date, codatype)` (sensitivities: `(Date, nclicks)`, `codamax >= 0.80` confidence gate, and unfiltered-duplicate sensitivity).
5. **`S03` (Galápagos 2023):**
   - Verify SHA-256 and report hygiene row counts only; do not compute a bout slope because no within-date bout or recording grouping exists.

## 4. Bout Segmentation Definition

- **Primary (`S19A` focal, `S01` focal):** Sort eligible rows within each `Tag` by `(TsTo, original_row_index)`. Define the inter-coda gap between consecutive codas `i` and `i+1` as the offset-to-onset gap:
  `gap_i = TsTo_{i+1} - (TsTo_i + Duration_i)`
  Start a new contiguous bout whenever `gap_i > T_bout`.
  - **Primary threshold:** `T_bout = 10.0 s`.
  - **Pre-registered threshold sensitivities:** `T_bout = 5.0 s` and `T_bout = 20.0 s`.
  - **Pre-registered gap-definition sensitivity:** onset-to-onset gap `TsTo_{i+1} - TsTo_i <= 10.0 s`.
  - **Pre-registered native-bout sensitivity (`S19A`):** group by `(Tag, Bout)` using the catalogue's own `Bout` column.
  - **Pre-registered multi-whale sensitivity (`S19A_ALL`):** all eligible `S19A` rows (focal + non-focal) segmented within `Tag` at `T_bout = 10.0 s`.
  - **Minimum bout length:** `L_bout >= 2` (primary; sensitivity `L_bout >= 1` including singletons).
- **Secondary coarse proxy (`S782M`):** Group clean, deduplicated rows by `(canonical_date, loc, file)`. Define `L_file` = number of eligible rows in that file, requiring `L_file >= 2`.

## 5. Primary Estimand, Statistical Inference, and Sensitivities

For each eligible coda `i` in stratum `s = (Date, Type)`:
- Outcomes:
  - **Primary:** `y_i = ln(Duration_i)`
  - **Secondary:** `y_i^{(ICI)} = ln(Duration_i / (nClicks_i - 1))`
- Predictor:
  - `x_i = ln(L_bout(i))` (or `ln(L_file(i))` in `S782M`).
- **Within-`(Date, Type)` demeaning:** Keep strata `s = (Date, Type)` with `n_s >= 2` and `S_{xx,s} = sum_{i in s} (x_i - xbar_s)^2 > 1e-12` (at least two distinct bout lengths within the stratum). Define `dx_i = x_i - xbar_s` and `dy_i = y_i - ybar_s`.
- **Estimands:**
  1. **Pooled within-`(Date, Type)` OLS slope:**
     `beta_pooled = sum_i (dx_i * dy_i) / sum_i (dx_i^2)`
  2. **Equal-date OLS slope:**
     For each eligible date `d` with `S_{xx,d} = sum_{i in d} dx_i^2 > 1e-12`, compute `beta_d = S_{xy,d} / S_{xx,d}` and report `beta_eq_date = mean_d(beta_d)`.
- **Inference:**
  1. **Date-cluster bootstrap 95% CI (`B = 4,000`, seed `20261226`):** Resample the `D` eligible dates with replacement and **refit OLS from scratch** on each bootstrap draw (`beta_pooled* = sum S_{xy,d*} / sum S_{xx,d*}`, `beta_eq_date* = mean(beta_{d*})`). Report 2.5th and 97.5th percentiles.
  2. **Within-date bout-label permutation p-value (`P = 4,000`, seed `20261227`):** Within each eligible date `d`, randomly permute the bout-level `ln(L_b)` values across the distinct bouts `b` in date `d` (keeping all codas inside each bout together to preserve within-bout tempo correlation), re-demean `x_perm` within each `(Date, Type)` stratum, and refit `beta_pooled` and `beta_eq_date`. Two-sided `p = (1 + count(|beta_perm| >= |beta_obs|)) / (P + 1)`.
  3. **Leave-One-Date-Out (LODO) sensitivity:** Recompute `beta_pooled` and `beta_eq_date` dropping each eligible date `d` in turn; report `[min, max]` and sign stability.
  4. **Within-bout position control (`S19A` primary):** Add normalized within-bout position `pos_norm = idx / (L_bout - 1) - 0.5` (within-`(Date, Type)` demeaned) to the OLS regression to test whether any bout-length slope is confounded by within-bout tempo drift.
  5. **Heterogeneity checks:** Report per-`guy_coda_type` slopes (all types with `>= 20` eligible codas and `>= 3` eligible dates), per-`Unit` slopes in `S19A`, and `BAL` vs `HEL` slopes in `S782M`.

## 6. Pre-Registered Decision Rules and Destination

| Verdict | Criteria | Destination |
| :--- | :--- | :--- |
| **`SUPPORTED_CROSS_OCEAN`** | Primary `S19A` (`Focal == 1`, `T_bout = 10 s`, `L >= 2`, within-`(Date, guy_coda_type)`, `ln Duration`) has `beta_pooled <= -0.02`, date-cluster bootstrap 95% CI strictly `< 0`, permutation two-sided `p < 0.05`, same negative sign under `beta_eq_date`, `T_bout in {5 s, 20 s}`, `S19A_DEDUP`, and all LODO drops; **AND** secondary Mediterranean coarse proxy `S782M` (`clean`, dedup, `L_file >= 2`, within-`(Date, codatype)`) also has `beta_pooled < 0`, date-cluster bootstrap 95% CI strictly `< 0`, and permutation two-sided `p < 0.05`. | `theories/current/bout-menzerath-compression.md` |
| **`REVERSED`** | Primary `S19A` (`Focal == 1`, `T_bout = 10 s`, `L >= 2`, within-`(Date, guy_coda_type)`, `ln Duration`) has `beta_pooled >= +0.02`, date-cluster bootstrap 95% CI strictly `> 0`, permutation two-sided `p < 0.05`, same positive sign under `beta_eq_date`, `T_bout in {5 s, 20 s}`, `S19A_DEDUP`, and all LODO drops. | `theories/failed/bout-menzerath-compression.md` |
| **`HETEROGENEOUS_OR_NULL`** | All other outcomes (null, CI spanning zero, sign flip across thresholds/dedup/LODO, or Dominica-only effect not mirrored in `S782M`). | `theories/failed/bout-menzerath-compression.md` |

## 7. Independent Verification Plan

After `score.py` produces `results.json`, an independent stdlib-only `experiments/bout-menzerath-compression/check.py` (with **zero imports** from `score.py`) will read the raw CSVs directly, verify all SHA-256 digests, recompute all primary and sensitivity estimands, bootstrap CIs, permutation p-values, and LODO ranges independently, and assert exact agreement with `results.json`.
