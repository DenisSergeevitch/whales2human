# Pre-registered Plan: Within-Coda Adjacent vs Lag-2 Gap Coupling Across Pacific Clans and Dominica

- **Status:** Exploratory (reused public catalogues [S02](../../SOURCES.md#s02-pacific-codas) and [S01](../../SOURCES.md#s01-dominica-dialogues) `DominicaCodas.csv`).
- **Date frozen:** 2026-12-23 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

Within a sperm whale coda of a given `(clan, coda_type)` (Pacific, `S02`) or `(Unit, CodaType)` (Dominica, `S01/DominicaCodas.csv`), do **adjacent** inter-click intervals (`lag-1`: $g_j$ vs $g_{j+1}$) co-vary more strongly or less strongly than **non-adjacent** intervals (`lag-2`: $g_j$ vs $g_{j+2}$)?

Comparing `lag-1` against `lag-2` on unnormalized within-panel gap residuals avoids the mechanical negative correlation induced by dividing each coda by its own total duration, while cleanly separating three timing mechanisms:

1. **Whole-coda tempo scaling + independent per-gap clock noise** ($u_{i,j} = a_i + \varepsilon_{i,j}$ with independent $\varepsilon_{i,j}$): both `r1` and `r2` are positive and equal, so $\Delta r = r_1 - r_2 \approx 0$.
2. **Smooth within-coda tempo drift / local inertia**: adjacent gaps share a slowly varying internal rate more strongly than non-adjacent gaps, so $\Delta r = r_1 - r_2 > 0$.
3. **Wing–Kristofferson peripheral motor / click-picking boundary jitter** ($g_j = C_j + M_{j+1} - M_j$): shared click-boundary noise $M_{j+1}$ enters $g_j$ and $g_{j+1}$ with opposite signs, reducing lag-1 relative to lag-2 so $\Delta r = r_1 - r_2 < 0$.

## Pinned Inputs (never redistributed)

1. `S02`: `pacific_coda_data.csv` — SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`.
2. `S01`: `DominicaCodas.csv` — SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`.

## Eligibility & Hygiene Filters (fixed before scoring)

- **Common coda criteria:**
  - `nClicks >= 5` (so $m = \text{nClicks} - 1 \ge 4$ gaps, giving at least 3 lag-1 pairs and 2 lag-2 pairs per coda).
  - Exact $m$ positive finite ICIs (`ICI1..ICI_m`), each strictly within `(0.02, 3.0]` seconds; any trailing non-zero ICI column beyond $m$ rejects the row.
- **`S02` (`pacific_coda_data.csv`):**
  - Valid ISO calendar date (`YYYY-MM-DD`, checked with `datetime.date.fromisoformat`).
  - Non-empty `clan` (excluding `#N/A`, `NA`, `UNK`) and non-empty `coda_type` (excluding `#N/A`, `NA`, `UNK`, `*-NOISE`).
  - Panel key: `(clan, coda_type)`.
  - Drop exact duplicate rows on `(date, clan, coda_type, nClicks, rounded_ICIs_to_1e-6)`.
- **`S01` (`DominicaCodas.csv`):**
  - Parse both `dd/mm/yyyy` and `dd-mm-yyyy` calendar dates (verified with `datetime.date(y, m, d)`).
  - Non-empty `Unit` (excluding `UNK`, `NA`, `#N/A`) and non-empty `CodaType` (excluding `UNK`, `NA`, `#N/A`, and any value ending with `-NOISE` case-insensitively).
  - Panel key: `(Unit, CodaType)`.
  - Drop exact duplicate rows on `(iso_date, Unit, CodaType, nClicks, rounded_ICIs_to_1e-6)`.
- **Panel inclusion gate:**
  - Keep panels with at least `20` eligible codas spanning at least `2` distinct recording dates.

## Primary & Secondary Metrics

Within each kept panel $p$ with $n_p$ codas and $m$ gaps:

1. **Log-scale centered residuals (primary):** $u_{i,j} = \log(g_{i,j}) - \overline{\log(g_{\cdot, j})}$.
   - Compute Pearson correlation $r(j, k)$ across codas $i = 1 \dots n_p$ for every adjacent pair $(j, j+1)$ ($j = 1 \dots m-1$) and every lag-2 pair $(j, j+2)$ ($j = 1 \dots m-2$).
   - Panel means: $r_{1,p} = \text{mean}_{j=1}^{m-1} r(j, j+1)$, $r_{2,p} = \text{mean}_{j=1}^{m-2} r(j, j+2)$, and $\Delta r_p = r_{1,p} - r_{2,p}$.
2. **Linear-scale sensitivity (secondary):** identical computation on raw seconds residuals $v_{i,j} = g_{i,j} - \bar{g}_{\cdot, j}$ ($\Delta r_{\text{lin}, p}$).
3. **Even-rhythm panel subset (secondary):** panels whose per-position median template ratio $\max_j \text{med}(g_{\cdot, j}) / \min_j \text{med}(g_{\cdot, j}) \le 1.5$ (near-isochronous codas where structural pauses cannot confound adjacent-vs-lag-2 differences).
4. **Interior-only sensitivity (secondary):** on kept panels with $m \ge 5$ gaps (`nClicks >= 6`), drop the final gap $g_m$ completely and recompute $r_{1,\text{int},p}$, $r_{2,\text{int},p}$, and $\Delta r_{\text{int},p}$ on gaps $1 \dots m-1$ only (ruling out `W01` final-gap effects).
5. **Group-level rollups:** equal-panel mean $\Delta r$, proportion of panels with $\Delta r > 0$, equal-clan mean (across Pacific clans in `S02`), and equal-unit mean (across Dominica units in `S01`).

## Inference & Decision Rule

- **Date-cluster bootstrap (`B = 1000`, seed `20261223`):** resample distinct recording dates within each corpus with replacement, recomputing panel residuals and equal-panel mean $\Delta r$ (retaining panels with $\ge 10$ codas in a draw) to obtain 95% percentile CIs.
- **Within-coda gap-order permutation test (`B = 1000`, seed `20261223`):** standardize each column $u_{i,j}$ to mean 0, std 1 within its panel, then independently permute the $m$ standardized gap values within each coda $i$ (preserving every coda's exact whole-coda tempo mean and within-coda variance, destroying only lag-1 vs lag-2 adjacency). Two-sided $p_{\text{perm}} = (1 + \#\{|\Delta r_{\text{perm}}| \ge |\Delta r_{\text{obs}}|\}) / (B + 1)$.
- **Pre-registered verdict:**
  - `DRIFT` if equal-panel $\Delta r > +0.02$, 95% date-bootstrap CI excludes `0` above, and $p_{\text{perm}} < 0.01$ in **both** `S02` and `S01/DominicaCodas.csv`, and the same sign holds on the even-rhythm subset.
  - `JITTER` if equal-panel $\Delta r < -0.02$, 95% date-bootstrap CI excludes `0` below, and $p_{\text{perm}} < 0.01$ in **both** corpora, and the same sign holds on the even-rhythm subset.
  - `NULL_OR_MIXED` otherwise.

## Independent Verification

A standalone stdlib `check.py` (zero imports from `score.py`) will independently verify SHA-256 hashes, row/panel counts, primary `r1`/`r2`/`delta_r`, linear-scale `delta_r_lin`, even-rhythm subset, interior-only (`nClicks >= 6`) subset, equal-clan / equal-unit rollups, date-bootstrap CIs, and gap-order permutation p-values.
