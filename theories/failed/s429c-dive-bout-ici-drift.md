# T-2929 · Elapsed-Time Click-Pace Drift During Bottom Foraging Across Seven Regions (`S429C`)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule: across `117` listed tags / `822` dives / `2,032,065` bottom-phase intervals at `z >= 0.75 * max_dive_z`, depth-controlled elapsed-time drift `b_tag = +0.0061` `ln ICI` from start to end of the bottom phase, `50/117` positive, `p_tag = 0.5342`, `p_shift = 0.5130`, 95% CI `[−0.0134, +0.0249]`, equal-region `+0.0151`, `4/7` positive; all `149` tags `G3`: `+0.0013`, `p_tag = 0.8927`)
- **Stage & Reuse:** Stage 3 (within-dive bottom-phase temporal click-pace drift across 7 regions; zero listener claim). Reuses the 118 listed `S429C` tags from [T-2463](../current/ascent-descent-click-pace.md) and [T-2677](s429c-bottom-depth-click-pace.md).
- **Frozen plan:** [experiments/s429c-dive-bout-ici-drift/plan.md](../../experiments/s429c-dive-bout-ici-drift/plan.md) (committed at `f6e451b3c` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s429c-dive-bout-ici-drift/score.py) (`--self-test` PASS: AR(1) null `+0.0005`, `p_shift = 0.9353`; planted `+0.20` gives `+0.2005`, `p_shift = 0.0050`) · [check.py](../../experiments/s429c-dive-bout-ici-drift/check.py) (pure-Python stdlib, 4 cohorts + equal-region verified, max abs diff `2.220e-16 < 1e-9`)

## 1. Method

Using `S429C` (`clall.txt`, SHA-256 `26606776...`; `ListOfTagsUsed.txt`, SHA-256 `47565640...`), we applied `usual()` uniformly to every tag, segmented dives at `> 600 s` gaps (`max_dive_z >= 200 m`), and extracted bottom foraging phases (`z_mid >= 0.75 * max_dive_z`, `>= 30` valid intervals `0.20 < ICI <= 2.50 s`, elapsed duration `>= 300 s`). Within each dive we fitted partial OLS `ln(ICI) ~ 1 + depth_km + prog` (`prog in [0, 1]` from start to end of the bottom phase), aggregated to equal-tag (`b_tag`) and equal-region (`b_region`) means, and evaluated `10,000`-flip tag sign-flip `p_tag` and `500`-shift within-dive circular-shift `p_shift` (seed `20261224`).

## 2. Results

| Analysis | Tags | Dives | Intervals | Equal-Tag `b_tag` | Positive Tags | `p_tag` | `p_shift` | 95% Tag-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1`: `>= 0.75 z_max` partial (adjusted for depth)** | 117 | 822 | 2,032,065 | **+0.0061** | 50/117 | 0.5342 | 0.5130 | `[−0.0134, +0.0249]` |
| Guard `G1`: `>= 0.85 z_max` core partial | 116 | 811 | 1,379,377 | +0.0334 | 68/116 | 0.0028 | 0.0140 | `[+0.0133, +0.0559]` |
| Guard `G2`: `>= 0.75 z_max` unadjusted (`no depth`) | 117 | 822 | 2,032,065 | +0.0059 | 54/117 | 0.5575 | 0.4092 | `[−0.0152, +0.0274]` |
| Guard `G3`: all tags `>= 0.75 z_max` partial | 149 | 1,071 | 2,463,041 | +0.0013 | 61/149 | 0.8927 | 0.8723 | `[−0.0169, +0.0196]` |

- **Regional breakdown (`P1`, equal-region `b_region = +0.0151`, `4/7` positive):** `Azores` (`n = 29`, `−0.0084`), `Delaware` (`7`, `+0.0264`), `Dominica` (`32`, `−0.0220`), `GoM` (`26`, `+0.0413`), `Kaikoura` (`6`, `+0.0567`), `Mediterranean` (`8`, `+0.0392`), `Norway` (`9`, `−0.0274`).

## 3. Interpretation

Across the standard `z >= 0.75 * max_dive_z` bottom foraging phase, sperm whales show no global elapsed-time drift in regular search-click pace (`+0.0061`, 95% CI `[−0.0134, +0.0249]`, `p_tag = 0.5342`, `p_shift = 0.5130`), with a tight 95% CI excluding drift larger than `~2.5%` from start to end of the bottom phase. A small positive slowing (`+0.0334`, `p_tag = 0.0028`, `p_shift = 0.0140`) appears only under the stricter `z >= 0.85 * max_dive_z` core cutoff (`G1`), showing that any temporal slowing is small and sensitive to how the bottom phase is bounded.
