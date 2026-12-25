# T-2973 · Within-Whale Coupling Between Dive Duration and Bottom-Phase Click Pace Beyond Max Depth (`S429C`)

- **PR:** [#2973](https://github.com/DenisSergeevitch/whales2human/pull/2973) (`@kviz781`)
- **Stage:** Stage 3 (within-whale dive-level foraging pace vs. dive duration across 6 qualifying regions; zero listener claim)
- **Frozen plan:** [`experiments/s429c-dive-duration-vs-bottom-pace/plan.md`](../../experiments/s429c-dive-duration-vs-bottom-pace/plan.md) (committed and pushed at `46149089f` before scoring)
- **Verdict:** **`NOT_SUPPORTED`** — across `67` listed `S429C` tags with `>= 6` qualifying deep dives (`693` dives across `6` regions; Delaware had `0` tags reaching `>= 6` dives), within-whale partial OLS `mean_ln_ici_bot ~ ln_dive_dur` given `max_dive_z_km` is centered on zero (`P1: b_tag = -0.0102`, `33/67` positive, `p_tag = 0.7611`, `p_shift = 0.8044`, 95% CI `[-0.0757, +0.0530]`), with null bivariate OLS (`G1: +0.0152`, `p_tag = 0.6743`), null Spearman `rho` (`G2: +0.0139`, `p_tag = 0.7869`), and null all-tags partial OLS (`G3: -0.0032`, `p_tag = 0.9015`).

## 1. Motivation and Scope

If sperm whales modulate their bottom-phase echolocation search pace in longer foraging dives (e.g., slowing down during longer dives to conserve effort or speeding up in richer patches that keep the whale at depth longer), `mean_ln_ici_bot` would covary systematically with `ln(dive_dur)` (first-to-last click duration) within the same whale beyond `max_dive_z_km`.

## 2. Dataset, Filtering, and Verification

- **Sources:** Pinned `S429C` `clall.txt` (`26606776...`) and `ListOfTagsUsed.txt` (`47565640...`), SHA-256 verified at runtime (never committed).
- **Hygiene:** Uniform `usual()` applied to every tag; bottom intervals restricted strictly to consecutive full-record `usual()` click pairs with both endpoints `z >= 0.75 * max_dive_z` and `0.20 < ici <= 2.50 s`; tags required `>= 6` qualifying dives and `R^2(ln_dive_dur, max_dive_z_km) < 0.95`.
- **Self-test & independent verification:**
  - `score.py --self-test`: AR(1) null gave `b_tag = -0.0065` (`p_tag = 0.7113`, `p_sh = 0.7363`); planted `+0.25` recovered `+0.2505` (`p_tag = 0.0001`, `p_sh = 0.0050`).
  - Independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verified all 4 cohorts and equal-region means to `max abs diff = 2.033e-13 < 1e-9`.

## 3. Frozen Results (Seed `20261224`)

| Cohort / Guard | Tags | Dives | `b_tag` (slope or `rho`) | Pos / Total | `p_tag` | `p_shift` | 95% Tag Bootstrap CI |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| **`P1` partial (given `max_dive_z_km`, listed)** | **67** | **693** | **`-0.0102`** | **33 / 67** | **`0.7611`** | **`0.8044`** | **`[-0.0757, +0.0530]`** |
| `G1` bivariate (no depth, listed) | 67 | 693 | `+0.0152` | 37 / 67 | `0.6743` | `0.6048` | `[-0.0519, +0.0843]` |
| `G2` Spearman `rho` (listed) | 67 | 693 | `+0.0139` | 35 / 67 | `0.7869` | `0.7784` | `[-0.0830, +0.1120]` |
| `G3` all `clall.txt` tags (incl. sonar-exposed unlisted tags) | 87 | 916 | `-0.0032` | 44 / 87 | `0.9015` | `0.9261` | `[-0.0553, +0.0482]` |

### Regional Breakdown (`P1`, 6 Qualifying Regions; Delaware Had 0 Tags with `>= 6` Dives; Equal-Region `-0.0387`, `4/6` Negative, `p_reg = 0.3750`)

| Region | Tags | Mean `b_tag` | Pos / Total Tags |
| --- | ---: | ---: | ---: |
| Azores | 23 | `-0.0613` | 8 / 23 |
| Dominica | 22 | `+0.0312` | 11 / 22 |
| GoM | 10 | `+0.0867` | 8 / 10 |
| Kaikoura | 2 | `-0.1951` | 1 / 2 |
| Mediterranean | 4 | `-0.0613` | 2 / 4 |
| Norway | 6 | `-0.0320` | 3 / 6 |

## 4. What to Preserve

- Within a single whale, bottom-phase regular search-click pace (`mean_ln_ici_bot`) does not covary systematically with click-record dive duration (`ln dive_dur`) beyond maximum dive depth (`b_tag = -0.0102`, `33/67` positive, 95% CI `[-0.0757, +0.0530]`, excluding effects larger than ~`±5%` per doubling of dive duration).
- Note that `dive_dur` here is first-to-last click span rather than full submerged submergence time (surface-to-surface); testing true breath-hold duration vs. click pace requires continuous surface-to-surface pressure records.
