# Plan: Cross-pulse duplicate ("ghost") sources in the #2762 Watkins master click tables

Owner: `@antonakulov` with Antigravity (Gemini) · 25 December 2026 · **Frozen and pushed publicly before opening any of the 17 scoring tapes of [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762).**

## Question and scope

In [#2762](https://github.com/DenisSergeevitch/whales2human/pull/2762) (`ponikarovskii/whales2human` commit `9a224fa134aab37dd9d3e5de34f42d7fa4485183`), `@ponikarovskii` published 32 compressed click tables (`t_s, delay_ms, source, level_db`) derived from 22 whole multi-hydrophone Watkins master tapes (`S1818M`, William A. Watkins Collection, courtesy of the New Bedford Whaling Museum and WHOI, non-commercial use). Recent downstream audits ([#2823](https://github.com/DenisSergeevitch/whales2human/pull/2823), [#2846](https://github.com/DenisSergeevitch/whales2human/pull/2846), [#2879](https://github.com/DenisSergeevitch/whales2human/pull/2879), [#2880](https://github.com/DenisSergeevitch/whales2human/pull/2880), [#2881](https://github.com/DenisSergeevitch/whales2human/pull/2881)) found that coda starts are often lost or merged on busy tapes and that ordinary click trains rarely stay coherent across hydrophone pairs.

**Question:** Do the `#2762` click tables systematically contain **cross-pulse duplicate ("ghost") sources** created by a specific algebraic failure in `#2762`'s `separate.py` — where a whale's own secondary click pulse (`p1`, typical sperm whale IPI 2–9 ms) or early multipath reflection (`<= 60 ms`) on the reference channel cross-correlates with the primary pulse (`p0`) on the non-reference channel, producing a second phantom source at a shifted delay (`d_ghost = d_true -/+ tau`) that points to the **exact same arrival timestamp on the non-reference hydrophone**?

**Scope and blinding commitment:**
- This is a **methodological measurement audit** of derived click tables. It makes **no claim about whale behavior, listeners, or call meaning**, and requests **no change** to the discovery table or translation progress bar.
- **No W01 scoring and no listener scoring:** this audit **never** evaluates click 10+ forecasts, coda endings, or any recipient response. Its secondary W01 opening check inspects **strictly clicks 1–9** (exactly as `#2762`'s own `count` command did). All 17 scoring tapes remain unscored for W01 and listener hypotheses.

## Physical and algorithmic mechanism

From `experiments/watkins-masters/separate.py` (SHA-256 `ec58d41e...`) and `gate.py` in `#2762`:
1. `detect()` uses `SPACE = 0.003` s (3 ms), so multi-pulse sperm whale clicks (`p0`, `p1`, `p2`) and early reflections generate separate peaks `t_1` and `t_2 = t_1 + tau` (`tau > 0`) on the chosen reference channel `ref in {0, 1}`.
2. `delays()` (GCC-PHAT, `MAXLAG = 0.060` s) can match `t_2` on the reference channel to the **same earlier pulse** on the non-reference channel that `t_1` matched.
3. In `gate.py` line 55 (`d = -d_raw if ref == 1 else d_raw`), the published signed delay is always `d = t_second - t_first`, whereas `t_s` is always the click time on the reference channel (`t_first` when `ref = 0`, `t_second` when `ref = 1`).
4. Therefore, two detections `(t_1, d_1)` and `(t_2, d_2)` assigned to **different** sources (`s_1 != s_2`) that matched the exact same click arrival `u` on the non-reference channel satisfy a **strict one-sided algebraic invariant**:
   - If `ref = 0` (`t = t_first`): `t_second = t + d`, so `u_+ = t + d` is constant (`|(t_2 + d_2) - (t_1 + d_1)| <= tol`, i.e., `Delta d = -Delta t`).
   - If `ref = 1` (`t = t_second`): `t_first = t - d`, so `u_- = t - d` is constant (`|(t_2 - d_2) - (t_1 - d_1)| <= tol`, i.e., `Delta d = +Delta t`).
5. `merge_pulses()` (`PULSE = 0.012` s) only merges detections **within the same track**, so a cross-pulse peak shifted by `tau >> TOLJ = 0.4` ms into a separate track is never merged.
6. `drop_echoes()` (`ECHO = 0.060` s, `0.6` ms lag tolerance, `>= 60%` match share) fails to drop these phantom tracks when:
   - **(a) Louder trailer (`separate.py` line 188: `if med[s] < med[j]: continue`):** `drop_echoes()` refuses to drop a trailing track whose median amplitude exceeds the leading track's — yet `p1` is often louder than `p0`.
   - **(b) Split/jittered leader:** fewer than 60% of the trailing track's clicks fall within `0.6` ms of a single constant lag against one single louder track (for example, when the leading track splits across `ACTIVE = 3.0` s or misses clicks).

## Inputs, split, and what has already been examined

All 36 pinned files (`tapes.csv`, `clicks.csv`, `lines.csv`, `separate.py`, and all 32 `clicks/*.csv.gz` tables) come from `@ponikarovskii`'s `#2762` branch at commit `9a224fa134aab37dd9d3e5de34f42d7fa4485183` and are pinned by SHA-256 and Git blob OID in [inputs.sha256](inputs.sha256). No audio is accessed, and no click tables are bundled in this PR.

- **Already examined (development set — never enters primary pass/fail):**
  - The 5 development tapes from `#2762`'s `tapes.csv` across 2 dates (`1990-04-05`: `90018_12`, `90018_34`, `90019_12`, `90019_34`, `90021_34`; `1990-10-14`: `90036_12`, `90040_12`, `90040_34` — 8 tables total: 7 `trusted=yes`, 1 `trusted=no`).
  - Public metadata files of `#2762`: `README.md`, `plan.md`, `tapes.csv`, `clicks.csv`, `lines.csv`, `clocks.csv` (development rows only), `count.txt`, `strict.txt`, `confirm.txt`, `listener.txt`, `separate.py`, `gate.py`, `after.py`.
- **Untouched held-out scoring set (0 bytes read before plan freeze; only blob SHA-256 digests computed):**
  - All 17 scoring tapes across 10 independent dates (`tapes.csv` role = `scoring`), yielding **23 primary tables** plus 1 post-hoc sensitivity variant (`81019_23_corrected`, reported separately so `81019_23` is not double-counted):
    - **Primary stratum (`trusted=yes` in `#2762` `clicks.csv`, 12 tables across 7 tapes and 5 dates):**
      - `1981-11-12`: `81019_13`, `81019_23` (+ sensitivity `81019_23_corrected`)
      - `1983-11-09`: `83022_12`, `83022_34`
      - `1984-03-20`: `84015_12`, `84015_34`
      - `1990-04-06`: `90026_12`, `90026_34`
      - `1994-05-05`: `94002_12`, `94002_34`, `94003_12`, `94003_34`
    - **Secondary stratum (`trusted=no` in `#2762` `clicks.csv`, 11 tables across 10 tapes and 5 additional dates):**
      `83031_34`, `84017_12`, `87005_12`, `87006_34`, `87018_34`, `87019_12`, `87022_34`, `87023_12`, `87024_12`, `90012_12`, `90013_12`.
  - Shared-recording note: per `SOURCES.md`, `84015`, `90036`, and `90040` are shared with `#1818`, `#2095`, `#2823`, `#2846`, `#2880`, and `#2881`, and `S28V` / `S63W` annotate excerpts of some of these tapes. All scoring dates are completely disjoint from the 2 development dates (`1990-04-05`, `1990-10-14`). Dates are grouped by museum tape date in `tapes.csv`; multiple tapes on the same date (`94002` + `94003` on `1994-05-05`) count as **one date**.

## Exact rules and constants (all frozen before scoring)

All rows of each `.csv.gz` table are loaded as `(t_s, delay_s = delay_ms / 1000, source, level_db)` and sorted by `(t_s, source, delay_s)`.

### 1. Click-level non-reference-channel collision and exact time-reversal control (`N_+` vs `N_-`)
For `sign in {+1, -1}`, define `u_i = t_i + sign * delay_i`. A click `i` is a **collision click** for `sign` if there exists at least one click `j` in the same table with:
- `source_j != source_i`,
- `0.002 <= |t_j - t_i| <= 0.060` s (inclusive bounds: 2.0 to 60.0 ms, matching `separate.py` `ECHO = 0.060`), and
- `|u_j - u_i| <= 0.0006` s (`0.6 ms`, matching `separate.py` `drop_echoes` lag tolerance).

Let `N_+` and `N_-` be the counts of distinct collision clicks for `sign = +1` and `sign = -1`. Define:
- Dominant sign `sign_dom = +1` if `N_+ >= N_-` else `-1` (inferred `ref = 0` if `+1`, `ref = 1` if `-1`),
- `N_dom = max(N_+, N_-)`, `N_opp = min(N_+, N_-)`, and sign-asymmetry ratio `R_asym = N_dom / max(1, N_opp)`.

**Strongest competing explanation and two built-in controls:**
The strongest rival explanation is coincidental click overlap in crowded recordings (multiple real whales clicking densely within 2–60 ms). We test against two deterministic, zero-RNG controls:
1. **Exact time-reversal control (`N_opp`):** Reversing time `t -> -t` while keeping every source membership, inter-click interval, burst density, and delay identical maps `u_+ = t + d` identically to `-u_- = -(t - d)`. Any density- or geometry-driven coincidental overlap between independent whales is symmetric under time reversal (`N_+ ~= N_-`, `R_asym ~= 1`), whereas reference-channel cross-pulse locking breaks time-reversal symmetry strictly onto one sign (`u_+` if `ref = 0`, `u_-` if `ref = 1`).
2. **Source-preserving delay-rotation control (`N_ctrl`):** Sort the table's `M` unique source IDs; compute each source's median delay `med(d_s)`. For each deterministic shift `k in {1, 2, 3}`, set `step = max(1, floor(k * M / 4))`, rotate source median delays by `step` (`rot_med[s_idx] = med[s_{(idx + step) mod M}]`), and assign `d_ctrl[i] = d[i] - med[s_i] + rot_med[s_i]`. This preserves exact click times, exact source grouping, exact within-source jitter, and the exact multiset of source delays while breaking click-by-click cross-source pairing. `N_ctrl` is the mean of `count_u_collisions(..., sign_dom)` over `k in {1, 2, 3}`, and `R_ctrl = N_dom / max(1.0, N_ctrl)`.

### 2. Cross-pulse ghost sources (`ghost_50`) and opposite-sign placebo
Using `u_dom = t + sign_dom * delay`, a click `i` is a **trailing cross-pulse duplicate click** if there exists at least one click `j` with `source_j != source_i`, `0.002 <= t_i - t_j <= 0.060` s, and `|u_dom[i] - u_dom[j]| <= 0.0008` s (`0.8 ms`).
- For each source `s`, `trail_frac[s]` is the fraction of `s`'s clicks that are trailing cross-pulse duplicate clicks.
- Primary ghost-source set: **`ghost_50`** = `{s : trail_frac[s] >= 0.50}`. Sensitivity thresholds `>= 0.35` (`g35`) and `>= 0.60` (`g60`) are reported alongside `ghost_50`.
- **Primary leader and `drop_echoes()` loophole decomposition:** For each `s in ghost_50`, its primary leader `p` is the leading source matched by the most distinct trailing clicks of `s` (tie-broken by smallest source ID). Because `level_db` is strictly monotonic in amplitude (rounded to `0.1 dB` in `#2762`), `s` is classified as **louder-trailer** if `median(level_db[s]) > median(level_db[p])` (directly blocked by `separate.py` line 188 `if med[s] < med[j]: continue`), and **quieter-or-equal trailer** otherwise.
- **Opposite-sign placebo (`opp_g50`):** Run the exact same `ghost_50` source rule using `-sign_dom` (`u_opp`).

### 3. Secondary downstream diagnostics (descriptive, no W01 scoring)
1. **W01 clicks 1–9 opening check (counted tables only):** Reconstruct W01 openings from clicks 1–9 only using the verbatim rule of `#2762` (`SIL = 0.6` s, `min(gaps[:8]) >= 0.015 - 1e-8`, `max(gaps[:2]) <= 0.23 + 1e-7`, `pace in [0.030, 0.060]` s, clean padding `+/- 5` ms). Report: total openings, original clean openings, openings whose own track is in `ghost_50`, not-clean openings whose spoiling clicks all share `u_dom` within `1.0` ms with clicks 1–9 of that same opening, not-clean openings spoiled solely by `ghost_50` sources, and clean non-`ghost_50` openings after removing `ghost_50`. Clicks 10+ are never inspected.
2. **Simultaneous distinct-direction short-burst overlaps:** Within each source, split runs at `>= 1.0` s silence; keep isolated bursts with `3–15` clicks, duration `<= 2.0` s, `min ICI >= 0.02` s, `max ICI <= 0.60` s, `median ICI <= 0.35` s. Count overlapping pairs from distinct sources with `|median_delay_1 - median_delay_2| >= 1.5` ms before vs after removing `ghost_50` sources.
3. **Cross-pair multi-label split diagnostic (one-clock trusted scoring tapes `83022`, `84015`, plus dev `90040`):** Using `#2762`'s published `lines.csv` channel `1-3` linear clock fit (choosing sign `+` vs `-` by maximizing clicks within `50` ms on a uniform stride of up to 2,000 clicks), match each non-`ghost_50` `3-4` source (`>= 10` clicks) to `1-2` via per-source lag histogram mode in `[-0.15, +0.15]` s (`2` ms bins), keeping sources with `>= 50%` clicks matched within `2.5` ms. Measure single-label purity before vs after collapsing `1-2` `ghost_50` tracks to their primary leaders, and report what fraction of multi-label splits (second label `>= 2` clicks) have `|Delta d_12|` in `3–10` ms (IPI band) or `10–25` ms (early reflection band).

## Pre-registered prediction and failure criteria (Scoring `trusted=yes`: 12 tables, 5 dates)

Date-level metrics pool counts across all `trusted=yes` tables on that date (excluding `81019_23_corrected`). The primary claim **cross-pulse duplicate contamination holds on unseen Watkins master tables** is **CONFIRMED** only if **all three** criteria pass on the 12 `trusted=yes` scoring tables across 5 independent dates:

1. **One-sided non-reference-channel signature:** `R_asym >= 3.0` AND `R_ctrl >= 2.0` on at least **10 of 12** `trusted=yes` scoring tables AND on **all 5 of 5** `trusted=yes` scoring dates.
2. **Material ghost-source share above opposite-sign placebo:** The median date-level `ghost_50` source share across the 5 `trusted=yes` scoring dates is **>= 10.0%**, AND `n_g50 >= 5 * max(1, n_g50_opp)` on **all 5 of 5** dates.
3. **Louder-trailer `drop_echoes()` bypass is non-trivial:** Across all 12 `trusted=yes` scoring tables pooled, at least **10.0%** of `ghost_50` sources have `median(level_db[ghost]) > median(level_db[leader])`.

**Failure condition:** If any of the three criteria fails on the 5 held-out dates, the primary claim fails (or is restricted to whichever criteria passed), and we report the failure plainly without changing any threshold.

## Development-set baseline (already seen — 5 tapes, 2 dates, 8 tables)

Executed on dev-only bundle via `python3 -I experiments/watkins-crosspulse-ghosts/audit.py <DEV_DIR> --role development --verify-hashes experiments/watkins-crosspulse-ghosts/inputs.sha256`:

- **All 7 `trusted=yes` dev tables (and 1 `trusted=no` table `90021_34`) pass sign asymmetry and delay-rotation control:** `R_asym` ranges from `8.4x` (`90018_34`) to `38.4x` (`90019_12`); `R_ctrl` ranges from `8.9x` (`90018_12`) to `19.9x` (`90040_34`). On `90040`, the dominant sign flips cleanly between pair `1-2` (`ref=1`, `27.3x`) and pair `3-4` (`ref=0`, `37.9x`).
- **Ghost-source share (`ghost_50`):** `13.0%–28.9%` on `trusted=yes` dev tables (`34.6%` on `90021_34`), date-level `22.0%` (`1990-04-05`, vs `0.15%` opposite-sign placebo, `144.5x`) and `20.7%` (`1990-10-14`, vs `0.00%` placebo, `196/0`).
- **Louder-trailer share:** `208 / 774 (26.9%)` across `trusted=yes` dev tables (`23.2%` on `1990-04-05`, `37.8%` on `1990-10-14`).
- **Downstream burst overlaps:** `724 -> 419 (-42.1%)` across `trusted=yes` dev tables after dropping `ghost_50`.
- **Cross-pair multi-label splits on `90040`:** `50 / 71 (70.4%)` have `|Delta d_12|` in `3–25` ms (`32` in `3–10` ms, `18` in `10–25` ms); collapsing `ghost_50` lifts 100%-pure `3-4 -> 1-2` matches from `46/145 (31.7%)` to `52/145 (35.9%)`.
- **W01 clicks 1–9 on counted dev tables:** matches `#2762` `count.txt` exactly (`90040_34`: 39 openings, 11 clean -> 13 clean non-ghost after removing `ghost_50`, with 1 spoiled solely by its own `u_dom` ghost; `90036_12`: 19/9 -> 9; `90019_34`: 1/0; `90021_34`: 1/0; `90018_34`: 0/0).
