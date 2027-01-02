# Plan: Audit of the Single-Microphone Judge (`twice <= 0.5`) in T-5592 (`four-regions.md`) Against Four-Microphone SADEON Ground Truth

Date: 2027-01-02
Owner: @antonakulov (worktree branch `research/w26b-four-regions-judge`, base commit `162d399dd0`)
Status: **Exploratory methodological audit on already-published repository tables** (all source tables were already public on `main` before this plan was written; this is NOT a blinded or prospective field test, and none of its findings move the translation progress bar on their own).

## 1. Scientific Question and Competing Explanations

In [T-5592 (`four-regions.md`)](../../discoveries/four-regions.md), the newest echo-line finder (`new`: mended version 4 with five mends including `no_beat.py` and `wide_ticks.py`) passed all four finding marks against version 3 (`old`) across 120 whale recordings in four new regions (American Samoa, Blake Plateau, Onslow Bay, Point Sur), with `71.2%` (`2,143 / 3,011`) of `new` lines confirmed versus `56.1%` (`1,112 / 1,983`) of `old` lines (`+15.1` pp) and `+63.8%` (`+42.2` to `+93.2`) more confirmed half-minutes.

However, T-5592 itself flags two critical vulnerabilities:
1. **Circular finder-judge coupling on `twice <= 0.5`:** The single-microphone judge ([`louder_too.py`](../california-four/louder_too.py)) confirms a line iff `follow >= 0.15` AND `twice <= 0.5`. Neither finder uses `follow`, **but `new` uses `twice > 0.5` inside its own post-filter ([`no_beat.py`](../california-four/no_beat.py), invoked in [`read_both.py`](../california-four/read_both.py) and inherited by [`read_here.py`](../six-regions/read_here.py))**, whereas `old` does not. When the `twice <= 0.5` requirement is removed (`follow`-only), T-5592's own count shows the confirmed-line share reverses (`84.3%` for `old` vs `75.0%` for `new`), the net half-minute gain drops from `+63.8%` to `+19.7%` (`-1.7` to `+46.0`, crossing zero), and the equal-reliability gain turns negative (`-13.4%`, `-35.7` to `+34.6`).
2. **Coarse, asymmetric, and potentially non-transportable calibration on four-microphone truth:** On the 205 four-microphone US Atlantic (SADEON) recordings summarized in [`known.txt`](../california-four/known.txt) (from [`known_lines.csv.gz`](../california-four/known_lines.csv.gz)), adding `twice <= 0.5` drops four-microphone-backed confirmation from `81%` to `55%` for `old` (`-26` pp) and from `76%` to `51%` for `new` (`-25` pp), while still confirming `37%` (`old`) and `36%` (`new`) of unbacked lines. Crucially, [`california-four/details.md`](../california-four/details.md) notes that the `new` lines in `known_lines.csv.gz` came from T-4607 (`mended-finder`, **three mends only**, before Mend 4 `no_ticks` and Mend 5 `no_beat.drop` were added!).

This audit asks four concrete questions:
1. **Exact reproduction:** Do we reproduce to the exact published integers and rounded shares both [`known.txt`](../california-four/known.txt) (SADEON 4-mic calibration) and [T-5592 (`count.txt`)](../six-regions/new/count.txt) across all four regions under both `follow + twice <= 0.5` and `follow`-only?
2. **Equal-judge breakdown and Mend 5 circularity:** When we measure the full confusion matrix (`TPR`, `FPR`, `FNR`, `Precision`, `NPV`, `Youden J = TPR - FPR`) separately for `old`, `new_3mends`, and `new_with_nobeat` (replaying the exact Mend 5 `no_beat.drop` rule on SADEON) under `follow`-only vs `follow + twice <= 0.5`, does the equal-judge assumption break down? And inside T-5592 itself, how much of the `+15.1` pp confirmation-rate advantage survives when `old` receives the exact same `no_beat.drop` cluster filter (`old_with_nobeat`)?
3. **Deconvolved true precision and calibration transportability:** Applying Rogan-Gladen (matrix-inversion) deconvolution `p_true = (p_obs - FPR) / (TPR - FPR)` with joint two-sample cluster bootstrap (SADEON calibration uncertainty + target-region uncertainty), what are the deconvolved true precisions and `new - old` differences overall and in each of the four T-5592 regions? Where does SADEON calibration fail transportability (`p_obs > TPR` or `p_obs < FPR`) or lose identifiability (small `TPR - FPR`)?
4. **Mechanistic map of the 25-26% true-line loss:** Why does `twice <= 0.5` discard 25-26% of four-microphone-backed lines on SADEON? Specifically, we test four competing physical explanations: (H1) four-microphone label contamination by horizontal ship beats passing `side == 1` but not strict elevation `answer == 1`; (H2) shallow-water or acoustic multipath / double-bounce geometry (`depth_m`, `ms`, `ms / t_2way`, `2x` harmonic line co-occurrence); (H3) whale and click crowding (`clicks / seconds`, concurrent lines within `+/- 15 s`, simultaneous 4-mic whales); and (H4) weak, short, or fast-drifting tracks (`score`, `follow`, `track_span_s`, `|way|`, denominator dilution in `twice = over(2) / max(over(1), 0.05)`).

## 2. Already-Examined Data and Locked Local Inputs

All inputs are 100% local repository tables (<0.6 MB total compressed; zero audio downloads, zero external files). Before locking this plan, we inspected only published documentation, scripts, published summary numbers in `known.txt` and `six-regions/new/count.txt`, and CSV schemas/row counts/date-grid metadata. We did **not** compute any new confusion matrices, Mend 5 replays, Rogan-Gladen estimates, bootstrap intervals, or mechanistic feature comparisons prior to committing this file.

Locked input files and exact SHA-256 checksums (verified programmatically by `analyze.py` and `recount.py`):

| File | Bytes | Rows | SHA-256 | Role |
| --- | ---: | ---: | --- | --- |
| [`../california-four/known_lines.csv.gz`](../california-four/known_lines.csv.gz) | 80,371 | 5,307 | `76bc80c4ae8b649d6cea9348d09ec968293adec563146521fa454f898937335e` | SADEON `old` (1,819) and `new` 3-mend (3,488) lines with `four`, `follow`, `wrong`, `twice` |
| [`../mended-finder/mended/atlantic-lines.csv.gz`](../mended-finder/mended/atlantic-lines.csv.gz) | 91,405 | 7,274 | `1cbb576f4b1de9337ea32304002f11e78fb1e902d8e6286136facb0e2f2f9404` | Exact 1-to-1 join (`old`+`new` = 5,307) supplying strict elevation `answer`, azimuth `side`, `pairs`, `above`, `aside` |
| [`../mended-finder/mended/atlantic-recordings.csv.gz`](../mended-finder/mended/atlantic-recordings.csv.gz) | 14,069 | 205 | `6fd0eb5cbcd5d68259bc3b014b700a8e076eaebee332148ba63ddc5cd19cc2df` | SADEON recording metadata (`place`, `depth`, `seconds`, `clicks`, `whales`, `error`) |
| [`../mended-finder/mended/atlantic-minutes.csv.gz`](../mended-finder/mended/atlantic-minutes.csv.gz) | 16,951 | 923 | `bd348714452626b348fca04ba1690d3dc1ed4969c3591be8012fbf07955c88d6` | SADEON 4-mic whale minutes (`whales`, `range`, `depth`, `level`, `ms`, `pairs`) |
| [`../mended-finder/mended/atlantic-tails.csv.gz`](../mended-finder/mended/atlantic-tails.csv.gz) | 54,093 | 3,444 | `1a719024315f1e257b7a5c3bbdf084c019b8490f66c69947353d843dcf48e887` | SADEON echo tail widths (`tail_ms`, `out`, `clicks`) for `ms >= 80 ms` |
| [`../six-regions/test.csv`](../six-regions/test.csv) | 22,557 | 140 | `1f12c1d32852c81d331445854fc2238e3d49def8a44d12241a83f29d0bd3a35b` | T-5592 recording list (`region`, `deployment`, `kind`, `file`) |
| [`../six-regions/recorders.csv`](../six-regions/recorders.csv) | 3,029 | 26 | `0c0810627f20ff72732cf0021580d22efe772bb6d78908fd82984cdd6b72d227` | T-5592 recorder depths (`depth_m`, `mic_m`) |
| [`../six-regions/new/islands-said.csv.gz`](../six-regions/new/islands-said.csv.gz) | 217,367 | 8,905 | `a4e0e61ea20d2db3a88aa8bb40d8d3a088fc7ca5e584d165196824dfeba19d43` | T-5592 finder lines with `sounds`, `follow`, `wrong`, `twice`, `wrong_twice`, `in_30s`, `row`, `step_ms`, `by_lot` |
| [`../six-regions/new/islands-recordings.csv.gz`](../six-regions/new/islands-recordings.csv.gz) | 10,207 | 140 | `df3e2995af011a221a2501fa4f22ccd8154197df73efaf8e315957211da1b1aa` | T-5592 recording summaries and error status |

Reference published outputs checked for exact numeric agreement (not modified):
- [`../california-four/known.txt`](../california-four/known.txt) (`6eeed7a80606216d85663df12a9540883a4df3165898147b69f053db5c29c754`)
- [`../six-regions/new/count.txt`](../six-regions/new/count.txt) (`2e1046740d8ac3e038c77b2e5a3396faaf6d0cb5b324714b9d8d7965fc216290`)

## 3. Exact Rules, Formulas, and Units

### 3.1. Joining and Filtering Rules

1. **SADEON join:** Join every row of `known_lines.csv.gz` (`5,307` rows: `1,819` `old`, `3,488` `new`) 1-to-1 to `mended/atlantic-lines.csv.gz` (`finder in {"old", "new"}`) on the exact 6-tuple `(recording, finder, mid, ms, way, score)`. Assert `5,307 / 5,307` exact matches and `four == backed(answer, side)` on all `5,307` rows, where `backed(a, s) = 1` if `1 in {a, s}`, else `0` if `0 in {a, s}`, else `-1` (copied from [`count4.py`](../echo-version-4/count4.py)). Join recording metadata from `mended/atlantic-recordings.csv.gz` on `recording` (assert 0 errors and 100% match across the 160 recordings present in `known_lines.csv.gz`). Join echo tail rows from `mended/atlantic-tails.csv.gz` on `(recording, finder, mid, ms)` (left join; covers lines with `ms >= 80 ms`).
2. **SADEON minute-level 4-mic whale join:** For each line in `known_lines.csv.gz`, match rows in `mended/atlantic-minutes.csv.gz` with the same `recording`:
   - **Minute-context crowding (`min_whales_any`):** maximum value of `int(whales)` over all `atlantic-minutes.csv.gz` rows in the same `recording` with `|mid_min - mid_line| <= 20.0` s (`0` if no tracked 4-mic whale minute lies within `+/- 20 s`).
   - **Specific whale-line match (copied from [`read4.py`](../echo-version-4/read4.py) and [`count4.py`](../echo-version-4/count4.py)):** candidate rows in `atlantic-minutes.csv.gz` with the same `recording`, `|mid_line - mid_min| <= 20.0` s, and `|ms_line + way_line * (mid_min - mid_line) - 1.0 - ms_min| < 4.0` ms. If one or more match, select the candidate minimizing delay error `|ms_line + way_line * (mid_min - mid_line) - 1.0 - ms_min|` (tie-break by smallest `|mid_line - mid_min|`, then smallest `int(whale)`) and extract `whale_range_m`, `whale_depth_m`, `whale_level_db`, `matched_whales`, `matched_pairs`.
3. **T-5592 join and ship filter (copied from [`count_six.py`](../six-regions/count_six.py) and [`recount_six.py`](../six-regions/recount_six.py)):**
   - From `six-regions/test.csv`, map each row to `recording = "p_" + deployment + "_20" + stamp_date + "_" + stamp_time`, where `stamp_date` and `stamp_time` are the last two `_`-separated tokens of the basename before `.x.flac`.
   - Keep `kind == "whales"` (`120` recordings: `30` per region; assert 0 errors in `islands-recordings.csv.gz`).
   - Keep rows of `islands-said.csv.gz` with `recording` in the 120 whale recordings and `finder in {"old", "new"}`.
   - Ship filter (primary T-5592 rule): exclude rows where `row` is non-empty and `float(row) >= 4.41`. Rows with empty `row` (`in_30s < 30`) remain included, matching `count_six.py`.
   - Water depth for each T-5592 recording: `depth_m` from `six-regions/recorders.csv` keyed by `deployment`.
4. **Judge definitions (copied from [`louder_too.py`](../california-four/louder_too.py) and [`count_here.py`](../california-four/count_here.py)):**
   - Constants: `SURE = 0.15`, `BEAT = 0.50`.
   - `follow_only`: line confirmed iff `float(follow) >= 0.15` (at +73 ms: `float(wrong) >= 0.15`).
   - `follow_and_twice`: line confirmed iff `float(follow) >= 0.15` AND `float(twice) <= 0.50` (at +73 ms: `float(wrong) >= 0.15` AND `float(wrong_twice) <= 0.50`).
   - Confirmed half-minutes for finder `f` under judge rule `r`: count of distinct `(recording, mid)` pairs having at least one line of finder `f` confirmed under rule `r`.
5. **Exact Mend 5 (`no_beat.drop`) replay rule (copied from [`no_beat.py`](../california-four/no_beat.py)):**
   - Constants: `HALF = 0.50`, `FEW = 3`, `SHARE = 0.50`, `WIDE = 60.0` s.
   - Applied independently within each continuous audio block (`recording` on SADEON, where each Atlantic recording is 293-539 s and processed as one block in `read4.py`; `(recording, piece)` in T-5592, matching `read_both.py` / `read_here.py`) and within each finder `f`:
     - If block line count `< 3`, drop 0 lines.
     - Otherwise, for each line `i` in the block with midpoint `m_i` and `twice` value `w_i`, let `b_i = 1` if `w_i > 0.50` else `0`; let `N_i = {j in block : |m_j - m_i| <= 60.0}`, `n_bad_i = sum(b_j for j in N_i)`. Line `i` is flagged `in_beat_cluster = 1` (dropped by `no_beat.drop`) iff `b_i == 1` AND `n_bad_i >= 3` AND `n_bad_i >= 0.50 * len(N_i)`.
   - Boundary note: On SADEON, this replays Mend 5 on post-`ms >= 26` lines of `new_3mends` (and counterfactually on `old`) without Mend 4 (`no_ticks`/`wide_ticks`, which requires raw click times and targets 50 Hz HARP ticks not documented on AMAR 4-mic recordings). In T-5592, `no_beat.drop` is applied per `(recording, piece)` across all lines of that finder BEFORE the `row >= 4.41` ship filter (mirroring `read_here.py`, where `no_beat.drop` executes inside `find41` prior to `count_six.py`'s ship exclusion), and then the identical `row >= 4.41` ship filter is applied; applying it to `old` produces the symmetric-filter arm `old_with_nobeat`, and applying it to `new` checks whether any `new` lines still trigger `no_beat.drop` under `finder4.sounds` vs `no_ticks.sounds`.

### 3.2. Confusion Matrix Algebra on SADEON 4-Mic Ground Truth

We evaluate four finder arms on SADEON (`old`, `new_3mends`, `new_with_nobeat`, and diagnostic `old_with_nobeat`), two judge rules (`follow_only`, `follow_and_twice`), and two ground-truth labelings:
- **Primary (`four`):** `Y = 1` if `four == 1`, `Y = 0` if `four == 0`; `four == -1` excluded from `TPR`/`FPR` and audited separately.
- **Strict elevation (`answer_strict`):** `Y = 1` if `answer == 1`, `Y = 0` if `answer == 0`; `answer == -1` excluded and audited separately.
- **Azimuth-only stratum (`side_only`):** lines with `four == 1` and `answer != 1` (i.e. `side == 1` and `answer in {0, -1}`), reported explicitly to isolate horizontal beats passing `side == 1`.

On askable lines (`Y in {0, 1}`):
- `TP = count(Y == 1 and J == 1)`, `FN = count(Y == 1 and J == 0)`
- `FP = count(Y == 0 and J == 1)`, `TN = count(Y == 0 and J == 0)`
- `N1 = TP + FN`, `N0 = FP + TN`, `N_ask = N1 + N0`
- `TPR = TP / N1` (sensitivity), `FNR = FN / N1 = 1 - TPR`
- `FPR = FP / N0` (false positive rate = 1 - specificity), `TNR = TN / N0 = 1 - FPR`
- `Precision (PPV) = TP / (TP + FP)`, `NPV = TN / (TN + FN)`
- `Youden_J = TPR - FPR` (deconvolution denominator; amplification factor `A = 1 / (TPR - FPR)` when `TPR > FPR`)
- `pi_sadeon = N1 / N_ask`, `p_obs_sadeon = (TP + FP) / N_ask = pi_sadeon * TPR + (1 - pi_sadeon) * FPR`

Differential judge metrics between arms (`new_3mends - old`, `new_with_nobeat - old`, and Mend 5 isolation `new_with_nobeat - new_3mends`):
- `dTPR = TPR_A - TPR_B`, `dFPR = FPR_A - FPR_B`, `dJ = Youden_J_A - Youden_J_B`, `dPrec = PPV_A - PPV_B`.

Stratified SADEON calibration checks (testing within-SADEON transportability):
- **Depth strata:** `deep` (`depth >= 460 m`: `BLE2018-384` 868 m, `BLE2019-705` 868 m, `SAV2018-509` 790 m, `WIL2018-504` 460 m) vs `shallow` (`depth < 300 m`: `HAT2018-501`, `HAT2019-378`, `VAC2018-510`, `VAC2019-510`, `AE22023-705`, `2022`, `2023`, `2024`).
- **Region strata:** `VOTE` (the 8 voted Atlantic deployments in T-4607) vs `Gulf of Maine` (`2022`, `2023`, `2024`, `AE22023-705`).
- **Unaskable (`four == -1`) Manski extreme bounds:** recompute `TPR` and `FPR` under (a) all `four == -1` treated as `Y = 1` and (b) all `four == -1` treated as `Y = 0`, establishing worst-case sensitivity to the ~23% unaskable lines.

### 3.3. Rogan-Gladen Deconvolution Algebra and Honest Boundary Handling

For a target stratum `g` (`ALL`, `American Samoa`, `Blake Plateau`, `Onslow Bay`, `Point Sur` in T-5592, without ship half-minutes), finder `f in {"old", "new"}`, and judge rule `r in {"follow_and_twice", "follow_only"}`:
- Observed line count `M_f`, confirmed count `K_f`, observed confirmation proportion `p_obs_f = K_f / M_f`.
- Given calibration `(TPR_f, FPR_f)` with denominator `D_f = TPR_f - FPR_f`:
  - **Raw (unclipped) Rogan-Gladen estimator** (Rogan & Gladen 1978):
    `p_raw_f = (p_obs_f - FPR_f) / (TPR_f - FPR_f)` (defined when `|D_f| > 1e-12`, interpretable only when `D_f > 0`).
  - **Boundary-clipped estimator (constrained MLE on `[0, 1]`):**
    `p_clip_f = min(1.0, max(0.0, p_raw_f))` when `D_f > 0` (else `NaN`).
  - **Exact boundary status flag (never silently masked):**
    - `IDENTIFIABLE_INTERIOR` if `D_f >= 0.15` and `FPR_f <= p_obs_f <= TPR_f`
    - `WEAK_SEPARATION` if `0 < D_f < 0.15` and `FPR_f <= p_obs_f <= TPR_f`
    - `UPPER_BOUNDARY_VIOLATION` if `D_f > 0` and `p_obs_f > TPR_f` (implies `p_raw_f > 1.0`, directly demonstrating that target `TPR` exceeds SADEON calibration `TPR`)
    - `LOWER_BOUNDARY_VIOLATION` if `D_f > 0` and `p_obs_f < FPR_f` (implies `p_raw_f < 0.0`, directly demonstrating that target `FPR` is below SADEON calibration `FPR`)
    - `NON_POSITIVE_SEPARATION` if `D_f <= 0`
  - **Deconvolved precision difference:**
    `delta_p_raw = p_raw_new - p_raw_old` (whenever both `D_old > 0.05` and `D_new > 0.05`)
    `delta_p_clip = p_clip_new - p_clip_old`
  - **Implied true-line count and relative yield:**
    `N_true_clip_f = M_f * p_clip_f`
    `yield_pct_clip = 100.0 * (N_true_clip_new / N_true_clip_old - 1.0)` (when `N_true_clip_old > 0`)

We evaluate deconvolution across **five explicit calibration regimes** (each applied to both `follow_and_twice` and `follow_only`, across `ALL` and all four T-5592 regions):
1. `cal_separate_3mends`: SADEON `four` truth, `old` calibrated on `old`, `new` calibrated on `new_3mends` (exact `known.txt` arms).
2. `cal_separate_nobeat`: SADEON `four` truth, `old` calibrated on `old`, `new` calibrated on `new_with_nobeat` (replaying Mend 5 circularity).
3. `cal_equal_old`: SADEON `four` truth, BOTH `old` and `new` calibrated on `old`'s `(TPR_old, FPR_old)` (the implicit equal-judge baseline).
4. `cal_deep_strict_3mends`: SADEON deep sites (`depth >= 460 m`) with strict elevation truth (`answer == 1` vs `answer == 0`), `old` vs `new_3mends`.
5. `cal_deep_strict_nobeat`: SADEON deep sites (`depth >= 460 m`) with strict elevation truth (`answer == 1` vs `answer == 0`), `old` vs `new_with_nobeat`.

We also compute the **model-free `#5592` symmetric-filter counterfactual** directly on `six-regions/new/islands-said.csv.gz` (without ship half-minutes): apply `no_beat.drop` per `(recording, piece)` to `old` -> `old_with_nobeat`, and compare `old_with_nobeat` vs `new` on confirmed-line share (`follow + twice <= 0.5` and `follow`-only) and net confirmed half-minutes (less +73 ms) overall and per region, with target-cluster bootstrap CIs.

### 3.4. Cluster Bootstrap Specification and Uncertainty Decomposition

To respect temporal and deployment correlation without treating correlated lines or same-day recordings as independent trials:
- **Bootstrap replicates:** `B = 10,000` deterministic draws using Python stdlib `random.Random(seed)`.
- **Cluster definitions:**
  - **SADEON primary cluster:** calendar date `YYYYMMDD` (`152` distinct calendar dates across the `160` recordings with lines in `known_lines.csv.gz`; keeps multi-recorder same-day recordings in one cluster).
  - **SADEON sensitivity clusters:** (a) recorder-week `(place, ISO_year-ISO_week)` (`129` clusters) and (b) recorder-day `(place, YYYYMMDD)` (`160` clusters).
  - **T-5592 primary cluster:** recorder-week `(deployment, ISO_year-ISO_week)` (`96` clusters overall; `20` American Samoa, `27` Blake Plateau, `19` Onslow Bay, `30` Point Sur — exact cluster unit of T-5592).
  - **T-5592 sensitivity cluster:** calendar date `YYYYMMDD` (`117` clusters overall; `28`, `30`, `29`, `30` per region — all 117 recorder-days fall on 117 distinct calendar dates).
- **Exact RNG seeds and draw procedure:**
  - Sort cluster keys lexicographically (`c_0, ..., c_{K-1}`). In draw `b = 0, ..., B-1`, draw `K` indices with replacement via `[rng.randrange(K) for _ in range(K)]` and aggregate pre-summed cluster sufficient statistics.
  - Seeds:
    - SADEON calendar dates (`152`): `seed = 20270102`
    - SADEON recorder-weeks (`129`): `seed = 20270103`
    - SADEON recorder-days (`160`): `seed = 20270104`
    - T-5592 ALL recorder-weeks (`96`): `seed = 20270105`
    - T-5592 ALL calendar dates (`117`): `seed = 20270106`
    - T-5592 per-region recorder-weeks (sorted regions `0 = American Samoa`, `1 = Blake Plateau`, `2 = Onslow Bay`, `3 = Point Sur`): `seed = 20270110 + idx`
    - T-5592 per-region calendar dates: `seed = 20270120 + idx`
- **Three-way uncertainty decomposition for every deconvolved estimate:**
  1. **Target-only 95% CI:** fix SADEON `(TPR, FPR)` at observed point estimates; vary target `p_obs` across target draws `b = 0..B-1`.
  2. **Calibration-only 95% CI:** fix target `p_obs` at observed point estimate; vary SADEON `(TPR, FPR)` across SADEON draws `b = 0..B-1`.
  3. **Joint 95% CI (primary inference):** pair draw `b` of SADEON clusters with draw `b` of target clusters (`b = 0..B-1`), propagating BOTH calibration uncertainty and target sampling uncertainty simultaneously!
- **Quantile and two-sided bootstrap p-value formulas:**
  - Type-7 linear interpolation percentile over finite draws `v[0..m-1]` (sorted): `h = q * (m - 1)`, `lo = floor(h)`, `hi = ceil(h)`, `Q(q) = v[lo] + (h - lo) * (v[hi] - v[lo])` for `q in {0.025, 0.975}`.
  - All SADEON subgroup calibrations (`deep`, `shallow`, `VOTE`, `Gulf of Maine`, `answer_strict`) draw from the same coupled SADEON calendar-date draw sequence (`seed = 20270102`, `152` clusters, `B = 10,000`), excluding any degenerate draw with zero subgroup denominator (reporting `m` valid draws whenever `m < B`).
  - For raw deconvolved quantiles, restrict to draws where `TPR_f - FPR_f > 0.05` (and report the exact count and percentage of excluded degenerate draws, plus exact percentages of draws hitting `p_raw < 0` and `p_raw > 1`).
  - Two-sided bootstrap p-value for a difference `Delta` (across `m` finite draws):
    `p_boot = min(1.0, (2 * min(count(Delta_b <= 0), count(Delta_b >= 0)) + 1) / (m + 1))`
    (strictly positive, minimum `1 / 10001 = 0.00010` at `B = 10,000`).

### 3.5. Mechanistic Diagnostics of True-Line Loss Under `twice <= 0.5`

On SADEON, define the core loss contrast among **4-mic-backed lines that already pass `follow >= 0.15`**:
- **Dropped true lines (`G_drop`):** `Y == 1` AND `follow >= 0.15` AND `twice > 0.50`
- **Retained true lines (`G_keep`):** `Y == 1` AND `follow >= 0.15` AND `twice <= 0.50`
Evaluate this contrast separately for `old` and `new_3mends`, under BOTH `Y = (four == 1)` (reproducing the 25-26 pp drop in `known.txt`) AND `Y = (answer == 1)` (strict elevation-confirmed whale echoes, immune to horizontal beats), plus unconditionally across all `Y == 1` lines (`twice > 0.50` vs `twice <= 0.50`).

Exact derived features computed for every SADEON line `i`:
1. **4-mic proof composition (H1):** `is_answer_strict = I[answer == 1]`, `is_side_only = I[four == 1 and answer != 1]`, `pairs`, `above`, `above_ratio = above / max(pairs, 1)`.
2. **Delay geometry and multiple reflections (H2):**
   - `ms` (echo delay in ms) and delay bins `[25, 60)`, `[60, 120)`, `[120, 250)`, `[250, inf)` ms.
   - `depth_m` (recorder depth in m) and `is_shallow = I[depth_m < 300.0]`.
   - `t_2way_ms = 2.0 * depth_m / 1.5` (vertical two-way surface-bottom acoustic travel time at `c = 1.5 m/ms`), and `delay_to_2way = ms / t_2way_ms`.
   - `has_2x_line = I[exists j != i in same (recording, finder) with |mid_j - mid_i| <= 15.0 and |ms_j - 2 * ms_i| <= 6.0]`.
   - `has_half_line = I[exists j != i in same (recording, finder) with |mid_j - mid_i| <= 15.0 and |2 * ms_j - ms_i| <= 6.0]`.
3. **Whale / click density and beat clustering (H3):**
   - `lines_within_15s`: count of lines `j` of the same `(recording, finder)` with `|mid_j - mid_i| <= 15.0` s (inclusive of `i`); `multi_line = I[lines_within_15s >= 2]`.
   - `click_rate_s = clicks / seconds` (from `atlantic-recordings.csv.gz`).
   - `rec_whales = int(whales)` (4-mic tracked whales in the recording).
   - `min_whales_any` (max simultaneous 4-mic whales within `+/- 20 s` in `atlantic-minutes.csv.gz`); `multi_whale_min = I[min_whales_any >= 2]`.
   - On whale-minute-matched subset: `whale_range_m`, `whale_depth_m`, `whale_level_db`.
   - `in_beat_cluster`: whether line `i` is dropped by `no_beat.drop` within its `(recording, finder)`.
4. **Track duration, stability, and strength (H4):**
   - Connected-component track graph within `(recording, finder)`: undirected edge between `i` and `j` iff `0.0 < |mid_j - mid_i| <= 35.0` s AND (`|ms_j - (ms_i + way_i * (mid_j - mid_i))| <= 6.0` ms OR `|ms_i - (ms_j + way_j * (mid_i - mid_j))| <= 6.0` ms). From each line's component: `track_span_s = max(mid) - min(mid)` (0.0 for isolated lines) and `track_lines = |component|`.
   - `abs_way = |way|` (delay drift magnitude, ms/s).
   - `score`, `follow`, `twice`.
   - On `atlantic-tails.csv.gz`-matched subset (`ms >= 80 ms`): `tail_ms`, `tail_out`, `tail_clicks`.

For every continuous feature, compute `median (IQR)` (Type-7 25th and 75th percentiles) in `G_drop` vs `G_keep`, difference of medians `med_drop - med_keep`, **Cliff's delta** `delta = (count(x > y) - count(x < y)) / (n_drop * n_keep)` in `[-1, +1]`, and a calendar-date cluster-bootstrap 95% CI on `med_drop - med_keep` and Cliff's delta (using exact integer cluster multiplicities: the bootstrap median is the exact ordinary median of the multiplicity-expanded sample of size `W = sum(w_i)` where odd `W` takes 0-based rank `(W - 1) // 2` and even `W` averages ranks `W // 2 - 1` and `W // 2`; weighted Cliff's delta uses `(sum_{x_i > y_j} w1_i w2_j - sum_{x_i < y_j} w1_i w2_j) / (W1 * W2)`, computed over `B = 2,000` SADEON calendar-date draws with `seed = 20270130` for fast deterministic stdlib runtime). For every binary feature, compute proportions in `G_drop` vs `G_keep`, drop rates `P(twice > 0.5 | feature = 1)` vs `P(twice > 0.5 | feature = 0)`, absolute rate difference, odds ratio (with Haldane `+0.5` correction only if any cell is 0, noted explicitly), and SADEON date-cluster 95% CI (`B = 10,000`, `seed = 20270102`).

**Cross-ocean bridge to T-5592:** Repeat the observable subset of this feature comparison (`ms`, `delay_to_2way`, `lines_within_15s`, `sounds`, `in_30s`, `abs_way`, `track_span_s`, `has_2x_line`, `in_beat_cluster`, `score`, `follow`) for `follow >= 0.15` lines with `twice > 0.50` vs `twice <= 0.50` in T-5592 overall and per region (highlighting American Samoa's high click density vs Blake Plateau, Onslow Bay, and Point Sur).

## 4. Pre-Scoring Verdict Criteria (Locked Before Computation)

### 4.1. Verdict A: Judge Symmetry and Circularity
- **`CIRCULARITY_AND_UNEQUAL_JUDGE_CONFIRMED`** if ANY of:
  1. On SADEON `four` truth under `follow + twice <= 0.5`, `|dTPR| >= 5.0` pp or `|dFPR| >= 5.0` pp between `new` (`new_3mends` or `new_with_nobeat`) and `old` with 95% date-cluster CI excluding `0`; OR
  2. Replaying Mend 5 on SADEON (`new_with_nobeat - new_3mends`) shifts `TPR` or `FPR` under `follow + twice <= 0.5` by `>= 3.0` pp with 95% date-cluster CI excluding `0`; OR
  3. Inside T-5592 (without ships), the `twice > 0.5` rejection rate among `follow >= 0.15` lines differs by `>= 15.0` pp between `old` and `new` (95% week-cluster CI excluding `0`) AND giving `old` the symmetric `no_beat.drop` filter (`old_with_nobeat`) shrinks the T-5592 `new - old` confirmation-rate gap (`+15.1` pp) by at least `50%` (to `<= +7.5` pp).
- **`MODERATE_JUDGE_ASYMMETRY`**: a statistically detectable asymmetry (95% CI excluding `0`) exists in SADEON `TPR`/`FPR` or T-5592 `twice` rejection, but all three thresholds above are not met.
- **`NO_EVIDENCE_OF_JUDGE_ASYMMETRY`**: all SADEON `TPR`/`FPR` differences and T-5592 symmetric-filter shifts have 95% CIs including `0`.

### 4.2. Verdict B: Deconvolved True-Precision Advantage in T-5592
Evaluated overall (`ALL`) and per region under primary calibration (`cal_separate_nobeat` and `cal_separate_3mends`) and sensitivity calibrations (`cal_equal_old`, `cal_deep_strict_nobeat`), contrasted against `follow`-only:
- **Identifiability / Transportability Gate:** A `(region, calibration_regime)` cell fails the gate (`NON_TRANSPORTABLE_OR_WEAKLY_IDENTIFIED`) if ANY of:
  1. Point-estimate separation `TPR_f - FPR_f < 0.15` for either `old` or `new`; OR
  2. Point-estimate `p_raw_f < 0.0` or `p_raw_f > 1.0` for either `old` or `new` (direct violation of `FPR_f <= p_obs_f <= TPR_f`); OR
  3. More than `25.0%` of the `10,000` joint bootstrap draws hit a boundary (`p_raw_f < 0` or `p_raw_f > 1`) or have `TPR_f - FPR_f <= 0.05` for either finder.
- **Outcome classification for T-5592 `new - old` true precision (`delta_p_true`):**
  - **`DECONVOLVED_PRECISION_GAIN_SUPPORTED`**: passes the identifiability gate AND the lower bound of the 95% joint CI for `delta_p_clip` is strictly `> 0.0` under BOTH `follow + twice <= 0.5` (`cal_separate_nobeat`) AND `follow`-only.
  - **`PRECISION_GAIN_UNVERIFIED_NON_TRANSPORTABLE`**: fails the identifiability/transportability gate under primary `follow + twice <= 0.5` calibration, OR the 95% joint CI for `delta_p_clip` crosses `0.0` (includes `0` or falls below `-3.0` pp).
  - **`DECONVOLVED_PRECISION_LOSS_DETECTED`**: passes the identifiability gate AND the upper bound of the 95% joint CI for `delta_p_clip` is `< 0.0` (or point estimate `< -3.0` pp with CI excluding `0`).

### 4.3. Verdict C: Dominant Physical Mechanism of SADEON True-Line Loss (`twice > 0.5`)
Each competing mechanism (H1-H4) is scored independently as `PRIMARY_DRIVER`, `SECONDARY_CONTRIBUTOR`, or `NOT_SUPPORTED` based on SADEON `Y == 1` (`follow >= 0.15`) lines:
- **H1 (4-mic `side`-only beat contamination):** `PRIMARY_DRIVER` if `twice > 0.5` loss rate on strict `answer == 1` lines is `< 10.0%` (meaning most of the 25-26% drop came from `side`-only lines), `SECONDARY_CONTRIBUTOR` if loss rate is significantly higher on `side`-only than `answer == 1` (`>= 10.0` pp, 95% CI excludes `0`) while `answer == 1` loss remains `>= 10.0%`, else `NOT_SUPPORTED`.
- **H2 (Multipath / shallow depth / delay / `2x` harmonic):** evaluated on strict `answer == 1` (`follow >= 0.15`) lines; `PRIMARY_DRIVER` if shallow-vs-deep drop-rate difference `>= 15.0` pp OR `has_2x_line` drop-rate difference `>= 25.0` pp OR `|Cliff's delta| >= 0.25` on `ms` or `delay_to_2way` (95% CI excludes `0`); `SECONDARY_CONTRIBUTOR` if `>= 8.0` pp or `|Cliff's delta| >= 0.12` (95% CI excludes `0`); else `NOT_SUPPORTED`.
- **H3 (Whale / click crowding):** evaluated on strict `answer == 1` (`follow >= 0.15`) lines; `PRIMARY_DRIVER` if `multi_line` or `multi_whale_min` drop-rate difference `>= 15.0` pp OR `|Cliff's delta| >= 0.25` on `click_rate_s` or `lines_within_15s` (95% CI excludes `0`); `SECONDARY_CONTRIBUTOR` if `>= 8.0` pp or `|Cliff's delta| >= 0.12` (95% CI excludes `0`); else `NOT_SUPPORTED`.
- **H4 (Weak / short / unstable tracks and denominator dilution):** evaluated on strict `answer == 1` (`follow >= 0.15`) lines; `PRIMARY_DRIVER` if `|Cliff's delta| >= 0.25` on `score`, `follow`, `track_span_s`, or `abs_way` (95% CI excludes `0`); `SECONDARY_CONTRIBUTOR` if `|Cliff's delta| >= 0.12` (95% CI excludes `0`); else `NOT_SUPPORTED`.

## 5. Planned Execution and Verification Protocol (Commit C2)

After this plan is committed as C1 (and frozen with 0 bytes of subsequent edits):
1. Write `analyze.py` (pure Python 3 stdlib, deterministic, supports `--no-write` to verify exact byte-for-byte reproducibility against `summary.txt` without rewriting files) and generate `summary.txt`.
2. Write a completely independent `recount.py` (pure Python 3 stdlib, **0 imports from `analyze.py`**) that recomputes every single data line of `summary.txt` from raw local CSV/CSV.GZ inputs and asserts 100% exact line-by-line agreement (0 skipped lines, 0 discrepancies).
3. Write `results.md` summarizing the verified tables, uncertainty decomposition, transportability failures, mechanistic map for `Hear` detector developers, and honest boundaries (without modifying `plan.md` or shared project ledgers).
4. Verify all checks: `analyze.py --no-write`, `recount.py`, `git diff C1..C2 -- experiments/four-regions-judge-audit/plan.md` (`0` bytes), `tools/check_pr_hygiene.py --base origin/main`, `tools/check_replays.py --base origin/main`, `tools/check_whale_guides.py`, `tools/check_guide_numbers.py --accepted --note-numbers`, clean git working tree, and forbidden-string audit.
