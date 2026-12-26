# Frozen Plan · Depth-Controlled Final-Ascent Click-Pace Ramp Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-ascent-click-deceleration`
- **Stage:** Stage 3 (within-dive temporal click-pace ramp during final ascent across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
  - Reuses the 118 listed tags from [T-2463](../../theories/current/ascent-descent-click-pace.md) and [T-2677](../../theories/failed/s429c-bottom-depth-click-pace.md) on a distinct temporal-ramp hypothesis during the final ascent climb.
- **Question:** During the **final 300 s of regular clicking** of a deep dive while ascending (`z_start - z_end >= 50 m`), do sperm whales systematically slow down (`+`) or speed up (`−`) their regular search clicks as they approach the end of clicking **beyond** instantaneous depth (`partial OLS slope(ln ICI ~ progress | depth_km)`) across all 7 regions?

## 1. Click Filtering, Dive Segmentation, and Final-Ascent Window (Frozen)

1. Sort each tag's finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`) to remove 2018–2021 listed buzz clicks.
3. Between consecutive retained usual clicks `i` and `i+1` in the same dive, define `ici = sss[i+1] - sss[i]`, midpoint time `t_mid = 0.5 * (sss[i] + sss[i+1])`, and midpoint depth `z_mid = 0.5 * (z[i] + z[i+1])`, requiring `z[i] >= 0`, `z[i+1] >= 0`, and `0.20 < ici <= 2.50 s`.
4. **Final-ascent window (primary `W = 300.0 s`):** Let `t_end` be the last valid interval midpoint time in the dive. Keep all valid intervals with `t_mid >= t_end - 300.0`. Require `>= 30` valid intervals, time span `t_end - t_first >= 60.0 s`, and net upward climb `z_first - z_last >= 50.0 m` (where `z_first` and `z_last` are the first and last interval midpoint depths in the window).
5. Define normalized progress `prog = (t_mid - t_first) / (t_end - t_first) in [0, 1]` and `depth_km = z_mid / 1000.0`.
6. **Primary cohort:** Tags listed in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each eligible dive, fit OLS `ln(ici) ~ 1 + depth_km + prog` and extract the partial slope `b_prog` (in `ln ICI` change from start to end of the final 300 s ascent window, controlling for instantaneous depth). Aggregate to **equal-tag mean `b_tag`** and **equal-region mean `b_region`**.
2. **Inference (seed `20261224`):**
   - Two-sided tag sign-flip `p_tag` (`10,000` flips) and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
   - `500`-shift within-dive circular-shift null (`p_shift`), shifting `ln(ici)` circularly against `(depth_km, prog)` inside each dive's final-ascent window.
3. **Guards:**
   - **`G1` (unadjusted slope):** `ln(ici) ~ 1 + prog` (without `depth_km`) to contrast total ascent ramp vs. depth-controlled temporal ramp.
   - **`G2` (tighter final 180 s window):** `W = 180.0 s`, `>= 20` intervals, time span `>= 45.0 s`, net climb `>= 30.0 m`.
   - **`G3` (all tags):** Include unlisted `clall.txt` tags.
4. **Verification:** `--self-test` (independent AR(1) depth + ICI gives `p_shift > 0.10`; planted `+0.25 * prog` ramp recovers `~+0.25`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (exact `3x3` Gaussian elimination, zero `numpy`/`scipy`) verifying counts and all 4 cohort slopes + equal-region mean to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`ASCENT_RAMP_SUPPORTED`:** `|b_tag| >= 0.05`, `p_tag <= 0.01`, `p_shift <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`, `p_shift <= 0.025`) under `G2` (final 180 s).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `p_shift > 0.05` OR `|b_tag| < 0.02`.
- **`INCONCLUSIVE`:** Otherwise.
