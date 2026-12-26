# Pre-registered Plan: Sympatric vs. Allopatric Acoustic Character Displacement Across Pacific Clans (`S02`)

- **Status:** Exploratory reanalysis of familiar public catalogue [S02](../../SOURCES.md#s02-pacific-codas) (`pacific_coda_data.csv`), NOT an independent biological replication (the underlying Pacific recordings were previously used in [T-1709](../../theories/current/accent.md), [T-2419](../../theories/current/clan-name-leak.md), and Hersh et al. 2022).
- **Date frozen:** 2026-12-26 (committed standalone before any scoring or verification code is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

When two Pacific sperm whale vocal clans are recorded in **sympatry** (same geographic location `loc`) versus **allopatry** (different geographic locations `loc`), do their shared click-count classes (`nclicks` 4–8) show:

1. **Greater pairwise divergence in sympatry** ($\Delta_{\text{sym}-\text{allo}} > 0$) — consistent with **acoustic character displacement** (diverging in tempo or rhythm shape where clans co-occur to preserve clan distinctiveness), or
2. **Smaller pairwise divergence in sympatry** ($\Delta_{\text{sym}-\text{allo}} < 0$) — consistent with **local geographic convergence** (or shared local recording/environmental/temporal conditions)?

We test two complementary acoustic divergence metrics at each shared click-count class $k \in \{4, 5, 6, 7, 8\}$:
- **Tempo divergence:** absolute difference in cell-mean log inter-click interval, $|\bar{t}_{g_1,k} - \bar{t}_{g_2,k}|$, where $t_i = \frac{1}{k-1}\sum_{j=1}^{k-1} \ln(g_{i,j})$.
- **Normalized rhythm-shape divergence:** Euclidean ($L_2$) distance between cell-mean relative ICI vectors, $\|\bar{r}_{g_1,k} - \bar{r}_{g_2,k}\|_2$, where $r_{i,j} = g_{i,j} / \sum_{u=1}^{k-1} g_{i,u}$.

## Strongest Competing Explanations

1. **Clan-pair composition bias:** Some clan pairs co-occur at many locations while others rarely co-occur; pooling unstratified pairs would confound sympatry with clan-pair identity. *Mitigation:* stratify strictly by `(clan_A, clan_B, nclicks)` and compare sympatric vs. allopatric `grpvar` pairs within the same stratum.
2. **Temporal / recording-era confounding:** Sympatric `grpvar`s at the same `loc` may be recorded in closer calendar years (e.g., same field expedition) than allopatric `grpvar`s across distant Pacific sites, so secular drift or recording-era effects could induce apparent convergence or divergence. *Mitigation:* year-difference-matched sensitivity matching each sympatric pair to the nearest allopatric pair in the same stratum within $\le 5.0$ years.
3. **Galápagos (`GAL`) dominance:** `GAL` accounts for ~45% of `S02` rows and is the only location where all 7 clans are heavily represented; a single-site anomaly could drive the whole Pacific summary. *Mitigation:* `GAL`-excluded sensitivity dropping all `loc == "GAL"` rows.
4. **Repertoire-composition & clan-name leak ([T-2419](../../theories/current/clan-name-leak.md)):** `S02` clan labels were assigned from repertoire-level coda clustering (Hersh et al. 2022). Comparing all codas of click-count $k$ mixes differences in clan-private identity coda-type proportions with acoustic divergence within shared coda types, and `S02` clan assignment itself uses acoustic features. *Mitigation:* shared non-identity coda-type guard restricting comparisons to `(grpvar, coda_type)` cells within shared non-identity `coda_type`s. Note that this guard removes cross-type repertoire composition effects but cannot eliminate repertoire-level clan-label circularity without independent photo-ID clan assignments.

## Pinned Input (never redistributed)

- `S02`: `pacific_coda_data.csv` — SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
- Metadata schema checked prior to freezing (zero ICI columns inspected): 24,237 rows, 7 named clans (`FP`, `PALI`, `PO`, `REG`, `RI`, `SH`, `SI`) plus `#N/A`, 23 `loc` codes, 251 unique `grpvar`s (each mapping to 1 `clan_name` and 1 `loc`), years 1978–2017.

## Eligibility & Hygiene Filters (fixed before scoring)

1. Read CSV with UTF-8 BOM handling (`encoding="utf-8-sig"`).
2. Require non-empty `clan_name`, `loc`, and `grpvar`, none in `{"#N/A", "NA", "UNK"}` (case-insensitive after stripping whitespace).
3. Require integer `nclicks` in `{4, 5, 6, 7, 8}` (so $m = \text{nclicks} - 1 \in \{3, 4, 5, 6, 7\}$ intervals).
4. Require integer `year` in `[1900, 2100]` and valid ISO calendar `date` (`YYYY-MM-DD`, checked with `datetime.date.fromisoformat`).
5. Require finite numeric `ICI1..ICI_m` strictly within `(0.02, 3.0]` seconds; reject any row with missing/non-finite/non-positive values in `ICI1..ICI_m` or any non-zero value in `ICI_{m+1}..ICI30`.
6. Deduplicate exact duplicate rows on `(date, grpvar, clan_name, loc, coda_type, nclicks, tuple(round(g, 6) for g in ICIs))`, keeping the first occurrence.
7. Verify every kept `grpvar` maps to exactly one `clan_name` and one `loc`. Define `grpvar_year` as the arithmetic mean of `year` across all eligible codas in that `grpvar`.

## Primary Analysis & Stratification

- **Unit of comparison:** `(grpvar, nclicks)` repertoire cell.
- **Cell inclusion gate:** keep `(grpvar, nclicks)` cells with at least `5` eligible codas.
- **Cell summaries:** for each kept cell $(g, k)$ with $n_{g,k} \ge 5$ codas:
  - Coda tempo $t_i = \frac{1}{k-1}\sum_{j=1}^{k-1} \ln(g_{i,j})$; cell tempo $\bar{t}_{g,k} = \frac{1}{n_{g,k}}\sum_i t_i$.
  - Coda relative rhythm vector $r_{i,j} = g_{i,j} / \sum_{u=1}^{k-1} g_{i,u}$; cell mean relative rhythm vector $\bar{r}_{g,k} = \frac{1}{n_{g,k}}\sum_i r_i$.
- **Inter-clan pair metrics:** for every unordered pair of kept cells $(g_1, k)$ and $(g_2, k)$ with $c(g_1) \neq c(g_2)$:
  - $d_{\text{tempo}}(g_1, g_2; k) = |\bar{t}_{g_1,k} - \bar{t}_{g_2,k}|$
  - $d_{\text{rhythm}}(g_1, g_2; k) = \sqrt{\sum_{j=1}^{k-1}(\bar{r}_{g_1,k,j} - \bar{r}_{g_2,k,j})^2}$
  - Classified as **sympatric** if $\ell(g_1) = \ell(g_2)$, **allopatric** if $\ell(g_1) \neq \ell(g_2)$.
- **Stratum contrast:** group pairs into strata $s = (\min(c_1, c_2), \max(c_1, c_2), k)$. Keep strata with $\ge 1$ sympatric pair and $\ge 1$ allopatric pair. Within each kept stratum $s$:
  - $\Delta_{\text{tempo}, s} = \overline{d_{\text{tempo}}}_{\text{sym}, s} - \overline{d_{\text{tempo}}}_{\text{allo}, s}$
  - $\Delta_{\text{rhythm}, s} = \overline{d_{\text{rhythm}}}_{\text{sym}, s} - \overline{d_{\text{rhythm}}}_{\text{allo}, s}$
- **Primary rollups:** equal-stratum mean $\Delta_{\text{tempo}}$ and $\Delta_{\text{rhythm}}$ across all qualifying strata $S$. Also report equal-clan-pair mean (averaging across $k$ within each clan pair first), per-`nclicks` ($4 \dots 8$) breakdown, per-clan-pair breakdown, and fraction of strata with $\Delta_s > 0$.

## Controls & Sensitivity Analyses

1. **Within-clan `loc`-label permutation of `grpvar`s (`B = 999`, seed `20261226`):**
   - Within each clan $c$, randomly permute the multiset of `loc` labels across all `grpvar`s of clan $c$ that appear in at least one kept cell, holding all acoustic vectors, `clan_name`, and `grpvar_year` fixed.
   - Recompute qualifying strata and equal-stratum $\Delta_{\text{tempo}}^{(b)}$ and $\Delta_{\text{rhythm}}^{(b)}$ for each draw $b = 1 \dots 999$.
   - Two-sided p-value: $p_{\text{perm}} = \frac{1 + \#\{|\Delta^{(b)}| \ge |\Delta_{\text{obs}}|\}}{1000}$.
   - Also compute a `(clan, loc)`-stratified `grpvar` bootstrap (`B = 999`, seed `20261226`) for 95% percentile CIs.
2. **Year-difference-matched sensitivity:**
   - Within each qualifying stratum $s$, compute $\delta y(g_1, g_2) = |\text{year}(g_1) - \text{year}(g_2)|$ for every sympatric and allopatric pair.
   - For each sympatric pair, select the allopatric pair in the same stratum minimizing $|\delta y_{\text{sym}} - \delta y_{\text{allo}}|$ (with replacement; ties broken deterministically by sorted `(g1, g2)`), keeping only matches with $|\delta y_{\text{sym}} - \delta y_{\text{allo}}| \le 5.0$ years.
   - Recompute stratum-mean $\Delta_{\text{tempo}}^{\text{yr}}$ and $\Delta_{\text{rhythm}}^{\text{yr}}$ across strata with $\ge 1$ matched pair, plus the 999-draw within-clan `loc`-label permutation test on this matched estimator.
3. **`GAL`-excluded sensitivity:**
   - Drop all rows with `loc == "GAL"` and re-run the exact primary analysis and 999-draw within-clan `loc`-label permutation test.
4. **Shared non-identity coda-type guard (`T-2419` guard):**
   - Restrict to eligible rows with valid `coda_type` (non-empty, not in `{"#N/A", "NA", "UNK"}` and not ending with `-NOISE` case-insensitively).
   - Keep only `coda_type`s that: (i) appear in $\ge 2$ distinct clans with $\ge 5$ eligible codas in each of those clans, AND (ii) have maximum single-clan share $\le 0.80$ of that `coda_type`'s eligible codas (excluding clan-private / identity coda types).
   - Form `(grpvar, coda_type)` cells with $\ge 3$ eligible codas. Group inter-clan cell pairs by `(clan_A, clan_B, coda_type)` strata having $\ge 1$ sympatric and $\ge 1$ allopatric pair. Compute equal-stratum $\Delta_{\text{tempo}}^{\text{shared}}$ and $\Delta_{\text{rhythm}}^{\text{shared}}$ plus the 999-draw within-clan `loc`-label permutation test.

## Pre-registered Verdict Rule

- **`CHARACTER_DISPLACEMENT`** if at least one primary metric (`tempo` or `rhythm`) has $\Delta_{\text{obs}} > 0$ with $p_{\text{perm}} < 0.01$, retains $\Delta > 0$ in the year-difference-matched sensitivity, the `GAL`-excluded sensitivity, AND the shared non-identity coda-type guard, and the other primary metric does not show a statistically significant opposite-sign effect ($p_{\text{perm}} < 0.01$ with $\Delta < 0$).
- **`LOCAL_CONVERGENCE`** if at least one primary metric (`tempo` or `rhythm`) has $\Delta_{\text{obs}} < 0$ with $p_{\text{perm}} < 0.01$, retains $\Delta < 0$ in the year-difference-matched sensitivity, the `GAL`-excluded sensitivity, AND the shared non-identity coda-type guard, and the other primary metric does not show a statistically significant opposite-sign effect ($p_{\text{perm}} < 0.01$ with $\Delta > 0$).
- **`NULL_OR_MIXED`** otherwise.
