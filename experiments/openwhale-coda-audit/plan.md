# Plan: Structural Hygiene, Duplicate/Regularity Audit, and T-5076 / W01 Transfer vs Synthetic Filter Null on OpenWhale Coda Library v1

Written on 2 January 2027, frozen before computing any `T-5076` correlations or `R^2_LODO`, any `W01` forecasts or peer comparisons, or any synthetic-filter null outcomes on OpenWhale v1.

- **Framing:** Exploratory structural and transfer audit of an open machine-generated coda candidate catalogue (`candidates.csv`) alongside its small expert-aligned Dominica reference table (`expert.csv`). This audit makes **zero** translation, semantic, caller-identity, or biological-replication claims, and does **not** alter any discovery-table row or progress bar.
- **Target release and parent pages:**
  - OpenWhale Coda Library v1 ([PR #5634](https://github.com/DenisSergeevitch/whales2human/pull/5634), [tools/coda-library/README.md](../../tools/coda-library/README.md), [tools/coda-library/FINDING.md](../../tools/coda-library/FINDING.md), [tools/coda-library/openwhale.py](../../tools/coda-library/openwhale.py), [tools/coda-library/find_groups.py](../../tools/coda-library/find_groups.py), [tools/coda-library/coda_rank.py](../../tools/coda-library/coda_rank.py)), extending [S1574O](../../SOURCES.md#s1574o-openwhale-findings) (earlier OpenWhale audits: [T-2176](../openwhale-click-coda-fastscan/README.md) and [T-1427](../../theories/current/weber-openwhale-audit.md)).
  - **T-5076** (opening-gap predictability of remaining coda duration): [theory](../../theories/current/first-gap-duration-predictability.md), [parent plan](../first-gap-duration-predictability/plan.md), and [T-5492 Watkins transfer plan](../watkins-opening-gap-test/plan.md).
  - **W01** (100 ms late slowdown ending forecast): [discovery](../../discoveries/closing.md), [ending guide](../../theories/current/ending-guide.md), [raw-sound check](../../discoveries/own-clicks.md), and [reference scorer](../closing.py).
  - **Known-faults ledger:** [tools/known-faults.csv](../../tools/known-faults.csv).

---

## 1. Pre-Freeze Data Exposure (Honest Boundary)

Before committing this plan, the following non-outcome metadata and scoping summaries were inspected:

1. Repository files listed above (`tools/coda-library/*`, `tools/known-faults.csv`, `SOURCES.md`, `T-5076` and `W01` plans/guides).
2. Exact file byte sizes, SHA-256 checksums, column headers, row 0 examples, and non-outcome categorical counts of `expert.csv` (85 rows, 84 unique clips, 4 Dominica dates, 7 `detector_version` strings) and `candidates.csv` (2,906 rows, 377 recordings, 331 dates, 20 places, 6 NOAA sources, 7 `method` strings, 33 `detector_version` strings, `trust` counts 1,286 `likely` and 1,620 `weak`, `clicks` counts).
3. Earlier structural scoping notes flagged three catalogue risks before this audit: overlapping rows within recordings (~55 pairs / 66 rows), ultra-regular candidate rows (`CV < 5%`, ~263 rows), and concentration of `trust=likely` across 3 sites with 612 PHR rows in 2 recordings (`PHR_A_04_110617_141230` and `PHR_A_04_110618_123345`).

**Zero** `T-5076` correlations, slopes, `R^2_LODO` values, permutation p-values, `W01` forecasts, peer comparisons, `uneven()` pass counts, or synthetic-filter null simulations were computed prior to freezing this plan. Because structural features of `candidates.csv` were already known during scoping and `expert.csv` aligns familiar Dominica `S01`/`S07` clips, every test in this plan is explicitly **exploratory**.

---

## 2. Scientific Questions and Strongest Competing Explanations

We ask three quantitative questions on the pinned OpenWhale v1 tables:

1. **Structural census and hygiene (Module A):** What are the exact volumes, detector-version heterogeneity (all 33 `detector_version` strings and 7 `method` values), within-recording overlapping duplicates, ultra-regular rows (`CV_pop < 0.05` and `coda_rank.py` mechanical flags), `find_groups.py` `uneven()` compliance, known-fault overlaps (`tools/known-faults.csv`), and site/file/date concentration in `candidates.csv` and `expert.csv`?
2. **Transfer of `T-5076` and `W01` before and after hygiene filtering (Modules B and C):** Do `T-5076` (`ln(ICI_1)` predicting `ln(Dur_rem)` within `(date, clicks)` and out-of-date `R^2_LODO`) and frozen `W01` (100 ms late slowdown forecast vs same-date matched peers) hold on `candidates.csv` before and after removing overlapping duplicates, ultra-regular rows (`CV_pop < 0.05`), the two dominant PHR recordings, and any known-fault rows, as well as stratified by `trust`, `level`, `source`, `detector_version`, and `uneven()` compliance? What do the 85 expert-aligned Dominica rows (`expert.csv`) show as a separate descriptive reference?
3. **Synthetic filter null control (Module D):** When purely structureless click sequences with **zero** internal tempo coupling and **zero** biological ending slowdown (independent identically distributed inter-click intervals, or memoryless stationary renewal streams segmented at `> 255 ms`) are passed through the exact timing selection rules of `tools/coda-library/find_groups.py` (`uneven()` + `5 <= clicks <= 12` + `max(gap) <= 255 ms`) and its individual clauses (`max < 2.6 * min`, `CV_pop >= 0.065`, and the `T-1427` `1.45x` ratio bound), how much apparent `T-5076` correlation and `W01` matched-peer excess does the selection filter manufacture mechanically?

### Strongest Competing Explanations
1. **Multiplicative ratio-bound selection bias (`max(gap) < 2.6 * min(gap)`):** Bounding the ratio of longest to shortest gap inside a candidate group forces `ICI_1` and `ICI_2 .. ICI_m` into a common multiplicative band, mechanically creating positive `r(ln ICI_1, ln Dur_rem)` even from completely independent gaps (analogous to the Weber slope artifact in [T-1427](../../theories/current/weber-openwhale-audit.md)).
2. **Click-count ceiling and median-floor coupling for `W01`:** Capping candidate length at `<= 12` clicks makes every `9..11`-click `W01` forecast arithmetically unmissable, while requiring overall `median(gaps) >= 60 ms` alongside `W01`'s `median(first 6) <= 60 ms` mechanically selects sequences whose late gaps are longer than their early gaps.
3. **Machine trains, regular hunting click series, and recording/file concentration:** Ultra-regular rows (`CV_pop < 0.05`), overlapping duplicate proposals from multi-threshold sweeps, 10 kHz hardware dropouts (`islands-dropouts`), or concentration in two PHR recordings / one dominant date could drive pooled statistics without reflecting broad coda structure.
4. **Mixture of acoustic sources or rhythm types within a date:** Even a signal that exceeds the synthetic filter null on machine-detected rows cannot distinguish within-type coda tempo coupling from a mix of distinct rhythm types, hunting trains, or non-sperm-whale impulsive sources on the same date.

---

## 3. Pinned Inputs, External Data Policy, and Parsing Rules

External OpenWhale CSV tables are **never committed to Git**. Both `analyze.py` and `recount.py` read them from `--data-dir PATH`, falling back to environment variable `WHALES_DATA_DIR`, and if unset, to `$HOME/.cache/whales2human/openwhale-v1`. Both programs verify exact byte size and SHA-256 checksums before scoring and fail closed on any mismatch or missing file. An optional `--fetch` flag downloads missing pinned files from HuggingFace revision `c1c4d3a796f801c2a478df1eff87da6c0a18c134` with the same byte-size and SHA-256 verification.

| Table | External filename | Pinned byte size | Pinned SHA-256 | Expected rows |
| :--- | :--- | ---: | :--- | ---: |
| Expert reference | `expert.csv` | `39731` | `f04990179fdc7a223f92126f06fd890723385af310ca9d84881e0d4b80f37143` | `85` |
| Machine candidates | `candidates.csv` | `1750393` | `0e4746bcbe43fe72223e57e7db46643cbf7da5f1e4c625e9835d7dde8171afc1` | `2,906` |

### Row Parsing and Intake Validation
Read each CSV as UTF-8 (`utf-8-sig`), preserving file order (`row_index = 0 .. N-1`). For every row:
1. Verify `id` is non-empty and unique within the table.
2. Parse `date` strictly as ISO `YYYY-MM-DD` via `datetime.date.fromisoformat`.
3. Parse `click_times_s` by splitting on whitespace into finite floats `times = [t_0, ..., t_{n-1}]`. Verify `n == int(clicks)`, `n >= 2`, and `times[j+1] > times[j]` for all `j`.
4. Define `gaps = [times[j+1] - times[j] for j in range(n - 1)]`, `m = n - 1`, `start_t = times[0]`, `end_t = times[-1]`, `duration = end_t - start_t`.
5. Normalize `source_code` to plain ASCII without non-ASCII separators:
   - In `candidates.csv`, take the trailing whitespace-delimited uppercase token of `sources` (`PIFSC`, `BOEM`, `ADEON`, `SANCTSOUND`, `SWFSC`, `AEON`).
   - In `expert.csv`, assign `DSWP_S01_S07`.
6. Parse `source_hz` as integer (`int(source_hz.strip())`) and `channel` as integer (`int(channel.strip())`).

---

## 4. Exact Rules and Constants for Modules A, B, C, and D

### Module A: Structural Census, Known Faults, Overlap Deduplication, and Regularity

1. **Known-faults screen (against `tools/known-faults.csv`):**
   - For `candidates.csv`, construct `hay = (recording + " " + sound + " " + source_url).lower()` and `rec_low = recorder.lower()`. Flag each row for:
     - `fault_islands_dropouts`: `source_hz == 10000` and (`"kauai_a_01"` in `hay` or `"phr_a_05"` in `hay`).
     - `fault_islands_one_value`: `"saipan_a_06_150529_004945"` in `hay`.
     - `fault_lander_dead_stretch`: (`"wil2020-371"` in `rec_low` and `"2021-01-09" <= date <= "2021-07-21"`) or (`"vac2019-510"` in `rec_low` and `"2019-10-26" <= date <= "2020-07-14"`) or (`"vac2018-506"` in `rec_low` and `date >= "2018-06-26"`).
     - `fault_gulf_s9`: `source_code == "BOEM"` and (`"_s9_"` in `hay` or `"/s9/"` in `source_url.lower()`) and `date >= "2020-04-02"`.
     - `known_fault_any`: logical OR of the four flags above.
   - For `expert.csv`, parse the integer clip number after `"dswp_"` in `recording` and flag:
     - `fault_s07_mismatch_clips`: `363 <= clip_num <= 387` (`clips-not-their-codas`).
     - `fault_s07_flat_tops`: `1206 <= clip_num <= 1422` (`s07-atwood-flat-tops`).

2. **Within-recording time-overlap clusters and deterministic deduplication:**
   - Within each table separately, group rows by `(recording, channel)`.
   - Two distinct rows `i < j` in the same `(recording, channel)` form an **overlap pair** iff their closed time intervals touch or intersect: `max(start_i, start_j) <= min(end_i, end_j)`.
   - For each overlap pair `(i, j)`, also compute:
     - `shared_click_5ms`: whether there exist clicks `a in times_i`, `b in times_j` with `abs(a - b) <= 0.005`.
     - `nested_5ms`: letting `S` be the row with fewer clicks (or `i` on tie) and `L` the other row, whether `all(min(abs(a - b) for b in times_L) <= 0.005 for a in times_S)`.
     - `same_detector`: whether `detector_version_i == detector_version_j`.
   - Partition all rows of each `(recording, channel)` into connected components of the overlap graph.
   - **Deduplication rule (`dedup`):** From every connected component, retain the single row minimizing the deterministic key:
     `(trust_rank, level_rank, -clicks, start_t, id)`
     where `trust_rank = {"labelled": 0, "likely": 1, "weak": 2}` and `level_rank = {"A": 0, "B": 1, "C": 2, "D": 3}`. All other rows in components of size `>= 2` are dropped.
   - **Drop-all-overlapping sensitivity (`drop_all_ovl`):** Exclude every row belonging to any overlap component of size `>= 2`.
   - **Exact timing copy diagnostic:** Count rows sharing `(date, clicks, tuple(round(g, 4) for g in gaps))` with an earlier row in the same table.

3. **Regularity, mechanical flags, and `find_groups.py` `uneven()` compliance:**
   - Population mean and standard deviation of gaps: `mean_g = sum(gaps) / m`, `sd_pop = sqrt(sum((g - mean_g) ** 2 for g in gaps) / m)`, `cv_pop = sd_pop / mean_g`.
   - Sample coefficient of variation (diagnostic, for `m >= 2`): `cv_sample = sqrt(sum((g - mean_g) ** 2 for g in gaps) / (m - 1)) / mean_g`.
   - **Ultra-regular flag:** `cv_pop < 0.05` (5%). Also report `cv_sample < 0.05` and `cv_pop < 0.065`.
   - **Exact `coda_rank.py` mechanical flags:**
     Let `times_us = [round(t * 1e6) for t in times]` and `gaps_us = [times_us[j+1] - times_us[j] for j in range(m)]`:
     - `nearly_fixed_beat`: `m >= 4` and `max(gaps_us) - min(gaps_us) <= 1000`.
     - `grid_20ms_fit`: `n >= 5` and `all(abs((t - times_us[0] + 10000) % 20000 - 10000) <= 2200 for t in times_us)`.
   - **Exact `find_groups.py` `uneven()` screen (`uneven_timing(gaps)`):**
     Using standard median `med_g` (`sorted_g[m // 2]` for odd `m`, `0.5 * (sorted_g[m // 2 - 1] + sorted_g[m // 2])` for even `m`):
     1. `min(gaps) >= 0.045`
     2. `max(gaps) < 2.6 * min(gaps)`
     3. `0.060 <= med_g <= 0.220`
     4. `cv_pop >= 0.065`
     5. `m >= 3` and `max(abs(gaps[j+2] - gaps[j]) for j in range(m - 2)) >= 0.006`
     - **Full `find_groups.py` timing screen (`find_groups_full`):** `5 <= clicks <= 12` and `max(gaps) <= 0.255` and `uneven_timing(gaps)`. Report clause-by-clause pass rates on `candidates.csv`.

4. **Concentration constants:**
   - `TOP2_PHR_RECORDINGS = {"PHR_A_04_110617_141230", "PHR_A_04_110618_123345"}`.
   - Report full census tables by `trust`, `level`, `trust x level`, `source_code`, `method`, `place` (top 10 and all `trust=likely` places), `recording` (top 10), `date` (top 10), and `detector_version` (total unique count, top 10, and complete list of versions with `>= 20` `T-5076` in-cell rows).

---

### Module B: `T-5076` Transfer (Opening-Gap Predictability of Remaining Duration)

Follows the exact formulas of [experiments/first-gap-duration-predictability/plan.md](../first-gap-duration-predictability/plan.md) and [experiments/watkins-opening-gap-test/plan.md](../watkins-opening-gap-test/plan.md).

1. **Eligibility:** `4 <= clicks <= 10` (`3 <= m <= 9`) and `min(gaps) >= 0.015`.
2. **Variables:** `x = ln(gaps[0])`, `y = ln(sum(gaps[1:]))`, `ln_m = ln(clicks - 1)`. (Note: `gaps[0]` and `sum(gaps[1:])` use disjoint intervals but share click 2's timestamp.)
3. **Primary within-`(date, clicks)` estimands:**
   - Group eligible rows by cell `(date, clicks)`. Retain cells with `k >= 2` rows.
   - Within each retained cell, subtract cell means `(mx, my)` to compute `Sxx_c`, `Syy_c`, `Sxy_c`.
   - Aggregate `(Sxx_d, Syy_d, Sxy_d, n_d)` by `date`. A date is a **contributing date** iff `Sxx_d > 1e-12` (i.e. holds at least one `k >= 2` cell with differing `x`).
   - Pooled partial correlation: `r = sum(Sxy_d) / sqrt(sum(Sxx_d) * sum(Syy_d))` (defined when `sum(Sxx_d) > 1e-12` and `sum(Syy_d) > 1e-12`).
   - Pooled within-cell OLS slope: `beta = sum(Sxy_d) / sum(Sxx_d)`.
4. **Leave-one-date-out `R^2_LODO` (against click-count mean baseline):**
   - Requires `>= 2` distinct dates among eligible rows. For each held-out date `d_hold` (in sorted ISO order):
     - From training dates `d != d_hold`, compute training means `(xbar_{-d, n}, ybar_{-d, n})` for every `clicks = n` with `n_train(n) >= 2`, and fit pooled within-`(date, clicks)` slope `beta_{-d} = sum_train(Sxy_c) / sum_train(Sxx_c)` across training cells with `k >= 2`. Skip `d_hold` if `sum_train(Sxx_c) <= 1e-12`.
     - For every held-out row `i` on `d_hold` whose `n = clicks_i` has `n_train(n) >= 2`:
       - Baseline `M0`: `yhat_0 = ybar_{-d, n}`
       - Predictor `M1`: `yhat_1 = ybar_{-d, n} + beta_{-d} * (x_i - xbar_{-d, n})`
       - Accumulate `SSE0 += (y_i - yhat_0)^2`, `SSE1 += (y_i - yhat_1)^2`.
     - Also accumulate **within-date LODO** (`R^2_LODO,within`) over held-out `(d_hold, n)` cells with `k >= 2`: `SSE0_w += sum((y_i - my_c)^2)`, `SSE1_w += sum(((y_i - my_c) - beta_{-d} * (x_i - mx_c))^2)`.
   - Report `R^2_LODO = 1 - SSE1 / SSE0` (if `SSE0 > 1e-12` else `NA`) and `R^2_LODO,within = 1 - SSE1_w / SSE0_w`.
5. **Unconditioned within-`date` (without `clicks`) estimands:**
   - Demean `x`, `y`, and `ln_m` within `date` (dates with `>= 2` eligible rows) to compute `r_uncond = r(x, y | date)` and `r_x_lnm = r(x, ln(clicks - 1) | date)`.
   - Compute `R^2_LODO,uncond` using training global means `(xbar_{-d}, ybar_{-d})` and within-`date` slope `beta_{-d, uncond}`.
6. **Date-cluster bootstrap 95% CI and within-cell permutation test:**
   - **Bootstrap CI:** `B = 2,000` draws using `random.Random(20270102)` (restarted per scored subset). Sort all dates having `>= 1` cell with `k >= 2` (for `r`; or `>= 2` eligible rows for `r_uncond`) in ascending ISO order (`D` dates). If `D < 2`, CI is `NA`. Each draw picks `D` dates with replacement via `rng.randrange(D)`, sums `(Sxx, Syy, Sxy)`, and evaluates `r*` (omitting degenerate draws with `Sxx <= 1e-12` or `Syy <= 1e-12`). Percentiles at `q = 0.025` and `q = 0.975` use linear interpolation `v[lo] + (v[hi] - v[lo]) * (idx - lo)` with `idx = q * (len(draws) - 1)`.
   - **Permutation p-value:** `P = 1,999` shuffles using `random.Random(20270103)` (restarted per scored subset). Iterate retained `(date, clicks)` cells (`k >= 2`) in sorted `(date, clicks)` order with rows in CSV order; shuffle `y` in place within each cell using `rng.shuffle` and recompute `r_perm`. Two-sided `p_perm = (1 + count(abs(r_perm) >= abs(r_obs) - 1e-12)) / 2000`.
7. **Published benchmark bars (from `T-5076` / `T-5492`):**
   - `BAR_R = 0.3302` (lowest cohort `r` among the 12 published `T-5076` cohorts, `S02_FP`).
   - `BAR_R2 = 0.0493` (lowest `R^2_LODO` among the same 12 cohorts).
   - Power adequacy gate: `>= 8` contributing dates and `>= 300` codas in `k >= 2` cells.
8. **Pre-specified `T-5076` subsets:**
   - Reference: `expert_raw`, `expert_dedup`.
   - Candidate ablation ladder:
     - `cand_raw` (all eligible rows of `candidates.csv`)
     - `cand_dedup` (after Module A overlap deduplication)
     - `cand_dedup_no_cv5` (`cand_dedup` with `cv_pop >= 0.05`)
     - `cand_dedup_no_top2phr` (`cand_dedup` with `recording not in TOP2_PHR_RECORDINGS`)
     - `cand_clean` (**primary audited candidate set**: `cand_dedup` + `cv_pop >= 0.05` + `recording not in TOP2_PHR_RECORDINGS` + `not known_fault_any`)
     - `cand_drop_all_ovl_clean` (`drop_all_ovl` + `cv_pop >= 0.05` + `recording not in TOP2_PHR_RECORDINGS` + `not known_fault_any`)
   - Leave-largest-date-out sensitivity on `cand_raw`, `cand_dedup`, and `cand_clean` (dropping the single date holding the most `4..10`-click eligible rows, earliest ISO date on tie).
   - By `trust`: `trust_likely_raw`, `trust_likely_dedup`, `trust_likely_clean`, `trust_weak_raw`, `trust_weak_dedup`, `trust_weak_clean`.
   - By `level` (deduplicated): `level_B_dedup`, `level_C_dedup`, `level_D_dedup`.
   - By `source_code`: `src_PIFSC_dedup`, `src_PIFSC_clean`, `src_BOEM_clean`, `src_ADEON_clean`, `src_SANCTSOUND_clean`, `src_SWFSC_clean`, `src_AEON_clean`.
   - By `find_groups.py` filter compliance on `cand_clean`: `cand_clean_uneven_pass` (`5 <= clicks <= 10`, `max(gaps) <= 0.255`, `uneven_timing(gaps)`) and `cand_clean_uneven_fail` (all other rows in `cand_clean`).
   - By exact `detector_version` on `cand_dedup` and on `cand_clean`: every `detector_version` string having `>= 20` codas in `(date, clicks)` cells of size `>= 2` (sorted by `codas_in_cells` descending, then `detector_version` ascending).

---

### Module C: `W01` Transfer (100 ms Slowdown Ending Forecast)

1. **Primary exact frozen `W01` rule (identical to [experiments/closing.py](../closing.py)):**
   - **Opening screen (`opening(gaps)`):**
     - Requires `len(gaps) >= 8` (`clicks >= 9`).
     - Let `q = gaps[:8]`. Require `min(q) >= 0.015 - 1e-8` and `max(q[:2]) <= 0.23 + 1e-7`.
     - Let `k0 = 1 if q[1] > q[0] else 0`.
     - `pace = median(q[k0+1 : k0+7])` if `q[k0] >= 0.1 - 1e-10` else `median(q[:6])`.
     - Eligible iff `0.030 <= pace <= 0.060`.
   - Report full attrition breakdown across all rows of each subset: `total_rows`, `fail_lt9`, `fail_min15`, `fail_first2_230`, `fail_pace_lt30`, `fail_pace_gt60`, `eligible`.
   - **Forecast trigger:** First index `i >= 7` with `gaps[i] >= 0.100`. Let `k = i + 1` (trigger ends at click `k + 1`). If no such `i`, count as `no_forecast`.
   - **Outcome:** `left = len(gaps) - k`, `hit = (left <= 2)`, `exact_one = (left == 1)`.
   - **Same-date matched peers:** Within the same `date`, consider all eligible rows `(h, other_pace)` with `len(h) >= k`, `max(h[7:k]) < 0.100`, `dt = abs(sum(h[:k]) - sum(g[:k])) <= 0.100`, and `dp = abs(other_pace - pace) <= 0.010`. Sort by `dt + 4 * dp` ascending (Python Timsort preserving file order on exact ties), take up to 3 nearest peers. Expected hit fraction for that forecast = `mean(len(h) - k <= 2)`.
   - **Ceiling-free breakdown:** Separately report `unmissable_le11` (issued forecasts in rows with `clicks <= 11`), `ge12_issued` / `ge12_hits`, `ge12_matched` / `ge12_matched_hits` / `ge12_matched_expected` (forecasts in rows with `clicks >= 12`), and `trigger_ge12_issued` / `trigger_ge12_hits` (`k >= 11`, trigger at click 12 or later).
   - **Date-cluster bootstrap 95% CI:** `B = 2,000` draws with `random.Random(20270104)` (restarted per subset), resampling dates with `>= 1` issued forecast (for raw hit rate `sum(hits) / sum(issued)`) and dates with `>= 1` matched forecast (for matched excess rate `sum(matched_hits - matched_expected) / sum(matched)`), reported whenever `>= 2` dates exist.
   - **Pre-specified `W01` subsets:** `expert_raw`, `cand_raw`, `cand_dedup`, `cand_dedup_no_cv5`, `cand_dedup_no_top2phr`, `cand_clean`, `trust_likely_dedup`, `trust_weak_dedup`, plus every exact `detector_version` in `cand_dedup` having `>= 10` W01-eligible rows.

2. **Secondary pace-adapted diagnostic (`W01_rel2x` — descriptive only, does NOT alter `W01_VERDICT`):**
   - Because `find_groups.py` enforces `median(gaps) >= 60 ms`, many `clicks >= 9` candidate rows may fail `W01`'s `30-60 ms` rapid opening screen. As a secondary diagnostic on `cand_raw`, `cand_dedup`, `cand_clean`, `trust_likely_dedup`, and `trust_weak_dedup` (and on Module D `D6` synthetic streams), test a relative slowdown rule on all rows with `clicks >= 9` and `min(gaps[:8]) >= 0.015`:
     - Opening pace `pace_raw = median(gaps[:6])`.
     - Trigger: first `i >= 7` with `gaps[i] >= 2.0 * pace_raw`; `k = i + 1`; `hit = (len(gaps) - k <= 2)`.
     - Same-date matched peers: eligible rows on the same date with `len(h) >= k`, `max(h[7:k]) < 2.0 * other_pace`, `abs(sum(h[:k]) - sum(g[:k])) <= 2.0 * pace_raw`, and `abs(ln(other_pace / pace_raw)) <= 0.20`; up to 3 nearest ranked by `abs(sum(h[:k]) - sum(g[:k])) / pace_raw + 4 * abs(ln(other_pace / pace_raw))`.

---

### Module D: Synthetic Filter Null Suite (Mechanical Selection Bias Control)

All synthetic null generators produce sequences with **zero** coda-level tempo coupling (all gaps within a sequence are drawn independently) and **zero** biological ending slowdown, except the positive calibration check `D0`. Every synthetic `T-5076` scenario (`D0` through `D4`) uses `D = 40` dates (`2099-01-01` through `2099-02-09`) with `100` accepted rows per date (`4,000` accepted rows total), scored with the exact Module B `T-5076` scorer (and recording `acceptance_rate = accepted / attempted`).

| Scenario | Seed | Generator (exact Python stdlib draws) | Filter applied | Purpose |
| :--- | ---: | :--- | :--- | :--- |
| `D0_unfiltered` | `20270200` | `n = rng.randint(5, 10)`, `tempo = rng.gauss(0.0, 0.28)`, each gap `max(0.015, 0.110 * exp(tempo + rng.gauss(0.0, 0.16)))` | None | Positive calibration control (true strong tempo coupling) |
| `D0_uneven` | `20270201` | Same as `D0_unfiltered` | `find_groups_full` | Positive calibration after `uneven()` |
| `D1_unfiltered` | `20270202` | `n = rng.randint(5, 10)`, i.i.d. `exp(rng.uniform(ln(0.045), ln(0.255)))` | None | Zero-coupling baseline (expected `r ~ 0`) |
| `D1_uneven` | `20270203` | Same as `D1_unfiltered` | `find_groups_full` | Mechanical `T-5076` bias of `uneven()` on broad log-uniform i.i.d. gaps |
| `D2_seg_only` | `20270204` | Stationary stream: i.i.d. `g = max(0.005, 0.140 * exp(rng.gauss(0.0, 0.45)))`, split at `g > 0.255`, emit non-empty groups with `5 <= clicks <= 10` | `min(gaps) >= 0.015` | Segmented stationary stream baseline (moderate dispersion) |
| `D2_uneven` | `20270205` | Same stationary stream as `D2_seg_only` | `find_groups_full` | Joint segmentation + `uneven()` bias (moderate dispersion) |
| `D3_seg_only` | `20270206` | Same stationary stream as `D2` with `sigma = 0.70` | `min(gaps) >= 0.015` | Segmented stationary stream baseline (wide dispersion) |
| `D3_uneven` | `20270207` | Same stationary stream as `D3_seg_only` | `find_groups_full` | Joint segmentation + `uneven()` bias (wide dispersion) |
| `D4_unfiltered` | `20270208` | `n = rng.randint(5, 10)`, i.i.d. `max(0.015, 0.120 + rng.gauss(0.0, 0.020))` | None | Fixed-beat + Gaussian jitter baseline |
| `D4_uneven` | `20270209` | Same as `D4_unfiltered` | `find_groups_full` | Mechanical `T-5076` bias of `uneven()` on steady beat + jitter |

#### Empirical-Marginal i.i.d. Ablations (`D5`)
Build `POOL`, the flat list of all individual gaps (in CSV row and click order) from all `T-5076`-eligible rows (`4 <= clicks <= 10`, `min(gaps) >= 0.015`) in `cand_dedup`. For each ablation below, iterate over those eligible rows `(date, clicks)` of `cand_dedup` in CSV order (restricting to `5 <= clicks <= 10` for `D5_uneven` and `D5_ratio_145_weber`), and repeatedly draw `m = clicks - 1` i.i.d. gaps `POOL[rng.randrange(len(POOL))]` until the filter accepts (hard cap `50,000` attempts per row):

- `D5_unfiltered` (seed `20270210`): accept every draw (expected `r ~ 0`).
- `D5_uneven` (seed `20270211`): accept iff `find_groups_full(gaps)` (`5 <= clicks <= 10`, `max <= 0.255`, `uneven_timing`).
- `D5_ratio_26_only` (seed `20270212`): accept iff `max(gaps) < 2.6 * min(gaps)` (isolates ratio ceiling).
- `D5_cv_065_only` (seed `20270213`): accept iff `cv_pop(gaps) >= 0.065` (isolates anti-evenness CV floor).
- `D5_ratio_145_weber` (seed `20270214`): accept iff `max(gaps) <= 1.45 * min(gaps)` on `5 <= clicks <= 10` (benchmark from [T-1427](../../theories/current/weber-openwhale-audit.md)).

#### `W01` Stationary Renewal-Stream Null (`D6`, seed `20270215`)
Across `30` dates (`2099-03-01` through `2099-03-30`), generate `5,000` non-empty emitted groups per date (`150,000` total) from a memoryless stationary renewal stream:
- For each draw, let `u = rng.random()`:
  - If `u < 0.08`: pause (`> 0.255 s`); if current `gaps` is non-empty, emit `gaps` and reset `gaps = []` (continue until `5,000` groups are emitted for that date).
  - Else if `u < 0.16`: draw slow internal gap `rng.uniform(0.100, 0.255)` and append to `gaps`.
  - Else: draw rapid gap `max(0.015, min(0.255, 0.056 * exp(rng.gauss(0.0, 0.15))))` and append to `gaps`.
- Score both exact frozen `W01` and secondary `W01_rel2x` on this identical set of `150,000` memoryless groups under four filter regimes:
  - `D6a_stream_uncapped`: `clicks <= 100` (baseline; true matched-peer excess is zero).
  - `D6b_stream_cap12`: `5 <= clicks <= 12` (isolates click-count ceiling).
  - `D6c_stream_uneven`: exact `find_groups_full` (`5 <= clicks <= 12`, `max <= 0.255`, `uneven_timing`).
  - `D6d_stream_ratio26_cv065_cap12`: `5 <= clicks <= 12`, `max(gaps) < 2.6 * min(gaps)`, and `cv_pop(gaps) >= 0.065` (without the `60 ms` median floor).

---

## 5. Frozen Verdict Criteria

Three component verdicts and one deterministic overall verdict are computed strictly from the rules below:

1. **`HYGIENE_VERDICT`** (on `candidates.csv`):
   - `MATERIAL_CONCENTRATION_AND_ARTIFACTS` if ANY of:
     - rows in overlap components of size `>= 2` are `>= 1.0%` of `candidates.csv`; OR
     - ultra-regular rows (`cv_pop < 0.05`) are `>= 5.0%` of `candidates.csv`; OR
     - `TOP2_PHR_RECORDINGS` supply `>= 20.0%` of all `candidates.csv` rows OR `>= 40.0%` of `trust=likely` rows; OR
     - `known_fault_any > 0` in `candidates.csv`.
   - `CLEAN_STRUCTURE` otherwise.

2. **`T5076_VERDICT`** (on `cand_clean` against synthetic `uneven()` nulls):
   - Define `r_null_max = max(0.0, r(D1_uneven), r(D2_uneven), r(D3_uneven), r(D4_uneven), r(D5_uneven))`.
   - Define `mech_share_clean = r_null_max / r(cand_clean)` (when `r(cand_clean) > 0`, else `NA`).
   - `UNDERPOWERED`: `cand_clean` has `< 8` contributing dates OR `< 300` codas in `k >= 2` cells.
   - `NOT_TRANSFERRED`: powered, AND (`r(cand_clean) < 0.3302` OR `R^2_LODO(cand_clean) < 0.0493` OR `ci95_lo(cand_clean) <= 0` OR `p_perm(cand_clean) >= 0.05`).
   - `FILTER_CONFOUNDED`: `cand_clean` passes `r >= 0.3302`, `R^2_LODO >= 0.0493`, `ci95_lo > 0`, `p_perm < 0.05`, BUT ANY of:
     - `r_null_max >= 0.50 * r(cand_clean)` (the `uneven()` filter alone generates at least 50% of the observed clean correlation on i.i.d. structureless gaps); OR
     - leave-largest-date-out on `cand_clean` drops below `r >= 0.3302` or `R^2_LODO >= 0.0493`; OR
     - NEITHER `trust_likely_clean` NOR `trust_weak_clean` achieves `r >= 0.3302` with `ci95_lo > 0`, OR either `trust` stratum with `>= 8` contributing dates fails `ci95_lo > 0`.
   - `TRANSFERRED_EXCEEDS_FILTER_NULL`: otherwise (passes `cand_clean` bars, survives leave-largest-date-out, passes `trust` consistency, and `r_null_max < 0.50 * r(cand_clean)`).

3. **`W01_VERDICT`** (on `cand_clean` using exact frozen `W01`):
   - Define `diff_null_max` as `max(0.0, ...)` of `matched_diff_pct` over `{D6b_stream_cap12, D6c_stream_uneven, D6d_stream_ratio26_cv065_cap12}` restricted to scenarios with `matched >= 20`.
   - `UNDERPOWERED`: `matched(cand_clean) < 20` OR `matched_dates(cand_clean) < 4`.
   - `NOT_TRANSFERRED`: powered, AND (`matched_diff_pct(cand_clean) <= 0` OR `matched_diff_ci95_lo(cand_clean) <= 0`).
   - `FILTER_OR_CEILING_CONFOUNDED`: powered with positive `matched_diff_pct` and `ci95_lo > 0`, BUT (`diff_null_max >= 0.50 * matched_diff_pct(cand_clean)` OR `ge12_matched(cand_clean) < 10` OR `ge12_matched_diff_pct(cand_clean) <= 0`).
   - `TRANSFERRED_EXCEEDS_FILTER_NULL`: otherwise.

4. **`OVERALL_VERDICT`** (exhaustive deterministic map of `(T5076_VERDICT, W01_VERDICT)`):
   - If both are `TRANSFERRED_EXCEEDS_FILTER_NULL`: `BOTH_EXCEED_FILTER_NULL`.
   - Else if `T5076_VERDICT == "TRANSFERRED_EXCEEDS_FILTER_NULL"`: `"T5076_EXCEEDS_FILTER_NULL_W01_" + W01_VERDICT`.
   - Else if `W01_VERDICT == "TRANSFERRED_EXCEEDS_FILTER_NULL"`: `"W01_EXCEEDS_FILTER_NULL_T5076_" + T5076_VERDICT`.
   - Else if `T5076_VERDICT == "FILTER_CONFOUNDED"` or `W01_VERDICT == "FILTER_OR_CEILING_CONFOUNDED"`: `FILTER_CONFOUNDED`.
   - Else: `NEITHER_TRANSFERRED`.

---

## 6. Verification and Replay Plan

1. Commit this frozen `plan.md` alone in commit `C1` before writing or running any scoring code. Never modify `plan.md` after `C1`.
2. Implement stdlib-only `analyze.py` (supporting `--no-write`, `--data-dir`, `WHALES_DATA_DIR`, and optional `--fetch`) producing deterministic machine-readable `summary.txt`.
3. Implement a completely independent stdlib-only `recount.py` (zero imports from `analyze.py`) that re-reads the pinned CSVs, independently recomputes every metric across Modules A, B, C, D, and verdicts, and verifies 100% of every data line in `summary.txt` with zero skips and zero mismatches.
4. Write `results.md` summarizing the audit, all exact numbers from `summary.txt`, limitations, and honest boundaries, keeping `expert.csv` (85 expert-aligned Dominica rows) strictly separate from `candidates.csv` (2,906 machine detections).
5. Run all repository checks (`analyze.py --no-write`, `recount.py`, `tools/check_pr_hygiene.py --base origin/main`, `tools/check_replays.py --base origin/main`, `tools/check_whale_guides.py`, `tools/check_guide_numbers.py --accepted --note-numbers`) before final handoff.
