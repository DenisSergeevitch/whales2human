# T-3524 · Unbounded linear OLS of deepest listed click depth on first listed click depth per segment is not supported (`S429C`, `70` tags)

- **Verdict:** `NOT_SUPPORTED` (Stage 3; individual foraging click-segment depth statistics; zero listener or social-call claim; reused recordings)
- **PR:** [#3524](https://github.com/DenisSergeevitch/whales2human/pull/3524)
- **Frozen plan:** [`experiments/s429c-bottom-pace-vs-onset-depth/plan.md`](../../experiments/s429c-bottom-pace-vs-onset-depth/plan.md) (committed in `daf0f17cb` before scoring)
- **Scorer & independent verifier:** [`score.py`](../../experiments/s429c-bottom-pace-vs-onset-depth/score.py) · [`check.py`](../../experiments/s429c-bottom-pace-vs-onset-depth/check.py) (pure Python stdlib, max diff `5.289e-11`)
- **Dataset:** Reused `S429C` (`clall.txt` + `ListOfTagsUsed.txt`, `118` listed tags across 7 global regions; excludes 32 unlisted sonar-exposed tags; credits Tiago A. Marques' supplement and the original multi-site tag teams, including the Dominica Sperm Whale Project).

## Plain-language summary

Within an individual tag's `> 120 s`-delimited click segments (`>= 6` qualifying segments per tag, deepest listed click `max_seg_z >= 200 m`, `dur >= 300 s`, `>= 30` listed clicks), does the depth of the first listed click (`z_first`) linearly forecast the segment's deepest listed click (`max_seg_z`)? Under the pre-registered within-tag OLS slope (`P1`, `70` tags, `757` segments), **`NOT_SUPPORTED`**: the mean slope is `+0.1214 m/m` (`p = 0.7465`, `42/70` positive, 95% CI `[-0.4215, +0.5538]`), and recording-day clustering (`G3`, `55` days) is similarly noisy (`+0.1305`, `p = 0.7901`). The secondary mechanistic check (`G1`, deepest-layer `mean_ln_ici_bot ~ z_first_km + max_seg_z_km`) is also null (`+2.0237`, `p = 0.7174`, `25/70` pos).

However, the pre-registered rank-correlation guard (`G2`, Spearman `rho(z_first, max_seg_z)` on the exact same `70` tags / `757` segments) shows a modest positive monotonic association (`+0.1638`, `p = 0.0009`, `46/70` positive, 95% CI `[+0.0708, +0.2538]`), indicating that unbounded OLS slopes were destabilized by a small number of tags with narrow first-click depth variance. Because `P1`, `G3`, and `G4` did not pass the frozen `p < 0.01` gate, the pre-registered claim is **`NOT_SUPPORTED`**.

## Observed results vs. pre-registered guards

| Spec | Metric | Unit | Units | Segments | `mean_stat` | `p_val` | Pos units | 95% boot CI |
| :--- | :--- | :--- | ---: | ---: | ---: | ---: | ---: | :--- |
| **`P1` (OLS `max_seg_z ~ z_first`)** | Slope (m/m) | Tag | 70 | 757 | `+0.1214` | `0.7465` | `42/70` | `[-0.4215, +0.5538]` |
| **`G1` (secondary: `ln_ici_bot ~ z_first_km + max_seg_z_km`)** | Partial slope | Tag | 70 | 757 | `+2.0237` | `0.7174` | `25/70` | `[-0.8166, +6.9693]` |
| **`G2` (Spearman `rho(z_first, max_seg_z)`)** | Rank `rho` | Tag | 70 | 757 | `+0.1638` | `0.0009` | `46/70` | `[+0.0708, +0.2538]` |
| **`G3` (day-clustered `P1`)** | Slope (m/m) | Day (`70` tags) | 55 | 757 | `+0.1305` | `0.7901` | `34/55` | `[-0.5757, +0.6761]` |
| **`G4` (drop final segment)** | Slope (m/m) | Tag | 64 | 669 | `+1.2559` | `0.0178` | `36/64` | `[+0.0864, +3.3727]` |

## Strongest limitation & next decisive test

- **Strongest limitations:**
  1. **Repeated/split dives and unverified boundaries:** Segmenting `clall.txt` by `> 120 s` gaps can split a single physical dive into multiple segments and miss the true maximum dive depth (for example, as noted by `@DenisSergeevitch` in review using `S06` pressure records, on `sw15_078a` `clall.txt` IDs `2290130` and `2290131` are `215.58 s` apart while `S06` pressure remains deeper than `784 m` and reaches `877.22 m` above both segment click maxima, so the second segment begins mid-dive at `865.04 m` and both segments enter the fit). The frozen metrics therefore measure only **first and deepest listed clicks per `> 120 s` segment**, not verified descent click onset or true maximum dive depth.
  2. **Unbounded OLS instability:** Unbounded within-tag OLS slopes (`cov / var`) blow up when `var(z_first)` is small, swamping the across-tag mean even when `46/70` tags show positive rank correlation (`G2`: `+0.1638`, `p = 0.0009`).
- **Next decisive test:** Pre-register a rank-based (`Spearman rho`) or pooled mixed-effects test with recording-day clustering on a dataset with **independently checked dive boundaries and continuous pressure-sensor depth coverage** (plus local bathymetry controls) to test true descent click onset against true maximum dive depth without split-dive artifacts.

## Reproduction

```bash
python3 -I experiments/s429c-bottom-pace-vs-onset-depth/score.py --self-test
python3 -I experiments/s429c-bottom-pace-vs-onset-depth/score.py --data-dir "$D" --json-out "$D/t3524.json"
python3 -I experiments/s429c-bottom-pace-vs-onset-depth/check.py --data-dir "$D" --score-json "$D/t3524.json"
```
