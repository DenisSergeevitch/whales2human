# Frozen Plan · Elapsed-Time Click-Pace Drift During Bottom Foraging Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-dive-bout-ici-drift`
- **Stage:** Stage 3 (within-dive bottom-phase temporal click-pace drift across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
  - Reuses the 118 listed tags from [T-2463](../../theories/current/ascent-descent-click-pace.md) and [T-2677](../../theories/failed/s429c-bottom-depth-click-pace.md) to test elapsed-time drift during bottom foraging (`partial OLS ln(ICI) ~ progress | depth_km`).
- **Question:** Across the **bottom foraging phase** (`z_mid >= 0.75 * max_dive_z`, duration `>= 300 s`) of deep dives (`max_dive_z >= 200 m`), where whales oscillate around foraging depth rather than climbing monotonically, does regular search-click pace drift systematically with **elapsed bottom time** (`prog in [0, 1]`) independently of instantaneous depth (`depth_km`) across all 7 regions?

## 1. Click Filtering, Dive Segmentation, and Bottom-Phase Window (Frozen)

1. Sort each tag's finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. Between consecutive retained usual clicks `i` and `i+1` in the same dive, define `ici = sss[i+1] - sss[i]`, `t_mid = 0.5 * (sss[i] + sss[i+1])`, and `z_mid = 0.5 * (z[i] + z[i+1])`, requiring `z[i] >= 0`, `z[i+1] >= 0`, and `0.20 < ici <= 2.50 s`.
4. **Bottom foraging phase (primary):** Keep valid intervals with `z_mid >= 0.75 * max_dive_z`. Require `>= 30` valid intervals and elapsed bottom span `t_last - t_first >= 300.0 s`. Define normalized elapsed bottom progress `prog = (t_mid - t_first) / (t_last - t_first) in [0, 1]` and `depth_km = z_mid / 1000.0`.
5. **Primary cohort:** Tags listed in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Within each eligible dive, fit partial OLS `ln(ici) ~ 1 + depth_km + prog` and extract `b_prog` (`ln ICI` change from start to end of the bottom foraging phase, controlling for instantaneous depth; `+` = slows down across bottom phase, `−` = speeds up). Aggregate to **equal-tag mean `b_tag`** and **equal-region mean `b_region`**.
2. **Inference (seed `20261224`):**
   - Two-sided tag sign-flip `p_tag` (`10,000` flips) and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
   - `500`-shift within-dive circular-shift null (`p_shift`), shifting `ln(ici)` circularly against `(depth_km, prog)` inside each dive's bottom phase.
3. **Guards:**
   - **`G1` (stricter bottom core):** `z_mid >= 0.85 * max_dive_z`, `>= 30` intervals, elapsed span `>= 180.0 s`.
   - **`G2` (unadjusted slope):** `ln(ici) ~ 1 + prog` (without `depth_km`).
   - **`G3` (all tags):** Include unlisted `clall.txt` tags.
4. **Verification:** `--self-test` (independent AR(1) depth + ICI gives `p_shift > 0.10`; planted `+0.20 * prog` drift recovers `~+0.20`, `p_shift < 0.01`) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts and all 4 cohort slopes + equal-region mean to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`BOTTOM_DRIFT_SUPPORTED`:** `|b_tag| >= 0.03`, `p_tag <= 0.01`, `p_shift <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`, `p_shift <= 0.025`) under `G1` (`z >= 0.85 z_max`).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `p_shift > 0.05` OR `|b_tag| < 0.01`.
- **`INCONCLUSIVE`:** Otherwise.
