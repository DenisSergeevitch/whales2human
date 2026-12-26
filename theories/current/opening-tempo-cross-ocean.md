# Retrospective Length-Conditioned Closing-Gap Scaling with Disjoint Opening Tempo in Mediterranean (`S782M`) and 2023 Galapagos (`S03`)

- **ID:** T-2850 · [#2850](https://github.com/DenisSergeevitch/whales2human/pull/2850) · **Owner:** @lebedevilya with Antigravity · **Date:** 2026-12-25
- **Pre-registered plan:** [experiments/opening-tempo-cross-ocean/plan.md](../../experiments/opening-tempo-cross-ocean/plan.md) (frozen in commit `7729a61ef` before scoring).
- **Scope caveat (length conditioning):** Because the conditioning cells use final `nclicks` (and published `codatype` in `S782M`), which are known only after a coda ends, the LODO gains below quantify a **retrospective, length-conditioned within-coda association**, not an online causal prefix forecast.
- **Verdict:** **`REPLICATED_BOTH` (reanalysis of familiar catalogues, not independent replication)** — Modeling the raw log closing gap $y = \log(\text{ICI}_m)$ directly from strictly disjoint opening tempo $x_{\text{open}} = \log(\text{mean}(\text{ICI}_1\dots\text{ICI}_{m-2}))$ (separated by at least $\text{ICI}_{m-1}$) beats both the cell-mean baseline `M0` and the 199-draw within-`(date, cell)` last-gap shuffle null (`p_null = 0.0050`) in both catalogues not used by `T-1291`:
  - **Mediterranean (`S782M_BY_TYPE`, within published `(codatype, nclicks)`):** equal-date $\Delta\text{MAE} = +0.01692$ (`95%` date-bootstrap CI `[+0.01109, +0.02251]`, `85/110` dates > 0, null `p95 = +0.00767`, `p_null = 0.0050`), pooled within-cell elasticity $\hat{\beta} = +0.3566$ (`95%` date-cluster refit bootstrap CI `[+0.3210, +0.3978]`). This `~0.36` slope is a **pooled average across heterogeneous coda types**, not a universal positive rule: per-type slopes range from significantly negative (`codatype 49`: `-0.1773`, CI `[-0.2706, -0.0735]`) and near-zero (`62`, `71`, `82`) to strongly positive (`42`: `+0.6354`, CI `[+0.5110, +0.7699]`; `53`: `+1.1343`, CI `[+0.8207, +1.3693]`).
  - **2023 Galapagos (`S03_BY_NC`, by `nclicks`):** equal-date $\Delta\text{MAE} = +0.07095$ (`95%` date-bootstrap CI `[+0.02086, +0.12009]`, `17/23` dates > 0, null `p95 = +0.04805`, `p_null = 0.0050`), pooled within-cell elasticity $\hat{\beta} = +0.4170$ (`95%` date-cluster refit bootstrap CI `[+0.2575, +0.5924]`). Because `S03` lacks `coda_type` labels, this `nclicks`-conditioned slope cannot establish within-type scaling.

## Question, Prior Work & What `#2850` Adds

[T-1291](../failed/opening-tempo-closing.md) retired the ratio-based closing-slowdown rule on `S02` Pacific codas after showing that ratio targets (`log(ICI_last / median(ICI_4..k-2))`) inherit denominator tempo scaling and fail a last-gap shuffle null, and recommended modeling the **raw closing gap** directly within matched coda types without a tempo-correlated ratio denominator.

Both catalogues analyzed here — Mediterranean [S782M](../../SOURCES.md#s782m-mediterranean-dialects) (`data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `67148f6e…`) and 2023 Galapagos [S03](../../SOURCES.md#s03-galapagos-codas) (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6…`) — were **not used by `T-1291`**, but they are familiar catalogues already examined for last-gap scaling in earlier repo work:
- [T-2631](cross-ocean-gap-elasticity.md) already reported leave-one-gap-out last-gap elasticities in both files (`S782M` all: `beta_last = +0.371`; `S03` all: `beta_last = +0.290`) alongside interior-gap elasticities (`+0.834` and `+0.322`), concluding that the last gap is stiffer than interior gaps in `S782M` and noisy in `S03`.
- [T-1388](last-gap.md) already showed on Mediterranean and Pacific calls with slow endings that the last gap is only loosely tied to the opening (`r = 0.28` in the Mediterranean vs `0.60` among opening gaps).

Accordingly, `REPLICATED_BOTH` here is a **reanalysis of familiar catalogues, not an independent replication**. What `#2850` adds beyond `T-2631` and `T-1388` is: (1) a strictly disjoint opening-tempo predictor (`ICI_1..m-2`, separated from `ICI_m` by at least `ICI_{m-1}`), (2) out-of-date LODO MAE evaluation against the cell-mean baseline `M0`, (3) a 199-draw within-`(date, cell)` last-gap shuffle null that preserves date-level co-movement, and (4) explicit per-coda-type slope heterogeneity across all 21 qualifying `S782M` `(codatype, nclicks)` cells.

## Results (generated directly from [`results.json`](../../experiments/opening-tempo-cross-ocean/results.json))

### Pooled Subsets

| Subset | Dates | Cells | Calls | `MAE(M0)` | `MAE(M1)` | Equal-date `Delta MAE` [95% boot CI] | Pooled `Delta MAE` | Dates > 0 | Median LODO `beta` [95% refit boot CI] | Last-gap Null Mean / `p95` (`p_null`) |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | --- | --- |
| `S782M_BY_TYPE` (primary Med, by `codatype, nclicks`) | 110 | 21 | 4,315 | 0.14788 | 0.13096 | `+0.01692 [+0.01109, +0.02251]` | `+0.01692` | `85/110` | `+0.3566 [+0.3210, +0.3978]` | `+0.00671` / `+0.00767` (`p=0.0050`) |
| `S782M_BAL_BY_TYPE` (Balearic) | 71 | 13 | 2,219 | 0.11953 | 0.09656 | `+0.02297 [+0.01547, +0.03154]` | `+0.02194` | `59/71` | `+0.3802 [+0.3364, +0.4589]` | `+0.00780` / `+0.00937` (`p=0.0050`) |
| `S782M_HEL_BY_TYPE` (Hellenic) | 41 | 20 | 2,069 | 0.19257 | 0.18279 | `+0.00978 [+0.00437, +0.01536]` | `+0.00916` | `26/41` | `+0.3307 [+0.2707, +0.3886]` | `+0.00405` / `+0.00518` (`p=0.0050`) |
| `S782M_BY_NC` (Med, `nclicks` only) | 110 | 7 | 4,375 | 0.34771 | 0.21338 | `+0.13433 [+0.11483, +0.15360]` | `+0.10674` | `102/110` | `+0.3631 [+0.3353, +0.3939]` | `+0.08338` / `+0.08653` (`p=0.0050`) |
| `S03_BY_NC` (primary Galapagos, `nclicks` only) | 23 | 6 | 522 | 0.53015 | 0.45920 | `+0.07095 [+0.02086, +0.12009]` | `+0.08192` | `17/23` | `+0.4170 [+0.2575, +0.5924]` | `+0.03781` / `+0.04805` (`p=0.0050`) |

### Per-Coda-Type Slopes in `S782M_BY_TYPE` (date-cluster refit bootstrap 95% CIs, `B = 1000`)

The pooled Mediterranean slope (`+0.3566 [+0.3210, +0.3978]`) is an average across strongly heterogeneous coda types rather than a uniform scaling rule. In particular, `codatype 49` (`444` calls, `34` dates) has a **negative** opening-to-closing slope (`-0.1773`, CI `[-0.2706, -0.0735]`), types `62`, `71`, and `82` are near zero with CIs spanning `0`, whereas types such as `42` (`+0.6354`, CI `[+0.5110, +0.7699]`) and `53` (`+1.1343`, CI `[+0.8207, +1.3693]`) scale strongly.

| `codatype` | `nclicks` | Dates | Calls | Within-cell `beta` | 95% date-refit boot CI |
| --- | ---: | ---: | ---: | ---: | --- |
| `43` | 4 | 46 | 843 | `+0.3042` | `[+0.2830, +0.3489]` |
| `49` | 4 | 34 | 444 | `-0.1773` | `[-0.2706, -0.0735]` |
| `41` | 4 | 44 | 433 | `+0.3918` | `[+0.2906, +0.4865]` |
| `42` | 4 | 55 | 373 | `+0.6354` | `[+0.5110, +0.7699]` |
| `47` | 4 | 36 | 352 | `+0.5048` | `[+0.0489, +0.9873]` |
| `46` | 4 | 48 | 306 | `+0.5047` | `[+0.3770, +0.6388]` |
| `45` | 4 | 49 | 282 | `+0.0910` | `[+0.0178, +0.1787]` |
| `54` | 5 | 45 | 231 | `+0.3686` | `[+0.2703, +0.4781]` |
| `61` | 6 | 44 | 155 | `+0.5646` | `[+0.4591, +0.6779]` |
| `71` | 7 | 28 | 131 | `+0.0026` | `[-0.2031, +0.1793]` |
| `62` | 6 | 33 | 118 | `+0.0681` | `[-0.1088, +0.2598]` |
| `48` | 4 | 28 | 97 | `+0.5164` | `[+0.3150, +0.6963]` |
| `53` | 5 | 32 | 94 | `+1.1343` | `[+0.8207, +1.3693]` |
| `52` | 5 | 31 | 90 | `+0.1952` | `[+0.1141, +0.2741]` |
| `82` | 8 | 28 | 90 | `+0.0901` | `[-0.0902, +0.3661]` |
| `44` | 4 | 33 | 89 | `+0.2949` | `[+0.1350, +0.4792]` |
| `55` | 5 | 26 | 83 | `+0.4689` | `[-0.0366, +1.1811]` |
| `72` | 7 | 20 | 40 | `+0.5377` | `[+0.4273, +0.7336]` |
| `51` | 5 | 21 | 38 | `+0.4410` | `[+0.3201, +0.6156]` |
| `81` | 8 | 10 | 13 | `+0.7145` | `[+0.0838, +1.4120]` |
| `83` | 8 | 9 | 13 | `+0.2619` | `[+0.1062, +0.5619]` |

## Limits & Interpretation

- **Reanalysis of familiar catalogues, not independent replication:** Both `S782M` and `S03` were previously scored for last-gap elasticity in [T-2631](cross-ocean-gap-elasticity.md) (`beta_last = +0.371` and `+0.290`) and Mediterranean last-gap coupling was previously analyzed in [T-1388](last-gap.md). Passing the pre-registered `REPLICATED_BOTH` gate verifies the disjoint-opening LODO MAE gain and within-`(date, cell)` shuffle null on these catalogues, but does not constitute independent out-of-sample replication on unseen populations.
- **Retrospective length-conditioned design:** Conditioning `M0` and `M1` on final `nclicks` (and published `codatype` in `S782M`) uses full-coda length information unavailable at click `m-1`; this establishes a retrospective within-coda scaling association rather than a real-time causal prefix forecast.
- **Pooled average vs. per-type heterogeneity:** The pooled Mediterranean elasticity (`+0.3566`, refit CI `[+0.3210, +0.3978]`; Balearic `+0.3802 [+0.3364, +0.4589]`, Hellenic `+0.3307 [+0.2707, +0.3886]`) averages over divergent coda types—including significantly negative `49` (`-0.1773`), near-zero `62`/`71`/`82`, and high-slope `42` (`+0.6354`) and `53` (`+1.1343`)—so closing-gap scaling is **type-dependent**, not a universal positive rule across all coda types.
- **Type-mixture caveat on `S03_BY_NC`:** `S03` lacks published `coda_type` labels, so its `nclicks`-only slope (`+0.4170 [+0.2575, +0.5924]`) and MAE gain (`+0.07095`) **cannot establish within-type scaling**. Comparing `S782M_BY_NC` (`+0.13433`) vs `S782M_BY_TYPE` (`+0.01692`) shows that `nclicks`-only conditioning absorbs substantial between-type variation into the MAE gain.
- **Row hygiene:** `S782M`: `5,291` total rows → `4,375` clean deduplicated `4–10`-click calls (`412` contaminated, `412` outside `4–10` clicks, `91` `<= 2 ms` duplicates, `1` short/bad gap); `S03`: `687` total rows → `529` deduplicated `4–10`-click calls (`150` outside `4–10` clicks, `6` short/bad gap, `2` `<= 2 ms` duplicates).
- **Within-date vs date-level coupling:** Because shuffling $y$ within `(date, cell)` preserves date-level co-movement between `x_open` and `y`, the null `p95` is positive (`+0.00767` in `S782M_BY_TYPE`, `+0.04805` in `S03_BY_NC`), yet observed LODO gain exceeds every one of 199 within-`(date, cell)` shuffles (`p_null = 0.0050` across all 5 subsets), establishing within-call coupling beyond day-level drift.
- **As-marked catalogues without caller IDs:** Neither `S782M` nor `S03` has verified per-call individual whale identities or direct-path audio re-marking.
- **Next step:** Test raw closing-gap elasticity within individual whales and matched coda types on caller-attributed multi-tag deployments from unseen encounters (e.g., future localized recordings) and evaluate prefix-only (non-length-conditioned) online forecasts.

## Reproduce

Python 3.11+, standard library only. Obtain `S782M` and `S03` separately outside git.

```sh
python3 -I experiments/opening-tempo-cross-ocean/score.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s03 "$D/S03/codasp.galapagos.20260423.csv" \
  --out experiments/opening-tempo-cross-ocean/results.json

python3 -I experiments/opening-tempo-cross-ocean/check.py \
  --s782m "$D/S782M/data_MedSpermWhales_AnalysedCodas.csv" \
  --s03 "$D/S03/codasp.galapagos.20260423.csv"
```
