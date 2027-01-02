# Plan: Overlap Audit and Transfer of Opening-Gap, Within-Rhythm, and W01 Tests on Gero et al. (2016) Atlantic Sperm Whale Clans (Dryad 10.5061/dryad.53g73)

2027-01-02, `@antonakulov` with Gemini Neon, written and committed before any ICI-vector overlap matching or outcome scoring. This plan file is frozen once committed and is never edited in later commits.

## 1. Scientific Motivation and Pre-Scoring Status

Recent work in this repository found that within a recording date and click count, the opening gap of a sperm whale coda correlates with its remaining duration ([T-5076](../../theories/current/first-gap-duration-predictability.md), [#5492](../watkins-opening-gap-test/README.md)), and that inside five-click rhythm bands of historical Watkins Caribbean codas, the relationship survives a selection-matched shuffle in the right band while resting on slow codas of one date in the left band ([#5649](../opening-gap-one-rhythm/README.md)). At the same time, automated click-train detectors using a `max < 2.6 * min` regularity screen distort opening-gap variance. Evaluating human-annotated, multi-clan Atlantic coda tables that are strictly disjoint from already spent collections is therefore a priority.

The target dataset is **Gero, Bøttcher, Whitehead, and Madsen (2016)**, *Data from: Socially segregated, sympatric sperm whale clans in the Atlantic Ocean*, Royal Society Open Science 3:160061 ([doi:10.1098/rsos.160061](https://doi.org/10.1098/rsos.160061)), Dryad [doi:10.5061/dryad.53g73](https://doi.org/10.5061/dryad.53g73), CC0 1.0. As noted in [LITERATURE.md](../../LITERATURE.md), this 0.60 MB workbook had not previously been opened in the repository because the Dryad API download endpoint requires a bearer token (`HTTP 401`), and `LITERATURE.md` explicitly warned to compare it against [S01](../../SOURCES.md#s01-dominica-dialogues) before treating it as new data. The official Dryad-curated Zenodo mirror ([record 5009858](https://zenodo.org/records/5009858), CC0 1.0) serves the exact same file (matching Dryad API v2 byte size `596,441` and MD5 `8c01265a3b281616e7adade9bab17efa`).

### Strictly What Was Inspected Before This Commit

Before freezing this plan, ONLY the following non-outcome metadata were inspected:
- Dryad v2 and Zenodo `5009858` API metadata, file sizes, MD5, and SHA-256 checksums of the four external input files.
- Workbook sheet names, XML row counts, column headers, cell emptiness/zero schema (masking all non-zero ICI magnitudes), and non-ICI categorical distributions (`typeName`, `Unit`) of the Gero et al. (2016) workbook.
- Non-ICI schema and categorical metadata (`Clan`, `Unit`, `UnitNum`, `Date` year counts, `SGUnit`, `SGUnitNum`, `LocName`, `Year`) of `S01` and `S28V`, plus line-number ranges of [tools/coda-pairs.csv](../../tools/coda-pairs.md).

**Zero** ICI values were read, **zero** row-to-row ICI matches were computed, and **zero** `T-5076`, `#5649`, or `W01` scores or eligibility counts were calculated before committing this file.

### Pre-Scoring Schema Observations

1. **Gero et al. (2016) workbook (`ICI data` sheet):** Contains two sheets: `Pivot of Coda Types` (33 XML summary rows) and `ICI data` (header + `4,930` data rows, 12 columns: `codaNUM`, `ICI1`..`ICI9`, `typeName`, `Unit`).
2. **Missing temporal and geographic columns:** `ICI data` contains **no** `Date`, `Year`, `Month`, `Day`, `Region`, `REC`, `Duration`, or `Clan` columns. Trailing unused `ICI` slots are stored as literal `"0"`.
3. **Structural 10-click ceiling:** Because the workbook has exactly 9 interval columns (`ICI1`..`ICI9`), no row can exceed 10 clicks (`max_clicks <= 10`). As established in [the ending guide](../../theories/current/ending-guide.md), tables capped at 10 clicks cannot produce a `W01` miss.
4. **Unit-count alignment with `S01` (2005-2012):** `ICI data` has 11 `Unit` values (`1`..`11`) whose row counts (`273, 336, 1207, 511, 296, 302, 382, 279, 530, 388, 426`; total `4,930`) match the 11 social units of `S01` `DominicaCodas.csv` in years 2005-2012 (`codaNUM2018` `1`..`4930`, 83 dates, total `4,930`) bijectively:
   - `EC1` ([S358G](../../SOURCES.md#s358g-unit-labels)): `1 -> A (273)`, `2 -> D (336)`, `3 -> F (1207)`, `4 -> J (511)`, `5 -> N (296)`, `6 -> R (302)`, `7 -> T (382)`, `8 -> U (279)`, `9 -> V (530)`.
   - `EC2` ([S358G](../../SOURCES.md#s358g-unit-labels)): `10 -> P (388)`, `11 -> K (426)`.
   - Meanwhile, categorical counts of `typeName` in Gero (2016) differ visibly from `CodaType` in `S01` 2005-2012 (for example, `5 1+1+3` has `1,504` rows in Gero 2016 vs `1,444` in `S01`; `5 NOISE` has `126` vs `193` `5-NOISE`). Module A will determine whether the actual ICI vectors are 100% duplicates of `S01`/`S28V` or contain novel codas, and will quantify any coda-type reclassification drift on overlapping rows.

## 2. Pinned External Inputs and Pre-Parse Integrity Rules

All external workbooks and CSVs remain strictly outside Git in the directory specified by `WHALES_DATA_DIR` (or `--data-dir`). Both `analyze.py` and the independent `recount.py` must verify exact byte size and SHA-256 of every external input file **strictly before parsing**; `recount.py` must additionally verify the SHA-256 of this frozen `plan.md` and `manifest.csv` **strictly before parsing** either file.

| Input ID | Source | Filename (external to Git) | License | Bytes | SHA-256 |
| :--- | :--- | :--- | :--- | ---: | :--- |
| `GERO2016` | Dryad `10.5061/dryad.53g73` / Zenodo `5009858` (MD5 `8c01265a3b281616e7adade9bab17efa`) | `ICI data from Gero et al 2016 Socially segregated sympatric sperm whales clans in RSOS.xlsx` | CC0 1.0 | 596,441 | `c7061951c06aefeb19e14c55660b0dc12a76739fb524f06d7fbbb0d51feae61c` |
| `S01_DC` | [S01](../../SOURCES.md#s01-dominica-dialogues) (`7228c8ee` / Zenodo `10817697`) | `DominicaCodas.csv` | CC BY 4.0 (Zenodo) | 747,518 | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` |
| `S01_DLG` | [S01](../../SOURCES.md#s01-dominica-dialogues) (`7228c8ee`) | `sperm-whale-dialogues.csv` | See `SOURCES.md` | 500,380 | `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2` |
| `S28V` | [S28V](../../SOURCES.md#s28v-caribbean-repertoires) (Figshare `19732274.v1`, sheets `FULL` and `less 25`) | `rsos211737_si_002.xlsx` | CC BY 4.0 | 7,789,337 | `0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8` |

### Implementation Hygiene Requirements

- Pure Python 3.11+ standard library only (`zipfile` + `xml.etree.ElementTree` for `.xlsx`; zero third-party packages). Include a 2-line pure-Python fallback for `math.sumprod` when unavailable on Python 3.11.
- Zero `assert` statements for validation or self-tests (all checks raise explicit exceptions so they remain fully enforced under `python3 -O`).
- Symmetrical rejection of non-finite floats (`nan`, `+inf`, `-inf`) both on input parsing and before formatting any output record; preserve literal `NA` only for mathematically undefined, ineligible, or underpowered summary fields.
- Zero shared code or cross-imports between `analyze.py` and `recount.py`.

## 3. Module A: Census, Anomaly Audit, and Strict Deduplication

### 3.1 Parsing and Internal Integrity Checks on `GERO2016`

Read sheet `ICI data` in XML row order (`4,930` data rows). For each row:
1. Parse `codaNUM` as an exact positive integer (verify 4,930 unique IDs `1..4930`), `Unit` as stripped string (`1`..`11`), and `typeName` as stripped string. Extract `n_type` from the leading integer token of `typeName` and normalized `type_label` from the remainder after stripping spaces.
2. Parse `ICI1`..`ICI9` as finite floats (reject any `nan`/`inf` or unparseable token).
3. Record exact row-level integrity flags:
   - `negative_ici_rows`: any `ICI_k < 0`.
   - `interior_zero_rows`: any `ICI_k == 0` followed by `ICI_j > 0` (`j > k`).
   - `sub_15ms_rows`: any positive active gap `0 < ICI_k < 0.015` s.
   - `nclicks_typename_mismatch_rows`: active click count `n_clicks = len(active_gaps) + 1` differs from `n_type` (where `active_gaps` are all positive ICIs in `ICI1..ICI9` when no interior zero exists).
   - `native_date_missing_rows`: count of rows lacking a native calendar date (`4,930`).
   - `cv_pop_lt_5pct_rows`: for rows with `n_clicks >= 3` and no interior zero, population coefficient of variation `CV_pop = sqrt(mean((g - mean(g))^2)) / mean(g) < 0.05`. Reported overall, by clan (`EC1` vs `EC2`), and split by regular vs non-regular `typeName` as an integrity diagnostic ONLY (never used to drop rows from `T-5076` or `#5649`).
   - `max_ge_2p6_min_rows`: diagnostic count of rows with `n_clicks >= 3` and `max(active_gaps) >= 2.6 * min(active_gaps)` (explicitly **not** filtered out; `max_min_filter_applied = false`).
4. Internal duplicate audit inside `GERO2016`:
   - Exact within-unit duplicates: repeated `(Unit, n_clicks, tuple(round(g, 6) for g in active_gaps))`.
   - Exact cross-unit duplicates: repeated `(n_clicks, tuple(round(g, 6) for g in active_gaps))` across all rows.
   - Within-unit near-copies: rows with identical `(Unit, n_clicks)` where `max_k |a_k - b_k| < 0.002` s relative to an earlier kept row in file order.

### 3.2 Strict Cross-Catalogue Matching Against `S01` and `S28V`

Parse every row of `S01_DC` (`8,719` rows; canonical ISO dates from `dd/mm/yyyy` and `dd-mm-yyyy`; active gaps `ICI1..ICI(nClicks-1)`), `S01_DLG` (`3,840` rows; active gaps `ICI1..ICI(nClicks-1)`), and `S28V` (`FULL` sheet `18,063` data rows with `NumClicks` at col 12 and `ICI1..ICI40` at cols 14..53; plus headerless `less 25` sheet `407` data rows with `NumClicks` at col 11 and `ICI1..ICI40` at cols 13..52).

Perform three nested, fully deterministic overlap checks:
1. **Direct ID alignment (`GERO2016` `codaNUM` vs `S01_DC` `codaNUM2018`):** For every row with `codaNUM` present in `S01_DC`, test whether `n_clicks` matches, the `Unit -> (Clan, Unit)` bijection holds, and `max_k |g_k^Gero - g_k^S01|` is within `1e-9` s, `1e-6` s, and `1e-4` s. Report the exact maximum absolute ICI discrepancy across aligned rows.
2. **Order-independent 1-to-1 multiset matching (`round6`, `tol = 1e-6` s):** Match `GERO2016` rows 1-to-1 (respecting multiplicity, not mere set membership) on `(n_clicks, tuple(round(g, 6) for g in active_gaps))` against:
   - `S01_DC` (2005-2012 subset, 2014-2016 subset, and all rows),
   - `S01_DLG`,
   - `S28V` (`FULL`, `less 25`, and combined, recording matched `LocName` and `Year` counts),
   - Union of `S01_DC`, `S01_DLG`, and `S28V`.
   Also report set-membership match counts for transparency.
3. **Residual tolerance matching (`1e-4` s = 0.1 ms, and `2e-3` s = 2 ms):** For any `GERO2016` row still unmatched at `1e-6` s, search unused reference rows with identical `n_clicks` and greedily assign closest matches in ascending `(max_abs_diff, ref_row_index)` order so float-formatting drift between XML and CSV cannot masquerade as novel data.

### 3.3 Strict Three-Way Partition of All 4,930 Rows

A `GERO2016` unit `u in {1..11}` is classified as a **verified Dominica S01 unit** if at least `90%` of its rows match `S01_DC` within `1e-4` s under a single unique `S01_DC` `(Clan, Unit)`. Every `GERO2016` row is then assigned to exactly one mutually exclusive partition:
- **`DOMINICA_OVERLAP`**: row in a verified Dominica unit that matches `S01_DC`, `S01_DLG`, or `S28V` (Dominica/Caribbean/blank `LocName` with matching `SGUnit`) 1-to-1 within `1e-4` s. Inherited ISO `Date` and `Clan` come from the unique direct `codaNUM == codaNUM2018` match in `S01_DC` (if any row matches `S01_DC` only via multiset, tie-break by ascending `codaNUM2018` and record `ambiguous_date_matches`).
- **`DOMINICA_NEW_OR_UNMATCHED`**: row in a verified Dominica unit not matched 1-to-1 to `S01` or `S28V` within `1e-4` s.
- **`NON_DOMINICA_NOVEL`**: row in a unit NOT verified as a Dominica `S01` unit and not matched to `S01` or `S28V` Dominica within `1e-4` s.

### 3.4 Coda-Type Reclassification Audit (`typeName` vs `S01` `CodaType`)

On all `DOMINICA_OVERLAP` rows uniquely paired to `S01_DC`, compare normalized `GERO2016` `type_label` against `S01_DC` `CodaType` (case-insensitive exact match, noise-to-named and named-to-noise flips, and top reclassification pairs).

## 4. Module B: Opening-Gap Predictability (`T-5076`)

Exact implementation following [T-5076](../first-gap-duration-predictability/plan.md) and [#5492](../watkins-opening-gap-test/plan.md):

1. **Row eligibility:** `4 <= n_clicks <= 10`, zero interior zeros, every active gap `ICI_1 .. ICI_{n-1}` finite and `>= 0.015` s. `Duration = sum(ICI_1 .. ICI_{n-1})`, `Dur_rem = sum(ICI_2 .. ICI_{n-1})`, `x = ln(ICI_1)`, `y = ln(Dur_rem)`. Deduplicate exact copies by keeping the first row per `(cluster_id, n_clicks, tuple(round(g, 6) for g in active_gaps))`. **No `max < 2.6 * min` filter is applied (`max_min_filter_applied = false`).**
2. **Cohorts and clustering units (never by row!):**
   - Primary clean test: `NON_DOMINICA_NOVEL` (overall and per-clan/unit if non-empty; clustered by native Date if available else `Unit`).
   - Secondary clean check: `DOMINICA_NEW_OR_UNMATCHED` (if non-empty; clustered by `Unit`).
   - Descriptive controls on spent `S01` recordings (strictly labelled as spent controls, never independent transfer):
     - `DOMINICA_OVERLAP_ALL` (clustered by inherited `S01_DC` ISO `Date`),
     - `DOMINICA_OVERLAP_EC1` (Units `1..9`, clustered by inherited `S01_DC` ISO `Date`),
     - `DOMINICA_OVERLAP_EC2` (Units `10..11`, clustered by inherited `S01_DC` ISO `Date`),
     - `DOMINICA_OVERLAP_NATIVE_UNIT` (all `DOMINICA_OVERLAP`, clustered by native `Unit` `1..11` without `S01_DC` date inheritance).
3. **Within-`(cluster, n_clicks)` statistics:** Retain cells `(c, n)` with `k >= 2` codas; center `x` and `y` inside each cell and sum `(Sxx_c, Syy_c, Sxy_c, n_c)` by cluster `c`. Pooled `r = sum(Sxy_c) / sqrt(sum(Sxx_c) * sum(Syy_c))` and `beta = sum(Sxy_c) / sum(Sxx_c)` when `sum(Sxx_c) > 1e-12` and `sum(Syy_c) > 1e-12`, else `NA`.
4. **Leave-One-Cluster-Out `R^2_LODO` (explicit zero-variance rule):**
   - Hold out each cluster `c_hold` in sorted order.
   - From training clusters `c != c_hold`, compute pooled within-`(c, n)` `tr_sxx` and `tr_sxy` over training cells with `k >= 2`.
   - **Zero-variance rule:** If `tr_sxx <= 1e-12`, **skip `c_hold` entirely** (do not impute `beta = 0` and do not include `c_hold` in `SSE_0`, `SSE_1`, or `n_scored`; record `lodo_skipped_zero_var_clusters`).
   - Otherwise set `beta_tr = tr_sxy / tr_sxx`. For each `n` with `n_train(n) >= 2` total training codas across all training clusters (including singleton cells in the training means, matching `#5492`), compute `ax_n, ay_n`. Score every held-out coda in `c_hold` with qualifying `n`: `e0 = y - ay_n` and `e1 = y - (ay_n + beta_tr * (x - ax_n))`. Accumulate per-cluster `(e0_c, e1_c)` and total `R^2_LODO = 1 - sum(e1_c) / sum(e0_c)` when `sum(e0_c) > 1e-12`, else `NA`.
   - Also compute unconditioned within-cluster `r_uncond`, `R^2_LODO,uncond` (without `n_clicks`, skipping `c_hold` if `tr_n < 2` or `tr_sxx <= 1e-12`), and within-cluster `r(ln(ICI_1), ln(n_clicks - 1))`.
5. **Clustered uncertainty and sensitivities:**
   - Cluster-bootstrap 95% CIs (`B = 2,000`, `random.Random(20270102)`, restarted per cohort, resampling clusters with replacement, linear interpolation at quantiles `0.025` and `0.975`; degenerate draws dropped and valid draw count reported) for `r`, `R^2_LODO` (resampling per-cluster `(e0_c, e1_c)`), and `r_uncond`.
   - Within-cell permutation test (`P = 1,999`, `random.Random(20270103)`, restarted per cohort, cells in sorted `(cluster, n)` order, codas in file order): `p_perm = (1 + count(|r_perm| >= |r_obs| - 1e-12)) / 2000`.
   - Largest-cluster drop sensitivity (removing the single cluster with the most eligible codas, earliest lexicographically on tie).
6. **Qualification and numeric bars (matching `#5492`):**
   - Qualifies if `n_usable_clusters >= 8` (clusters with `Sxx_c > 1e-12` in `k >= 2` cells) AND `codas_in_usable_clusters >= 300`.
   - Numeric pass bars: `r >= 0.3302` AND `R^2_LODO >= 0.0493`.

## 5. Module C: Within-Rhythm and Within-Type Opening-Gap Test (`#5649`)

### 5.1 Module C1: Exact `#5649` Five-Click Rhythm Bands with Besag-Clifford Selection-Matched Null

Following [#5649](../opening-gap-one-rhythm/plan.md):
1. **Subset:** Eligible 5-click codas (`n_clicks == 5`, 4 active gaps each strictly `> 0.015` s, zero interior zeros), deduplicated by first occurrence per `(cluster_id, round6_gaps)`. Also report sensitivity under `#5649`'s `< 0.002` s within-cluster near-copy screen.
2. **Rhythm bands:** `z = ln((g1 + g2) / (g3 + g4))` with exact edges:
   - `left`: `-0.12 <= z < 0.12`
   - `middle`: `0.20 <= z < 0.44`
   - `right`: `0.52 <= z < 0.76`
   - `outside`: all other 5-click codas (no rhythm verdict).
3. **Qualification per band:** At least `8` clusters with `Sxx_c > 1e-12` (differing `g1` in cells of `>= 2`) AND at least `100` codas in those clusters.
4. **Estimands:** Held-cluster `R^2_LODO` (with the explicit zero-variance skip rule: skip `c_hold` if training count `< 2` or training `Sxx <= 1e-12`) and within-cluster `r`.
5. **Exact Besag-Clifford (1989) parallel selection-matched null (pure stdlib):**
   - One **sweep**: iterate clusters in sorted order; copy member indices of the cluster in deterministic file order; call `rng.shuffle(order)`; pair `(order[0], order[1]), (order[2], order[3]), ...`; for each pair `(i, j)`, draw `rng.random() < 0.5`; if true and swapping tails `(g2, g3, g4)` keeps BOTH codas inside `[exp(lo), exp(hi))` (and, in duration-split sub-tests, on the same side of the median duration cut), execute the swap.
   - Run `50` sweeps from observed state to state `Z`; from `Z`, run `N = 999` independent chains of `50` sweeps (`random.Random(20270112)` for `left`, `20270113` for `middle`, `20270114` for `right`, restarted per cohort).
   - `p_BC = (1 + count(R^2_null >= R^2_obs - 1e-12)) / 1000`.
   - Report `R^2_obs`, `null_R2_median`, `null_R2_p95`, `R^2_excess = R^2_obs - null_R2_median`, `r_obs`, `null_r_median`, `swaps_made_of_offered`, `p_BC`, cluster-bootstrap 95% CIs (`B = 2,000`, `random.Random(20270115)`, linear percentiles), largest-cluster drop sensitivity, and `200`-sweep sensitivity (`N = 499` chains, seed `+ 1000`).
6. **Pre-committed speed-confound guard (incorporating `#5649` lesson):** Within every qualifying band, split at the band's exact median total duration into `lower_half` (`dur <= med`) and `upper_half` (`dur > med`), re-running `R^2_LODO`, `r`, and the Besag-Clifford null (`50` sweeps, `N = 999`, seed `+ 2000` / `+ 3000`) with the duration-half constraint enforced inside the swap admissibility check.
7. **Band-alone decomposition:** On all 5-click codas of each cohort, compute held-cluster `R^2` against one training mean for `band_mean` (treating `outside` as a 4th band), `first_gap`, `band_mean_plus_first_gap`, and `first_gap_over_band_mean`.
8. **Cohorts:** `NON_DOMINICA_NOVEL` (primary clean test if present), plus `DOMINICA_OVERLAP_ALL`, `DOMINICA_OVERLAP_EC1`, and `DOMINICA_OVERLAP_EC2` (clustered by inherited `S01_DC` `Date`) as descriptive controls on spent recordings.
9. **Band-level pass bars:**
   - `#5649` bar: `p_BC <= 0.05` AND `R^2_obs >= 0.0493`.
   - Stricter excess-over-selection bar (addressing `#5649`'s post-hoc note): `p_BC <= 0.05` AND `R^2_excess = R^2_obs - null_R2_median >= 0.0493`.

### 5.2 Module C2: Within-`typeName` Conditioning Across 4-10 Clicks and Type-Reclassification Sensitivity

1. Exclude noise/unclassified labels (`type_label.lower()` in `{"", "noise", "699", "na", "#n/a", "nan", "unk", "unknown", "?"}` or containing `"noise"`).
2. Compute pooled within-`(cluster, typeName)` `r`, `beta`, cluster-bootstrap 95% CI (`B = 2,000`, `random.Random(20270116)`), within-cell permutation `p_perm` (`P = 1,999`, `random.Random(20270117)`), and LODO `R^2` (using `(cluster, typeName)` means for types with `n_train >= 2` and skipping held-out clusters with `tr_sxx <= 1e-12`).
3. Compute individual per-type `r`, `p_perm`, and `R^2_LODO` for every non-noise `typeName` having `>= 8` usable clusters and `>= 100` codas in `k >= 2` cells.
4. On `DOMINICA_OVERLAP_ALL`, `DOMINICA_OVERLAP_EC1`, and `DOMINICA_OVERLAP_EC2`, repeat the pooled within-type computation using `S01_DC` `CodaType` to measure sensitivity to the 2016 vs 2018/2024 OPTICSxi reclassification.
5. **Caveat:** Because `typeName` and `CodaType` are defined from relative ICI vectors, plain within-type permutations do not condition on type-membership selection. Module C1 (Besag-Clifford selection-matched bands) is therefore the primary selection-controlled rhythm test, while Module C2 provides the named-type companion and reclassification check.

## 6. Module D: `W01` Applicability and Power Audit

Following [W01](../../discoveries/closing.md) and [the ending guide](../../theories/current/ending-guide.md):
1. Record structural click-count ceiling (`max_ici_columns`, `structural_max_clicks = max_ici_columns + 1`, and count of rows with `n_clicks >= 12` where a `W01` miss is algebraically possible).
2. Across each partition (`NON_DOMINICA_NOVEL`, `DOMINICA_NEW_OR_UNMATCHED`, `DOMINICA_OVERLAP`), count:
   - rows with `n_clicks >= 9` and all `ICI_1 .. ICI_8 >= 0.015` s;
   - diagnostic count with simple mean opening pace `mean(ICI_1 .. ICI_8) <= 0.060` s;
   - exact canonical `W01` opening-screen eligible rows (`ICI_1 .. ICI_8 >= 0.015` s, `ICI_1, ICI_2 <= 0.230` s, 6-gap median opening pace per `discoveries/closing.md` in `[0.030, 0.060]` s);
   - triggered forecasts (first gap `>= 0.100` s from `ICI_8` onward), hits (`remaining_clicks <= 2`), misses (`remaining_clicks >= 3`), and matched same-date peers (up to 3 peers on the same date passing `W01` screen, reaching trigger click with elapsed time within `100` ms, opening pace within `10` ms, and no gap `>= 100` ms from `ICI_8` through trigger click, ranked by `|elapsed_diff| + 4 * |pace_diff|`).
3. **Verdict rule for Module D:**
   - **`STRUCTURALLY_INELIGIBLE_10_CLICK_CAP`**: `structural_max_clicks <= 10` (or `0` rows with `n_clicks >= 12`, making a miss algebraically impossible).
   - **`UNDERPOWERED`**: `>= 12`-click rows exist, but fewer than `20` matched forecasts on novel dates or fewer than `4` independent novel dates with matched forecasts (matching [#1680](../w01-watkins-gap/README.md) and [the ending guide](../../theories/current/ending-guide.md)).
   - Otherwise report matched forecast excess over peers with date-clustered 95% CI.

## 7. Pre-Committed Verdict Decision Matrix

Every verdict below is determined strictly by the rules fixed in this commit:

1. **Module A (Overlap / Novelty Verdict):**
   - `COMPLETE_OVERLAP_WITH_S01_2005_2012`: `NON_DOMINICA_NOVEL == 0` AND `DOMINICA_NEW_OR_UNMATCHED == 0` (all `4,930` rows matched 1-to-1 within `1e-4` s to `S01`/`S28V` Dominica).
   - `PARTIAL_OVERLAP_WITH_RESIDUAL`: `NON_DOMINICA_NOVEL == 0` AND `DOMINICA_NEW_OR_UNMATCHED > 0`.
   - `CONTAINS_NOVEL_NON_DOMINICA_COHORTS`: `NON_DOMINICA_NOVEL > 0`.
2. **Primary Clean Transfer Verdict (Modules B and C on `NON_DOMINICA_NOVEL`):**
   - `NO_NOVEL_TRANSFER_SAMPLE`: `NON_DOMINICA_NOVEL == 0` (zero novel non-Dominica / non-`S01` codas exist in `GERO2016`; Modules B and C on `DOMINICA_OVERLAP` are reported solely as descriptive controls on spent `S01` 2005-2012 recordings).
   - `UNDERPOWERED_NOVEL_SAMPLE`: `NON_DOMINICA_NOVEL > 0` but neither Module B (`>= 8` usable clusters and `>= 300` codas) nor any Module C1 band (`>= 8` usable clusters and `>= 100` codas) qualifies.
   - `CLEAN_TRANSFER_PASS`: `NON_DOMINICA_NOVEL` qualifies and passes Module B (`r >= 0.3302` and `R^2_LODO >= 0.0493`) AND in Module C1 at least one qualifying band meets `p_BC <= 0.05`, `R^2_obs >= 0.0493`, and `R^2_excess >= 0.0493` (and if any qualifying band fails, report band by band).
   - `CLEAN_TRANSFER_MIXED_OR_FAIL`: `NON_DOMINICA_NOVEL` qualifies in Module B or C1 but does not meet `CLEAN_TRANSFER_PASS`.
3. **Module D (`W01`) Verdict:** `STRUCTURALLY_INELIGIBLE_10_CLICK_CAP`, `UNDERPOWERED`, or matched-peer outcome as defined in Section 6.

## 8. Strongest Rival Explanations and Scope Limits

- **Complete reuse of spent recordings:** If Module A shows that `GERO2016` is 100% the 2005-2012 Dominica `S01` dataset, then any positive `T-5076` or `#5649` score on `DOMINICA_OVERLAP` is an audit of spent recordings (already inside `S01_EC1` and `S01_EC2` of `T-5076`) and contributes zero new independent biological evidence.
- **Missing native dates:** Without inheriting dates from `S01`, `GERO2016` cannot separate encounter days from long-term social-unit mixtures (`11` units spanning 8 years).
- **One speed per coda vs rhythm mixture:** Even inside a 5-click rhythm band, a coda produced faster or slower as a whole produces positive `r` and `R^2_LODO`, and a band constrains only one half-ratio rather than a unique rhythm template.
- **Shared second click:** Measurement error on click 2 shifts `ICI_1` and `Dur_rem` in opposite directions, attenuating positive coupling.
- Nothing in this study makes listener, semantic, or causal claims, nor alters any discovery row.

## 9. Replay and Verification Contract

After freezing this plan in commit C1, commit C2 will add only `manifest.csv` (Unix LF), `analyze.py`, `recount.py`, `summary.txt`, and `results.md` inside `experiments/gero2016-atlantic-clans/` (touching zero shared ledgers). Verification commands (stdlib-only, quiet single-threaded execution):
- `python3 -O -I -B experiments/gero2016-atlantic-clans/analyze.py --self-test`
- `python3 -O -I -B experiments/gero2016-atlantic-clans/recount.py --self-test`
- `WHALES_DATA_DIR=<cache_dir> python3 -O -I -B experiments/gero2016-atlantic-clans/analyze.py --no-write`
- `WHALES_DATA_DIR=<cache_dir> python3 -O -I -B experiments/gero2016-atlantic-clans/recount.py` (verifying 100% of lines in `summary.txt` with 0 skipped and 0 mismatches)
- `python3 -I tools/check_pr_hygiene.py --base origin/main`
- `python3 -I tools/check_replays.py --base origin/main`
- `python3 -I tools/check_whale_guides.py`
- `python3 -I tools/check_guide_numbers.py --accepted --note-numbers`
