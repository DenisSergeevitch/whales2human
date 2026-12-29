# Frozen Plan: Sub-Second Empirical Audit of 1-Second Clock Bounds & Cross-Caller Purity (`S08` Hawaii + `S19A` Dominica)

- **Owner:** `@kirill-developer` (scripted execution and independent verification with Antigravity).
- **Status:** Frozen **before** downloading `S19A` `retag.csv` or computing any outcome statistic on `hawaii-codas.csv`, `known-voices.csv`, or `S19A`. Only metadata counts (row counts, flag counts, and pair counts per `field_encounter`) were inspected prior to this commit.
- **Closest results & encounters shared:**
  - [#4493](https://github.com/DenisSergeevitch/whales2human/pull/4493) (`T-4493`, `@alitsvin`, `theories/current/clock-bound.md`): proved worst-case half-open 1-second forced-overlap bounds (`D_min >= 1.0 s` for `dt_1s == 0`, `D_i >= 2.0 s` for `dt_1s == 1`) on `S02` + `#4403`, and explicitly requested: *"Test these bounds against independent subsecond arrivals and caller annotations before using them to select exchanges. A typical pause cannot supply a hard lower bound."*
  - [#4488](https://github.com/DenisSergeevitch/whales2human/pull/4488) (`T-4488`, `@kirill-developer`, `theories/failed/pacific-overlap-lock.md`): used Dominica `S19A` (`dt == 0 s`: `100.0%` cross-whale, `dt == 1 s`: `99.2%` cross-whale) as a 1-second cross-whale lock for Pacific `S02` + `#4403`.
  - [#1539](https://github.com/DenisSergeevitch/whales2human/pull/1539) / [#1764](https://github.com/DenisSergeevitch/whales2human/pull/1764) (`T-1539`, `@yesetsissenov`): `experiments/hawaii-codas.csv` (`2,802` rows, `0.1 ms` start/end times, 6-channel towed-array `delay_ms`) and `experiments/hawaii-codas-card.md`.
  - [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086) (`T-3086`, `@Tenischev`): `experiments/who-calls-next/known-voices.csv` (`1,089` click-multipulse voice vectors on `S08`).
  - **Shared encounters:** Reuses `S08` (HICEAS 2017, same 50 NOAA detections / 15+ `field_encounters` as `T-1539` and `T-3086`) and `S19A` (Dominica 2014–2016, same tags as `T-4488`, `T-3074`, `T-2524`). Zero overlap with Pacific `S02` / `#4403` / `#4493`.
  - **Distinguishing observation:** Degrading exact sub-second arrivals (`S08` bearing-separated + `S19A` tag-labeled) to 1-second half-open bins directly measures (1) `#4493` forced-overlap precision & recall, (2) cross-caller purity inside **forced** vs **non-forced** `dt_1s == 0` and `dt_1s == 1` pairs, and (3) empirical minimum-pause distributions (`gap = start_j - end_i`) across oceans.

## What the Data Card Permits & Forbids

Per `experiments/hawaii-codas-card.md`, `hawaii-codas.csv` is **good for**: *when* a coda arrived (`0.1 ms` relative precision within an `encounter`) and *from which direction* it came (`0.018 ms` typical scatter, `0.05 ms` 90th percentile). It is **not good for**: coda types, rhythm, silence, or recordings without sperm whales. Accordingly:
- **Primary tests (`H1`–`H3`)** use **only** arrival times (`start`, `end`, `D = end - start`), 6-channel acoustic bearing (`delay_ms`), flags (`endfire`, `double`, `echo`), `sharp_db`, `likely` (sensitivity only — lookahead warning below), NOAA species times, and independent click-multipulse voice vectors (`known-voices.csv`).
- No claim is made about receiver attention, causal response, coda types, or translation.
- `likely` uses a 3-second lookahead (`near` counts clicks up to 3 s after the coda); therefore **Tier A** uses non-lookahead `sharp_db >= 12.0` as primary, while `likely >= 0.5` is reported separately as lookahead-affected Sensitivity Tier C.

## Pinned Inputs & SHA-256 Checksums

| File | SHA-256 | Source |
| --- | --- | --- |
| `experiments/hawaii-codas.csv` | `04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0` | Repo (`#1539`/`#1764`, `S08`) |
| `experiments/hawaii-codas-encounters.csv` | `5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66` | Repo (`#1539`/`#1764`, `S08`) |
| `experiments/hawaii-codas-noaa-times.csv` | `5e3e488acaa83005b6c9070aa6532666286989fdee9e34003fa3a599cb10e8f7` | Repo (`#1764`, `S08`) |
| `experiments/who-calls-next/known-voices.csv` | `c813b0819ce8e0b4a70fe7096f97b0cede0182a3317c925a1ffe9594ed0c10d8` | Repo (`#3086`, `S08`) |
| `tools/coda-pairs.csv` | `61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b` | Repo (`#3074`, `S19A`/`S01`) |
| `retag.csv` (fetched after this commit, kept outside repo) | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | `S19A` (`MaorAssayag/coda-sequences-relations-and-prediction@aab40e2`) |

Both `score.py` and `recount.py` verify every SHA-256 before scoring and abort on mismatch.

## Exact Method, Formulas & Thresholds

### 1. Continuous Time & 1-Second Clock Degradation (Matching `#4493`)

Within a single continuous clock stream (`encounter` in `S08`, `REC` recording in `S19A`), sort rows by `(start, end)`. Consider every ordered pair `(i, j)` with `i < j` and `start_j - start_i < 300.0 s`:
- **Duration:** `D_i = end_i - start_i`, `D_j = end_j - start_j`.
- **True continuous start lag & gap:** `dt_cont = start_j - start_i >= 0`, `gap = start_j - end_i`.
- **True sub-second physical span overlap:** `is_overlap = (start_j < end_i)` (strict inequality, i.e., `gap < 0`).
- **1-second clock degradation:** For phase `φ ∈ {0.00, 0.01, ..., 0.99} s` (`100` uniform phases, eliminating arbitrary clock-origin luck):
  - `s_i(φ) = floor(start_i + φ)`, `s_j(φ) = floor(start_j + φ)`, `dt_1s = s_j(φ) - s_i(φ)`.
  - Report **both** unshifted `φ = 0.00 s` (`floor(start)`) and the exact **100-phase sum/average** across all `100` phases.
- **Exact `#4493` forced-overlap rules (assuming half-open 1-second start bins):**
  - At `dt_1s == 0` (same printed second): `forced_0 = (min(D_i, D_j) >= 1.0)`.
  - At `dt_1s == 1` (consecutive printed second): pair-level `forced_1_pair = (D_i >= 2.0)`.
  - At `dt_1s == 1` step-level (matching `#4493`): group consecutive-second cross-pairs `(i, j)` by `(stream, s_i(φ))` where `s_j(φ) = s_i(φ) + 1`; the step is `forced_1_step = all(D_i >= 2.0 for i in bin s)`.

### 2. Hawaii `S08` Eligibility Tiers & Bearing Classes

- **Always excluded:** rows with any flag token in `{"endfire", "double", "echo"}` (`2,329` rows remain).
- **Primary — Tier A (`sharp_db >= 12.0`, non-lookahead):** `1,150` rows, `10` `field_encounters`.
- **Sensitivity — Tier B (all non-`endfire/double/echo`):** `2,329` rows, `15` `field_encounters`.
- **Sensitivity — Tier C (`likely >= 0.5`, data-card rule, 3-s lookahead-affected):** `764` rows, `11` `field_encounters`.
- **Sensitivity — Tier A_sw_only:** Tier A rows whose `encounter` is one of the 5 development encounters covered by `hawaii-codas-noaa-times.csv` AND whose timestamp `start` falls inside at least one `Sperm whale` NOAA interval and **no** other-species NOAA interval (following `experiments/hawaii_codas_other_species.py`).
- **Bearing-separation classes (`Δd = |delay_ms_j - delay_ms_i|`):**
  - `same_dir`: `Δd <= 0.40 ms` (well within towing/array jitter for one direction; note two whales side-by-side can share `same_dir`, making `same_dir` a conservative proxy for same-caller + aligned neighbors).
  - `ambig_dir`: `0.40 < Δd < 1.00 ms` (reported explicitly, excluded from resolved purity denominator `same_dir + cross_dir`).
  - `cross_dir`: `Δd >= 1.00 ms` (distinct 6-ch directions, `> 20×` the 90th-percentile within-coda scatter of `0.05 ms`).
  - `echo_proof_cross`: `Δd >= 3.50 ms` (strictly outside the `0.4–3.4 ms` echo-double zone documented in `hawaii-codas-card.md`).
- **Grouping & concentration checks:** Pair ONLY within `encounter` (single continuous clock & wiring). Aggregate by **`field_encounter`** from `hawaii-codas-encounters.csv`. Report:
  1. Pooled counts & rates across all `field_encounters`.
  2. Equal-weight mean across qualifying `field_encounters` (`>= 1` resolved pair in that bin).
  3. Leave-`1706-58`-out (`no_1706_58`) pooled counts & rates (checking dominance of 19 July).
- **Independent acoustic voice cross-check (`known-voices.csv`):**
  - Join rows on `(encounter, f"{float(start):.4f}")` (exact 4-decimal match; abort/report if join fails).
  - Implement `alike(O, E, i, j)` identically to `experiments/who-calls-next/voice.py`: map 128-character strings via `LETTERS` (`0..63`), multiply by `0.05`, subtract row mean, L2-normalize (`+ 1e-9`), compute `0.5 * (dot(O_i, E_j) + dot(E_i, O_j))`.
  - Report median `alike` and count for `same_dir` vs `cross_dir` in `dt_1s == 0`, `dt_1s == 1`, and `dt_1s ∈ [10, 300]` (`φ = 0.00 s` and 100-phase pooled).

### 3. Dominica `S19A` Benchmark

- Load `retag.csv`, verify SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- Drop rows with missing/unparseable `TsTo`, `Duration <= 0`, or empty `Whale`.
- Set `start = float(TsTo)`, `D = float(Duration)`, `end = start + D`, caller = `Whale.strip()`.
- Report maximum/median discrepancy between `Duration` and the sum of valid `ICI` columns as a sanity check (diagnostic only).
- Run **both**:
  1. `S19A_raw`: all within-`REC` pairs (`i < j`).
  2. `S19A_dedup`: excluding duplicate `codaNUM` rows listed in `tools/coda-pairs.csv` (`#3074`).
- Explicitly note `T-2524`: in overlapping Dominica codas, ~1-in-5 pairs share one click across rows and 5 pairs are echoes listed as another whale.

## Pre-Registered Hypotheses & Pass/Fail Gates

### `H1` — Exact `#4493` Forced-Overlap Bounds (Evaluated on `S08 Tier A` and `S19A_dedup`, 100-phase)
1. **Precision (theorem check):** Forced-overlap pairs have true overlap rate `== 1.0000` at both `dt_1s == 0` (`D_min >= 1.0 s`) and `dt_1s == 1` (`D_i >= 2.0 s`), and forced steps at `dt_1s == 1` have `100%` of member pairs overlapping.
2. **Same-second overlap & recall:** True sub-second overlap rate in `dt_1s == 0` is `>= 0.70`, **AND** `#4493` forced-overlap recall of true overlaps (`n_forced_and_overlap / n_true_overlap`) is `< 0.50` on **both** `S08 Tier A` and `S19A_dedup`.
3. **Next-second overlap:** True sub-second overlap rate in `dt_1s == 1` is `< 0.25` on **both** `S08 Tier A` and `S19A_dedup`.

### `H2` — Transfer of `#4488`'s 1-Second Cross-Caller Lock vs `#4493`'s Non-Forced Leak Warning (`S08 Tier A`, 100-phase)
1. **Monotonic decay:** Resolved cross-bearing purity `P(cross_dir | same_dir + cross_dir)` strictly decreases across `dt_1s == 0 > dt_1s == 1 > dt_1s == 2 > dt_1s ∈ [3, 10]`.
2. **Forced-overlap purity:** `#4493` forced-overlap `dt_1s == 0` (`D_min >= 1.0 s`) achieves `P(cross_dir | resolved) >= 0.95` (same-bearing leakage `<= 0.05`).
3. **Dominica lock transfer gate (`#4488` falsification test):** Non-forced `dt_1s == 0` (`D_min < 1.0 s`) has same-bearing leakage `<= 0.10` **AND** `dt_1s == 1` has same-bearing leakage `<= 0.20`. **If either is violated**, `#4488`'s Dominica-calibrated 1-second lock (`99–100%`) **fails to transfer** without `#4493`'s bound or bearing separation.

### `H3` — Empirical Minimum-Pause Distribution (Descriptive + Bound Comparison)
- Report `min`, `p01`, `p05`, `p10`, `p25`, `median` of continuous `gap = start_j - end_i` (restricted to `start_j - start_i < 10.0 s`) for `same_caller` (`same_dir` / same `Whale`) vs `cross_caller` (`cross_dir` / different `Whale`) across `S08` (`Tier A`, `Tier B`, `Tier C`, `echo_proof_cross`) and `S19A` (`raw`, `dedup`).
- Report exact same-caller leakage rates for four selection rules: `gap < 0`, `#4493 forced (D >= Δ+1)`, `dt_1s == 0`, and `dt_1s == 1`.

### Secondary Caveated Check (`S4` — Explicit Data-Card Warning)
On `S08 Tier B` (all non-`endfire/double/echo`) and `Tier A` (`cross_dir >= 1.0 ms` and `echo_proof_cross >= 3.5 ms`), report within-encounter demeaned `Duration` Pearson `r` and `same_nclicks` fraction at continuous `dt ∈ [0, 1)`, `[1, 2)`, and `[10, 300) s` strictly as a coarse duration comparison alongside `#4488`. Because `hawaii-codas-card.md` warns against rhythm/click-count claims, `S4` cannot establish coda-type copying or rhythm matching.

## Decision / Placement Rule
- If `H1` passes AND `H2.1` + `H2.2` hold (whether `H2.3` passes or fails — failing `H2.3` validates `#4493`'s warning and qualifies `#4488`!), publish under `theories/current/clock-bound-subsecond.md` with explicit pass/fail table for every gate (`H1`, `H2.1`, `H2.2`, `H2.3`).
- If `H1` itself fails (e.g., overlap rates or recall contradict `#4493`/prediction), report transparently in `theories/failed/clock-bound-subsecond.md` (or `current/` if strictly updating `clock-bound.md` limits).
- **Progress bar:** `assets/progress.json` and `README.md` are **not** modified — this is a measurement/clock-bound audit, not a listener/meaning discovery.
