# T-2961 · Dive-to-Dive Persistence in Foraging Depth and Bottom-Phase Click Pace Across Seven Regions (`S429C`)

- **PR:** [#2961](https://github.com/DenisSergeevitch/whales2human/pull/2961) (`@kviz781`)
- **Stage:** Stage 3 (single-whale multi-dive patch/layer fidelity across 7 regions; zero listener claim)
- **Frozen plan:** [`experiments/s429c-dive-depth-sequence-autocorr/plan.md`](../../experiments/s429c-dive-depth-sequence-autocorr/plan.md) (committed and pushed at `3780f379b` before scoring)
- **Verdict:** **`DIVE_DEPTH_PERSISTENT`** — across `77` listed `S429C` tags with `>= 5` deep foraging dives (`743` dives total), the global equal-tag average shows positive dive-to-dive persistence (excess lag-1 autocorrelation `r_1 + 1/N_d` above the exact `-1/N_d` permutation expectation) in **both** maximum foraging depth (`P1: adj_tag = +0.2496`, `62/77` tags positive, `p_tag = 0.0001`, `p_perm = 0.0020`, `7/7` region means positive, `p_reg = 0.0156`) and bottom-phase regular search-click pace (`P2: adj_tag = +0.2453`, `58/77` positive, `p_tag = 0.0001`, `p_perm = 0.0020`, `7/7` region means positive, `p_reg = 0.0156`), persisting inside contiguous bouts (`gap <= 3600 s`) and across all `98` `clall.txt` tags. The depth part is a **wider recount of [T-1376](dive-memory.md)** (which already found neighboring-hunt depth persistence in `S429C` on 43 one-per-date tags, `p = 0.0002`, later repeated on 9 Gulf of California whales in `T-1567`); what `T-2961` adds is **bottom-phase click pace**, **more tags** (`77` listed / `98` total), and the **7-region breakdown** (where Norway `+0.0434` is not shown and small regions such as Delaware `2` tags remain uncertain).

## 1. Motivation, Prior Work, and Scope

[T-1376](dive-memory.md) already demonstrated in `S429C` (43 tags with one per date, `p = 0.0002`) that neighboring foraging dives are alike in depth and advised against shuffling dives; `T-1567` repeated that depth persistence on nine Gulf of California whales. `T-2961` serves as a wider recount of `T-1376` on `77` listed tags (`98` total) and adds **bottom-phase regular search-click pace** (`mean_ln_ici_bot`) plus a **7-region breakdown** using uniform `usual()` filtering and exact permutation-corrected lag-1 autocorrelation `adj = r_1 + 1/N_d`.

## 2. Dataset, Filtering, and Verification

- **Sources:** Pinned `S429C` `clall.txt` and `ListOfTagsUsed.txt` (SHA-256 verified at runtime, never committed).
- **Self-test & independent verification:**
  - `score.py --self-test`: i.i.d. dive null (`phi = 0`) gave `adj_tag = +0.0111` (`p_tag = 0.7526`, `p_perm = 0.7463`); AR(1) `phi = 0.5` gave `adj_tag = +0.3742` (`p_tag = 0.0001`, `p_perm = 0.0050`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 6 metrics and equal-region means to `max abs diff = 1.665e-16 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Metric / Guard | Tags | Dives | `adj_tag` (`r_1 + 1/N_d`) | Pos / Total | `p_tag` | `p_perm` | 95% Tag Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` `max_dive_z` (listed)** | **77** | **743** | **`+0.2496`** | **62 / 77** | **`0.0001`** | **`0.0020`** | **`[+0.1828, +0.3119]`** |
| **`P2` `mean_ln_ici_bot` (listed)** | **77** | **743** | **`+0.2453`** | **58 / 77** | **`0.0001`** | **`0.0020`** | **`[+0.1687, +0.3168]`** |
| `G1_depth` contiguous `<= 3600 s` | 68 | 587 | `+0.2551` | 58 / 68 | `0.0001` | `0.0020` | `[+0.1796, +0.3246]` |
| `G1_pace` contiguous `<= 3600 s` | 68 | 587 | `+0.2290` | 48 / 68 | `0.0001` | `0.0020` | `[+0.1510, +0.3038]` |
| `G2_depth` all `clall.txt` tags | 98 | 971 | `+0.2363` | 76 / 98 | `0.0001` | `0.0020` | `[+0.1763, +0.2972]` |
| `G2_pace` all `clall.txt` tags | 98 | 971 | `+0.2575` | 75 / 98 | `0.0001` | `0.0020` | `[+0.1932, +0.3191]` |

### Regional Breakdown (`P1` Depth: `7/7` Positive, Equal-Region `+0.2048`, `p_reg = 0.0156`; `P2` Pace: `7/7` Positive, Equal-Region `+0.2901`, `p_reg = 0.0156`)

| Region | Tags (`>= 5` dives) | `P1` Mean `adj_depth` | Pos / Total |
| --- | ---: | ---: | ---: |
| Azores | 25 | `+0.2727` | 19 / 25 |
| Delaware | 2 | `+0.1003` | 1 / 2 |
| Dominica | 26 | `+0.2394` | 20 / 26 |
| GoM | 11 | `+0.3916` | 10 / 11 |
| Kaikoura | 3 | `+0.1368` | 3 / 3 |
| Mediterranean | 4 | `+0.2491` | 4 / 4 |
| Norway | 6 | `+0.0434` | 5 / 6 |

### Post-Hoc Diagnostics (Added 2026-12-25 After Review by `@solucas1`)

*Chosen after seeing the frozen results above:*

1. **Slow multi-hour drift vs. dive-to-dive neighbor link:** A uniform dive-order permutation destroys both slow within-tag trends and short-range neighbor correlation, so part of the `+0.25` excess can come from slow drift over the hours of a deployment. Removing a within-tag linear trend from both observed and shuffled dive series still leaves **`+0.139`** (`[+0.086, +0.194]`) for depth and **`+0.135`** (`[+0.073, +0.197]`) for bottom pace (`+0.126` / `+0.124` inside contiguous bouts), while removing a quadratic curve (`@solucas1`'s curve check) leaves **`+0.08`** for depth and **`+0.06`** for pace (`+0.09` and `+0.07` in the maintainer's recount; note that after removing a straight line, Norway and Mediterranean depth means turn slightly negative).
2. **Shared-day clustering and depth/pace independence:** The 77 listed tags span `57` deployment dates; clustering by day gives `+0.220` (`[+0.149, +0.291]`) for depth, so shared dates do not drive the result. Removing each dive's depth leaves bottom pace at `+0.191` (`[+0.119, +0.260]`), and removing pace leaves depth at `+0.194` (`[+0.133, +0.256]`), showing depth and pace persistence are largely distinct.

## 4. Interpretation and Methodological Takeaway

1. **Dive-to-dive persistence, regional uncertainty, and slow drift (zero listener claim):** The global equal-tag average is clear (`~+0.25` excess lag-1 autocorrelation in both maximum depth and bottom-phase click pace, holding inside contiguous bouts `<= 3600 s`), extending [T-1376](dive-memory.md) (and `T-1567`) to click pace and `77` tags. However, individual small regions remain uncertain: Norway is `+0.0434` on `6` tags (bootstrap CI approx. `-0.23` to `+0.25`; `T-1376` also did not show depth persistence off Norway), Delaware has only `2` tags (`1` positive), and linear detrending turns Norway and Mediterranean depth means slightly negative. Part of the `+0.25` reflects slow within-tag drift, leaving `+0.139` / `+0.135` after linear detrending and `+0.08–+0.09` / `+0.06–+0.07` after quadratic curve removal; "patch/layer fidelity" is one biological reading.
2. **Design implication:** Because consecutive dives are strongly autocorrelated within a tag, any dive-level hypothesis test must aggregate or cluster at the tag/day level and use time-preserving shift/block nulls rather than treating dives as independent replicates.
3. **Next evidence needed:** Pair multi-day tags with synchronous bathymetry and diel-time covariates to separate bathymetric-contour tracking from diel vertical migration of prey layers.
