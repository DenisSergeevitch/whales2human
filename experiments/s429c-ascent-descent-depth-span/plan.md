# Frozen Plan · Asymmetry Between Descent Click-Onset Depth and Ascent Click-Cessation Depth Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-ascent-descent-depth-span`
- **Stage:** Stage 3 (within-dive acoustic onset vs. cessation depth asymmetry across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
- **Question:** Within deep foraging dives (`max_dive_z >= 200 m`, `dive_dur >= 300 s`, `>= 30` clicks), do sperm whales systematically cease regular clicking deeper on ascent than they initiate regular clicking on descent (`d_z = z_last - z_first > 0`), or initiate clicking deeper than they cease (`d_z < 0`), across all 7 global regions?
- **Closest prior result & distinguishing observation:** Closest to `T-2972` (ascent vs. descent click-interval jitter) and `T-2960` (ascent vs. descent click-pause asymmetry) on the same `S429C` 118 listed tags; comparing the depths of the first descent `usual()` click and last ascent `usual()` click (`z_last - z_first`) directly tests whether whales stop vocalizing at a deeper hydroacoustic/prey boundary on ascent than they start on descent (as predicted by early prey-layer abandonment / silent ascent) versus symmetric shallow-water acoustic margins.

## 1. Dive Segmentation and Endpoint Extraction (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss` (stable sort) and compute `usual()` uniformly across the tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
2. Split into dives at raw-click gaps `> 600.0 s`. Retain dives with `n_clicks >= 30`, `dive_dur = t[-1] - t[0] >= 300.0 s`, and `max_dive_z = max(z) >= 200.0 m`.
3. Let `i_peak` be the first index attaining `max_dive_z` within the dive, `i_first` be the first index in the dive with `usual == True`, and `i_last` be the last index in the dive with `usual == True`.
4. Require `i_first < i_peak < i_last` so `z_first = z[i_first]` is strictly on the descent leg and `z_last = z[i_last]` is strictly on the ascent leg.
5. Compute within-dive depth asymmetry `d_z = z_last - z_first` (metres; `+` = stops deeper on ascent than starts on descent).
6. **Primary cohort:** Listed tags in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Average `d_z` across qualifying dives within each tag, then take the **equal-tag mean `d_tag`** and **equal-region mean `d_region`** (7 regions).
2. **Inference (seed `20261224`):** Two-sided tag sign-flip `p_tag` (`10,000` flips), exact `2^7` two-sided region sign-flip `p_region`, and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (very deep dives `max_dive_z >= 400 m`):** Same `d_z` metric restricted to dives with `max_dive_z >= 400.0 m`.
   - **`G2` (depth-normalized fraction):** `d_frac = (z_last - z_first) / max_dive_z` on all qualifying dives (`max_dive_z >= 200 m`).
   - **`G3` (all `clall.txt` tags):** Same `d_z` metric across all tags in `clall.txt` (noting that unlisted tags include the 32 sonar-exposed tags documented in `experiments/unlisted-tags/README.md`).
4. **Verification:** `--self-test` (symmetric onset/cessation depths -> `p_tag > 0.10`; deeper cessation `+100 m` -> `d_tag > 80`, `p_tag < 0.01`; deeper onset `-100 m` -> `d_tag < -80`, `p_tag < 0.01`; non-usual buzz click at start/end ignored) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `d_tag`, and `d_region` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`ONSET_CESSATION_DEPTH_ASYMMETRIC`:** `|d_tag| >= 25.0 m`, `p_tag <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`) under both `G1` (`max_dive_z >= 400 m`) and `G2` (depth-normalized fraction).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `|d_tag| < 10.0 m`.
- **`INCONCLUSIVE`:** Otherwise.
