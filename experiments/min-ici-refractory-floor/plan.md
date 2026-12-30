# Pre-Registered Plan: Minimum ICI Refractory Floor vs. Click-Count Compression Across Five Multi-Ocean Coda Catalogues

- **Status:** Pre-registered before any scoring or inspection of `min_ICI` distributions or slopes.
- **Framing:** Exploratory reanalysis of five familiar public sperm-whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). This study does not test a new encounter, listener response, or communication claim and does not change any discovery row or progress bar.
- **Data location:** External input directory `$D` (passed via `--data-dir`; never committed to git).

## 1. Scientific Question

Across five multi-ocean sperm-whale coda catalogues (`S02` Pacific 7 clans, `S782M` Mediterranean Balearic and Hellenic regions, `S01` Dominica `EC1`/`EC2`, `S03` Galápagos 2023, plus `S19A` Dominica DTAG focal validation), does the **minimum inter-click interval within a coda** (`min_ICI = min(ICI_1, ..., ICI_{n-1})`, analyzed on the log scale `ln(min_ICI)`):

1. **Sit at or above the i.i.d. order-statistic expectation** across click counts `nClicks = 4..10` (shrinking less than expected by order-statistic chance, consistent with a physiological refractory floor or positive within-coda gap correlation preventing arbitrarily short gaps), OR
2. **Compress systematically faster than expected by i.i.d. order-statistic chance** in longer codas?

### Why an Explicit Order-Statistic Control Is Required

Taking the minimum of `k = n - 1` random draws mechanically decreases with `k` even when the underlying gap distribution is completely invariant to click count `n`. A negative raw slope of `ln(min_ICI)` on `ln(n - 1)` is therefore confounded with pure order-statistic selection. To separate genuine click-count compression (or a refractory floor) from mechanical minimum-of-`k` scaling, the primary outcome subtracts the **exact within-cohort i.i.d. order-statistic expectation**:

$$\Delta_{\min, i} = \ln(\min(\text{ICI}_{i,1}, \dots, \text{ICI}_{i, n_i-1})) - E_{\text{iid}}\!\left[\ln\!\left(\min_{1 \le j \le n_i - 1} G_j\right)\right]$$

where $G_1, \dots, G_{n_i - 1}$ are drawn independently with replacement from the cohort's empirical pool of all valid gaps across retained `4 <= n <= 10` codas.

Let the cohort's empirical gap pool contain $M$ gaps taking distinct sorted values $v_1 < v_2 < \dots < v_U$ with counts $c_1, \dots, c_U$ ($\sum_u c_u = M$) and upper tail counts $S_u = \sum_{j \ge u} c_j$ ($S_{U+1} = 0$). Then for any $k = n - 1$, the exact order-statistic expectation is computed in closed form with zero Monte Carlo error:

$$E_{\text{iid}}(k) = \sum_{u=1}^{U} \ln(v_u) \left[ \left(\frac{S_u}{M}\right)^k - \left(\frac{S_{u+1}}{M}\right)^k \right].$$

Interpretation of the within-date slope $\beta$ of $\Delta_{\min}$ on $\ln(n - 1)$:
- $\beta < 0$: `min_ICI` shrinks **faster** with click count than expected from `n - 1` i.i.d. draws from the cohort's gap pool (click-count compression beyond order-statistic chance, overriding positive within-coda correlation).
- $\beta > 0$: `min_ICI` shrinks **less** with click count than expected from `n - 1` i.i.d. draws (consistent with a physiological refractory floor and/or positive within-coda gap correlation); raw `ln(min_ICI)` slope distinguishes a flat floor ($\beta_{\text{raw}} \approx 0$) from partial compression ($\beta_{\text{raw}} < 0$ but shallower than $E_{\text{iid}}$).
- $\beta \approx 0$ or inconsistent across cohorts: no consistent ocean-wide departure from the i.i.d. order-statistic baseline.

## 2. Pinned Inputs and SHA-256 Verification

All five CSV files are verified at runtime against their pinned SHA-256 digests before any row is parsed:

| Source ID | Relative path under `$D` | Pinned SHA-256 | Role |
| :--- | :--- | :--- | :--- |
| `S02` | `S02/pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | Primary (7 Pacific clans: `FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI`) |
| `S782M` | `S782M/data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | Primary (2 Mediterranean regions: `BAL`, `HEL`) |
| `S01` | `S01/DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | Primary (2 Caribbean clans: `EC1`, `EC2`) |
| `S03` | `S03/codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | Primary (1 cohort: `GAL2023`) |
| `S19A` | `S19A/dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | Separate DTAG focal validation (`S19A_FOCAL`; overlaps `S01`, NOT pooled into the 12-cohort meta-analysis) |

Cross-tag duplicate list: `tools/coda-pairs.csv` (in-repo, T-3074).

## 3. Cohort Definitions and Hygiene / Deduplication Rules

### Universal Row-Level Validity (`4 <= n <= 10`)
- Click count `n` must be an integer with `4 <= n <= 10`.
- Active gaps `ICI1 .. ICI_{n-1}` must all parse as finite positive floats with `ICI_j >= 0.015` s (`15 ms`; removes zero/negative/double-marked sub-15 ms artifacts documented in `tools/corpus-hygiene.md`).
- Valid calendar date required (canonicalized to `YYYY-MM-DD`, except `S19A` which groups by tag-day `Tag[:-1]` to avoid the Hebrew-month `Date` bug documented in `tools/corpus-hygiene.md`).

### Catalogue-Specific Hygiene and Deduplication
1. **`S02` (`pacific_coda_data.csv`):**
   - Keep rows with `clan_name` in `{FP, PALI, PO, REG, RI, SH, SI}` (drops `#N/A` and empty clan rows).
   - Require valid `YYYY-MM-DD` calendar date (drops the 36 malformed/1992-only dates).
   - Exact deduplication on `(date_iso, clan_name, n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.
2. **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
   - Keep rows with `loc` in `{BAL, HEL}` and `codacontam.strip().lower() == "clean"` (removes contaminated rows).
   - Exclude the 33 second-mark `codanum` values identified by T-3340 (`135..148, 278, 279, 1029, 1030, 1032..1038, 2976, 3090..3092, 3095, 3096, 5917, 6101`).
   - Canonical date from `(year, month, day)` validated as a calendar date.
   - Exact deduplication on `(date_iso, loc, n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence (removes any remaining exact duplicates, including the 19 exact-dup rows).
3. **`S01` (`DominicaCodas.csv`):**
   - Exclude all 1-indexed file lines flagged as second rows in `tools/coda-pairs.csv` for `table == "DominicaCodas"` using the T-3074 rule `behind(r) = int(r["click_twice"]) or max(int(r["line"]), int(r["other_line"]))`.
   - Keep rows with `Clan` in `{EC1, EC2}` and exclude unclassified `*-NOISE` rows (`CodaType.strip().upper().endswith("-NOISE")`).
   - Parse both `dd/mm/yyyy` and `dd-mm-yyyy` date formats into canonical `YYYY-MM-DD`.
   - Exact deduplication on `(date_iso, Clan, n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.
4. **`S03` (`codasp.galapagos.20260423.csv`):**
   - Parse `date` (`YYYYMMDD`) into canonical `YYYY-MM-DD`.
   - Infer `n` as `1 + count(non-empty positive ICI1..ICI25)`, verifying contiguous non-empty gaps starting at `ICI1` (no internal blanks before trailing empty columns).
   - Exact deduplication on `(date_iso, "GAL2023", n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.
5. **`S19A` (`dswp-2014-2016-retagged-maor-2025.csv`, separate validation cohort `S19A_FOCAL`):**
   - Exclude all 1-indexed file lines flagged as second rows in `tools/coda-pairs.csv` for `table == "S19A"` using the T-3074 rule.
   - Keep focal rows (`Focal.strip() == "1.0"`).
   - Group by tag-day `Tag.strip()[:-1]` (avoiding raw `Date` Hebrew-month fragmentation).
   - Exact deduplication on `(tag_day, "S19A_FOCAL", n, tuple(round(g, 6) for g in gaps))`, keeping first occurrence.

## 4. Primary Estimand, Uncertainty, and Rollup

### Within-Cohort Estimator
Within each cohort $c$, let $d$ index dates (or tag-days in `S19A`) and $i \in d$ index retained codas with $x_i = \ln(n_i - 1)$ and $y_i = \Delta_{\min, i}$. Demeaning within each date ($\tilde{x}_i = x_i - \bar{x}_d$, $\tilde{y}_i = y_i - \bar{y}_d$), the within-date fixed-effects OLS slope is:

$$\hat{\beta}_c = \frac{\sum_d \sum_{i \in d} \tilde{x}_i \tilde{y}_i}{\sum_d \sum_{i \in d} \tilde{x}_i^2} = \frac{\sum_d s_d}{\sum_d w_d}.$$

Dates with zero within-date click-count variance ($w_d = 0$) contribute 0; `n_eff_dates` is the number of dates with $w_d > 0$.

### Inference (Deterministic Seed `20261228`)
- **Date-cluster bootstrap (`B_boot = 2000`):** Resample dates (all retained dates in cohort $c$) with replacement. On **every** bootstrap draw, rebuild the cohort's empirical gap pool from the resampled codas, recompute $E_{\text{iid}}^*(k)$ for $k = 3..9$, recompute $\Delta_{\min}^*$, and refit the within-date OLS slope $\hat{\beta}_c^*$. Report percentile 95% CI `[q_0.025, q_0.975]` and bootstrap standard error $\text{SE}_c = \text{sd}(\hat{\beta}_c^*)$.
- **Within-date sign-flip test (`B_perm = 10000`):** Draw independent Rademacher signs $\epsilon_d \in \{-1, +1\}$ across effective dates $d$, compute $T^* = (\sum_d \epsilon_d s_d) / (\sum_d w_d)$, and report two-sided $p_c = (1 + \sum_{b=1}^{B_{\text{perm}}} \mathbf{1}(|T_b^*| \ge |\hat{\beta}_c|)) / (B_{\text{perm}} + 1)$.
- **Leave-One-Date-Out (LODO):** Drop each effective date $d$ in turn, rebuild $E_{\text{iid}}^{(-d)}(k)$ and refit $\hat{\beta}_c^{(-d)}$, reporting `[min, max]` and whether the sign is preserved across all LODO drops.

### 12-Cohort Random-Effects Meta-Analysis
All qualifying non-overlapping primary cohorts (from the 12 cohorts across `S02`, `S782M`, `S01`, `S03`; requiring `n_eff_dates >= 3` and finite $\text{SE}_c > 0$) are combined via DerSimonian-Laird random-effects meta-analysis:
- Fixed-effect weights $w_c = 1 / \text{SE}_c^2$, Cochran's $Q$, $df = K - 1$, $I^2 = \max(0, (Q - df)/Q) \times 100\%$, $\tau^2$, random-effects weights $w_c^* = 1 / (\text{SE}_c^2 + \tau^2)$, pooled slope $\hat{\beta}_{\text{RE}}$, $\text{SE}_{\text{RE}}$, 95% CI $\hat{\beta}_{\text{RE}} \pm 1.96 \cdot \text{SE}_{\text{RE}}$, and two-sided Wald $p_{\text{RE}}$.
- **Leave-One-Cohort-Out (LOCO):** Recompute $\hat{\beta}_{\text{RE}}$ dropping each primary cohort in turn; report `[min, max]`.

## 5. Pre-Registered Sensitivity Analyses

1. **Raw `ln(min_ICI)` slope:** Identical within-date OLS + date-cluster bootstrap + sign-flip + 12-cohort random-effects rollup on raw $y_i = \ln(\min\text{ICI}_i)$ (no $E_{\text{iid}}$ subtraction), plus the pure order-statistic null slope $\hat{\beta}_{\text{null}} = \hat{\beta}_{\text{raw}} - \hat{\beta}_{\Delta}$ for direct comparison.
2. **Terminal-excluded `min_ICI_no_last`:** Compute $\min(\text{ICI}_1, \dots, \text{ICI}_{n-2})$ using the cohort's non-terminal gap pool ($\text{ICI}_1 \dots \text{ICI}_{n-2}$), subtract exact $E_{\text{iid}}^{\text{no-last}}(n - 2)$, and regress on $\ln(n - 2)$ for `4 <= n <= 10` across all 12 primary cohorts and `S19A_FOCAL`.
3. **`S02` fine-grid and post-1993 sensitivities:** Re-run the 7 `S02` clans under:
   - **`S02_fine_grid`:** Excluding coarse 12.5 ms-step rows from June 1992–April 1993 (`1992-06-01 <= date <= 1993-04-30` and all active gaps in ms within `0.051` ms of a 5 ms multiple, matching T-3399).
   - **`S02_post1993`:** Restricting `S02` to `year > 1993`.
   Check whether the 7-clan `S02` random-effects pooled slope sign reverses under either restriction.
4. **DTAG focal validation (`S19A_FOCAL`):** Report primary $\Delta_{\min}$, raw $\ln(\min\text{ICI})$, and terminal-excluded $\Delta_{\min}^{\text{no-last}}$ slopes separately for `S19A_FOCAL`.

## 6. Pre-Registered Decision Rules and Destination

Let $K$ be the number of qualifying primary cohorts (target $K = 12$) and $K_{\text{neg}}, K_{\text{pos}}$ be the counts with $\hat{\beta}_c < 0$ and $\hat{\beta}_c > 0$.

1. **`COMPRESSES_BEYOND_IID`** (destination: `theories/current/min-ici-refractory-floor.md`):
   - $\hat{\beta}_{\text{RE}} < 0$, upper 95% CI bound $U_{\text{RE}} < 0$, and $p_{\text{RE}} < 0.01$;
   - $K_{\text{neg}} \ge \lceil 2K / 3 \rceil$ (at least 8 of 12 cohorts negative);
   - All LOCO pooled slopes $< 0$;
   - Terminal-excluded `min_ICI_no_last` pooled $\hat{\beta}_{\text{RE}} < 0$;
   - `S02_fine_grid` pooled slope does not reverse sign relative to the full `S02` pooled slope.
2. **`REFRACTORY_FLOOR_ABOVE_IID`** (destination: `theories/current/min-ici-refractory-floor.md`):
   - $\hat{\beta}_{\text{RE}} > 0$, lower 95% CI bound $L_{\text{RE}} > 0$, and $p_{\text{RE}} < 0.01$;
   - $K_{\text{pos}} \ge \lceil 2K / 3 \rceil$ (at least 8 of 12 cohorts positive);
   - All LOCO pooled slopes $> 0$;
   - Terminal-excluded `min_ICI_no_last` pooled $\hat{\beta}_{\text{RE}} > 0$;
   - `S02_fine_grid` pooled slope does not reverse sign relative to the full `S02` pooled slope.
3. **`HETEROGENEOUS_OR_NULL`** (destination: `theories/failed/min-ici-refractory-floor.md`):
   - Any outcome not meeting either criterion above.

## 7. Verification and Reproducibility Plan

- `experiments/min-ici-refractory-floor/score.py`: Python 3.11+ standard library only, deterministic seed `20261228`, `--self-test` synthetic verification mode, writes `results.json`.
- `experiments/min-ici-refractory-floor/check.py`: Independent Python 3.11+ standard-library verifier with zero imports from `score.py`; independently re-hashes all 5 CSVs, re-applies all hygiene/deduplication rules, recomputes exact $E_{\text{iid}}$, within-date OLS, LODO, date-cluster bootstrap CIs/SEs, sign-flip p-values, DerSimonian-Laird random-effects meta-analysis (`Q`, `I^2`, `tau^2`, LOCO), all sensitivities, and verdict, asserting agreement with `results.json`.
- `experiments/min-ici-refractory-floor/report.md` and the destination theory note are generated programmatically from `results.json` with zero hand-copied numbers.
