# Frozen Plan · Dive-to-Dive Persistence in Foraging Depth and Bottom-Phase Click Pace Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-dive-depth-sequence-autocorr`
- **Stage:** Stage 3 (single-whale multi-dive patch/layer fidelity across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
- **Question:** Across multi-dive foraging records (`N_d >= 5` deep dives per tag, `max_dive_z >= 200 m`), do sperm whales exhibit positive **dive-to-dive persistence** in (a) maximum foraging depth (`max_dive_z`, Primary `P1`) and (b) bottom-phase regular search-click pace (`mean_ln_ici_bot`, Secondary `P2`) beyond tag-level means — measured by excess within-tag lag-1 autocorrelation `adj_tag = r_1 + 1 / N_d` relative to the exact uniform dive-order permutation expectation `-1 / N_d`?

## 1. Click Filtering and Dive-Series Extraction (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. Retain deep dives with `max_dive_z >= 200.0 m`, `dive_dur = t[-1] - t[0] >= 300.0 s`, and `>= 20` valid bottom-phase usual intervals (`z[i] >= 0.75 * max_dive_z`, `z[i+1] >= 0.75 * max_dive_z`, `0.20 < ici <= 2.50 s`).
4. For each qualifying dive `d`, record:
   - `max_dive_z` (in metres)
   - `mean_ln_ici_bot = mean(ln(ici))` over valid bottom-phase usual intervals
   - `t_start = t[0]`, `t_end = t[-1]`
5. Retain tags with `N_d >= 5` qualifying dives and non-zero within-tag variance (`sum_d (x_d - mean(x))^2 > 1e-18`).
6. **Primary cohort:** Listed tags in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Exact permutation-corrected lag-1 autocorrelation:** For a tag's sequence `x_1..x_{N_d}` with `R_d = x_d - mean(x)` and `S = sum_d R_d^2 > 1e-18`:
   - `r_1 = sum_{d=1}^{N_d - 1} (R_d * R_{d+1}) / S`.
   - Under uniform random permutation of dive order within the tag, exact `E_perm[r_1] = -1 / N_d`.
   - Define `adj = r_1 + 1 / N_d` (`+` = consecutive dives stay closer in depth/pace than random dive order).
2. **Primary (`P1`):** Equal-tag mean `adj_depth` for `max_dive_z` (listed tags) and equal-region mean across 7 regions.
3. **Secondary (`P2`):** Equal-tag mean `adj_pace` for `mean_ln_ici_bot` (listed tags) and equal-region mean.
4. **Inference (seed `20261224`):**
   - Two-sided tag sign-flip `p_tag` (`10,000` flips) and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
   - `500`-permutation within-tag dive-order null (`p_perm`, two-sided `(1 + count(|mean_perm| >= |obs|)) / 501`).
   - Exact `2^7` two-sided region sign-flip `p_region`.
5. **Guards:**
   - **`G1` (longest contiguous bout `gap <= 3600 s`):** For each tag, take its longest contiguous run of qualifying dives where every inter-dive gap `t_start(d+1) - t_end(d) <= 3600.0 s` (tie-break earliest), requiring `N_b >= 5` dives in that bout, and recompute `adj_depth` and `adj_pace`.
   - **`G2` (all `clall.txt` tags):** Include unlisted tags for both `max_dive_z` and `mean_ln_ici_bot`.
6. **Verification:** `--self-test` (i.i.d. dive series -> `p_perm > 0.10`; AR(1) `phi = 0.5` -> `adj > 0.25`, `p_perm < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `adj_tag`, and `adj_region` across `P1`, `P2`, `G1_depth`, `G1_pace`, `G2_depth`, and `G2_pace` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1` `max_dive_z`, Listed Tags)

- **`DIVE_DEPTH_PERSISTENT`:** `adj_depth >= +0.05`, `p_tag <= 0.01`, `p_perm <= 0.01`, positive in `>= 5/7` regions, AND persists (`> 0`, `p_tag <= 0.025`) under `G1` (contiguous bout `<= 3600 s`).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `p_perm > 0.05` OR `adj_depth < +0.02`.
- **`INCONCLUSIVE`:** Otherwise.
