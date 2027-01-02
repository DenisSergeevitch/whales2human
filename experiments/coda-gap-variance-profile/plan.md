# Pre-Registered Plan: Within-Coda Log-ICI Variance Profile Across Click Positions (`n = 4..10`)

- **Status:** Pre-registered exploratory reanalysis of five familiar public sperm whale coda catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). **Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. Leaves `README.md` (discovery table) and `assets/progress.json` unchanged.
- **Date frozen:** 2027-01-02 (committed in its own standalone commit before writing or running `score.py`, `check.py`, or `render_docs.py`).
- **Owner:** `@lebedevilya` with Antigravity.

## 1. Scientific Question & Framing

Prior cross-ocean analyses of sperm whale codas ([T-1762](../../theories/current/rhythm-universals.md), [T-5002](../../theories/current/coda-duration-allometry.md), [T-5003](../../theories/failed/terminal-gap-ratio-scaling.md)) focused on mean duration scaling and mean terminal-gap ratios across click counts. Here we ask a complementary question about **within-coda relative timing precision** across gap positions `k = 1..n-1` within fixed `(Date, CodaType, nClicks)` strata (and `(Date, nClicks)` for untyped `S03`):

> Within `(Date, CodaType)` strata (and `(Date, nClicks)` for untyped `S03`) over `4 <= n <= 10` clicks (`m = n - 1` gaps in `3..9`), do **opening** (`k = 1`), **interior** (`2 <= k <= m - 1`), and **terminal** (`k = m = n - 1`) inter-click intervals carry systematically different relative timing jitter (`SD[ln(ICI_k) | Date, CodaType, nClicks]` or robust `MAD[ln(ICI_k)]`), and does any position-dependent variance gradient (`delta_term`: terminal vs. interior; `delta_open`: opening vs. interior; or `slope_pos`: linear position slope of `ln(SD_k)` from start to end) hold consistently across five multi-ocean catalogues?

### Strongest Competing Explanations & Pre-Registered Guards

1. **Coda-type mixture & click-count composition:** Mixing different coda types or click counts on the same date would confound gap-position variance with deterministic type shapes (e.g., `1+1+3` vs. `5R1`). All variances and MADs are therefore computed strictly **within `(Date, CodaType, nClicks)` strata** (and `(Date, nClicks)` for untyped `S03`), ensuring identical `nClicks` and named coda type inside every stratum, with minimum stratum size **`N_s >= 5`** (`N_s >= 10` in the `MIN_STRATUM_10` sensitivity). Because finite-sample log-variance bias depends only on `N_s` and is identical across all `k = 1..m` within a stratum, it cancels identically in every within-stratum position contrast.
2. **Coarse 5 ms / 12.5 ms timing grids in `S02` (1992–1993):** Quantized ICIs can collapse within-stratum variance to zero on small strata or distort relative dispersion. We apply a small zero-safe regularization floor (`eps = 1e-3` log-units, `eps^2 = 1e-6`) and pre-register **`S02_FINE_GRID`** (dropping 1992–1993 coarse-step rows) and **`S02_POST1993`** (`date >= 1994-01-01`).
3. **Date / encounter clustering & dominant-date leverage:** Correlated codas within a single day (especially `S02_REG` `2000-04-09`) can dominate pooled regressions. Within each date `d`, qualifying strata are weighted by degrees of freedom `(N_s - 1)`, and dates themselves are weighted **equally** across `D_c` qualifying dates. Uncertainty is evaluated via **date-cluster bootstrap (`B = 1,000`)**, **Leave-One-Date-Out (LODO)**, and a **`S02_REG_OMIT_20000409`** dominant-date omission sensitivity.
4. **Heavy-tailed / outlier ICIs:** A single mis-tracked interval can inflate sample variance at one gap position. We pre-register a **`MAD_ROBUST`** sensitivity replacing sample SD with normal-consistent `MAD = 1.4826 * median(|y - median(y)|)`.
5. **Cross-tag duplicate inflation, T-3340 repeats, & tag-off contamination:**
   - In `S782M`, **all 33 `T-3340` repeated `codanum` second copies** listed in `SOURCES.md` under `S782M` are **excluded in the PRIMARY clean cohort**, followed by exact deduplication.
   - In `S01` and `S19A`, cross-tag duplicates are removed via [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv) (`once` rule, plus `S19A_FOCAL_DROP_BOTH` sensitivity dropping both rows of all matched dual-focal pairs).
   - In `S19A`, `sw106a >= 30,625 s` is excluded per [`tools/s06.py`](../../tools/s06.py) line 31, mixed numeric/Hebrew `Date` strings are normalized to 14 canonical ISO dates with an explicit **1-tag-to-1-day assertion**, `Focal == 1.0` is framed strictly as a table-level annotation role, and `S19A_FOCAL` is kept strictly out of the 12-cohort meta-analysis so Dominica 2014–2016 is never double-counted.
6. **Small-`K` random-effects CI anti-conservatism:** Alongside standard DerSimonian-Laird (DL) RE meta-analysis across the 12 cohorts, we compute **Hartung-Knapp-Sidik-Jonkman (HKSJ)** safer intervals (with `max(1.0, q_HK)` floor), **95% prediction intervals**, and **6-group** (`S02` pooled) / **4-group** (collection-level) rollups.

## 2. Pinned Inputs (Never Redistributed)

All five CSV files are read locally from a user-supplied `--data-dir` directory outside Git and verified by SHA-256 before parsing:

| Source ID | Filename | Pinned SHA-256 | Cohorts | Credit / Ledger |
| --- | --- | --- | --- | --- |
| `S02` | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 7 Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`) | [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) (Hersh et al. 2022) |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 2 Mediterranean regions (`BAL`, `HEL`) | [S782M Mediterranean dialects](../../SOURCES.md#s782m-mediterranean-dialects) (Hersh et al. 2026 & Balearic/Hellenic survey teams, CC BY-SA 4.0) |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 2 Dominica clans (`EC1`, `EC2`) | [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) (Sharma et al. 2024; DSWP) |
| `S03` | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | 1 Galápagos 2023 cohort (`S03_GAL`) | [S03 Galapagos codas](../../SOURCES.md#s03-galapagos-codas) (Beguš 2026) |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 1 Dominica focal annotation validation (`S19A_FOCAL`) | [S19A Retagged deployment](../../SOURCES.md#s19a-retagged-deployment) (**Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant 2026**, *Bioacoustics*; DSWP) |

### Cohort Set & Non-Overlap

- **Primary non-overlapping cross-ocean set (12 cohorts, indices `0..11`):**
  `S02_REG`, `S02_SH`, `S02_FP`, `S02_PALI`, `S02_PO`, `S02_RI`, `S02_SI`, `S782M_BAL`, `S782M_HEL`, `S01_EC1`, `S01_EC2`, `S03_GAL`.
- **Separate validation cohort (index `12`, excluded from 12-cohort meta-analysis):**
  `S19A_FOCAL` (Dominica 2014–2016 DTAG rows annotated with table-level role `Focal == 1.0`, overlapping `S01` calendar dates).

## 3. Eligibility, Hygiene & Deduplication Rules (Fixed Before Scoring)

Read every CSV with `encoding="utf-8-sig"`.

1. **Common interval rules (`4 <= n <= 10`):**
   - `n` must be an exact integer with `4 <= n <= 10` (`m = n - 1` gaps in `3..9`, giving `1` opening gap `k = 1`, `m - 2 >= 1` interior gaps `2 <= k <= m - 1`, and `1` terminal gap `k = m`).
   - All required intervals `ICI1 .. ICI_m` must parse as finite floats `>= 0.015 s`.
   - Any trailing interval column beyond `ICI_m` (up to `ICI30` in `S02`, `ICI9` in `S782M`/`S01`, `ICI25` in `S03`, `ICI40` in `S19A`) that is non-empty and parses as a non-zero float (`abs(val) > 0`) rejects the row (`trailing_ici`).

2. **Catalogue-specific parsing, stratification & deduplication:**
   - **`S02` (`pacific_coda_data.csv`):**
     - Require `date` stripped to parse strictly as 10-char ISO `YYYY-MM-DD`.
     - Require `clan_name` stripped in `{"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}`.
     - Require integer `4 <= nclicks <= 10` and integer `coda_type` (`parse_exact_int`).
     - **Exact dedup:** Within `(cohort, iso_date, nclicks)`, collapse exact duplicate `tuple(round(x, 6) for x in icis)`, keeping first in CSV order.
     - **Stratum key:** `(iso_date, str(coda_type_int), nclicks)`.
   - **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
     - Require `codacontam.strip().lower() == "clean"`.
     - Parse integer `(year, month, day)` -> valid `datetime.date(y, m, d).isoformat()`.
     - Require `loc.strip() in {"BAL", "HEL"}`, integer `4 <= nclicks <= 10`, and integer `codatype`.
     - **PRIMARY `T-3340` exclusion (mandatory in primary cohort):** Reject any row whose integer `codanum` is in the 33 listed second-copy IDs from `SOURCES.md` under `S782M`:
       `{135..148, 278, 279, 1029, 1030, 1032..1038, 2976, 3090..3092, 3095, 3096, 5917, 6101}`.
     - **Exact dedup:** Within `(cohort, iso_date, nclicks)`, collapse exact duplicate `tuple(round(x, 6) for x in icis)`, keeping first in CSV order.
     - **Stratum key:** `(iso_date, str(codatype_int), nclicks)`.
   - **`S01` (`DominicaCodas.csv`):**
     - Parse `Date.strip()` strictly as `DD/MM/YYYY` or `DD-MM-YYYY` -> `iso_date`.
     - Require `Clan.strip() in {"EC1", "EC2"}`.
     - Exclude unclassified/noise `CodaType`: reject if `CodaType.strip().lower()` is in `{"", "na", "#n/a", "unk", "noise", "-noise", "i"}` or ends with `"-noise"`.
     - Require integer `4 <= nClicks <= 10`.
     - **`tools/coda-pairs.csv` deduplication (`table == "DominicaCodas"`, `once` rule):** Using 1-based CSV line numbers, collect all `DominicaCodas` pairs `(line, other_line)` where both lines passed eligibility above; drop `behind = int(click_twice) if click_twice else max(line, other_line)`, then collapse remaining exact duplicates `(cohort, iso_date, nClicks, tuple(round(x, 6) for x in icis))`, keeping first in CSV order.
     - **Stratum key:** `(iso_date, CodaType.strip(), nClicks)`.
   - **`S03` (`codasp.galapagos.20260423.csv`):**
     - Parse `date.strip()` strictly as 8-digit `YYYYMMDD` -> `iso_date`.
     - Read `ICI1..ICI25`: count contiguous leading non-empty entries, reject if any non-empty follows an empty entry (`non_contiguous_ici`), set `n = m + 1`, require `4 <= n <= 10`.
     - **Exact dedup:** Within `("S03_GAL", iso_date, n)`, collapse exact duplicate `tuple(round(x, 6) for x in icis)`, keeping first in CSV order.
     - **Stratum key:** `(iso_date, "UNTYPED", n)` (untyped `(Date, nClicks)` strata).
   - **`S19A_FOCAL` (`dswp-2014-2016-retagged-maor-2025.csv`):**
     - Require `Focal` parses as `1.0` (strictly table-level annotation role).
     - Normalize `Date.strip()` (replacing `/` with `-` and Hebrew months `ינואר`->`01`, `פברואר`->`02`, `מרץ`->`03`, `אפריל`->`04`, `מאי`->`05`, `יוני`->`06`, `יולי`->`07`, `אוגוסט`->`08`, `ספטמבר`->`09`, `אוקטובר`->`10`, `נובמבר`->`11`, `דצמבר`->`12`) -> canonical ISO `YYYY-MM-DD`, and **assert 1-tag-to-1-canonical-ISO-date** across all rows in `S19A` (14 canonical ISO dates `2014-04-16` through `2016-05-13`).
     - **Tag-off cutoff ([`tools/s06.py`](../../tools/s06.py) line 31):** Parse `TsTo` as finite float; reject rows with `Tag.strip() == "sw106a"` and `TsTo >= 30625.0`.
     - Exclude unclassified/noise `guy_coda_type` (same rule as `S01`) and require integer `4 <= nClicks <= 10`.
     - **`tools/coda-pairs.csv` deduplication (`table == "S19A"`):**
       - **Primary (`once`):** For all eligible `S19A` pairs, drop `behind = int(click_twice) if click_twice else max(line, other_line)`, then collapse remaining exact duplicates.
       - **Sensitivity (`S19A_FOCAL_DROP_BOTH`):** Drop **both** `line` and `other_line` for all eligible `S19A` pairs, then collapse remaining exact duplicates.
     - **Stratum key:** `(iso_date, guy_coda_type.strip(), nClicks)`.

## 4. Statistical Estimators, Bootstrap, Permutation Test & Meta-Analysis

### 4.1 Within-Stratum Variance Profile & Three Contrasts

For each qualifying stratum `s` with `N_s >= 5` codas (`N_s >= 10` in `MIN_STRATUM_10`) and `m = n - 1` intervals (`3 <= m <= 9`):

- Let $y_{i,k} = \ln(\text{ICI}_{i,k})$ for coda $i \in s$ and gap position $k \in \{1, \dots, m\}$.
- Primary dispersion (`SD`): sample variance $v_{s,k} = \frac{1}{N_s - 1}\sum_{i \in s} (y_{i,k} - \bar{y}_{s,k})^2$ and regularized log-SD:
  $$L_{s,k} = \frac{1}{2}\ln(v_{s,k} + \epsilon^2), \qquad \epsilon = 10^{-3}\ (\epsilon^2 = 10^{-6}).$$
- Robust dispersion (`MAD_ROBUST`): $\text{MAD}_{s,k} = 1.4826 \times \text{median}_{i \in s}|y_{i,k} - \tilde{y}_{s,k}|$ where $\tilde{y}_{s,k} = \text{median}_{i \in s}(y_{i,k})$, and $L^{\text{MAD}}_{s,k} = \frac{1}{2}\ln(\text{MAD}_{s,k}^2 + 10^{-6})$.
- Compute the three pre-registered profile contrasts (plus descriptive `delta_term_open`):
  1. **Terminal vs. Interior (`delta_term`):**
     $$\Delta_{\text{term}, s} = L_{s,m} - \frac{1}{m - 2}\sum_{k=2}^{m-1} L_{s,k}.$$
  2. **Opening vs. Interior (`delta_open`):**
     $$\Delta_{\text{open}, s} = L_{s,1} - \frac{1}{m - 2}\sum_{k=2}^{m-1} L_{s,k}.$$
  3. **Linear position slope (`slope_pos`):** OLS slope of $L_{s,k}$ across normalized position $u_k = \frac{k - 1}{m - 1} \in [0, 1]$:
     $$\hat{\gamma}_s = \frac{\sum_{k=1}^{m}(u_k - 0.5)(L_{s,k} - \bar{L}_s)}{\sum_{k=1}^{m}(u_k - 0.5)^2}.$$
  4. **Descriptive Terminal vs. Opening (`delta_term_open`):** $L_{s,m} - L_{s,1}$.

### 4.2 Within-Date & Cohort Aggregation

For each cohort `c` (index `0..12`) and contrast $M \in \{\text{delta\_term}, \text{delta\_open}, \text{slope\_pos}, \text{delta\_term\_open}\}$:

- Retain qualifying dates `d` having at least one qualifying stratum (`N_s >= MIN_STRATUM_CODAS`).
- Date-level summary (inverse-variance / df-weighted across qualifying strata `s` on date `d`):
  $$\hat{\theta}_d = \frac{\sum_{s \in d} (N_s - 1)\,\theta_s}{\sum_{s \in d} (N_s - 1)}.$$
- Cohort-level estimate across the `D_c` qualifying dates:
  $$\bar{\theta}_c = \frac{1}{D_c}\sum_{d=1}^{D_c} \hat{\theta}_d.$$
  Also report median $\hat{\theta}_d$, fraction of dates with $\hat{\theta}_d > 0$, pooled `(N_s - 1)`-weighted mean across all qualifying strata, and equal-date mean centered log-SDs for opening, interior, and terminal positions (and per-position profiles at `n = 5`).

### 4.3 Date-Cluster Bootstrap (`B = 1,000`), Permutation (`B_perm = 2,000`), & LODO

1. **Date-cluster bootstrap 95% CI (`B = 1,000`):**
   - Seed `rng = random.Random(20270102 + 1000 * spec_idx + cohort_idx)` (`spec_idx`: `0` primary, `1` `S02_FINE_GRID`, `2` `S02_POST1993`, `3` `S02_REG_OMIT_20000409`, `4` `MAD_ROBUST`, `5` `MIN_STRATUM_10`, `6` `S19A_FOCAL_DROP_BOTH`).
   - On each draw `b = 1..1000`, sample `D_c` qualifying dates with replacement from the sorted list of qualifying dates, compute the draw mean across the `D_c` sampled date summaries $\hat{\theta}_d$ (equivalently, recomputing strata/dates on each drawn date cluster).
   - Report 2.5% and 97.5% linear-interpolated quantiles (`pos = p * (B - 1)`) and bootstrap standard error `SE_c` (`ddof = 1`).
2. **Within-stratum position permutation p-value (`B_perm = 2,000`):**
   - Seed `rng = random.Random(20270102 + 100000 + 1000 * spec_idx + cohort_idx)`.
   - Precompute position-centered log-ICI residuals $r_{i,k} = y_{i,k} - \bar{y}_{s,k}$ (or $y_{i,k} - \tilde{y}_{s,k}$ in `MAD_ROBUST`) for every coda $i$ in each qualifying stratum `s`.
   - On each permutation draw `r = 1..2000`, walk qualifying dates `d` in sorted ISO order, qualifying strata `s` on `d` in sorted `(coda_type, n)` order, and codas `i` in CSV order; copy `[r_{i,1}, ..., r_{i,m}]`, shuffle in place via `rng.shuffle`, recompute position sample variances/MADs $v^*_{s,k}$ across `i in s`, $L^*_{s,k}$, contrasts, date means $\hat{\theta}^*_d$, and cohort mean $\bar{\theta}^{*(r)}_c$.
   - Two-sided permutation p-value:
     $$p_{\text{perm}} = \frac{1 + \#\{r : |\bar{\theta}^{*(r)}_c| \ge |\bar{\theta}_c| - 10^{-15}\}}{B_{\text{perm}} + 1}.$$
3. **Leave-One-Date-Out (LODO) sensitivity per cohort (`D_c >= 2`):**
   - Omit each qualifying date `d` in turn, recompute $\bar{\theta}_{c,-d}$, and report `[min, max]`, sign preservation (`lodo_same_sign`), and top-leverage date.

### 4.4 Meta-Analysis Across the 12 Non-Overlapping Primary Cohorts

Across all primary cohorts with `D_c >= 2` and `SE_c > 0` (`K = 12` primary):

1. **DerSimonian-Laird (DL) RE meta-analysis:**
   - $v_c = \text{SE}_c^2$, $w_c = 1 / v_c$, $\hat{\mu}_{\text{FE}} = \sum w_c \hat{\theta}_c / \sum w_c$, $Q = \sum w_c(\hat{\theta}_c - \hat{\mu}_{\text{FE}})^2$, $I^2 = \max(0, (Q - (K - 1)) / Q) \times 100\%$, $C = \sum w_c - \sum w_c^2 / \sum w_c$, $\hat{\tau}^2_{\text{DL}} = \max(0, (Q - (K - 1)) / C)$.
   - RE weights $w^*_c = 1 / (v_c + \hat{\tau}^2_{\text{DL}})$, $\hat{\mu}_{\text{RE}} = \sum w^*_c \hat{\theta}_c / \sum w^*_c$, $\text{SE}_{\text{RE}} = (\sum w^*_c)^{-1/2}$, 95% normal CI $\hat{\mu}_{\text{RE}} \pm 1.959963984540054\,\text{SE}_{\text{RE}}$, $z = \hat{\mu}_{\text{RE}} / \text{SE}_{\text{RE}}$, $p_{\text{RE}} = \text{erfc}(|z| / \sqrt{2})$.
2. **Hartung-Knapp-Sidik-Jonkman (HKSJ) safer interval & prediction interval:**
   - $q_{\text{HK}} = \max\!\left(1.0,\ \frac{1}{K - 1}\sum w^*_c (\hat{\theta}_c - \hat{\mu}_{\text{RE}})^2\right)$, $\text{SE}_{\text{HK}} = \sqrt{q_{\text{HK}}}\,\text{SE}_{\text{RE}}$, 95% HKSJ CI $\hat{\mu}_{\text{RE}} \pm t_{K - 1, 0.975}\,\text{SE}_{\text{HK}}$, two-sided Student-$t$ $p_{\text{HK}}$ on `df = K - 1`.
   - When `K >= 3`, 95% prediction interval: $\hat{\mu}_{\text{RE}} \pm t_{K - 2, 0.975}\sqrt{\hat{\tau}^2_{\text{DL}} + \text{SE}_{\text{RE}}^2}$.
3. **Grouping sensitivity (primary):**
   - **6-group rollup:** Combine the 7 `S02` clans first via DL RE (`mu_S02`, `SE_S02^2`), then run DL RE + HKSJ across the 6 groups (`S02`, `S782M_BAL`, `S782M_HEL`, `S01_EC1`, `S01_EC2`, `S03_GAL`).
   - **4-group rollup:** Combine `S02` (7 clans), `S782M` (`BAL`+`HEL`), and `S01` (`EC1`+`EC2`) first via DL RE, then run DL RE + HKSJ across the 4 collections (`S02`, `S782M`, `S01`, `S03`).
4. **Leave-One-Cohort-Out (LOCO) RE sensitivity:** Omit each of the 12 primary cohorts in turn and recompute DL RE and HKSJ intervals on the remaining 11 cohorts.

## 5. Pre-Registered Sensitivity Analyses

1. **`S02_FINE_GRID` (`spec_idx = 1`):** Drop `S02` coarse-step rows (`1992-06-01 <= date <= 1993-04-30` where every gap satisfies `abs(g - 0.005 * round(g / 0.005)) < 0.000051`). Recompute all 7 `S02` cohorts and the 12-cohort meta-analysis.
2. **`S02_POST1993` (`spec_idx = 2`):** Restrict `S02` to `date >= "1994-01-01"`. Recompute qualifying `S02` cohorts (`D_c >= 2` and `SE_c > 0`) and the RE meta-analysis.
3. **`S02_REG_OMIT_20000409` (`spec_idx = 3`):** Omit the dominant `S02_REG` date `2000-04-09` and recompute `S02_REG` and the 12-cohort RE meta-analysis.
4. **`MAD_ROBUST` (`spec_idx = 4`):** Replace sample variance/SD with normal-consistent `MAD = 1.4826 * median(|y - median(y)|)` across all 13 cohorts and meta-analysis.
5. **`MIN_STRATUM_10` (`spec_idx = 5`):** Raise minimum stratum size from `5` to `10` codas per `(Date, CodaType, n)` stratum (`(Date, n)` in `S03`) across all 13 cohorts and meta-analysis.
6. **`S19A_FOCAL_DROP_BOTH` (`spec_idx = 6`):** Drop both rows of every eligible dual-focal pair in `tools/coda-pairs.csv` for `S19A_FOCAL`.

## 6. Pre-Registered Classification, Verdict & Destination Rules

For each contrast `M in {delta_term, delta_open, slope_pos}` and each cohort `c` with `D_c >= 5` qualifying dates:
- `POS_GRADIENT` if $\bar{\theta}_c > 0$, date-bootstrap 95% CI strictly `> 0`, and `p_perm < 0.05`;
- `NEG_GRADIENT` if $\bar{\theta}_c < 0$, date-bootstrap 95% CI strictly `< 0`, and `p_perm < 0.05`;
- `NULL` otherwise (`UNDERPOWERED` if `D_c < 5`).

For each primary contrast `M in {delta_term, delta_open, slope_pos}` and direction $s \in \{+1, -1\}$, define `passes(M, s)` as **ALL 6 gates** holding simultaneously in direction $s$:
1. **DL RE & HKSJ (12 cohorts):** 12-cohort $\hat{\mu}_{\text{RE}}$ has sign $s$, 95% DL CI strictly excludes 0 with Bonferroni-adjusted `p_RE < 0.05 / 3` (`0.0166667`), **AND** 12-cohort 95% HKSJ CI strictly excludes 0 in direction $s$.
2. **LOCO robustness:** All `12/12` Leave-One-Cohort-Out folds retain sign $s$ with 95% DL RE CI strictly excluding 0.
3. **Cohort consistency:** At least `8/12` primary cohorts have point estimate $\bar{\theta}_c$ in sign $s$, **AND** at least `5/12` primary cohorts are individually significant (`POS_GRADIENT` for $s=+1$, `NEG_GRADIENT` for $s=-1$).
4. **`S02` timing/date guards:** Both `S02_FINE_GRID` and `S02_POST1993` RE meta-analyses retain sign $s$ with 95% DL RE CI strictly excluding 0.
5. **Dominant-date, robust-MAD, & stratum-size guards:** `S02_REG_OMIT_20000409`, `MAD_ROBUST`, and `MIN_STRATUM_10` RE meta-analyses all retain sign $s$ with 95% DL RE CI strictly excluding 0.
6. **External `S19A_FOCAL` consistency:** `S19A_FOCAL` (`once` rule) is not individually significant in the opposite direction ($-s$).

**Final Verdict & Destination:**
- **`CONSISTENT_GRADIENT`** (destination: `theories/current/coda-gap-variance-profile.md`) if `passes(M, s)` is `True` for at least one `(M, s)` pair among `{delta_term, delta_open, slope_pos} x {+1, -1}`.
- **`HETEROGENEOUS_OR_NULL`** (destination: `theories/failed/coda-gap-variance-profile.md`) otherwise.

## 7. Planned Verification & Programmatic Rendering

1. Commit this `plan.md` alone in a standalone commit before writing or running `score.py`.
2. Write stdlib-only `experiments/coda-gap-variance-profile/score.py` (with `--self-test` and `--data-dir`), run it to produce `results.json` and `inputs.sha256`.
3. Write an independent stdlib-only verifier `experiments/coda-gap-variance-profile/check.py` (zero imports from `score.py`, accepts `--data-dir`) recomputing every SHA-256 digest, row/exclusion/dedup count, stratum/date/cohort estimate, bootstrap 95% CI, permutation p-value, LODO, DL/HKSJ meta-analysis, 6/4-group rollups, sensitivities, and verdict from the raw CSVs and verifying exact match with `results.json` (within `1e-9`).
4. Write `experiments/coda-gap-variance-profile/render_docs.py` (with `--check`) to generate `report.md` and the verdict-appropriate theory note directly from `results.json` with zero hand-copied numbers, zero unescaped `|` inside Markdown table headers, and explicit `--data-dir "$D"` replay commands.
