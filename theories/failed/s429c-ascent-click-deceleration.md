# T-2928 · Depth-Controlled Final-Ascent Click-Pace Ramp Across Seven Regions (`S429C`)

- **Verdict:** **`NOT_SUPPORTED`** (frozen decision rule: across `109` listed tags / `639` dives / `308,421` final-ascent intervals, depth-controlled partial OLS `ln(ICI) ~ progress | depth_km` failed the within-dive circular-shift null: `b_tag = −0.2772`, `p_tag = 0.0498`, `p_shift = 0.4491 > 0.05`, and blew up in variance on all `140` tags `G3`: `−3.4359`, `p_tag = 0.9093`; unadjusted `G1` without depth control showed speeding `−0.0668`, `p_tag = 0.0039`, `p_shift = 0.0020`)
- **Stage & Reuse:** Stage 3 (within-dive temporal click-pace ramp during final ascent across 7 regions; zero listener claim). Reuses the 118 listed `S429C` tags from [T-2463](../current/ascent-descent-click-pace.md) and [T-2677](s429c-bottom-depth-click-pace.md).
- **Frozen plan:** [experiments/s429c-ascent-click-deceleration/plan.md](../../experiments/s429c-ascent-click-deceleration/plan.md) (committed at `493535333` before scoring)
- **Code & independent verification:** [score.py](../../experiments/s429c-ascent-click-deceleration/score.py) (`--self-test` PASS: AR(1) null `+0.0068`, `p_shift = 0.7413`; planted `+0.25` gives `+0.2568`, `p_shift = 0.0050`) · [check.py](../../experiments/s429c-ascent-click-deceleration/check.py) (pure-Python stdlib, 4 cohorts + equal-region verified, max abs diff `1.041e-11 < 1e-9`)

## 1. Method

Using `S429C` (`clall.txt`, SHA-256 `26606776...`; `ListOfTagsUsed.txt`, SHA-256 `47565640...`), we applied `usual()` uniformly to every tag, segmented dives at `> 600 s` gaps (`max_dive_z >= 200 m`), and isolated the final `300 s` of valid regular intervals (`0.20 < ICI <= 2.50 s`, `>= 30` intervals, time span `>= 60 s`, net climb `z_first - z_last >= 50 m`). Within each dive we fitted partial OLS `ln(ICI) ~ 1 + depth_km + prog` (`prog in [0, 1]`), aggregated to equal-tag (`b_tag`) and equal-region (`b_region`) means, and evaluated `10,000`-flip tag sign-flip `p_tag` and `500`-shift within-dive circular-shift `p_shift` (seed `20261224`).

## 2. Results

| Analysis | Tags | Dives | Intervals | Equal-Tag `b_tag` | Positive Tags | `p_tag` | `p_shift` | 95% Tag-Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **Primary `P1`: 300 s partial (`given depth_km`)** | 109 | 639 | 308,421 | **−0.2772** | 36/109 | 0.0498 | **0.4491** | `[−0.5669, −0.0183]` |
| Guard `G1`: 300 s unadjusted (`no depth`) | 109 | 639 | 308,421 | −0.0668 | 35/109 | 0.0039 | 0.0020 | `[−0.1098, −0.0216]` |
| Guard `G2`: 180 s partial (`given depth_km`) | 113 | 671 | 203,552 | −0.3517 | 41/113 | 0.0216 | 0.0339 | `[−0.6726, −0.0534]` |
| Guard `G3`: all tags 300 s partial | 140 | 826 | 345,067 | −3.4359 | 54/140 | 0.9093 | 0.1098 | `[−11.9775, +1.3157]` |

- **Regional breakdown (`P1`, equal-region `b_region = −0.3111`, `6/7` negative):** `Azores` (`n = 27`, `−0.2746`), `Delaware` (`7`, `−0.6475`), `Dominica` (`32`, `−0.2083`), `GoM` (`23`, `−0.1127`), `Mediterranean` (`7`, `−1.7787`), `Norway` (`8`, `−0.2610`), `Kaikoura` (`5`, `+1.1052`).

## 3. Interpretation

While unadjusted click intervals shorten across the final `300 s` of ascending clicks (`G1`: `−0.0668`, `p_tag = 0.0039`, `p_shift = 0.0020`), depth and elapsed progress share a median `90%` of their variance within a dive (`R^2`), so partialing out `depth_km` inflates slope variance (`G3` all-tags CI `[−11.98, +1.32]`) and fails the within-dive circular-shift null (`P1`: `p_shift = 0.4491`). As noted in review, the primary mean is driven by a few nearly collinear dives: keeping only dives with `R^2(depth, progress) < 0.99` yields `−0.051` (`95% CI [−0.155, +0.069]`) across `108` tags. Thus a depth-independent temporal ramp during final ascent is **not supported** by this test, while a modest ramp remains open rather than ruled out.
