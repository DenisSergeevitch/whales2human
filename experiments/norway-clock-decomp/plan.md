# Plan: Separating Target Clock Shifts from Training Instability in the T01 (#5368) Norway Search-Restart Forecast

Written on 2 January 2027, before executing any new clock-shift combination, refitting any shifted training model, or inspecting any per-row key match or outcome decomposition across the 81-point shift grid.

- **Parent experiment and track:** [T01 paired search-restart forecast](../recheck-paired-search-restart/README.md) ([frozen plan](../recheck-paired-search-restart/plan.md), [score.py](../recheck-paired-search-restart/score.py), [check.py](../recheck-paired-search-restart/check.py), [open question](../../theories/current/paired-search-restart.md); PR [#5368](https://github.com/DenisSergeevitch/whales2human/pull/5368), synthetic-check fix [#5421](https://github.com/DenisSergeevitch/whales2human/pull/5421)).
- **Owner and execution:** `@antonakulov` (exploratory methodological decomposition on reused Norwegian paired-tag recordings; no new animals, no new encounters, no progress-bar claim).
- **Pre-freeze data exposure:** Before committing this plan, we inspected only the published `#5368` documentation and scripts (`plan.md`, `README.md`, `score.py`, `check.py`), `theories/current/paired-search-restart.md`, `SOURCES.md`, `tools/known-faults.csv`, and file-level byte sizes and SHA-256 digests of the three input files. No script was executed against the data and no off-diagonal shift combination, retained-row overlap, or outcome decomposition was computed before this commit. Because `#5368`'s three diagonal summaries (`0 s`, `-20 s`, `+20 s`) are already public, this study is a pre-specified **exploratory methodological decomposition** of reused recordings, not an independent biological test.

---

## 1. Scientific Question and Motivation

In `#5368` (`T01`), giving extra log-odds weight (`+d * ln(2)`) to whale A's earlier vertical direction (`d in {-1, 0, +1}`) after a wearer-annotated regular-click (RC) restart reduced Brier loss for whale B's next-minute deepening on the close Norwegian encounter `sw19_241a/b` from `0.155889` (`C`, both histories) to `0.131468` (`F`, gated restart), a Brier gain of `+0.024421` across `11` scored windows (`7` restarts, `4` continued pauses, `0` opposite binary calls across `0.5`). Under `#5368`'s clock-sensitivity check, a `-20 s` displacement gave `13` windows and gain `+0.009426`, while a `+20 s` displacement gave `15` windows and reversed the sign to `-0.019491`, with an empty three-way common window intersection across `{-20, 0, +20} s`.

Inspection of [score.py](../recheck-paired-search-restart/score.py) shows that `collect(source, shift)` applies a **single shared shift** `shift in {-20, 0, +20} s` simultaneously to the lexically second tag (`b`) of **all four encounters** (`241`, `182`, `186`, `259`), and `forecast(issues)` then refits the ridge linear probability models `H` and `C` on the shifted comparison encounters (`182`, `186`, `259`). Consequently, `#5368`'s published `-20 s`, `0 s`, and `+20 s` checks correspond to only the **three diagonal points** `(-20, -20, -20, -20)`, `(0, 0, 0, 0)`, and `(+20, +20, +20, +20)` of the four-pair shift space `{-20, 0, +20}^4`. Moving along the diagonal confounds two distinct mechanisms:

1. **Training-set instability:** Refitting `C` (and `H`) on shifted comparison pairs (`182`, `186`, `259`) changes the baseline probability forecast on `241` even when `241`'s own clock and `11` scored windows are held completely fixed.
2. **Target-pair (`241`) clock displacement and window turnover:** Moving `sw19_241b`'s clock relative to `sw19_241a` changes which B minutes enter or exit the `241` risk set and shifts A's depth anchor and RC pause alignment on any retained B minutes, even when the fitted model from `(0, 0, 0)` is held completely fixed.

This experiment decouples both mechanisms exhaustively across all `3^4 = 81` independent shift tuples `(s_241, s_182, s_186, s_259) in {-20, 0, +20}^4` seconds.

**Guardrail against post-hoc rescue:** These shifts are sensitivity scenarios, not physical clock calibrations. No shift combination in the 81-point grid can promote `#5368`, substitute for missing acoustic arrival measurements, or establish a listener response. Regardless of which mechanism explains the `+20 s` sign reversal, `#5368`'s substantive listener status remains **unresolved** without synchronized new close encounters, verified signal reception, and sufficient directional conflicts.

---

## 2. Pinned Inputs, Credits, Licensing, and Known-Faults Check

### Input Files and Exact SHA-256 Checksums

All programs (`analyze.py` and the independent `recount.py`) verify these exact SHA-256 digests before computing any number and abort on mismatch:

1. **`experiments/dc-blackfish-audit/extract/s2648r_audit_rc_buzz.csv.gz`** (in repository)
   - SHA-256: `68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d`
   - Origin: [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (Alec Burslem, Patrick Miller, Saana Isojunno, and the 3S field and acoustic audit teams; OSF `g698z` v1, CC BY 4.0, upstream SHA-256 `22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9`), via [#3107 extract](../dc-blackfish-audit/extract/README.md).
   - Fields used: `ind`, `label` (filtered to `RC`), `GMTtime`, `duration`, `sfromtot`.
2. **`experiments/tagged-course/norway/headings.csv.gz`** (in repository)
   - SHA-256: `40861bc52ad8806c68e23821bbb3bee837b227b464123b85f6d0d28b3433759b`
   - Origin: [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) via [#3847 minute extract](../tagged-course/norway/README.md).
   - Fields used: `tag`, `start_utc`, `least_depth_m`, `session`, `sonar`. Compass fields (`head_mean`, `pitch_mean`) are not used.
3. **`Supplementary_data.Rdata`** (external, kept strictly outside Git and located via `--rdata` or `$WHALES_DATA_DIR/Supplementary_data.Rdata`)
   - Byte size: `331,837` bytes
   - Pinned upstream commit: `PaulWens/sperm-whale-RL-v-Distance` revision `0a36e4c7cccc514bf19796b3ae5f087bda9d4904`
   - SHA-256: `aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8`
   - Origin: [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter A. Lam, Charlotte Cure, Alexander M. von Benda-Beckmann, and Patrick J. O. Miller, 2025, *Marine Pollution Bulletin* 214, 117742, article CC BY 4.0; no separate license identified for the supplementary archive).
   - **Data-handling rule:** Link-only. Never commit `Supplementary_data.Rdata` or any case-level table containing S160W depths, timestamps, or feature rows into Git. Decode inertly as binary RDX3 XDR data in pure Python standard library without executing R (matching the exact schema validated by [buzz_rdx.py](../buzz_rdx.py), SHA-256 `eeef8d547b107c13b0052360e4b9e401fdaa4722a81a290ef91368ad9184664b`), reading only `mtab` columns `ind`, `datetime` (verifying `tzone == ["GMT"]`), `depth_first`, `row.names`, and exposure fields `SEL_max_incr`, `NS`, `TS`, `UPAS_2h`. Publish only original scripts and aggregate statistics.

Reference hashes recorded at freeze time:
- `experiments/recheck-paired-search-restart/score.py`: `77b0ef089672fe5d64e2f6ca427013b721c612779c563078706985693d1d0f2a`
- `experiments/recheck-paired-search-restart/plan.md`: `d32b295ad9e8c6d1ae123a80a6485f165645f66882ed104e211971f768903d36`
- `experiments/recheck-paired-search-restart/check.py`: `881ab162d7033853b183325c2aaf2c128891aed07ca885232eb74258cf2a05cf`
- `tools/known-faults.csv`: `5623f18ec56dea2cff0082851dd6a1e25cb30c48bc6730cbcb64ba75ce413361`

### Known-Faults Audit (`tools/known-faults.csv`)

Every fault entry referencing `S2648R`, `S160W`, or the eight tags (`sw19_241a/b`, `sw17_182a/b`, `sw17_186a/b`, `sw19_259a/b`) was checked before freezing:
- `norway-attachment`: handled by using UTC directly (`GMTtime` and UTC pressure starts) and verifying per-tag constancy `max(ms(GMTtime) - ms(sfromtot)) - min(...) <= 100 ms` across all RC rows.
- `norway-baseline-flag` and `norway-baseline-sonar`: handled by censoring at the earliest exposure timestamp across either tag in the pair (`sonar == "yes"`, `session != "Baseline"`, or any positive S160W exposure field `SEL_max_incr`, `NS`, `TS`, `UPAS_2h`), plus a `20 s` pre-censor guard and requiring all four S160W exposure fields to be finite on every used minute of `241`.
- `norway-minutes-apart`: handled by causal anchoring of A at `q = t - 80 s` (last available A sample `<= q`, strictly `< 60 s` old) and timestamping S2648R full-minute minimum depths at minute end `start + 60 s`.
- `norway-lost-buzzes`, `norway-255d-depth`, `norway-no-compass`, `norway-182-north`, `norway-double-clicks-as-dolphins`, `norway-blackfish-early`, `norway-shallow-zeros`, `norway-no-strokes`: unaffected because this analysis uses only direct RC audit intervals, pressure depths, and exposure/session screens on `241`, `182`, `186`, and `259` (no `BUZZ_pres`, no `255d`, no compass headings, no `DW_2h` or `fluken`).

---

## 3. Exact Inherited Case-Construction, Feature, and Forecasting Rules

To ensure exact comparability with `#5368`, every eligibility, timestamp, risk-set, feature, model-fit, and scoring rule is copied verbatim from [experiments/recheck-paired-search-restart/plan.md](../recheck-paired-search-restart/plan.md) and [score.py](../recheck-paired-search-restart/score.py):

### Encounters and Measurement-Definition Boundary

- **Close target encounter (`241`):** `("sw19_241a", "sw19_241b")` (29 to 30 August 2019; deployment-level proximity documented in `#401`, no case-level propagation or arrival evidence). Depth samples are S160W `depth_first` values available at the minute boundary: `start = available = ms(datetime)`.
- **Comparison / training encounters (`182`, `186`, `259`):**
  - `182`: `("sw17_182a", "sw17_182b")` (1 to 2 July 2017; estimated far apart in `#401`).
  - `186`: `("sw17_186a", "sw17_186b")` (5 to 6 July 2017; estimated far apart in `#401`).
  - `259`: `("sw19_259a", "sw19_259b")` (16 to 17 September 2019; proximity unresolved).
  - Depth samples are S2648R `least_depth_m` (minimum depth across the minute), available at the minute end: `start = ms(start_utc)`, `available = start + 60,000 ms`.
- **Preserved measurement separation:** `241` predicts whether B's point boundary depth at `t + 60 s` is strictly deeper than at `t`; `182`, `186`, and `259` predict whether B's full-minute minimum depth over `(t, t + 60 s]` is strictly deeper than over `(t - 60 s, t]`. These two definitions are never pooled into a single test score; comparison encounters are used only to fit the ridge models evaluated on `241` (and for the leave-one-comparison-encounter-out replay of `#5368`).
- Both ordered directions `(tag_0, tag_1)` and `(tag_1, tag_0)` and both sides of midnight belong to one encounter.

### Independent Per-Pair Clock Shifts

For each pair `g in ("241", "182", "186", "259")` with ordered tags `(tag_0, tag_1)` (`a` first, `b` second), let `s_g in {-20, 0, +20}` seconds (`shift_ms = s_g * 1000`):
- `tag_0` receives shift `0 ms`.
- `tag_1` receives shift `+shift_ms` applied simultaneously to all its RC mark starts and ends, all its depth `start` and `available` timestamps, and all its exposure censor timestamps.
- Pair boundaries are recomputed under `(0, shift_ms)`:
  - `censor = min(t + change)` over all censor events on both tags (`+inf` if none),
  - `earliest = max(depths[tag][0].start for tag in pair) + 180,000 ms` (excluding the first 3 minutes of common archived pressure start),
  - `last = min(depths[tag][-1].available for tag in pair)`,
  - `limit = min(last, censor - 20,000 ms)` (preserving the `20 s` pre-censor guard).

**Exact factorization across the 81-point grid:** Because eligibility, features, cue class, direction sign `d`, and target `y` for pair `g` depend solely on `s_g`:
- Target pair `241` produces exactly `3` scored case sets `D_241(s_241)` for `s_241 in {-20, 0, +20}`.
- Each comparison pair `g in {182, 186, 259}` produces `3` scored case sets `D_g(s_g)`. Their Cartesian product produces `3^3 = 27` training sets `T(s_182, s_186, s_259) = D_182(s_182) U D_186(s_186) U D_259(s_259)`.
- Scoring all `27` fitted model pairs `(H, C)` on each of the `3` target sets `D_241(s_241)` yields all `3 * 27 = 81` cells of `{-20, 0, +20}^4`. If any training set `T` were empty, that cell is marked `UNSUPPORTED_EMPTY_TRAIN` with no imputation.

### Per-Case Eligibility, Risk Set, Features, and Outcome

- **Rounding:** `ms(x) = round(float(x) * 1000)` (integer milliseconds, round-half-to-even).
- **RC span union:** Keep `label == "RC"` rows for the 8 tags; require finite `GMTtime`, `sfromtot`, and `duration >= 0`; verify origin constancy within `100 ms` per tag. Construct raw spans `[ms(GMTtime), ms(GMTtime + duration)]` carrying 1-based CSV row numbers, sort by `(start, end, first_row)`, apply tag shift, and merge whenever `span.start <= prev.end` (extending `end` and `last_row` only if `span.end > prev.end`).
- **Issue scan:** For each direction `(a, b)` and native B row `bi` with issue time `t = b_rows[bi].available` and cue anchor `q = t - 80,000 ms`:
  1. Require `earliest <= t <= limit` (else `before_common_or_after_censor`).
  2. Find A's latest depth row `ai` with `a_rows[ai].available <= q`; require `ai >= 0` and `q - a_rows[ai].available < 60,000 ms` (else `no_A_anchor`).
  3. Compute `history(rows, idx, earliest)` for both A at `ai` and B at `bi`: walk backwards up to `10` consecutive rows while `row.start >= earliest`, `row.exposure_known`, finite `row.metres >= 100.0`, and adjacent `abs(rows[k + 1].available - rows[k].available - 60,000) <= 1 ms`. Require `count >= 3` on both tags (else `depth_history`). History vector is `[d0, d0 - d1, d1 - d2, count]`.
  4. Apply A's RC risk set at `q` (window `[q, u)` where `u = t - 20,000 = q + 60,000 ms`): let `idx = bisect_left(a_starts, q)`. Require `idx > 0` and `q - 60,000 <= a_spans[idx - 1].end <= q` (else `no_recent_pause`). If no A span starts in `[q, q + 60,000)`, classify as `continued`. Otherwise let `onset = a_spans[idx]`: if `20,000 <= onset.start - prior.end <= 120,000 ms`, classify as `restart`; else exclude as `short_gap`.
  5. Require continuous common coverage `covered(a, starts_at, t)` and `covered(b, starts_at, t)` from `starts_at = min(a_rows[ai - 2].available, b_rows[bi - 2].available)` through `t` (else `history_clock_gap`), where `covered(rows, lo, hi)` requires a row `<= lo` within `< 60,000 ms`, a row `<= hi` within `< 60,000 ms`, all intervening rows `exposure_known`, and all adjacent gaps within `60,000 +/- 1 ms`.
  6. Compute B's own RC context at `q`: `(active, age_s)` where if no B span starts `<= q`, `(0, 120.0)`, else for the last B span starting `<= q`, `(int(span.start <= q < span.end), min(120,000, q - span.start) / 1000.0)`.
  7. Feature vectors:
     - `H` (6 features): `[b_d0, b_d0 - b_d1, b_d1 - b_d2, b_count, b_rc_active, b_rc_age_s]`.
     - `C` (12 features): `H + [a_d0, a_d0 - a_d1, a_d1 - a_d2, a_count, (q - prior.end) / 1000.0, a_d0 - b_d0]`.
  8. Outcome at `t + 60,000 ms`: measured iff `bi + 1 < len(b_rows)`, `t + 60,000 <= limit`, `abs(b_rows[bi + 1].available - t - 60,000) <= 1 ms`, finite `b_rows[bi + 1].metres`, and `covered(a, t, next_avail)` and `covered(b, t, next_avail)`. Then `step = b_rows[bi + 1].metres - row.metres`, `y = int(step > 0)`.

### Ridge LPM, Fixed Directional Update, and Encounter Weighting

- **Training fit:** On measured training rows `T` with equal row weights, compute column means `mu_j` and population standard deviations `sd_j = sqrt(mean((x_ij - mu_j)^2))` (using `1.0` where `sd_j == 0`). Standardize `Z_ij = (x_ij - mu_j) / sd_j`. Fit unpenalized intercept `beta_0 = mean(y)` and ridge slopes `beta` solving `(Z^T Z + 10 I) beta = Z^T (y - beta_0)` (`lambda = 10.0`).
  - `analyze.py` solves the normal equations `(Z^T Z + 10 I) beta = Z^T (y - beta_0)` via Cholesky decomposition (`L L^T`) in pure Python stdlib.
  - `recount.py` independently solves the augmented least-squares problem `[1, Z; 0, sqrt(10) I] [beta_0; beta] ~ [y; 0]` via Householder QR decomposition in pure Python stdlib, matching `#5368/check.py`'s independent linear-algebra strategy.
- **Predictions and fixed update:**
  - `p_H = clip(beta_0_H + z_H @ beta_H, 0.05, 0.95)`, `p_C = clip(beta_0_C + z_C @ beta_C, 0.05, 0.95)`.
  - `p_persistence = 0.5 + 0.25 * sign(b_d0 - b_d1)`.
  - Fixed A direction `d = sign(a_d0 - a_d1) in {-1, 0, +1}` (feature `c[7]`).
  - Log-odds update: `update(p, g) = (p * 2^g) / (1 - p + p * 2^g)`.
  - `p_F = update(p_C, d)` if `sound == "restart"` else `p_C`.
  - `p_U = update(p_C, d)` on all eligible rows.
  - `p_mirror = update(p_C, -d)` if `sound == "restart"` else `p_C`.
- **Per-row loss and encounter weighting:**
  - `L_m(r) = (p_m(r) - y(r))^2`, per-row gain `g(r) = L_C(r) - L_F(r)` (`0` identically on every `continued` row).
  - Encounter `241` Brier loss `L_m` and primary gain `Gain = L_C - L_F` weight observed tag directions `b in B_obs` (`B_obs <= {"sw19_241a", "sw19_241b"}`) equally and rows equally within each direction `b`:
    - Per-row weight `w(r) = 1 / (|B_obs| * n_b)`.
    - `L_m = sum_{r} w(r) * L_m(r)`, `Gain = sum_{r} w(r) * g(r) = L_C - L_F`.
- **Opposite calls (conflicts):** Count of `restart` rows where `(p_C >= 0.5) != (p_F >= 0.5)`.
- **Causality and synthetic self-tests:** Both `analyze.py` and `recount.py` verify `#5368`'s prefix-causality invariance on all four encounters at `0 s` (truncating all source records strictly after `t` leaves every feature and cue decision identical) and `#5368`'s synthetic `update` and `risk` boundary controls.

---

## 4. Pre-Specified Decomposition Modules

### Module A: Exact `#5368` Baseline Replay

Reproduce all published `#5368` diagonal results at `(-20, -20, -20, -20)`, `(0, 0, 0, 0)`, and `(+20, +20, +20, +20)`:
- Target `241` at `(0, 0, 0, 0)`: `n = 11` (`7` restarts, `4` continued), `H = 0.143429`, `C = 0.155889`, `persistence = 0.237500`, `F = 0.131468`, `U = 0.158702`, `mirror = 0.206586`, `gain = +0.024421`, `conflicts = 0`, 30-minute block-omission gain range `+0.015809` to `+0.036361`, restarts-only `C = 0.089295` / `F = 0.048452`.
- Target `241` at global `(-20, -20, -20, -20)`: `n = 13`, `gain = +0.009426`.
- Target `241` at global `(+20, +20, +20, +20)`: `n = 15`, `gain = -0.019491`.
- Three-way diagonal common key intersection count (`0`), comparison-group leave-one-out scores at `0 s` (`182`, `186`, `259`, equal-pair mean `C = 0.097476`, `F = 0.079704`, `gain = +0.017773`), and `#5368` gate verdict (`unresolved`).

### Module B: Control 1 (Primary) — Fixed `s_241 = 0` Across All 27 Training Shift Tuples

Hold target pair `241` strictly at `s_241 = 0` (the exact same `11` scored windows: `6` on `sw19_241a` or `sw19_241b` and `5` on the reverse direction, `7` restarts, `4` continued pauses) and evaluate all `27` training tuples `(s_182, s_186, s_259) in {-20, 0, +20}^3`:
- Report for every one of the 27 tuples: `n_182`, `n_186`, `n_259`, `n_train`, `H`, `C`, `F`, `U`, `mirror`, `gain`, `gain_restarts_only`, `conflicts`, `wins`, `losses`, `ties`, and `max_abs_dC` (maximum absolute change in `p_C` across the 11 windows relative to `(0, 0, 0)`).
- Report summary statistics across the 27 models on the fixed 11 windows: `min`, `median`, `max`, `mean`, `sd` of `Gain`, counts with `Gain > 0`, `Gain <= 0`, `Gain >= 0.005`, `F < H`, `F < U`, and `F < mirror`, plus the two diagonal training configurations `(0; -20, -20, -20)` and `(0; +20, +20, +20)` and single-training-pair sweeps (moving only `182`, only `186`, or only `259` while holding the other two at `0`).
- **Companion fixed-window slices at `s_241 = -20` and `s_241 = +20`:** Report the identical 27-model summary statistics holding `241` fixed at `s_241 = -20` (on strictly the same `n(-20)` rows) and at `s_241 = +20` (on strictly the same `n(+20)` rows).

### Module C: Control 2 — Fixed Training `(0, 0, 0)` Across Target Shifts `s_241 in {-20, 0, +20}` and Exact Row-Turnover Decomposition

Hold the trained `(H, C)` models strictly fixed at `(s_182, s_186, s_259) = (0, 0, 0)` and vary only `s_241 in {-20, 0, +20}`:
- Report full `241` losses (`H`, `C`, `persistence`, `F`, `U`, `mirror`), `gain`, `n`, `n_restart`, `n_continued`, per-direction counts (`sw19_241a`, `sw19_241b`), `conflicts`, `wins / losses / ties`, `deeper_y`, and `flat` at each `s_241`.
- For each pairwise shift comparison `0 -> -20`, `0 -> +20`, and `-20 -> +20`, match scored `241` rows by the `#5368` key `k = ("241", b, issue_row)` (tag `b` and B's integer S160W `mtab` `row.names` locator) and partition keys into three disjoint sets (overall and separately per direction `b`):
  - **Retained (`S = K_0 & K_s`):** further stratified by A's cue-status transition (`rr`: `restart -> restart`, `cc`: `continued -> continued`, `rc`: `restart -> continued`, `cr`: `continued -> restart`), plus counts of retained rows whose A depth-step sign `d` changed (`dir_changed`) or whose A depth anchor row changed (`anchor_changed`).
  - **Exited (`X = K_0 \ K_s`):** rows scored at `0` that dropped out at `s`, tallied by exact exclusion gate at `s` (`before_common_or_after_censor`, `no_A_anchor`, `depth_history`, `no_recent_pause`, `short_gap`, `history_clock_gap`, `unmeasured_outcome`).
  - **Entered (`N = K_s \ K_0`):** rows scored at `s` that were absent at `0`, tallied by exact exclusion gate at `0`.
- **Exact symmetric algebraic decomposition of `Gain(s) - Gain(0)`:**
  Let `w_k^(0)` and `w_k^(s)` be the encounter weights of row `k` at shift `0` and shift `s` (`w_k^(t) = 1 / (|B_obs^(t)| * n_b^(t))`), and let `g_k^(t) = L_C^(t)(k) - L_F^(t)(k)`. Then:
  - `delta_total = Gain(s) - Gain(0)`
  - `delta_ret_val = sum_{k in S} 0.5 * (w_k^(0) + w_k^(s)) * (g_k^(s) - g_k^(0))` (further split additively into `delta_ret_rr`, `delta_ret_rc`, `delta_ret_cr`, `delta_ret_cc` where `delta_ret_cc == 0` identically)
  - `delta_ret_wt = sum_{k in S} (w_k^(s) - w_k^(0)) * 0.5 * (g_k^(0) + g_k^(s))` (pure denominator reweighting of retained rows caused by sample-size change)
  - `delta_entered = +sum_{k in N} w_k^(s) * g_k^(s)` (direct gain contribution of newly entered rows)
  - `delta_exited = -sum_{k in X} w_k^(0) * g_k^(0)` (removal of baseline gain from exited rows)
  - `delta_composition = delta_entered + delta_exited + delta_ret_wt` (total sample-turnover / composition contribution)
  - Algebraic check: `delta_ret_val + delta_ret_wt + delta_entered + delta_exited == delta_total` identically (residual `< 1e-12`).
  - Apply the identical exact decomposition separately to `L_C(s) - L_C(0)`, `L_F(s) - L_F(0)`, and within each direction `b in {"sw19_241a", "sw19_241b"}`.
- **Common-subset gain:** When `|S| > 0`, also report `Gain_common(0)` and `Gain_common(s)` computed on `S` alone (with equal direction weights over directions present in `S`); when `|S| == 0`, record `NA` (`UNDEF_EMPTY_COMMON`). Also explicitly verify the three-way intersection `K_(-20) & K_(0) & K_(+20)` (recording `NA` if empty).

### Module D: Full 81-Combination Grid (`3 x 27`), Path Decomposition, and Variance Share

1. **Complete 81-cell ledger:** Emit all `81` cells `(s_241, s_182, s_186, s_259)` in `summary.txt` (ordered lexicographically by `s_241, s_182, s_186, s_259` over `(-20, 0, +20)`), plus grid-wide summary counts (`n_pos`, `n_nonpos`, `n_ge_005`, `min`, `median`, `max`).
2. **Exact 2-step path decomposition of `#5368`'s diagonal shifts** for `s in {-20, +20}`:
   - `diag_delta(s) = Gain(s; s, s, s) - Gain(0; 0, 0, 0)`
   - `train_only(s) = Gain(0; s, s, s) - Gain(0; 0, 0, 0)`
   - `target_only(s) = Gain(s; 0, 0, 0) - Gain(0; 0, 0, 0)`
   - `interaction(s) = diag_delta(s) - train_only(s) - target_only(s)`
3. **Exact 2-way ANOVA variance decomposition across all 81 cells** of `Y[i, j] = Gain(s_241=i; s_train=j)` (`i in {0, 1, 2}`, `j in {0..26}`):
   - `SS_total = sum_{i,j} (Y[i,j] - Y_bar)^2`
   - `SS_241 = 27 * sum_i (Y_i. - Y_bar)^2` (target `241` main effect, `2` df)
   - `SS_train = 3 * sum_j (Y_.j - Y_bar)^2` (training-shift main effect, `26` df; further decomposed into orthogonal main effects `SS_182`, `SS_186`, `SS_259` of `2` df each and higher-order training interactions `SS_train_int` of `20` df)
   - `SS_interact = sum_{i,j} (Y[i,j] - Y_i. - Y_.j + Y_bar)^2` (`52` df)
   - Identity: `SS_241 + SS_train + SS_interact == SS_total` (residual `< 1e-12`).
4. **Comparison-group shift inventory:** For each comparison pair `g in {182, 186, 259}` across `s_g in {-20, 0, +20}`, report scored counts (`n`, `n_restart`, `n_continued`, `n_dir_a`, `n_dir_b`, `deeper_y`) and pairwise key overlap with `s_g = 0` so readers can see how much each training encounter itself shifts under `+/-20 s` on S2648R full-minute minimum depths.

---

## 5. Pre-Specified Verdict Criteria

This decomposition produces a deterministic methodological verdict `PRIMARY_VERDICT` describing what drives `#5368`'s sign reversal, while leaving `#5368`'s biological listener status fixed at `LISTENER_STATUS=UNRESOLVED_UNCHANGED`.

Define two binary primary indicators:
- `train_sign_flip_at_0 = any(Gain(0; s_182, s_186, s_259) <= 0 for all 27 training tuples)` (with `train_diag_flip_at_0 = (Gain(0; +20, +20, +20) <= 0)` reported beside it).
- `target_sign_flip_at_000 = (Gain(+20; 0, 0, 0) <= 0 or Gain(-20; 0, 0, 0) <= 0)` (with `target_plus20_flip_at_000 = (Gain(+20; 0, 0, 0) <= 0)` and `target_minus20_flip_at_000 = (Gain(-20; 0, 0, 0) <= 0)` reported separately).

Mutually exclusive and exhaustive `PRIMARY_VERDICT`:
1. **`TRAINING_INSTABILITY_SUFFICIENT`**: `train_sign_flip_at_0 == True` and `target_sign_flip_at_000 == False`. Refitting on shifted training pairs alone reverses the sign on the fixed `11` baseline windows, while shifting `241` alone under frozen `(0, 0, 0)` training does not reverse the sign.
2. **`BOTH_TRAINING_AND_TARGET_FLIP_SIGN`**: `train_sign_flip_at_0 == True` and `target_sign_flip_at_000 == True`. Both training re-estimation on the fixed `11` windows and target `241` clock displacement under frozen `(0, 0, 0)` training independently reverse the sign.
3. **`TARGET_241_CLOCK_AND_TURNOVER_DRIVEN`**: `train_sign_flip_at_0 == False` and `target_sign_flip_at_000 == True`. All `27` training models preserve `Gain > 0` on the fixed `11` baseline windows; sign reversal requires moving `241`'s clock.
4. **`INTERACTION_ONLY_SIGN_FLIP`**: `train_sign_flip_at_0 == False` and `target_sign_flip_at_000 == False`. Neither training re-estimation alone nor target `241` clock displacement alone reverses the sign; the published `+20 s` reversal arises only from their interaction.

Secondary diagnostic labels recorded beside `PRIMARY_VERDICT`:
- `VARIANCE_DOMINANT_FACTOR`: `TARGET_241` if `SS_241 > SS_train`, `TRAINING_SHIFTS` if `SS_train > SS_241`, else `TIE`.
- `PLUS20_PRIMARY_DRIVER`: whichever of `TRAINING_ONLY`, `TARGET_241_ONLY`, or `INTERACTION` has the largest absolute magnitude in the exact 2-step decomposition of `Gain(+20; +20,+20,+20) - Gain(0; 0,0,0)`.
- `TARGET_PLUS20_MECHANISM`: for `0 -> +20 s` under frozen `(0, 0, 0)` training, `PURE_SAMPLE_TURNOVER` if `n_retained == 0`, `COMPOSITION_DOMINANT` if `n_retained > 0` and `|delta_composition| >= |delta_ret_val|`, else `RETAINED_SHIFT_DOMINANT`.
- `LISTENER_STATUS`: always `UNRESOLVED_UNCHANGED`.

---

## 6. Verification and Reproducibility Protocol

- **Runtime:** Pure Python standard library (`python3 -I -B`, single thread: `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1`).
- **Primary script (`analyze.py`):** Reads the two pinned repository `.csv.gz` files and the external `Supplementary_data.Rdata` (via `--rdata` or `$WHALES_DATA_DIR/Supplementary_data.Rdata`), verifies all SHA-256 digests, runs synthetic and prefix-causality checks, writes `summary.txt`, and supports `--no-write` verifying `0` byte differences against `summary.txt`.
- **Independent verifier (`recount.py`):** Zero imports from `analyze.py`. Uses an independent binary RDX3 reader, independent interval-union and scan-join logic, and an independent Householder QR augmented least-squares solver, then verifies **100% of every non-comment, non-header data line in `summary.txt`** (`0` skipped, `0` mismatches).
- **Plan freeze check:** This file (`experiments/norway-clock-decomp/plan.md`) is committed alone in Commit `C1` before running any analysis and must remain byte-identical in Commit `C2` (`git diff C1..C2 -- experiments/norway-clock-decomp/plan.md` empty).
