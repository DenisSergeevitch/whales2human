# T-3524 · Unbounded linear OLS of maximum dive depth on descent click-onset depth is not supported (`S429C`, `70` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging dive mechanics; zero listener or social-call claim; reused recordings)
- **PR:** [#3524](https://github.com/DenisSergeevitch/whales2human/pull/3524)
- **Frozen plan:** [`experiments/s429c-bottom-pace-vs-onset-depth/plan.md`](../../experiments/s429c-bottom-pace-vs-onset-depth/plan.md) (committed in `daf0f17cb` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-bottom-pace-vs-onset-depth/score.py) · [`check.py`](../../experiments/s429c-bottom-pace-vs-onset-depth/check.py) (pure Python stdlib, max diff `5.289e-11`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within an individual whale's deep foraging dives (`>= 6` dives per tag, `max_dive_z >= 200 m`, `dur >= 300 s`, `>= 30` clicks), does the depth of the first usual click on descent (`z_first`) linearly forecast the dive's eventual maximum depth (`max_dive_z`)? Under the pre-registered within-tag OLS slope (`P1`, `70` tags, `757` dives), **`NOT_SUPPORTED`**: the mean slope is `+0.1214 m/m` (`p = 0.7465`, `42/70` positive, 95% CI `[-0.4215, +0.5538]`), and recording-day clustering (`G3`, `55` days) is similarly noisy (`+0.1305`, `p = 0.7901`). The secondary mechanistic check (`G1`, bottom-phase `mean_ln_ici_bot ~ z_first_km + max_dive_z_km`) is also null (`+2.0237`, `p = 0.7174`, `25/70` pos).

However, the pre-registered rank-correlation guard (`G2`, Spearman `rho(z_first, max_dive_z)` on the exact same `70` tags) shows a modest positive monotonic association (`+0.1638`, `p = 0.0009`, `46/70` positive, 95% CI `[+0.0708, +0.2538]`), indicating that unbounded OLS slopes were destabilized by a small number of tags with narrow onset-depth variance. Because `P1`, `G3`, and `G4` did not pass the frozen `p < 0.01` gate, the pre-registered claim is **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Metric | Unit | Units | Dives | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (OLS `max_z ~ z_first`)** | Slope (m/m) | Tag | 70 | 757 | `+0.1214` | `0.7465` | `42/70` | `[-0.4215, +0.5538]` |
| **`G1` (secondary: `ln_ici_bot ~ z_first_km + max_z_km`)** | Partial slope | Tag | 70 | 757 | `+2.0237` | `0.7174` | `25/70` | `[-0.8166, +6.9693]` |
| **`G2` (Spearman `rho(z_first, max_z)`)** | Rank `rho` | Tag | 70 | 757 | `+0.1638` | `0.0009` | `46/70` | `[+0.0708, +0.2538]` |
| **`G3` (day-clustered `P1`)** | Slope (m/m) | Day (`70` tags) | 55 | 757 | `+0.1305` | `0.7901` | `34/55` | `[-0.5757, +0.6761]` |
| **`G4` (drop final dive)** | Slope (m/m) | Tag | 64 | 669 | `+1.2559` | `0.0178` | `36/64` | `[+0.0864, +3.3727]` |

## Strongest limitation & next decisive test

- **Strongest limitation:** Unbounded within-tag OLS slopes (`cov / var`) blow up when a whale starts clicking at nearly the same depth on every dive (`var(z_first)` small), swamping the across-tag mean even when most tags (`46/70`) have positive rank correlation (`G2`: `+0.1638`, `p = 0.0009`).
- **Next decisive test:** Pre-register a rank-based (`Spearman rho`) or pooled mixed-effects test with recording-day clustering on a new multi-region tag dataset (controlling for dive-to-dive serial autocorrelation and local bathymetry) to verify whether the `+0.16` rank-order association is genuine dive planning or bathymetric drift along a track.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-pace-vs-onset-depth/score.py --self-test
python3 -I experiments/s429c-bottom-pace-vs-onset-depth/score.py --data-dir "$D" --json-out "$D/t3524.json"
python3 -I experiments/s429c-bottom-pace-vs-onset-depth/check.py --data-dir "$D" --score-json "$D/t3524.json"
```
