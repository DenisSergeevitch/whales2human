# T-2962 · Does Feeding-Buzz Duration Scale with Capture Depth on Norwegian Baseline Tags? (`S299R`)

- **PR:** [#2962](https://github.com/DenisSergeevitch/whales2human/pull/2962) (`@kviz781`)
- **Stage:** Stage 3 (single-whale depth-stratified foraging chase duration on Norway baseline tags; zero listener claim)
- **Frozen plan:** [`experiments/s299r-buzz-duration-vs-depth/plan.md`](../../experiments/s299r-buzz-duration-vs-depth/plan.md) (committed and pushed at `3bdec1b33` before scoring)
- **Verdict:** **`NOT_SUPPORTED`** (frozen rule label — **a depth effect is not excluded**) — across `893` feeding buzzes **before the first sonar** (`266` of which follow a no-sonar ship approach `NS`; dropping post-`NS` buzzes gives `+0.37`, `p = 0.56`) from `13` Norwegian tags (`12` day-clusters) in `S299R`, within-cluster `slope(ln duration ~ depth_km)` shows an exact `6/12` sign split around zero (`P1: b_bar = +0.1055 ln s / km`, exact `p_cluster = 0.8306`, `p_shift = 0.6567`, `95% CI [-0.7332, +1.0324]`), with Spearman rank correlation `G2: -0.0375` (`p_cluster = 0.7192`) and all-`BP` slope `G3: +0.1769` (`p_cluster = 0.6533`). Because the 95% CI spans `[-0.73, +1.03]` (far wider than the `0.15` threshold) and individual days strongly disagree (`sw17_191` Spearman `-0.69` vs. `sw16_131` `+0.45`), failing the frozen equal-day linear slope rule does **not** exclude a depth effect.

## 1. Motivation, Prior Published Result, and Scope

Isojunno et al. (2021, §3.2) already modelled log buzz duration on this `S299R` dataset and found support for a depth effect ("Buzzes were longer" at shallower depths). Our own `893` pre-sonar rows show the same non-monotonic depth profile: median buzz duration is `13.1 s` above `200 m`, `18.8 s` at `200–400 m`, `7.3 s` at `400–800 m`, and `6.6 s` deeper than `800 m`, with a pooled within-day slope of `-0.71` (`-1.38` to `+0.06`). Open PR [#2951](https://github.com/DenisSergeevitch/whales2human/pull/2951) (still open) showed that preceding search-train click pace and acceleration do not forecast ensuing feeding-buzz duration. Here we tested whether an **equal-day-cluster linear slope** `slope(ln duration ~ depth_km)` shows a consistent sign across Norwegian day-clusters before the first sonar.

## 2. Dataset, Hygiene, and Verification

- **Source:** Pinned `S299R` `s299r_supplement.csv` (`SHA-256 6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d`, never committed).
- **Hygiene:** Deduplicated exact `(ind, sfromtot)` pairs (first kept); each tag cut **before its first `CAS`/`HPS`/`MPS` sonar row** (`sfromtot < t_sonar`; note that `266` of the `893` buzzes follow the start of a no-sonar ship approach `NS`, and dropping post-`NS` buzzes gives `+0.37`, `p = 0.56`), requiring `label == 'BUZZ'`, `ExposureType == 'BP'`, `Focal == 'TRUE'`, `duration > 0`, `depth_first >= 0`; grouped into `12` day-clusters (`ind[:8]`, `>= 10` buzzes per cluster).
- **Self-test & independent verification:**
  - `score.py --self-test`: AR(1) null gave `b_bar = +0.0240` (`p_cl = 0.8809`, `p_sh = 0.8308`); planted `+0.50 / km` recovered `+0.4928` (`p_cl = 0.0063`, `p_sh = 0.0050`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 4 cohorts and exact `p_cluster` values to `max abs diff = 2.220e-16 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Cohort / Guard | Clusters / Tags / Buzzes | `b_bar` (`ln s / km` or `rho`) | Pos / Total | Exact `p_cluster` | `p_shift` | 95% Cluster Bootstrap CI |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| **`P1` pre-sonar OLS** | **12 / 13 / 893** | **`+0.1055`** | **6 / 12** | **`0.8306`** | **`0.6567`** | **`[-0.7332, +1.0324]`** |
| `G1` `depth_first >= 200 m` OLS | 10 / 11 / 644 | `-1.3003` | 4 / 10 | `0.1172` | `0.0080` | `[-2.9307, +0.0653]` |
| `G2` pre-sonar Spearman `rho` | 12 / 13 / 893 | `-0.0375` | 7 / 12 | `0.7192` | `0.4032` | `[-0.2361, +0.1436]` |
| `G3` all-`BP` OLS | 12 / 13 / 1,370 | `+0.1769` | 6 / 12 | `0.6533` | `0.3593` | `[-0.5621, +0.8852]` |

### Per-Day-Cluster Breakdown

| Day-Cluster | `P1` OLS (`ln s / km`) | `G1` `>= 200 m` OLS | `G2` Spearman `rho` | `G3` All-`BP` OLS |
| --- | ---: | ---: | ---: | ---: |
| `sw16_126` | `-0.4574` | `-2.2074` | `-0.0928` | `+0.5644` |
| `sw16_130` | `+0.8984` | `-7.0000` | `+0.1409` | `+1.5353` |
| `sw16_131` | `+0.8597` | `+0.3857` | `+0.4508` | `+0.8597` |
| `sw16_134` | `+0.2045` | `-1.9967` | `+0.0171` | `+0.9419` |
| `sw16_135` | `-1.1242` | `-0.2606` | `-0.6037` | `-1.0600` |
| `sw16_136` | `-2.1597` | `+0.6613` | `-0.0353` | `-0.7129` |
| `sw17_180` | `+3.6488` | — | `+0.2334` | `-0.5229` |
| `sw17_182` | `+0.4365` | — | `+0.1709` | `+2.5563` |
| `sw17_184` | `+1.7786` | `+1.1715` | `+0.2940` | `+1.4300` |
| `sw17_186` | `-0.4318` | `-0.4318` | `-0.3780` | `-0.3286` |
| `sw17_188` | `-0.4528` | `+0.2090` | `+0.0449` | `-1.0879` |
| `sw17_191` | `-1.9352` | `-3.5338` | `-0.6917` | `-2.0527` |

## 4. What to Preserve

- **A depth effect is not excluded:** Failing the frozen equal-day linear slope rule (`+0.1055`, 95% CI `[-0.7332, +1.0324]`, `6/12` positive, `p_cl = 0.8306`) reflects strong between-day heterogeneity (Spearman `-0.69` on `sw17_191` vs. `+0.45` on `sw16_131`) and non-monotonicity across depth bands (peaking at `200–400 m` at `18.8 s` and falling to `7.3 s` at `400–800 m` and `6.6 s` deeper, consistent with Isojunno et al. 2021 §3.2).
- **`G1` (`depth >= 200 m`) leverage:** `G1` yields `-1.3003` (`4/10` positive, exact `p_cl = 0.1172`, `p_shift = 0.0080`), but its steepest slope (`-7.000`) comes from `sw16_130` (`13` buzzes restricted to `200–285 m`); without `sw16_130`, the `G1` mean is `-0.67`, not `-1.30`. Any future test should model nonlinear depth / seafloor altitude (`bottom_depth - depth`) rather than a single linear depth slope.
