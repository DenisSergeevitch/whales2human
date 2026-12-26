# Pre-registered Plan: Raw Closing-Gap Scaling with Disjoint Opening Tempo in Mediterranean (`S782M`) and 2023 Galapagos (`S03`)

- **Status:** Exploratory cross-ocean follow-up to [T-1291](../../theories/failed/opening-tempo-closing.md) on two populations untouched by `T-1291`: Mediterranean [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, Hersh et al. 2026) and 2023 Galapagos [S03](../../SOURCES.md#s03-galapagos-codas) (`codasp.galapagos.20260423.csv`).
- **Date frozen:** 2026-12-25 (committed before any scoring script is written or executed).
- **Owner:** @lebedevilya with Antigravity.

## Question

[T-1291](../../theories/failed/opening-tempo-closing.md) retired the ratio-based closing-slowdown rule on `S02` Pacific codas after showing that ratio targets (`log(ICI_last / median(ICI_4..k-2))`) inherit denominator tempo scaling and fail a last-gap shuffle null, and recommended modeling the **raw closing gap** directly within matched coda types without a tempo-correlated ratio denominator.

Using strictly disjoint predictors and target on `nclicks >= 4` codas ($m = \text{nclicks} - 1 \ge 3$ gaps):
- **Target:** raw log closing gap $y = \log(\text{ICI}_m)$.
- **Predictor:** disjoint log opening tempo $x_{\text{open}} = \log(\text{mean}(\text{ICI}_1, \dots, \text{ICI}_{m-2}))$ (separated from $\text{ICI}_m$ by at least the penultimate gap $\text{ICI}_{m-1}$).

Does $x_{\text{open}}$ improve leave-one-date-out (LODO) forecasts of raw $\log(\text{ICI}_m)$ beyond a `(coda_type, nclicks)` baseline (`M0`) and beyond a within-`(date, cell)` last-gap shuffle null, and is the elasticity $\beta$ consistent with proportional tempo scaling ($\beta \approx 1$), sub-proportional scaling ($0 < \beta < 0.85$), or null ($\beta \approx 0$)?

## Pinned Inputs (never redistributed)

- `S782M`: `data_MedSpermWhales_AnalysedCodas.csv` — SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`.
- `S03`: `codasp.galapagos.20260423.csv` — SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`.

## Eligibility & Hygiene Filters (fixed before scoring)

- **S782M:** `codacontam.lower() == "clean"`, valid `(year, month, day)` ISO date, non-empty `loc` (`BAL`/`HEL`) and `codatype` (excluding `NA`, `#N/A`, `UNK`), `4 <= nclicks <= 10`, all `ICI1..ICI_m >= 0.015 s`, deduplicated within `(date, loc, nclicks)` at `<= 2 ms` max ICI tolerance.
- **S03:** valid `YYYYMMDD` ISO date, contiguous `ICI1..ICI_m` with `4 <= nclicks <= 10`, all `>= 0.015 s`, deduplicated within `(date, nclicks)` at `<= 2 ms` max ICI tolerance.
- **Subsets (all pre-registered):**
  1. `S782M_BY_TYPE` (primary Mediterranean): conditioning cell = `(codatype, nclicks)`, keeping cells with `>= 10` total calls across `>= 3` dates.
  2. `S782M_BAL_BY_TYPE` and `S782M_HEL_BY_TYPE`: regional splits of `S782M_BY_TYPE`.
  3. `S782M_BY_NC`: conditioning cell = `nclicks` only (directly comparable to `S03` which lacks `coda_type`).
  4. `S03_BY_NC` (primary Galapagos): conditioning cell = `nclicks` only (zero target leakage), keeping cells with `>= 10` total calls across `>= 3` dates.

## Model, Shuffle Null & Decision Rule

1. **Leave-one-date-out (LODO) evaluation** across all qualifying dates:
   - `M0` (baseline): predicts training-set cell mean $\hat{\mu}_{c}$ for each held-out call in cell $c$ (fallback to training global mean if cell $c$ has no training calls).
   - `M1` (augmented): predicts $\hat{\mu}_{c} + \hat{\beta}(x_{\text{open}} - \bar{x}_c)$, where $\hat{\beta}$ is the pooled within-cell OLS slope fit strictly on training dates (`sum((x - x_c)(y - y_c)) / sum((x - x_c)^2)`).
2. **Metrics:**
   - Equal-date mean MAE gain: $\Delta\text{MAE} = \text{mean}_d(\text{MAE}_{M0,d} - \text{MAE}_{M1,d})$ (positive = `M1` beats `M0`), plus 95% date-cluster bootstrap CI (`B = 1000`, seed `20261225`), fraction of dates with positive gain, pooled LODO $\Delta\text{MAE}$, and median LODO elasticity $\hat{\beta}$ with 95% date-bootstrap CI.
   - **Within-`(date, cell)` last-gap shuffle null** (`B_null = 199`, seed `20261225`): independently permute $y = \log(\text{ICI}_m)$ within each `(date, cell)` stratum and recompute LODO equal-date $\Delta\text{MAE}$; report null mean, null `p95`, and one-sided tail $p_{\text{null}} = (1 + \#\{\Delta_{\text{null}} \ge \Delta_{\text{obs}}\}) / (B_{\text{null}} + 1)$.
3. **Pre-registered verdict (evaluated on `S782M_BY_TYPE` and `S03_BY_NC`):**
   - `REPLICATED_BOTH` if BOTH `S782M_BY_TYPE` and `S03_BY_NC` have equal-date $\Delta\text{MAE} > +0.01$, 95% date-bootstrap CI excluding `0` above, and $p_{\text{null}} \le 0.05$.
   - `PARTIAL_ONE_BASIN` if exactly one of the two passes all three gates.
   - `NULL_BOTH` if neither passes.

## Independent Verification

A standalone stdlib `check.py` (zero imports from `score.py`) will independently verify both SHA-256 digests, row/cell counts, LODO MAE gains, bootstrap CIs, LODO elasticity $\hat{\beta}$, and the 199-draw shuffle null against `results.json`.
