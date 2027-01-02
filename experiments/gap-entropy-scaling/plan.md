# Pre-registered Plan: Cross-Ocean Scale-Invariant Rhythm Evenness (`Delta_E`) Scaling with Click Count

- **Status:** Pre-registered reanalysis of familiar public catalogues (`S02`, `S782M`, `S01`, `S03`, `S19A`). **Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding.
- **Date frozen:** 2026-12-26 (committed in its own standalone commit before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

Across sperm whale coda catalogues from three ocean basins, does scale-invariant rhythm evenness — measured by normalized Shannon gap-entropy $E = H(p) / \ln(n - 1)$ — systematically increase or decrease with coda click count $n \in [4, 12]$ **beyond** the exact finite-sample expectation of i.i.d. inter-click interval draws $E_{\text{iid}}(n)$, and does any scaling survive **excluding the terminal gap** ($\text{ICI}_{m}$)?

Prior cross-ocean work ([T-1762](../../theories/current/rhythm-universals.md), [T-2471](../../theories/current/README.md)) established that codas across Pacific, Mediterranean, and Caribbean populations frequently end with a lengthened final gap. Two confounds can produce a spurious positive slope of raw $E$ on $\ln(n - 1)$:

1. **Finite-sample Shannon entropy bias:** Even when gaps are drawn i.i.d. from a fixed positive marginal distribution, $\mathbb{E}[H(p)/\ln(m)]$ increases with $m = n - 1$ as the normalization denominator $\ln(m)$ grows.
2. **Terminal-gap dilution artifact:** A single fixed terminal lengthening contributes $1/m$ of the gaps; spreading that single long gap over more clicks mechanically increases full-coda $E$ with $n$ even if interior rhythm evenness is flat.

This plan neutralizes both confounds in advance by (1) subtracting a cohort- and click-count-specific Monte Carlo i.i.d. null $E_{\text{iid}}(\text{cohort}, n)$ to form **excess evenness** $\Delta E = E - E_{\text{iid}}(\text{cohort}, n)$, and (2) repeating the entire analysis after dropping the terminal gap (`E_no_last` on `nClicks >= 5`).

## Pinned Inputs (never redistributed)

All five CSV files are read locally outside the repository; no source rows or coordinates are published. Only column headers, date string formats, and categorical value inventories were checked prior to freezing this plan.

| Source ID | Filename | Pinned SHA-256 | Cohorts | Ledger entry |
| --- | --- | --- | --- | --- |
| `S02` | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 7 Pacific clans (`REG`, `SH`, `FP`, `PALI`, `PO`, `RI`, `SI`) | [S02 Pacific codas](../../SOURCES.md#s02-pacific-codas) |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 2 Mediterranean regions (`BAL`, `HEL`, `codacontam == "clean"`) | [S782M Mediterranean dialects](../../SOURCES.md#s782m-mediterranean-dialects) |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 2 Eastern Caribbean clans (`EC1`, `EC2`) | [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues) |
| `S03` | `codasp.galapagos.20260423.csv` | `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d` | 1 Galápagos 2023 cohort (`S03_GAL`) | [S03 Galapagos codas](../../SOURCES.md#s03-galapagos-codas) |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 1 Dominica focal-tag cohort (`S19A_FOCAL`, `Focal == 1`) | [S19A Retagged deployment](../../SOURCES.md#s19a-retagged-deployment) |

### Cohort Set & Recording Overlap

- **Primary non-overlapping cross-ocean set (12 cohorts):** `S02_REG`, `S02_SH`, `S02_FP`, `S02_PALI`, `S02_PO`, `S02_RI`, `S02_SI`, `S782M_BAL`, `S782M_HEL`, `S01_EC1`, `S01_EC2`, `S03_GAL` (canonical indices `0..11`). No recording dates overlap across `S02` (Pacific 1978–2014), `S782M` (Mediterranean 2003–2018), `S01` (Dominica 2005–2016), and `S03` (Galápagos 2023).
- **Focal-wearer validation cohort (index `12`):** `S19A_FOCAL` (Dominica DTAG focal wearers 2014–2016). Because `S19A` overlaps `S01` Dominica 2014–2016 recordings, `S19A_FOCAL` is scored identically and reported alongside the 12 cohorts, but is **excluded** from the primary 12-cohort cross-ocean rollup so Dominica 2014–2016 is never double-counted.

## Eligibility, Parsing & Deduplication Rules (fixed before scoring)

Read every CSV as UTF-8 (`utf-8-sig`).

1. **Common coda rules:**
   - Click count $n = \text{nClicks}$ must be an exact integer with $4 \le n \le 12$ (giving $m = n - 1 \in [3, 11]$ inter-click intervals; note `S782M` and `S01` provide `ICI1..ICI9`, capping their schemas at $n \le 10$).
   - Every required interval `ICI1 .. ICI_m` must parse as a finite float $\ge 0.015\text{ s}$.
   - Any trailing ICI column beyond `ICI_m` (up to `ICI30` in `S02`, `ICI9` in `S782M`/`S01`, `ICI25` in `S03`, `ICI40` in `S19A`) that is non-empty and parses as a non-zero float (`abs(val) > 0`) rejects the row (`"trailing_ici"`).
2. **Dataset-specific admission:**
   - **`S02`:** `date` stripped must parse strictly as ISO `YYYY-MM-DD` (`datetime.date.fromisoformat`, excluding year-only strings such as `1992`); `clan_name` stripped must be in `{"REG", "SH", "FP", "PALI", "PO", "RI", "SI"}`; `nclicks` exact integer in `[4, 12]`.
   - **`S782M`:** `codacontam` stripped lowercased must equal `"clean"`; `year`, `month`, `day` exact integers forming valid `datetime.date(y, m, d)` -> ISO `YYYY-MM-DD`; `loc` stripped in `{"BAL", "HEL"}`; `nclicks` exact integer in `[4, 10]`.
   - **`S01`:** `Date` stripped parsed strictly as `DD/MM/YYYY` or `DD-MM-YYYY` -> `datetime.date(y, m, d)` -> ISO `YYYY-MM-DD`; `Clan` stripped in `{"EC1", "EC2"}`; `CodaType` stripped must not be in `{"", "na", "#n/a", "unk"}` (case-insensitive) and must not end in `"-noise"` (case-insensitive); `nClicks` exact integer in `[4, 10]`.
   - **`S03`:** `date` stripped must be 8 digits `YYYYMMDD` forming valid `datetime.date(y, m, d)` -> ISO `YYYY-MM-DD`; count leading non-empty `ICI1..ICI25`, reject if any non-empty value appears after an empty value, set $n = \text{count} + 1$, require $4 \le n \le 12$.
   - **`S19A`:** `Focal` stripped must parse as float `1.0` (`Focal == 1`); `Date` stripped parsed as `DD-MM-YYYY` or `DD-<HebrewMonth>-YYYY` with Hebrew month map `{"מרץ": 3, "מאי": 5}` -> `datetime.date(y, m, d)` -> ISO `YYYY-MM-DD`; `nClicks` exact integer in `[4, 12]`.
3. **Deduplication:** Within each `(cohort, iso_date, nClicks)`, collapse exact duplicate ICI vectors using the rounded tuple `tuple(round(x, 6) for x in icis)`, keeping the first row in file order. Report total rows, exclusions by reason, collapsed duplicates, and retained unique codas per cohort.

## Metrics & Finite-Sample Null

### 1. Primary Metric: Full-Coda Excess Evenness (`Delta_E`)

For each retained coda with $n \in [4, 12]$ clicks ($m = n - 1$ gaps $g_1, \dots, g_m$):

$$p_k = \frac{g_k}{\sum_{j=1}^{m} g_j}, \qquad E = \frac{-\sum_{k=1}^{m} p_k \ln p_k}{\ln(m)}$$

- **Cohort-level finite-sample i.i.d. null $E_{\text{iid}}(\text{cohort}, n)$:**
  - Build the cohort's marginal ICI pool by sorting its retained unique codas by `(iso_date, nClicks, rounded_icis)` and concatenating all $m$ gaps from each coda.
  - For each `(cohort, n)` present in the cohort (canonical cohort index $c \in \{0, \dots, 12\}$), initialize `rng = random.Random(20261226 + c * 100 + n)` and draw $M = 2{,}000$ synthetic $m$-gap codas by sampling $m = n - 1$ intervals with replacement (`rng.choice(pool)`). Compute $E$ for each draw and set $E_{\text{iid}}(\text{cohort}, n)$ to the mean across the 2,000 draws.
  - **Excess evenness:** $\Delta E = E - E_{\text{iid}}(\text{cohort}, n)$.
  - Raw $E$ slopes are also reported alongside $\Delta E$ slopes to expose the magnitude of the finite-sample correction.

### 2. Crucial Guard: Terminal-Gap Exclusion (`Delta_E_no_last`)

To ensure that diluting a single lengthened terminal gap (`ICI_m`) over more clicks cannot artificially create a positive slope:

- Restrict to retained codas with $5 \le n \le 12$ ($m' = n - 2 \ge 3$ interior gaps $g_1, \dots, g_{m-1}$ after dropping $g_m$).
- Compute $E_{\text{no\_last}} = -\sum_{k=1}^{m'} q_k \ln q_k / \ln(m')$ where $q_k = g_k / \sum_{j=1}^{m'} g_j$.
- Build the cohort's interior-gap marginal ICI pool by sorting its retained $n \ge 5$ codas by `(iso_date, nClicks, rounded_icis)` and concatenating $g_1, \dots, g_{m-1}$.
- For each `(cohort, n)` with $n \ge 5$, initialize `rng = random.Random(20261226 + 10000 + c * 100 + n)` and draw $M = 2{,}000$ synthetic $m'$-gap codas (`rng.choice(interior_pool)`) to obtain $E_{\text{iid,no\_last}}(\text{cohort}, n)$.
- **Interior excess evenness:** $\Delta E_{\text{no\_last}} = E_{\text{no\_last}} - E_{\text{iid,no\_last}}(\text{cohort}, n)$, regressed within date on $\ln(n - 2)$ (with a secondary check on $\ln(n - 1)$ for direct slope-scale comparison).

## Within-Date OLS, Bootstrap CI & Sign-Flip Test

Within each cohort and each ISO date $d$:

- **Date qualification gate:** Retain dates with $\ge 5$ eligible codas spanning $\ge 2$ distinct click counts $n$ (ensuring $\sum (x_i - \bar{x}_d)^2 > 0$).
- **Within-date OLS slope:** With $x_i = \ln(n_i - 1)$ (primary) or $x_i = \ln(n_i - 2)$ (terminal-excluded guard) and $y_i = \Delta E_i$:
  $$\hat{\beta}_d = \frac{\sum_{i \in d} (x_i - \bar{x}_d)(y_i - \bar{y}_d)}{\sum_{i \in d} (x_i - \bar{x}_d)^2}$$
- **Cohort estimator:** Equal-date mean slope $\bar{\beta}_c = \frac{1}{D_c} \sum_{d=1}^{D_c} \hat{\beta}_d$, accompanied by median $\hat{\beta}_d$, fraction of dates with $\hat{\beta}_d > 0$, and pooled within-date-demeaned OLS slope.
- **Date-cluster bootstrap 95% CI (`B = 1000`):** Using `rng = random.Random(20261226 + 20000 + c)` (primary) and `20261226 + 30000 + c` (terminal-excluded), sample $D_c$ qualifying dates with replacement from the sorted qualifying date list, refitting the within-date OLS slope from raw $(x_i, y_i)$ on each sampled date and averaging across the $D_c$ draws. Report the 2.5% and 97.5% linear-interpolated quantiles (at positions $p(B - 1)$) and bootstrap standard error $\text{SE}_c$.
- **Date sign-flip test (`B_flip = 10000`):** Using `rng = random.Random(20261226 + 40000 + c)` (primary) and `20261226 + 50000 + c` (terminal-excluded), independently multiply each date slope $\hat{\beta}_d$ by $s_d \in \{-1, +1\}$ with probability $1/2$ and compute $\bar{\beta}_{\text{flip}} = \frac{1}{D_c}\sum_d s_d \hat{\beta}_d$. Two-sided $p_{\text{flip}} = (1 + \#\{|\bar{\beta}_{\text{flip}}| \ge |\bar{\beta}_c|\}) / (B_{\text{flip}} + 1)$.

## Cross-Cohort Heterogeneity & Pre-Registered Verdict

Across the **12 non-overlapping cohorts** (with `S19A_FOCAL` reported separately as focal-wearer validation):

- A cohort with $D_c \ge 5$ qualifying dates is individually classified as:
  - `POSITIVE` if $\bar{\beta}_c > 0$, 95% bootstrap CI strictly $> 0$, and $p_{\text{flip}} < 0.05$;
  - `NEGATIVE` if $\bar{\beta}_c < 0$, 95% bootstrap CI strictly $< 0$, and $p_{\text{flip}} < 0.05$;
  - `NULL` otherwise (`UNDERPOWERED` if $D_c < 5$).
- Report cross-cohort heterogeneity via equal-cohort mean and SD of $\bar{\beta}_c$, sign counts, significant cohort counts, and inverse-variance heterogeneity statistics ($Q$, $I^2$) using bootstrap $\text{SE}_c$.
- **Pre-registered verdict (on the 12 non-overlapping cohorts):**
  - `CONSISTENT_POSITIVE`: $\ge 9/12$ cohorts have $\bar{\beta}_c > 0$ and $\ge 6/12$ are `POSITIVE` on primary $\Delta E$, **and** $\ge 9/12$ have $\bar{\beta}_{\text{no\_last}, c} > 0$ with $\ge 6/12$ `POSITIVE` and positive equal-cohort mean on the terminal-excluded guard `Delta_E_no_last`.
  - `CONSISTENT_NEGATIVE`: symmetric criteria with $< 0$ and `NEGATIVE` on both primary $\Delta E$ and `Delta_E_no_last`.
  - `TERMINAL_ARTIFACT`: primary $\Delta E$ satisfies `CONSISTENT_POSITIVE` or `CONSISTENT_NEGATIVE`, but `Delta_E_no_last` fails the sign/significance persistence gate.
  - `HETEROGENEOUS_OR_NULL`: otherwise (report filed under `theories/failed/gap-entropy-scaling.md`; `CONSISTENT_POSITIVE` or `CONSISTENT_NEGATIVE` filed under `theories/current/gap-entropy-scaling.md`).

## Independent Verification

A standalone stdlib-only `check.py` (zero imports from `score.py`) will independently recompute all five SHA-256 digests, row/exclusion/deduplication counts, Monte Carlo i.i.d. nulls $E_{\text{iid}}$ and $E_{\text{iid,no\_last}}$, within-date OLS slopes, date-cluster bootstrap 95% CIs, date sign-flip $p$-values, heterogeneity statistics, and the pre-registered verdict against `results.json`.
