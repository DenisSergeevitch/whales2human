# Pre-registered Plan: Fixed-ms vs Fixed-% Click-Timing Tolerance in 2023 Galapagos Sperm Whales (`S03`)

- **Status:** Exploratory cross-ocean follow-up to [T-1427](../../theories/current/weber.md), [T-1843](../../theories/failed/weber-all-clans.md), and [T-2124](../../theories/current/weber-mediterranean.md) on the 2023 Galapagos campaign table [S03](../../SOURCES.md#s03-galapagos-codas) (`codasp.galapagos.20260423.csv`, Whitehead & Sharma 2023 campaign). Measures as-marked catalogue scatter, not a biological clock without sub-millisecond audio re-marking.
- **Date frozen:** 2026-12-25 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

[T-1427](../../theories/current/weber.md) found that as-marked click-timing scatter in Dominica (`S01`) and Pacific Regular (`REG`) even codas is closer to fixed milliseconds (`~7–9 ms`) than a fixed percentage of gap length. [T-1843](../../theories/failed/weber-all-clans.md) tested all 7 historical Pacific clans (`S02`, 1985–2013) and found fixed-ms in `REG` (`+0.06165`) but a tie across the other 6 clans (`+0.00201`). [T-2124](../../theories/current/weber-mediterranean.md) tested the isolated Mediterranean population (`S782M`) and found fixed-ms beat fixed-% overall (`+0.23553`) while the fitted power-law exponent `beta_fit` was intermediate (`0.389` overall, `0.602` on 5–10 clicks).

None of those three studies tested the independent **2023 Galapagos campaign** (`S03`: 687 codas across 23 dates in Feb–Mar 2023, recorded a decade after `S02` with independent marking). Using the exact leave-one-call-out rhythm-template and leave-one-date-out (LODO) Gaussian NLL framework of `T-1843` and `T-2124`, does 2023 Galapagos as-marked timing scatter favour fixed milliseconds (`M_ms`), fixed percentage (`M_pct`), or tie between them?

## Pinned Input (never redistributed)

- `S03`: `codasp.galapagos.20260423.csv` — SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.

## Eligibility & Hygiene Filters (fixed before scoring)

- Valid `YYYYMMDD` calendar date parsed via `datetime.date(y, m, d).isoformat()`.
- Contiguous positive finite `ICI1..ICI_m` columns (no intermediate holes), each `>= 0.015 s` (`15 ms`), with `nclicks = m + 1`.
- Deduplicate within `(date, nclicks)` using `<= 2 ms` max ICI tolerance (matching `T-1843` and `T-2124`).
- Because `S03` does not include a `coda_type` column, grouping only by `(date, nclicks)` can mix distinct rhythm types of the same click count on one date. We therefore define **order-invariant connected-component rhythm clustering** within each `(date, nclicks)`: compute each call's relative-ICI vector $r_{i,k} = \text{ICI}_{i,k} / \sum_j \text{ICI}_{i,j}$, connect two calls if $\max_k |r_{i,k} - r_{j,k}| \le 0.12$, and keep connected components with at least `5` codas.
- **Primary sample (`ALL_4_10_CLUSTER`):** `4 <= nclicks <= 10` (`m >= 3` gaps), grouped by `(date, nclicks, rhythm_cluster)`, `n >= 5` calls per group.
- **Secondary subsets (all pre-registered):**
  - `NC_5_10_CLUSTER`: `5 <= nclicks <= 10` (exact `T-1843` click-count range), rhythm-clustered.
  - `NC_4_CLUSTER`: `nclicks == 4`, rhythm-clustered (paralleling `T-2124`'s 4-click vs 5–10-click comparison).
  - `ALL_4_10_UNCLUSTERED`: `4 <= nclicks <= 10`, grouped by `(date, nclicks)` without rhythm clustering (sensitivity to clustering).
  - `EVEN_CLUSTER` (`max(mean_gaps) / min(mean_gaps) < 1.3`) and `UNEVEN_CLUSTER` (`>= 1.3`): rhythm-evenness splits of `ALL_4_10_CLUSTER`.

## Model, Metrics & Decision Rule (identical to `T-1843` / `T-2124`)

1. Within each kept group of $n$ codas and $m$ gaps, compute leave-one-call-out rhythm template $G_{-i}$, predicted gaps $p_{i,k} = (\sum_j c_{i,j} / \sum_j G_{-i,j}) G_{-i,k}$ (in ms), residuals $r_{i,k} = c_{i,k} - p_{i,k}$, and degrees-of-freedom-scaled squared residuals $r^2_{i,k} = \frac{m}{m-1} r_{i,k}^2$.
2. Evaluate leave-one-date-out (LODO) Gaussian negative log-likelihood per gap for:
   - `M_ms`: constant variance $\sigma^2$ (fixed ms),
   - `M_pct`: proportional variance $(c \cdot p)^2$ (fixed %),
   - `M_fit`: power-law MLE $\sigma(p) = a (p / 200)^\beta$.
3. Primary statistic: $\Delta\text{NLL} = \text{NLL}(M_{\text{pct}}) - \text{NLL}(M_{\text{ms}})$ (positive favours fixed-ms; negative favours fixed-%), reported with 95% date-cluster bootstrap CI (`B = 1000`, seed `20261225`), equal-date mean $\Delta\text{NLL}$, fraction of dates favouring `M_ms`, median LODO $\beta_{\text{fit}}$, median group RMS/MAD scatter (ms), and within-group position-scaling slope `pos_beta` on uneven groups (`ratio >= 1.3`). Subsets with `< 5` qualifying dates return `null` (insufficient dates for LODO).
4. **Pre-registered verdict:**
   - `FIXED_MS` if `ALL_4_10_CLUSTER` has $\Delta\text{NLL} > +0.02$ and 95% date-bootstrap CI excludes `0` above.
   - `FIXED_PCT` if `ALL_4_10_CLUSTER` has $\Delta\text{NLL} < -0.02$ and 95% date-bootstrap CI excludes `0` below.
   - `MIXED_OR_TIE` otherwise.

## Independent Verification

A standalone stdlib `check.py` (zero imports from `score.py`) will independently verify the SHA-256 digest, row/group counts, connected-component rhythm clustering, LODO NLLs, $\Delta\text{NLL}$, date-bootstrap 95% CIs, LODO $\beta_{\text{fit}}$, median scatter, and `pos_beta` across all pre-registered subsets against `results.json`.
