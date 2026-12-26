# Pre-Registered Plan: Within-Whale and Matched-Type Retrospective Length-Conditioned Closing-Gap Scaling

**Track:** T6 follow-up to [T-1291](../../theories/failed/opening-tempo-closing.md) (`#1291`), [T-1377](../../theories/failed/raw-final-gap-within-type.md) (`#1377`), and `#2850`  
**Owner:** `@lebedevilya`  
**Date:** 2026-12-25  
**Status:** Frozen pre-registration (committed before writing or running any scoring code)

---

## 1. Scientific Question and Scope Framing

### Question
Within a known coda length (`4 <= nClicks <= 10`), matched coda type, and (where available) single identified whale (`IDN > 0`), does a coda's strictly disjoint opening tempo `x_open = ln(mean(ICI_1 .. ICI_{m-2}))` predict its raw closing inter-click interval `y = ln(ICI_m)` (where `m = nClicks - 1`) out-of-sample across held-out recording dates?

### Explicit Scope & Limitations (Pre-Specified)
1. **Retrospective, length-conditioned reanalysis:** Both the gap index `m = nClicks - 1` (which partitions `ICI_1..ICI_{m-2}` from the skipped penultimate gap `ICI_{m-1}` and target `ICI_m`) and the published coda type (`guy_coda_type` in `S19A`, `CodaType` in `S01`) depend on the completed coda. This is **not** an online causal prefix forecast.
2. **Familiar, overlapping catalogues (no independent replication):** Both `S19A` (2014–2016 Dominica DTAG focal codas) and `S01` (2005–2018 Dominica codas) are familiar catalogues previously analyzed in this repository, and `S19A` overlaps `S01` in Dominica recordings. Agreement across `S19A` and `S01` therefore tests within-whale vs. catalogue-level consistency rather than independent-population replication.
3. **Zero listener / translation claim:** This analysis examines within-coda temporal structure of single callers only and makes no claim about recipient response, turn-taking, or semantic meaning. `README.md` discovery table and `assets/progress.json` are not modified by this study.
4. **Strongest competing explanation:** Residual within-type coda-length/subtype heterogeneity, cross-tag duplicate inflation in `S19A`, or recording-day tempo drift could generate an apparent opening-to-closing slope even without genuine within-`(date, cell)` coupling between opening tempo and the final gap. We directly guard against these via (a) matching on `(IDN, type)` or `type`, (b) strict cross-tag deduplication on `S19A` using tag-day `Tag[:-1]` (plus drop-both-duplicates and drop-`sw133b` sensitivities), (c) leave-one-date-out (LODO) evaluation, (d) date-cluster refit bootstrapping for `beta`, and (e) a 199-draw within-`(date, cell)` last-gap shuffle null.

---

## 2. Pinned Inputs and Deterministic Hygiene Rules

No source rows are committed to Git. Both CSVs are read from outside the checkout and verified by SHA-256 before scoring:

1. **S19A (`dswp-2014-2016-retagged-maor-2025.csv`)** — [SOURCES.md#s19a-retagged-deployment](../../SOURCES.md#s19a-retagged-deployment)
   - Expected SHA-256: `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`
   - Columns read: `Tag`, `Date`, `Focal`, `IDN`, `nClicks`, `ICI1`–`ICI9`, `guy_coda_type`.
   - **Date normalization:** Strip whitespace; replace Hebrew month names (`ינואר`→`01`, `פברואר`→`02`, `מרץ`→`03`, `אפריל`→`04`, `מאי`→`05`, `יוני`→`06`, `יולי`→`07`, `אוגוסט`→`08`, `ספטמבר`→`09`, `אוקטובר`→`10`, `נובמבר`→`11`, `דצמבר`→`12`); replace `/` with `-`; parse `dd-mm-yyyy` (or ISO `yyyy-mm-dd` if present) to canonical `yyyy-mm-dd`. Exclude rows with unparseable dates.
   - **Tag-day key for cross-tag dedup:** `tag_day = Tag[:-1]` if `len(Tag) >= 2 and Tag[-1].isalpha()` else `Tag` (matching `tools/check_corpus_hygiene.py`). Never rely on raw `Date` strings for cross-tag dedup.
   - **Cross-tag duplicate detection (`DUP_TOL_S = 0.002` s):** Among all rows passing `Focal == 1.0`, valid canonical date, `4 <= nClicks <= 10`, all `m = nClicks - 1` ICIs finite and `>= 0.015` s, and classified `guy_coda_type`, two rows `(i, j)` with `Tag_i != Tag_j`, `tag_day_i == tag_day_j`, and `nClicks_i == nClicks_j` form a cross-tag duplicate pair if `max(|ICI_k^(i) - ICI_k^(j)| for k = 1..m) <= 0.002` s.
     - **Keep-one dedup:** Build connected components of duplicate pairs; within each component, retain only the row with the smallest 1-based CSV row index.
     - **Drop-both dedup:** Exclude every row participating in any cross-tag duplicate pair.
   - **Focal & IDN parsing:** Parse `Focal` as float; require `Focal == 1.0`. Parse `IDN` as float; require finite, integer-valued (`abs(v - round(v)) < 1e-9`), and `int(round(v)) > 0`.
   - **Type filter:** `type = guy_coda_type.strip()`. Exclude unclassified/noise labels where `type.lower()` is in `{"", "noise", "-noise", "i", "na", "#n/a"}` or ends with `"-noise"`.

2. **S01 (`DominicaCodas.csv`)** — [SOURCES.md#s01-dominica-dialogues](../../SOURCES.md#s01-dominica-dialogues)
   - Expected SHA-256: `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`
   - Columns read: `Date`, `nClicks`, `ICI1`–`ICI9`, `CodaType`, `Clan`, `IDN`.
   - **Date normalization:** Strip whitespace; replace `/` with `-`; parse `dd-mm-yyyy` (handles mixed `dd/mm/yyyy` and `dd-mm-yyyy` dates) to canonical `yyyy-mm-dd`. Exclude rows with unparseable dates.
   - **Type filter:** `type = CodaType.strip()`. Exclude unclassified/noise labels where `type.lower()` is in `{"", "noise", "-noise", "i", "na", "#n/a"}` or ends with `"-noise"` (excluding all `*-NOISE` labels).
   - **IDN parsing:** Parse `IDN` as float; require finite, integer-valued, and `> 0` for the named-whale subset.

3. **Shared ICI & Variable Definitions:**
   - Eligible click count: integer `nClicks` with `4 <= nClicks <= 10`, giving `m = nClicks - 1` gaps (`3 <= m <= 9`).
   - Gap floor: every `ICI_1 .. ICI_m` must be a finite float `>= 0.015` s (`MIN_GAP_S = 0.015`).
   - Target: `y = ln(ICI_m)` (natural logarithm of the final gap).
   - Strictly disjoint opening predictor: `x_open = ln(mean(ICI_1 .. ICI_{m-2}))` (natural logarithm of the arithmetic mean of the first `m - 2` gaps, omitting both the adjacent penultimate gap `ICI_{m-1}` and the target `ICI_m`).

---

## 3. Six Pre-Registered Subsets

| Subset ID | Role | Source | Filter | Cell Key |
| --- | --- | --- | --- | --- |
| `S19A_FOCAL_BY_IDN_TYPE` | **Primary** | `S19A` | `Focal == 1`, `IDN > 0`, classified `guy_coda_type`, cross-tag keep-one dedup | `(IDN, guy_coda_type)` |
| `S19A_FOCAL_DROP_BOTH_DUPS` | Sensitivity | `S19A` | Same as above, but cross-tag drop-all-participants dedup | `(IDN, guy_coda_type)` |
| `S19A_FOCAL_NO_SW133B` | Sensitivity | `S19A` | `Focal == 1`, `Tag.lower() != "sw133b"` (removed prior to dedup), `IDN > 0`, classified `guy_coda_type`, keep-one dedup | `(IDN, guy_coda_type)` |
| `S01_NAMED_BY_IDN_TYPE` | **Primary** | `S01` | `IDN > 0`, non-noise `CodaType` | `(IDN, CodaType)` |
| `S01_EC1_BY_TYPE` | Clan sensitivity | `S01` | `Clan == "EC1"`, non-noise `CodaType` (all `IDN >= 0`) | `CodaType` |
| `S01_EC2_BY_TYPE` | Clan sensitivity | `S01` | `Clan == "EC2"`, non-noise `CodaType` (all `IDN >= 0`) | `CodaType` |

---

## 4. Models, Cross-Validation, Uncertainty, and Null Test

All calculations are deterministic in Python 3.11+ standard library only.

### 4.1 Leave-One-Date-Out (LODO) Evaluation (`M0` vs `M1`)
- Group rows by canonical ISO date `d`.
- For each date `d`:
  - Training set `T_{-d}` = all rows in the subset with `date != d`.
  - Test set `E_d` = all rows in the subset with `date == d`.
  - Retain training cells `c` with `n_{c, -d} >= 2` (`MIN_TRAIN_CELL_N = 2`), and compute training cell means `xbar_{c, -d}` and `ybar_{c, -d}`.
  - Score every test row `i in E_d` whose cell `c(i)` has `n_{c(i), -d} >= 2` (other test rows abstain and are counted in abstentions). Dates with `0` scored test rows abstain from the equal-date average.
  - **Baseline `M0` (training cell mean):** `yhat_0(i) = ybar_{c(i), -d}`.
  - **Model `M1` (pooled within-cell OLS):** fit a single within-cell slope on `T_{-d}` across all training rows in cells with `n_{c, -d} >= 2`:
    ```
    beta_{-d} = sum (x_j - xbar_{c(j), -d}) * (y_j - ybar_{c(j), -d})
                / sum (x_j - xbar_{c(j), -d})^2
    ```
    (if denominator `<= 1e-12`, set `beta_{-d} = 0.0`). Predict `yhat_1(i) = ybar_{c(i), -d} + beta_{-d} * (x_i - xbar_{c(i), -d})`.
  - Per-date metrics: `MAE_0(d) = mean |y_i - yhat_0(i)|`, `MAE_1(d) = mean |y_i - yhat_1(i)|`, `Delta_MAE(d) = MAE_0(d) - MAE_1(d)` (positive = `M1` improves over `M0`).
- **Equal-date LODO summary:** `MAE_0 = mean_d MAE_0(d)`, `MAE_1 = mean_d MAE_1(d)`, `Delta_MAE = mean_d Delta_MAE(d)`, and `dates_won = count(Delta_MAE(d) > 0)`.

### 4.2 Uncertainty
1. **95% Date-Bootstrap CI for `Delta_MAE` (`B = 1000`, `random.Random(20261225)`):** Resample the sorted list of scored per-date `Delta_MAE(d)` values with replacement `1,000` times; compute the 2.5th and 97.5th percentiles via linear interpolation (`idx = p * (B - 1)`).
2. **Full-sample pooled within-cell OLS `beta` and 95% Date-Cluster Refit Bootstrap CI (`B = 1000`, `random.Random(20261225)`):**
   - Compute full-sample `beta` across all rows in cells with `n_c >= 2`.
   - For each bootstrap draw `b = 1..1000`, sample `|D|` dates with replacement from the sorted list `D` of all dates present in the subset, concatenate all rows from the sampled dates (with multiplicity), recompute cell means on cells with `>= 2` rows in the resampled dataset, and **refit `beta^{(b)}` from scratch** by pooled within-cell OLS. (Never resample fold slopes without refitting.) Report the 2.5th and 97.5th percentiles of `beta^{(b)}`.

### 4.3 199-Draw Within-`(date, cell)` Last-Gap Shuffle Null (`p_null`)
- Using `random.Random(20261226)`, for each draw `r = 1..199`:
  - Within every `(date, cell)` group containing `>= 2` rows, randomly permute the `y = ln(ICI_m)` values across rows while holding `x_open`, `date`, and `cell` fixed. (Singleton `(date, cell)` groups remain unchanged.)
  - Run the exact LODO `M0` vs `M1` pipeline to obtain `Delta_MAE_null^(r)`.
- One-sided upper-tail `p_null = (1 + count(Delta_MAE_null^(r) >= Delta_MAE_obs)) / 200`. Also report `null_mean`, `null_sd`, `null_p95`, and `excess_Delta_MAE = Delta_MAE_obs - null_mean`.

### 4.4 Per-Cell Slope Heterogeneity Summary
- For every cell `c` with `n_c >= 10` rows and `sum_c (x_i - xbar_c)^2 > 1e-8`, fit the cell-specific OLS slope `beta_c` and Pearson `r_c`.
- Report qualifying cell count, number and fraction with `beta_c > 0`, median, IQR (`Q25`, `Q75`), min, max, and a summary table of the largest and most extreme cells so sign reversals or counterexamples are visible.

---

## 5. Pre-Registered Verdict Rule

A **primary subset** (`S19A_FOCAL_BY_IDN_TYPE` or `S01_NAMED_BY_IDN_TYPE`) **PASSES** if and only if ALL of the following hold:
1. `Delta_MAE > 0` and its 95% date-bootstrap CI lower bound `> 0`.
2. Full-sample pooled within-cell `beta > 0` and its 95% date-cluster refit bootstrap CI lower bound `> 0`.
3. Within-`(date, cell)` last-gap shuffle null `p_null <= 0.025` (Bonferroni-adjusted for 2 primary subsets at `alpha = 0.05`).
4. For `S19A_FOCAL_BY_IDN_TYPE` additionally: both sensitivity guards (`S19A_FOCAL_DROP_BOTH_DUPS` and `S19A_FOCAL_NO_SW133B`) retain `Delta_MAE > 0` and `beta > 0`.

Overall verdict:
- **`REPLICATED_BOTH`**: Both `S19A_FOCAL_BY_IDN_TYPE` and `S01_NAMED_BY_IDN_TYPE` pass (report in `theories/current/opening-tempo-within-whale.md`, explicitly noting the Dominica overlap between `S19A` and `S01`).
- **`PARTIAL_ONE`**: Exactly one primary subset passes (report in `theories/current/opening-tempo-within-whale.md` with failure analysis for the other).
- **`NULL_BOTH`**: Neither primary subset passes (retire in `theories/failed/opening-tempo-within-whale.md`).

---

## 6. Verification Plan

1. `experiments/opening-tempo-within-whale/score.py`: stdlib-only script verifying input SHA-256 digests, running all 6 subsets, and writing `experiments/opening-tempo-within-whale/results.json`.
2. `experiments/opening-tempo-within-whale/check.py`: independent stdlib-only verifier with **zero imports from `score.py`**, re-parsing both CSVs from scratch, checking all row/date/cell counts, `MAE_0`, `MAE_1`, `Delta_MAE`, full-sample `beta`, and per-cell heterogeneity to `< 1e-9`, plus verifying bootstrap CIs and shuffle `p_null` with independent seeds to print `CHECK PASS`.
3. Report generated programmatically from `results.json` so every reported number matches the JSON artifact.
