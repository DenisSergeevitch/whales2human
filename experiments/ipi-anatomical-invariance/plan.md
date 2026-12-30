# Pre-Registered Plan: Within-`(Name, Date)` Anatomical Invariance of Coda Mean IPI in `S19A`

- **Status:** Frozen before inspecting any IPI slopes, tempo/type associations, or outcome distributions.
- **Framing:** Exploratory reanalysis of the familiar [`S19A`](../../SOURCES.md#s19a-retagged-deployment) Dominica coda catalogue (tag-wearer automated IPI measurements). No new recordings, no raw waveforms, and no discovery or progress-bar changes.
- **Hypothesis under test:** In sperm whale bioacoustics, inter-pulse interval (IPI) is widely treated as an anatomically fixed proxy for spermaceti-organ and body length. Holding both the individual focal whale and the recording date completely fixed via `(Name, Date)` fixed effects (so body size and tag placement cannot vary), is coda mean IPI (`mean_IPI`) invariant to:
  1. **Click count** (`nClicks`),
  2. **Coda tempo** (`ln(Duration)` controlling for `nClicks`), and
  3. **Coda type** (`guy_coda_type`, within-`(Name, Date)` ANOVA / $R^2_{\text{type}}$)?

## 1. Competing Explanations & Interpretation Limits

Because `S19A` contains table-level automated IPI estimates without raw acoustic waveforms or 3D tag orientation here:
- **Anatomical invariance (null):** If IPI is strictly fixed by spermaceti-organ geometry on a given day, within-`(Name, Date)` slopes on `nClicks` and `ln(Duration)` and adjusted within-`(Name, Date)` variance explained by `guy_coda_type` should be near zero.
- **Genuine biomechanical / vocal-tract modulation:** Pneumatic pressure, nasal-complex tension, or acoustic-path geometry during rapid or long codas could slightly shift multipulse timing across coda types or tempos even in the same whale on the same day.
- **Automated IPI-tracker bias / overlap artifact:** Concurrent overlapping clicks (`overlap_pair`), reverberation bleed at fast tempos (short ICIs), off-axis orientation changes, or single-click peak-picking glitches can bias automated `mean_IPI` without any true anatomical shift. Testing (a) `median_IPI` (robust to single-click glitches), (b) non-overlapped codas (`overlap_pair` excluded), and (c) `Focal == 0` far-field non-wearer codas provides diagnostic leverage to separate overlap/outlier tracker artifacts from persistent within-wearer covariation, though raw waveforms remain required to separate near-field tracker bias from true vocal-tract modulation.

## 2. Source Data & Deterministic Hygiene Rules

- **Primary table:** Assayag, Gero, Paradise & Diamant / DSWP [`S19A`](../../SOURCES.md#s19a-retagged-deployment), `dswp-2014-2016-retagged-maor-2025.csv` (`3,933` data rows, `109` columns).
- **Pinned SHA-256:** `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` (verified at runtime; scripts fail closed on mismatch).
- **Cross-tag duplicate list:** Repository-tracked [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) ([T-3074](../../tools/coda-pairs.md)).
- **No hardcoded local paths:** All scripts accept `--data` (or `--data-dir` / `WHALES_S19A_CSV` environment variable) and resolve `tools/coda-pairs.csv` relative to the repository root.

### Exact Parsing & Exclusion Funnel
1. **Line numbering:** CSV header is line `1`; data rows are 1-based lines `2..3934` (matching `tools/coda-pairs.csv`).
2. **ISO date normalization:** Parse `Date` (`DD-MM-YYYY`), mapping Hebrew month tokens `מרץ` -> `03` and `מאי` -> `05` (fail loudly on any unrecognized non-numeric month), formatted as `YYYY-MM-DD`.
3. **Cross-tag deduplication (`tools/coda-pairs.csv`):** Read all rows of `tools/coda-pairs.csv` with `table == "S19A"`. Following [`tools/coda_pairs.py`](../../tools/coda_pairs.py) (`second("S19A")`), drop line `int(click_twice)` if `click_twice` is non-empty, else `max(int(line), int(other_line))`.
4. **Single-tag duplicate check:** Among remaining rows on the same `Tag`, sort by `(TsTo, line)`. Flag a later row `b` as a single-tag duplicate of an earlier row `a` on the same `Tag` if:
   - both have finite `TsTo` with `abs(TsTo_b - TsTo_a) <= 0.05` s,
   - `nClicks_a == nClicks_b`, AND
   - either all shared valid `ICI1..ICI_m` (for `1 <= k <= min(nClicks - 1, 40)`) match within `0.005` s (with at least 2 valid ICIs), OR both have finite `Duration` with `abs(Duration_a - Duration_b) <= 0.020` s.
   Drop flagged later rows and record the exact count in the exclusion funnel.
5. **Focal status & caller identity:**
   - Parse `Focal`: `"1"` / `"1.0"` -> `1`; `"0"` / `"0.0"` -> `0`; otherwise `None` (excluded).
   - Strip `Name`: for **primary `Focal == 1`** analyses, require non-empty `Name` and `Name.upper() != "UNID"` (recording excluded `UNID`/empty rows).
   - For **`Focal == 0`** comparison (Arm S3), `Name` is the listening tag-wearer rather than the caller, so we group by `(Tag, Date)` with non-empty `Tag`.
6. **Click-level IPI extraction & `65535.0` sentinel stripping:**
   - Parse `nClicks` as integer $N = \text{int}(\text{float}(\text{nClicks}))$.
   - Scan `IPI1..IPI{min(N, 40)}` (strictly ignoring columns $> N$).
   - Explicitly strip `65535.0` sentinels (`abs(y - 65535.0) < 1e-6`), empty/non-finite entries, and out-of-range values: keep finite floats with $0.5 \le y_k \le 15.0\text{ ms}$. Record total stripped `65535.0` sentinel entries in the funnel.
   - Require $N \ge 3$ and $n_{\text{valid}} \ge 3$ valid IPI clicks per coda.
   - Compute `mean_IPI` (arithmetic mean of valid IPIs, in `ms`) and `median_IPI` (standard median of valid IPIs, in `ms`).
7. **Duration & coda type:**
   - Require finite `Duration > 0` for all primary codas; compute `ln_dur = math.log(Duration)`.
   - Strip `guy_coda_type`; treat empty strings, `"NA"`, and `"nan"` (case-insensitive) as missing (`None`) for Test 3 only.
   - Overlap flag: `is_overlap = (overlap_pair.strip().lower() not in {"", "[]", "nan", "none"})`. Also track `is_any_overlap = is_overlap or (reverse_overlap_pair.strip().lower() not in {"", "[]", "nan", "none"})`.
8. **Stratum eligibility:**
   - For Tests 1 and 2: group by `g = (Name, Date)` (or `(Tag, Date)` in Arm S3), retaining strata with $n_g \ge 2$ codas.
   - For Test 3: restrict to codas with non-missing `guy_coda_type`, retaining `(Name, Date)` strata with at least 2 distinct coda types and $n_g \ge 3$ codas (so within-stratum residual degrees of freedom are well-defined).

## 3. Pre-Registered Statistical Models & Inference

All computations use Python 3.11+ standard library only with deterministic `random.Random` seeds derived from `20261228`.

### Primary Estimands (on `Focal == 1`, `mean_IPI` in `ms`)
Let $g = (\text{Name}, \text{Date})$, $\tilde{y}_{gi} = y_{gi} - \bar{y}_g$, $\tilde{x}_{1,gi} = \text{nClicks}_{gi} - \overline{\text{nClicks}}_g$, and $\tilde{x}_{2,gi} = \ln(\text{Duration}_{gi}) - \overline{\ln(\text{Duration})}_g$.

1. **Test 1 — Click-count slope (`beta_nclicks`, `ms/click`):**
   $$\hat{\beta}_{\text{nClicks}} = \frac{\sum_{g,i} \tilde{x}_{1,gi}\,\tilde{y}_{gi}}{\sum_{g,i} \tilde{x}_{1,gi}^2}, \qquad R^2_{\text{nClicks}} = \frac{\left(\sum \tilde{x}_1 \tilde{y}\right)^2}{\left(\sum \tilde{x}_1^2\right)\left(\sum \tilde{y}^2\right)}$$
2. **Test 2 — Coda-tempo slope controlling for `nClicks` (`beta_lndur_given_nclicks`, `ms` per unit $\ln(\text{Duration})$):**
   Joint within-`(Name, Date)` fixed-effects OLS $\tilde{y}_{gi} = \beta_1 \tilde{x}_{1,gi} + \beta_2 \tilde{x}_{2,gi} + \varepsilon_{gi}$ solved via exact $2\times 2$ normal equations:
   $$\hat{\beta}_{\ln\text{Dur}\mid\text{nClicks}} = \hat{\beta}_2 = \frac{S_{11} S_{2y} - S_{12} S_{1y}}{S_{11} S_{22} - S_{12}^2}$$
   Also report $\hat{\beta}_{1,\text{joint}}$, per-doubling shift $\hat{\beta}_2 \ln 2$, joint within-stratum $R^2_{\text{joint}}$, and partial $R^2$ of $\ln(\text{Duration})$ given `(Name, Date)` and `nClicks`.
3. **Test 3 — Coda-type effect (`guy_coda_type`, within-`(Name, Date)` ANOVA):**
   Partition each stratum $g$ by coda type $t$:
   $$\text{SST}_{\text{within}} = \sum_{g,i} (y_{gi} - \bar{y}_g)^2, \quad \text{SS}_{\text{type}\mid g} = \sum_{g,t} n_{gt}(\bar{y}_{gt} - \bar{y}_g)^2, \quad \text{SS}_{\text{resid}} = \text{SST}_{\text{within}} - \text{SS}_{\text{type}\mid g}$$
   $$R^2_{\text{type}} = \frac{\text{SS}_{\text{type}\mid g}}{\text{SST}_{\text{within}}}, \qquad R^2_{\text{type,adj}} = 1 - \frac{\text{SS}_{\text{resid}} / \text{df}_{\text{resid}}}{\text{SST}_{\text{within}} / \text{df}_0}, \qquad F_{\text{type}} = \frac{\text{SS}_{\text{type}\mid g} / \text{df}_{\text{type}}}{\text{SS}_{\text{resid}} / \text{df}_{\text{resid}}}$$
   where $\text{df}_0 = N_{\text{type}} - G$, $\text{df}_{\text{type}} = \sum_g (T_g - 1)$, and $\text{df}_{\text{resid}} = N_{\text{type}} - \sum_g T_g$. Also report permutation-null mean $\overline{R^2}_{\text{type,perm}}$ and excess $\Delta R^2_{\text{type}} = R^2_{\text{type}} - \overline{R^2}_{\text{type,perm}}$.

### Inference, Sensitivity & Heterogeneity
- **Within-`(Name, Date)` permutation tests (`B_perm = 1,999`, seeds `202612281` / `202612282` / `202612283`):** Permute $y_{gi}$ independently inside each `(Name, Date)` stratum (preserving all covariates and stratum/type counts). Two-sided $p_{\text{perm}} = (1 + \#\{|\hat{\beta}^*| \ge |\hat{\beta}_{\text{obs}}|\}) / 2000$ for Tests 1–2; upper-tail $p_{\text{perm}} = (1 + \#\{R^{2*}_{\text{type}} \ge R^2_{\text{type,obs}}\}) / 2000$ for Test 3.
- **Date-cluster bootstrap 95% CIs (`B_boot = 1,999`, seed `202612284`):** Resample normalized calendar `Date` clusters with replacement; each resampled copy of a date enters with its own fresh `(Name, Date)` stratum IDs so demeaning and full OLS/ANOVA refitting are performed on every bootstrap draw. Percentile 95% CI `[q2.5, q97.5]` computed via linear interpolation on the sorted finite bootstrap draws (`pos = q * (m - 1)`).
- **Leave-one-date-out (LODO) sensitivity:** Drop each calendar `Date` in turn, refit all three primary estimands, and report `[min, max]` ranges and worst-case dates.
- **Per-whale heterogeneity breakdown:** For every named focal whale with $\ge 10$ eligible codas, refit within-`Date` fixed-effects $\hat{\beta}_{\text{nClicks}}$, $\hat{\beta}_{\ln\text{Dur}\mid\text{nClicks}}$, and within-`Date` $R^2_{\text{type}}$ / $R^2_{\text{type,adj}}$.
- **Sensitivity & diagnostic arms:**
  - **S1 (`median_IPI`):** Repeat Tests 1–3 on `Focal == 1` using `median_IPI`.
  - **S2 (Non-overlap):** Repeat Tests 1–3 on `Focal == 1` excluding `overlap_pair` non-empty (and also report strict non-overlap excluding either `overlap_pair` or `reverse_overlap_pair`).
  - **S3 (`Focal == 0` far-field):** Repeat Tests 1–3 on deduplicated `Focal == 0` codas with `(Tag, Date)` fixed effects.
  - **S4 (Drop dual-focal pairs):** Drop *both* rows of any `tools/coda-pairs.csv` pair where both rows have `Focal == 1`, then repeat Tests 1–3.
  - **S5 (Frequent coda-type cells):** Repeat Test 3 keeping only `(Name, Date, guy_coda_type)` cells with $n_{gt} \ge 3$ (retaining strata with $\ge 2$ qualifying types).

## 4. Pre-Registered Decision Rules & Destination

A primary test on `Focal == 1` (`mean_IPI`) is **detected** iff ALL of the following hold:
- **Test 1 (`beta_nclicks`):** $p_{\text{perm}} < 0.01$ (two-sided), date-cluster bootstrap 95% CI excludes `0`, LODO `[min, max]` excludes `0`, and $|\hat{\beta}_{\text{nClicks}}| \ge 0.005\text{ ms/click}$.
- **Test 2 (`beta_lndur_given_nclicks`):** $p_{\text{perm}} < 0.01$ (two-sided), date-cluster bootstrap 95% CI excludes `0`, LODO `[min, max]` excludes `0`, and $|\hat{\beta}_{\ln\text{Dur}\mid\text{nClicks}}| \ge 0.020\text{ ms}$.
- **Test 3 (`R2_type`):** $p_{\text{perm}} < 0.01$ (upper-tail), $R^2_{\text{type,adj}} \ge 0.02$, date-cluster bootstrap 95% CI lower bound for $R^2_{\text{type,adj}} > 0$, and LODO min $R^2_{\text{type,adj}} > 0$.

A primary test is **borderline** if it is not detected, yet has $p_{\text{perm}} < 0.05$ and date-cluster bootstrap 95% CI excluding `0` (for $R^2_{\text{type,adj}}$, lower bound $> 0$).

### Verdicts & Summary Destination
1. **`COVARIES_WITH_STRUCTURE`** -> `theories/current/ipi-anatomical-invariance.md`:
   At least one primary test is **detected** on `Focal == 1` (`mean_IPI`), AND that same test **survives both** Arm S1 (`median_IPI`: same sign, $p_{\text{perm}} < 0.01$, retaining $\ge 50\%$ of primary magnitude) **and** Arm S2 (non-overlap: same sign, $p_{\text{perm}} < 0.01$, retaining $\ge 50\%$ of primary magnitude).
2. **`MIXED_OR_OVERLAP_ARTIFACT`** -> `theories/current/ipi-anatomical-invariance.md`:
   Either (a) at least one primary test is detected on `Focal == 1` (`mean_IPI`) but fails Arm S1 (`median_IPI`) or Arm S2 (non-overlap), OR (b) no primary test is detected, but at least one primary test is **borderline**.
3. **`INVARIANT_WITHIN_WHALE`** -> `theories/failed/ipi-anatomical-invariance.md`:
   No primary test is detected and no primary test is borderline (within-`(Name, Date)` mean IPI shows no reliable covariation with click count, coda tempo, or coda type in `S19A`).
