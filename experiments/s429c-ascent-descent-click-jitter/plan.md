# Frozen Plan · Ascent vs. Descent Transit Click-to-Click Timing Jitter Across Seven Regions (`S429C`)

- **Branch:** `research/s429c-ascent-descent-click-jitter`
- **Stage:** Stage 3 (within-dive transit motor/echolocation timing stability across 7 regions; zero listener claim)
- **Sources:** Pinned `S429C` files verified by SHA-256 at runtime (never committed to Git):
  - `clall.txt`: SHA-256 `266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`
  - `ListOfTagsUsed.txt`: SHA-256 `4756564011fa6dbadb4ede563cff1a285bfb3eccf4001f0fda25c4308ad58eb6`
  - Reuses the 118 listed `S429C` tags across 7 regions to test click-to-click relative timing jitter (`SD(diff(ln ICI)) / sqrt(2)`), distinct from mean click pace ([T-2463](../../theories/current/ascent-descent-click-pace.md)) and pause fraction ([PR #2960](https://github.com/DenisSergeevitch/whales2human/pull/2960), still open).
- **Question:** During strict transit (`z <= 0.75 * max_dive_z`) of deep foraging dives (`max_dive_z >= 200 m`), is click-to-click relative timing jitter (`SD(diff(ln ICI)) / sqrt(2)`) systematically higher (`+`) or lower (`−`) on **ascent** vs. **descent** (`d_jit = ln(jitter_asc / jitter_desc)`) across all 7 global regions?

## 1. Click Filtering, Consecutive-Triple Jitter, and Dive Eligibility (Frozen)

1. For each tag, sort finite `(sss, z)` clicks by ascending `sss`; split into dives at raw-click gaps `> 600.0 s`; retain dives with `max_dive_z >= 200.0 m`.
2. Apply `usual()` uniformly to every tag (`(g_prev > 0.2) & (g_next > 0.2)` with boundary gaps `9.0`).
3. Let `i_max` be the first index in the dive achieving `max_dive_z`, dividing descent (`0..i_max`) from ascent (`i_max..n-1`).
4. **Consecutive-triple jitter (no boundary-crossing jumps):** Within each leg, retain every consecutive raw-record click triple `(i, i+1, i+2)` where all three clicks are `usual()`, all three satisfy the depth band (`0 <= z <= 0.75 * max_dive_z` for `P1`), and both consecutive intervals `ici_1 = t[i+1] - t[i]` and `ici_2 = t[i+2] - t[i+1]` satisfy `0.20 < ici <= 2.50 s`. Compute `d_i = ln(ici_2) - ln(ici_1)`.
5. Require `>= 20` valid consecutive-triple differences `d_i` on BOTH descent and ascent, with `jitter_desc = SD(d_desc, ddof=1) / sqrt(2) > 0` and `jitter_asc = SD(d_asc, ddof=1) / sqrt(2) > 0`. Define `d_jit = ln(jitter_asc / jitter_desc)`.
6. **Primary cohort:** Listed tags in `ListOfTagsUsed.txt` (7 regions).

## 2. Test Statistic, Inference, and Guards (Frozen)

1. **Primary (`P1`):** Average `d_jit` across qualifying dives within each tag, then take the **equal-tag mean `d_tag`** and **equal-region mean `d_region`** (7 regions).
2. **Inference (seed `20261224`):** Two-sided tag sign-flip `p_tag` (`10,000` flips), exact `2^7` two-sided region sign-flip `p_region`, and 95% tag-bootstrap CI (`2,000` resamples, linear quantiles).
3. **Guards:**
   - **`G1` (mid-water depth-matched `200.0 <= z <= 0.75 * max_dive_z`):** Require `max_dive_z >= 350.0 m` and `>= 15` valid consecutive triples on both legs.
   - **`G2` (robust `MAD` scale):** Replace `SD(d, ddof=1)` with `median(|d - median(d)|)` (linear median), requiring both `MAD > 0`.
   - **`G3` (all `clall.txt` tags):** Include unlisted tags (explicitly noting in the report that unlisted `S429C` tags include the 32 sonar-exposed tags).
4. **Verification:** `--self-test` (equal-jitter null -> `p_tag > 0.10`; planted `1.5x` ascent jitter -> `~+0.405`, `p_tag < 0.01`; double-boundary-crossing constant-ICI dive -> exact `0.0` jitter) + independent pure-Python stdlib `check.py` (zero `numpy`/`scipy`) verifying counts, `d_tag`, and `d_region` across `P1`, `G1`, `G2`, and `G3` to `< 1e-9`.

## 3. Frozen Decision Rules (Evaluated on Primary `P1`, Listed Tags)

- **`TRANSIT_JITTER_ASYMMETRIC`:** `|d_tag| >= 0.05`, `p_tag <= 0.01`, same sign in `>= 5/7` regions, AND persists (same sign, `p_tag <= 0.025`) under both `G1` (mid-water `200..0.75 z_max`) and `G2` (`MAD`).
- **`NOT_SUPPORTED`:** `p_tag > 0.05` OR `|d_tag| < 0.02`.
- **`INCONCLUSIVE`:** Otherwise.
