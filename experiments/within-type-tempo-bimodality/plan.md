# Pre-registered Plan: Unimodal Continuous Rubato vs. Discrete Tempo Sub-Modes Within Named Coda Types

- **Status:** Exploratory cross-ocean reanalysis of three familiar public coda catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues)). Does not alter any discovery or the progress bar.
- **Date frozen:** 2026-12-26 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

Within canonical named sperm whale coda types across three oceans — Pacific (`S02`, 7 clans), Mediterranean (`S782M`, `BAL`/`HEL`), and Caribbean (`S01`, `EC1`/`EC2`) — is log total coda duration $\ln(\text{Duration})$ within a `(Cohort, CodaType)` genuinely unimodal (continuous tempo rubato), or does it split into discrete fast/slow tempo sub-modes?

Two major catalogue artifacts can manufacture fake bimodality in pooled duration histograms:
1. **Recording-date / encounter mixing:** distinct encounters, social units, or recording sessions on different days often sit at different mean tempos, so pooling dates can create a multi-peaked distribution even when every individual encounter is unimodal. We therefore evaluate **within-date demeaned** $\ln(\text{Duration}) - \overline{\ln(\text{Duration})}_{\text{date}}$ as our **primary** test, compare it directly against **pooled raw** $\ln(\text{Duration})$ (secondary, to measure how much apparent bimodality is between-date shift), and run an independent **within-single-date** guard on individual `(Cohort, CodaType, Date)` cells with $n \ge 30$ calls.
2. **Timing-grid quantization:** early 1980s–1993 Pacific recordings in `S02` include coarser timing grids. We pre-register both a post-1993 filter (`S02_POST1993`) and a coarse-grid date exclusion (`S02_FINE_GRID`) to verify that no Pacific multimodality signal is driven by quantized timestamps.

## Pinned Inputs (never redistributed)

- **`S02` (Pacific, 7 clans):** `pacific_coda_data.csv` — SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
- **`S782M` (Mediterranean, `BAL`/`HEL`):** `data_MedSpermWhales_AnalysedCodas.csv` — SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- **`S01` (Caribbean / Dominica, `EC1`/`EC2`):** `DominicaCodas.csv` — SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.

## Eligibility & Hygiene Filters (fixed before scoring)

All three catalogues are parsed into `(catalogue, cohort, coda_type, iso_date, year, nclicks, icis, duration)` with strict pre-registered hygiene:

- **Common duration & ICI hygiene:** `nclicks >= 3`, contiguous finite positive `ICI1..ICI_{nclicks-1}` each `>= 0.015 s` (`15 ms`), finite `duration > 0`, and `|sum(ICI) - duration| <= 0.010 s` (`10 ms`).
- **`S02` (`pacific_coda_data.csv`):**
  - Keep `clan_name` in `{"FP", "PALI", "PO", "REG", "RI", "SH", "SI"}` (drop `#N/A` and empty).
  - Drop empty, `#N/A`, `NA`, `NaN`, `?`, or `NOISE`-containing `coda_type` labels.
  - Parse `date` strictly as ISO `YYYY-MM-DD` via `datetime.date(y, m, d).isoformat()` (dropping malformed calendar dates).
  - Deduplicate exact rows on `(iso_date, clan_name, coda_type, nclicks, tuple(round(x, 6) for x in icis))` (keeping first occurrence).
  - **Timing-grid sensitivity guards:**
    - `S02_POST1993`: restrict `S02` to `year >= 1994`.
    - `S02_FINE_GRID`: restrict `S02` to `year >= 1994` AND drop any `(iso_date, clan_name)` date on which `>= 50%` of individual ICIs fall on an exact `10 ms` grid (`abs(ici * 100 - round(ici * 100)) < 1e-4`).
- **`S782M` (`data_MedSpermWhales_AnalysedCodas.csv`):**
  - Keep `loc` in `{"BAL", "HEL"}`.
  - Contamination filter: require `codacontam == "clean"` (dropping contaminated rows).
  - Drop empty, `#N/A`, `NA`, `?`, or `NOISE`-containing `codatype` labels.
  - Parse calendar date from integer `(year, month, day)` via `datetime.date(y, m, d).isoformat()`.
  - Deduplicate exact rows on `(iso_date, loc, nclicks, tuple(round(x, 6) for x in icis))` (keeping first occurrence), removing the 19 known exact-duplicate Balearic rows before any scoring.
- **`S01` (`DominicaCodas.csv`):**
  - Keep `Clan` in `{"EC1", "EC2"}`.
  - Drop empty, `#N/A`, `NA`, `?`, or `*-NOISE` `CodaType` labels.
  - Parse both `dd/mm/yyyy` and `dd-mm-yyyy` date strings by normalizing `-` to `/` and validating `datetime.date(y, m, d).isoformat()`.
  - Deduplicate exact rows on `(iso_date, Clan, nClicks, tuple(round(x, 6) for x in icis))` (keeping first occurrence).

## Target Variable & Cell Definitions

Let $y_i = \ln(\text{Duration}_i)$ (natural log of coda duration in seconds).

1. **Primary (`WITHIN_DATE_DEMEANED`):**
   - Within each `(Catalogue, Cohort, CodaType)`, keep only dates $d$ with $n_d \ge 3$ calls (excluding 1-call and 2-call dates so exact-zero residuals do not create an artificial spike at `0`).
   - Require `n >= 50` total retained calls across `>= 5` retained dates.
   - Compute within-date demeaned residuals $r_i = y_i - \bar{y}_d$ for each retained call $i$ on date $d$.
2. **Secondary (`POOLED_RAW`):**
   - On the exact same qualifying `(Catalogue, Cohort, CodaType)` cells and retained dates (matched 1-to-1 with `WITHIN_DATE_DEMEANED`), evaluate raw pooled $y_i = \ln(\text{Duration}_i)$.
   - Also compute the between-date variance share $R^2_{\text{date}} = \text{Var}(\bar{y}_d) / \text{Var}(y)$ for each cell.
3. **Within-Single-Date Guard (`SINGLE_DATE`):**
   - Evaluate raw $y_i = \ln(\text{Duration}_i)$ inside every individual `(Catalogue, Cohort, CodaType, Date)` cell with $n \ge 30$ calls (zero cross-date mixing).

## Multimodality Metrics (100% Python stdlib, deterministic)

For any 1D sample $x_1, \dots, x_n$ with sample standard deviation $s > 10^{-9}$:

1. **2-Component vs 1-Component Gaussian Mixture Model ($\Delta\text{BIC}$, Ashman's $D$, $\pi_{\min}$):**
   - 1-component Gaussian MLE: $\ell_1 = -\frac{n}{2}(\ln(2\pi\hat{\sigma}^2) + 1)$, $\text{BIC}_1 = -2\ell_1 + 2\ln n$.
   - 2-component Gaussian Mixture Model (5 free parameters: $\pi_1, \mu_1, \mu_2, \sigma_1^2, \sigma_2^2$) fitted by deterministic EM (`max_iter = 200`, tolerance `1e-9`, variance floor $\sigma_k^2 \ge (0.05 s)^2$ to prevent degenerate point-mass spikes on quantized ties) from 5 fixed quantile starts for $(\mu_1^{(0)}, \mu_2^{(0)})$: `(0.20, 0.80)`, `(0.25, 0.75)`, `(0.33, 0.67)`, `(0.15, 0.65)`, `(0.35, 0.85)`, each with initial weight `0.5` and initial variance `(0.5 s)^2`. Keep the highest-likelihood converged fit, ordered $\mu_1 \le \mu_2$.
   - $\text{BIC}_2 = -2\ell_2 + 5\ln n$, $\Delta\text{BIC} = \text{BIC}_1 - \text{BIC}_2$ (positive favours 2 components).
   - Ashman's separation $D = \frac{\sqrt{2}\,|\mu_1 - \mu_2|}{\sqrt{\sigma_1^2 + \sigma_2^2}}$ and minor component weight $\pi_{\min} = \min(\pi_1, 1 - \pi_1)$.
2. **Sarle's Bimodality Coefficient (`BC`):**
   - Bias-adjusted skewness $g_1$ and excess kurtosis $g_2$:
     $$\text{BC} = \frac{g_1^2 + 1}{g_2 + \frac{3(n-1)^2}{(n-2)(n-3)}}$$
     (reported alongside the primary criteria; benchmark threshold `5/9 ≈ 0.5556`).
3. **Silverman Critical-Bandwidth Unimodality Test ($h_{\text{crit}}$ and $p_{\text{unimodal}}$):**
   - Evaluate the Gaussian KDE via linear binning on a fixed `M = 128` grid spanning $[\min(x) - 0.5 s, \max(x) + 0.5 s]$ and count local maxima (strict derivative sign changes from `+` to `-` on interior grid points).
   - Find $h_{\text{crit}} \in [0.05 s, 2.0 s]$ by 30-step bisection as the smallest bandwidth yielding $\le 1$ mode.
   - Run a variance-calibrated Silverman smoothed bootstrap (`B = 200` resamples, deterministic per-cell seed derived from `sha256(f"silverman:20261226:{cell_key}")`): resample $x^*$ with replacement, add $h_{\text{crit}} Z$ ($Z \sim \mathcal{N}(0, 1)$), rescale by $(1 + h_{\text{crit}}^2 / s^2)^{-1/2}$, and count how many resamples have $\ge 2$ modes at bandwidth $h_{\text{crit}}$.
   - $p_{\text{unimodal}} = (1 + \#\{\text{resamples with } \ge 2 \text{ modes}\}) / (B + 1)$.

## Cell-Level Classification & Pre-Registered Decision Rules

A cell is classified as **genuinely bimodal** (`is_bimodal = true`) iff **all three** criteria hold simultaneously:
- $\Delta\text{BIC} \ge 10.0$, AND
- Ashman's $D \ge 2.0$ and $\pi_{\min} \ge 0.10$ (well-separated non-trivial sub-modes, guarding against skewness/heavy tails), AND
- Silverman unimodality test rejects unimodality ($p_{\text{unimodal}} < 0.05$).

Let $K$ be the number of qualifying primary `WITHIN_DATE_DEMEANED` cells across `S02`, `S782M`, and `S01`, $K_{\text{bi,dem}}$ be the number classified as genuinely bimodal, `oc_bi` be the number of oceans (out of 3) with $\ge 1$ genuinely bimodal primary cell, and $K_{\text{bi,sd}} / K_{\text{sd}}$ be the genuinely bimodal fraction among qualifying `SINGLE_DATE` (`n >= 30`) cells.

- **`DISCRETE_SUBMODES`** (destination: `theories/current/within-type-tempo-bimodality.md`):
  - $K_{\text{bi,dem}} / K \ge 0.25$ across at least `2` of `3` oceans (`oc_bi >= 2`), AND
  - $K_{\text{bi,sd}} / K_{\text{sd}} \ge 0.15$, AND
  - Either `S02_FINE_GRID` retains $\ge 1$ genuinely bimodal cell or both `S782M` and `S01` retain $\ge 1$ genuinely bimodal cell.
- **`UNIMODAL_RUBATO`** (destination: `theories/failed/within-type-tempo-bimodality.md`):
  - $K_{\text{bi,dem}} / K < 0.10$ AND $K_{\text{bi,sd}} / K_{\text{sd}} < 0.10$.
- **`HETEROGENEOUS_OR_DATE_ARTIFACT`**:
  - All other outcomes (e.g., apparent bimodality collapses after within-date demeaning, is confined to a single ocean or subset of types, or depends on coarse timing grids).
  - Destination: `theories/failed/within-type-tempo-bimodality.md` if $K_{\text{bi,dem}} / K < 0.15$; `theories/current/within-type-tempo-bimodality.md` if $K_{\text{bi,dem}} / K \ge 0.15$.

## Independent Verification

A standalone Python stdlib-only `check.py` (zero imports from `score.py`) will independently read the three raw CSVs, verify all three SHA-256 digests, recompute all hygiene filters, cell counts, GMM $\Delta\text{BIC}$, Ashman's $D$, $\pi_{\min}$, Sarle's `BC`, Silverman $h_{\text{crit}}$ and $p_{\text{unimodal}}$, `POOLED_RAW` vs `WITHIN_DATE_DEMEANED` comparisons, `SINGLE_DATE` guards, `S02_POST1993` / `S02_FINE_GRID` sensitivities, and overall verdict against `results.json`.
