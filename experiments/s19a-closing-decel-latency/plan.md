# Pre-registered Plan: Partner Closing Deceleration (`rho_end_A`) vs. Recipient Response Latency (`gap_AB`) in S19A

- **Track / ID:** `[NEW]` (PR number unassigned at plan time)
- **Branch:** `research/s19a-closing-decel-latency`
- **Owner:** `@hstlx` (with Gemini autonomous agent)
- **Date frozen:** 2026-12-29 (before inspecting any outcomes or correlations in `S19A.csv`)
- **Status:** Exploratory / pre-registered on reused Dominica `S19A` recordings

## 1. Scientific question & closest prior work

**Question:** In non-overlapping cross-caller sperm whale coda exchanges in `S19A`, does partner `A`'s **tempo-normalized closing deceleration** (final-lengthening ratio, `rho_end_A = ln(ICI_last / median(ICI_1..k-1))`) predict recipient `B`'s **response latency** (`gap_AB = t_B_start - t_A_end`) beyond `A`'s total duration, coda type, raw `ICI_last`, and bout-level shared rhythm?

- **Acoustic distinction:** Dimensionless final-lengthening / closing-deceleration log-ratio `rho_end_A = ln(ICI_last / median(ICI_1, ..., ICI_{k-1}))` for codas with `nClicks >= 4` (`k >= 3` positive `ICI`s). Positive values indicate slowing down into the final click; negative values indicate accelerating into the final click.
- **Prediction time:** Immediately after `A`'s final click (`t_A_end = TsTo_A + sum(ICI_1..ICI_k)`).
- **Caller & recipient:** Two distinct local caller labels (`Whale_A != Whale_B`) within the same `REC` and `Bout` on a single tag view per calendar date.
- **Behavior & horizon:** Recipient `B`'s non-overlapping response latency `gap_AB = t_B_start - t_A_end`, restricted to `0 < gap_AB <= 5.0 s`.
- **Unit of comparison:** Calendar date (normalized from Hebrew month names `מרץ -> 03`, `מאי -> 05` before selecting one tag view per date). Dates with `< 8` qualifying turns are excluded from that arm's date-level mean.
- **Expected direction (turn-yielding hypothesis):** **Negative** correlation between `rho_end_A` and `ln(gap_AB)` (stronger final lengthening signals turn completion, yielding shorter listener latency).

**Closest prior results & how this differs:**
- [T-4112](../../theories/failed/s19a-turn-response-latency-vs-partner-dur.md) (`#4112`) tested partner total `Duration` vs. `gap_AB` in `S19A` (`P1 = -0.1695`, `p = 0.0287`, `NOT_SUPPORTED`), noting a mechanical onset-clock confound (`dur_A` shrinks `t_B_start - t_A_end`).
- Open PR `#4134` tests unnormalized `ICI_last` vs. response latency in `S19A` (`NOT_SUPPORTED`).
- [T-2434](../../theories/current/coda-contour-contagion.md) (`#2434`) tested within-coda log-ICI slope contagion in `S19A` and found coda type (`guy_coda_type`) absorbed the apparent gain.
- Here we test **dimensionless closing deceleration `rho_end_A`** (invariant to overall coda tempo) and explicitly pit it against `ln(dur_A)` residualization, `guy_coda_type` residualization, raw `ICI_last`, onset-to-onset latency (`t_B_start - t_A_start`), within-date partner shuffles, and a **future-`A` placebo**.

**Strongest competing explanations:**
1. **Mechanical duration confound:** If `B` calls on a fixed onset clock, longer `A` codas mechanically yield smaller `t_B_start - t_A_end`.
2. **Coda-type confounding:** Specific `guy_coda_type` classes (e.g., `1+1+3` vs. `5R1`) have both characteristic `rho_end_A` and characteristic turn spacing.
3. **Shared bout tempo / drift:** Temporal autocorrelation within a bout links both `rho_end_A` and `gap_AB` without acoustic signaling (tested via future-`A` placebo and within-date partner shuffle).
4. **Tag-off / role-assignment artifacts:** `sw14_106a` came off near `30,625 s` ([T-4389](../../experiments/tag-off/late-codas.md)), and `sw061b00` pools multiple bouts with ambiguous label 2 ([T-2524](../../theories/current/second-voice.md)).

## 2. Data, source versions, and encounter overlap

- **Primary source:** [S19A](../../SOURCES.md#s19a-retagged-deployment) `dswp-2014-2016-retagged-maor-2025.csv` (Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant, 2026; Dominica Sperm Whale Project field recordings), pinned SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- **Cross-tag duplicate reference:** `tools/coda-pairs.csv` (`T-3074`, `#3074`) to verify zero dual-tag duplicate rows remain after one-view-per-date selection.
- **Reused encounters:** All dates in `S19A` are previously explored Dominica 2014–2016 recordings (overlapping `S01` and `S82R`). No unseen holdout exists here; therefore this study is strictly **exploratory** even with a frozen plan. Passing would only place an open candidate in `theories/current/`, never promote the progress bar.
- **Data not yet examined:** No `rho_end_A` vs. `gap_AB` correlations, counts, date means, or outcomes in `S19A.csv` were inspected before committing this plan.

## 3. Exact inclusion, exclusion, and scoring rules

1. **Date normalization:** For each row's `Date` string, replace Hebrew month names `מרץ` -> `03` and `מאי` -> `05`, replace `/` with `-`, and normalize `DD-MM-YYYY` to `YYYY-MM-DD`.
2. **Tag-off truncation (`T-4389`):** Exclude all rows from `Tag == "sw14_106a"` with `TsTo >= 30625.0` (both `Focal == 1` and `Focal == 0`, per `experiments/tag-off/late-codas.md`).
3. **One tag view per calendar date:** Exclude `sw133b` (unsteady magnetometer / excluded in prior `S19A` turns). For each normalized calendar date, select the single `Tag` with the largest row count (tie-break: lexicographically smallest `Tag`). Verify zero remaining paired duplicate rows from `tools/coda-pairs.csv` within the selected views.
4. **Valid coda ICIs & `rho_end_A`:** Parse `ICI1`..`ICI40` in order, keeping positive finite floats (`> 0`). Let `k = len(icis)`. Require `k >= 3` (i.e., at least 4 clicks) and `k == int(nClicks) - 1` (drop schema-mismatch rows). Define:
   - `t_start = float(TsTo)`
   - `dur = sum(icis)` (reconstructed coda duration in seconds)
   - `t_end = t_start + dur`
   - `ici_last = icis[-1]`
   - `ici_prev_med = median(icis[:-1])`
   - `rho_end = ln(ici_last / ici_prev_med)`
   - `ici_cv = stdev(icis) / mean(icis)` (secondary exploratory feature)
5. **Turn extraction (within selected tag view):** Sort rows by `(REC, Bout, t_start, t_end)`. Consider adjacent pairs `(A, B)` within the same `(REC, Bout)` where:
   - `Whale_A != Whale_B` (non-empty strings after stripping)
   - `A` has valid `rho_end` (`k >= 3`, schema match)
   - `gap_AB = t_B_start - t_A_end` satisfies `0.0 < gap_AB <= 5.0` (strictly non-overlapping, within 5 s)
   - Abstain (exclude) on overlapping turns (`gap_AB <= 0`), gaps `> 5.0 s`, missing/blank `Whale`, or `A` failing the `k >= 3` / schema check.
6. **Future-`A` placebo pairing (`G6`):** For each qualifying turn `(A, B)`, find `A_next` = the first subsequent row of caller `Whale_A` in the same `(REC, Bout)` with `t_start > t_B_start` and valid `rho_end` (`k >= 3`, schema match). Pair `rho_end_{A_next}` with the same `ln(gap_AB)`.
7. **Primary & guard statistics:** Within each calendar date having `U_d >= 8` qualifying turns, compute the **Spearman rank correlation** `r_d` (average-rank ties). Across the `U` qualifying dates, compute:
   - `mean_r = (1 / U) * sum(r_d)` (equal-date mean)
   - Exact two-sided **date sign-flip p-value** (exact enumeration over `2^U` sign flips when `U <= 16`, otherwise 100,000 deterministic draws)
   - **95% date-level bootstrap CI** (10,000 resamples of dates, fixed seed `20261229`)
   - **200 deterministic within-date partner shuffles** of `rho_end_A` (seed `20261229`) to compute `p_shift` and shuffle-subtracted excess.

## 4. Test arms & decision rule

| Arm | Definition | Purpose |
| --- | --- | --- |
| **`P1` (primary)** | Spearman(`rho_end_A`, `ln(gap_AB)`) across all dates with `>= 8` turns | Primary test |
| **`G1` (dur-resid)** | Spearman(`rho_end_A`, OLS residual of `ln(gap_AB)` on `ln(dur_A)` within date) | Removes mechanical duration confound |
| **`G2` (onset-gap)** | Spearman(`rho_end_A`, `ln(t_B_start - t_A_start)`) | Separates post-call latency from onset clock |
| **`G3` (no-061b00)** | `P1` excluding `REC` starting with `sw061b00` | Removes `T-2524` pooled ambiguous recording |
| **`G4` (focal-B)** | `P1` restricted to `Focal_B == 1` | Verified tag-wearer recipient subset |
| **`G5` (type-resid)** | Spearman(within-date `guy_coda_type`-demeaned `rho_end_A`, `ln(gap_AB)`) | Removes coda-type confounding (`T-2434`) |
| **`G6` (future-A)** | On turns with valid `A_next`, compare past `P1_sub` vs. future `rho_end_{A_next}` placebo | Controls for bout-level drift |
| **`G7` (raw ICI_last)** | Sensitivity: Spearman(residual of `rho_end_A` on `ln(ICI_last_A)`, `ln(gap_AB)`) | Distinguishes normalized shape from `#4134` raw `ICI_last` |

**Frozen decision rule:**
- **`SUPPORTED` (exploratory candidate in `theories/current/`):** **All** of `P1`, `G1`, `G3`, `G4`, and `G5` have the **same sign** (negative per turn-yielding prediction, or consistently nonzero two-sided), `U >= 6` qualifying dates, `p < 0.025` (exact date sign-flip), `P1` beats the 200-shuffle null (`p_shift < 0.025`), **and** in `G6` the past `|mean_r|` strictly exceeds the future-`A` placebo `|mean_r|`.
- **`NOT_SUPPORTED` (retired to `theories/failed/`):** Any of those conditions fails.

## 5. What could this study detect?

With ~12–14 calendar dates in `S19A` (one tag view per date), an exact two-sided sign-flip test at `p < 0.025` has high power only for consistent cross-date effects (roughly `>= 10/12` or `>= 11/14` dates sharing the same sign, corresponding to an average within-date Spearman `|r| ~ 0.12–0.18`). A weak effect (`|r| <= 0.05`) or an effect restricted to one rare coda type would likely be missed.

## 6. Independent verification

A standalone stdlib-only Python script `check.py` (no numpy/scipy, does not import `score.py`) will independently reload `S19A.csv`, normalize dates, apply `T-4389` and `T-3074` checks, extract turns, compute exact average-rank Spearman correlations, exact sign-flip p-values, and verify exact numerical agreement (`max_abs_diff < 1e-10`) against `results.json`.
