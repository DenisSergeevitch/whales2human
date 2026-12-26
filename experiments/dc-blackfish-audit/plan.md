# Pre-registered audit plan: sperm whale double clicks (`dc`) coded as blackfish (`DW` / `DW_2h` / `tt_reco_bf`) and `-7.5 min` future look-ahead in Norwegian 3S tables

Frozen on `2026-12-25` before opening any confirmatory outcomes in `S429C` (`clall.txt`), `S148M` (`Manuscript_mtab_etab.Rd`), `2009–2017` `S2648R` (`mtabs.rd`/`dtabs.rd`), refitted `S160W`/`S2648R` models, or repaired replays of merged `whales2human` programs.

## 1. Goal, closest prior studies, and uncertainty resolved

- **Closest studies and shared encounters:** This data-integrity audit examines the 2019 3S-2019-OPS tags shared by [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) (Wensveen et al. 2025, *Marine Pollution Bulletin* 214, 117742), [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals) (Burslem, Miller & Isojunno 2026, *Ecological Applications*, OSF `g698z`), and [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques et al. 2024), together with the 2005–2017 Norwegian 3S records shared by `S2648R` and [S148M](../../SOURCES.md#s148m-norwegian-minute-records) (Isojunno et al. 2020). Inside `whales2human`, it directly audits the `DW_2h` covariate used by seven merged paired-tag forecast programs ([T-95/#160](../../theories/failed/delayed-buzz.md) `delayed_buzz.py`, [T-374](../../theories/failed/buzz-recency.md) `buzz_recency.py`, [T-163](../../theories/failed/buzz-depth-target.md) `buzz_layer.py`, [T-228](../../theories/failed/stroke-dip.md) `stroke_dip.py`, [T-1038](../../theories/failed/buzz-time-direction.md) `buzz_time_direction.py`, [T-1197](../../theories/failed/buzz-issue-gates.md) `buzz_issue_gates.py`, [T-1495](../../theories/failed/feeding-start-spacing.md) `buzz_package_repeat.py`), the pair-separation audit ([T-401](../../theories/failed/norway-pair-separation.md) `norway_pair_separation.py`), and the future-peek audit ([T-2611](../forecast-peeks/README.md) `adapters/11.py`), and is orthogonal to open PR `#2964` (which audits missing 2019 `BUZZ_pres` dives and does not examine `dc`, `DW`, `DW_2h`, or `tt_reco_bf`).
- **Uncertainty resolved:** This audit resolves whether the published blackfish covariates (`DW_2h` in `S160W`, `tt_reco_bf` in `S2648R`, `GMOO_tsince` in `S148M`) are physically contaminated by misclassified sperm-whale deep-foraging double clicks (`dc`) and non-causal `-7.5 min` future look-ahead, and whether repairing both defects alters published behavioral inferences or any merged `whales2human` forecast verdict.
- **Progress bar note:** This is a measurement/data-pipeline audit and correction on existing recordings; it adds no new listener evidence and does not advance the translation progress bar.

## 2. Already-seen exploratory evidence (frozen before confirmatory scoring)

All items below were inspected during exploratory forensic discovery on `2019` records and are explicitly labeled **exploratory**:

1. **Coding collision in `S2648R` `experiment_clean.RData` (`audit` table, `53,567 × 17`):**
   - `186` rows have `label == "DW"` and `label_orig == "dc"`. All `186/186` occur in `2019` across all `16` audited 2019 tags (`0` in `2005–2017`).
   - Verbatim `notes` contain `29` unique strings explicitly describing sperm whale double/triple/hiccup clicks (e.g., `'dc c- 2 clicks'`, `'dc c- 3 clicks'`, `'dc c-double click'`, `'dc c- actually a triple-click just as it starts to buzz'`, `'dc c- hiccup clicks'`), with `0/186` mentioning blackfish, killer whales, pilot whales, or dolphins.
   - Physical context of `dc`: median duration `0.12 s` (max `0.90 s`), median depth `1,345.4 m` (`94.1% >= 500 m`), `99.5%` (`185/186`) inside a wearer `RC` train (`±5 s`), `92.5%` within `60 s` of a wearer `BUZZ` (median `13.6 s`, `37.1% <= 10 s`), vs median `229.6 s` for true blackfish (`pkw`/`kw`/`ORCA`/`pw`) and `173.1 s` for delphinids (`dw`/`dcs`/`dbz`).
   - Across `2005–2017`, `1,139` `label == "DW"` rows contain `0` `dc`, `1,119` true blackfish (`ORCA`, `kw`, `pkw`, `pkw?`, `pw`, `pw/sonar`), and `19` delphinids (`dcs`, `dw`, `dw?`) plus `1` `sonar/whistle?`. Across `2019`, `391` `label == "DW"` rows contain `186` `dc`, `172` `dw`, `14` `dbz`, and only `19` true blackfish (`17` `pkw`, `2` `pkw/dw?`).
2. **Exact reconstruction of `S160W` `DW_2h` and `-7.5 min` look-ahead (`15` audited 2019 tags overlapping `S160W`, `15,943` minutes):**
   - Clock sync between `S2648R` `audit` (`GMTtime`) and `S160W` `mtab` (`datetime`) is `+0.00 min` (`100.00%` `BUZZ_pres` match on `sw19_254a`, `259b`, `241a`; `99.87%` on `245a`).
   - Marking every minute row with start timestamp `dt` satisfying `dt >= ev_start - 510 s` and `dt <= ev_end + 7590 s` (equivalently bin end `dt + 60 s ∈ [ev_start - 450 s, ev_end + 7650 s]`, i.e., **`[-7.5 min, +127.5 min]`**) for any `label == "DW"` event matches **`15,941 / 15,943` (`99.987%`, `FP = 0`, `FN = 2`)** minutes. The sole `2` `FN` rows (`sw19_244a` rows `166–167`) occur `-499.6 s` before a `DW?` (`sonar/pkw?`) row immediately preceding a real `pkw` detection.
   - Of `8,474` minutes with `DW_2h == 1` across the `15` audited 2019 tags, **`7,000 / 8,474` (`82.61%`)** are triggered solely by `dc` (`0` overlap with `pkw`, `pkw/dw?`, `dw`, or `dbz`), while only `949 / 8,474` (`11.20%`) overlap any true blackfish (`pkw`/`pkw/dw?`). `11` of `15` audited tags (including Fig. 1 example whale `sw19_259b`) have zero acoustic true-blackfish detections, and `9` tags have zero real blackfish or delphinid detections of any kind.
   - `sw19_248a` (`n = 612`) and `sw19_250b` (`n = 1,155`) are not in the 2019 `audit` table and have `DW_2h == 0` everywhere, explaining the `T-401` same-whale double-tag discrepancy against `sw19_248b` (`775` min `DW_2h == 1`) and `sw19_250a` (`884` min `DW_2h == 1`).
   - Raw summary means on the `9` pure-`dc` tags (already seen): higher depth (`669.0` vs `415.5 m`), higher `BUZZ_pres` (`38.9%` vs `28.3%`), lower `NF_prob` (`0.0106` vs `0.0385`), and in the `8`-min pre-`dc` look-ahead lead-in (`n = 120` min): `depth = 907.6 m`, `BUZZ_pres = 57.5%`, `NF_prob = 0.0003`.
3. **2019 `S2648R` `mtabs.rd`/`dtabs.rd` contamination share (already seen, 2019 only):**
   - `tt_reco_bf` also turns on `~7.5–8.5 min` before acoustic `DW` timestamps (verified on example tags `sw10_150a`, `sw17_179a`, `sw19_241a`, `245a`, `259b`).
   - Pure-`dc` 2019 whales account for `48.0%` (`8,306 / 17,298`) of all `tt_reco_bf > 0` rows in `mtabs.rd` and `43.7%` (`173 / 396`) of all `tt_reco_bf > 0` dives in `dtabs.rd` (2019 raw means already seen on those pure-`dc` whales).

## 3. Strictly unseen data and four pre-registered confirmatory tests (C1–C4)

Prior to freezing this commit, **NONE** of the following have been opened or scored:
- Click timestamps or inter-click intervals (`ICI`) in `S429C` `clall.txt` (only header and per-tag line counts for `sw19_*` were checked).
- Any values, offsets, or behavioral outcomes of `GMOO_tsince` in `S148M` `Manuscript_mtab_etab.Rd` (only table keys, column names, and `Tag_ID` list were checked).
- Any `2009–2017` behavioral outcomes (`p_deepgi`, `Max_depth`, `non_foraging`, `nBUZZ`, `NF Active`) or refitted models in `S2648R` `dtabs.rd`/`mtabs.rd` (only column names and `ind` lists were checked).
- Any refitted Wensveen et al. (2025) models in `S160W` or any repaired replays of the merged `whales2human` programs.

### Test C1 — Independent raw-click physical confirmation of `dc` in `S429C` (`clall.txt`)

- **Scope & units:** All tags present in both `S429C` `clall.txt` and `S2648R` 2019 `audit` (`13` tags: `sw19_241a`, `241b`, `243a`, `245a`, `248b`, `250a`, `253b`, `253c`, `254a`, `255b`, `255c`, `259a`, `259b`). Primary statistical unit: **tag** (to respect within-tag correlation).
- **Clock alignment gate (computed strictly from `RC` starts, never `dc`):** For each of the `13` tags, compare every audited `RC` start time `sfromtot` (`S2648R`) against its nearest click `sss` in `S429C` `clall.txt` within `±30 s`, taking the tag median signed difference `δ_tag = median(sss_nearest - sfromtot_RC)` (expected `≈ 0.0 s`). Require `|δ_tag| <= 5.0 s` and median absolute residual `median(|sss_nearest - (sfromtot_RC + δ_tag)|) <= 1.0 s` on every qualifying tag before scoring C1. Apply `t_aligned = sfromtot + δ_tag` uniformly to `dc`, `BUZZ`, `RC`, and `pkw`/`dw` events.
- **Buzz-free primary screen (ruling out nearby-buzz confounding):** Because `dc` events cluster near foraging buzzes, define an event window `[t_ev - 2.0 s, t_ev + dur + 2.0 s]` as **buzz-free** iff it has zero overlap with any audited `BUZZ` interval `[t_bz - 2.0 s, t_bz + dur_bz + 2.0 s]` on the same tag.
- **Measurement:** Within any window `[a, b]`, extract sorted `S429C` clicks `c_1 < ... < c_m`. Require `m >= 2` to compute `min_ici = min_{k}(c_{k+1} - c_k)` and `is_short = 1[min_ici <= 0.30 s]` (normal sperm whale search ICI is `~0.5–1.0 s`; double clicks have sub-0.30 s pairs).
- **Matched same-train buzz-free `RC` control:** For each buzz-free `dc` event at `t_dc` with `m >= 2` clicks, evaluate candidate control windows centered at `t_dc - 15.0 s` and `t_dc + 15.0 s` (same width `[t_c - 2.0, t_c + dur + 2.0]`). A control window qualifies iff its center lies inside an audited `RC` interval, it is buzz-free (`±2.0 s` around any `BUZZ`), it does not overlap any `dc` event (`±2.0 s`), and it has `m >= 2` clicks. If neither `±15.0 s` qualifies, try `±30.0 s`. For each paired event, compute `ctrl_min_ici` and `ctrl_is_short` as the mean across qualifying side(s) (1 or 2).
- **Secondary specificity comparison:** Compute the identical buzz-free `min_ici` and `is_short` metrics on all buzz-free non-`dc` `DW` events (`pkw`, `pkw/dw?`, `dw`, `dbz`) falling inside `RC` trains on the `13` tags.
- **Primary metric & decision rule:**
  - Within each tag `g` with `>= 1` paired buzz-free `dc` event, compute `Δ_ici(g) = mean(ctrl_min_ici - dc_min_ici)` (positive = shorter `min_ici` at `dc`) and `Δ_short(g) = mean(dc_is_short - ctrl_is_short)`.
  - Run an exact two-sided sign-flip permutation test across all qualifying tags `G` (`2^G` enumerations) on `mean_g(Δ_ici(g))` and `mean_g(Δ_short(g))`, plus leave-one-tag-out checks.
  - **Pass (Confirmed):** `G >= 8` qualifying tags, `mean_g(Δ_ici(g)) > 0`, exact two-sided sign-flip `p < 0.05`, and pooled median `min_ici(dc) < 0.35 s` while pooled median `min_ici(ctrl) > 0.45 s`.
  - **Inconclusive:** `G < 8` OR fewer than `30` paired buzz-free `dc` events (e.g., if `S429C` pre-filtered sub-0.2 s clicks out of `clall.txt` on some tags — report exact click counts and empirical ICI floor of `clall.txt` per tag).
  - **Fail (Disconfirmed):** `G >= 8` and `>= 30` paired events, yet `mean_g(Δ_ici(g)) <= 0` OR exact two-sided `p >= 0.05` OR pooled median `min_ici(dc) >= 0.35 s`.

### Test C2 — Effect of repairing `dc` & `-7.5 min` look-ahead in published behavioral models (`S160W` & `S2648R`)

#### Definitions of repaired strictly causal blackfish covariates
For any minute row with start `dt` (covering `[dt, dt + 60 s)`):
- **Bin-causal rule (zero future leakage into bin `dt + 60 s`, matching `BUZZ_pres`):** An acoustic event `[ev_start, ev_end]` is active in minute bin `dt` iff `ev_start < dt + 60.0` (event has already started by the end of bin `dt`) AND `dt <= ev_end + W` (where `W = 7200 s` = `120 min` for `S160W` `DW_2h`).
- **`DW_2h_nodc_causal` (R1):** Bin-causal `[0, +120 min]` over `label == "DW"` with `label_orig != "dc"` (`pkw`, `pkw/dw?`, `dw`, `dbz`).
- **`DW_2h_truebf_causal` (R2):** Bin-causal `[0, +120 min]` over `label == "DW"` with `label_orig ∈ {"pkw", "pkw/dw?"}` (2019 true blackfish only; across 2005–2019 true blackfish set is `{"ORCA", "kw", "pkw", "pkw?", "pkw/dw?", "pw", "pw/sonar"}`).
- **`DW_2h_dc_only`:** Published `[-510 s, +7590 s]` window over `label == "DW"` with `label_orig == "dc"` only.
- Note for `S160W` `sw19_248a` and `sw19_250b` (unaudited second tags on double-tagged whales, `DW_2h == 0` everywhere): remain `0` in all variants.

#### Test C2a (`S160W` Wensveen et al. 2025, 15 audited 2019 tags)
- **Scope:** `fitBool_baseline` (`n_tags = 15` audited tags) and `fitBool_exposures` (`n_tags = 14` or `15` audited tags with `fitBool_exposures == True`), plus the exact response masks from `Supplementary_code.R`:
  - `pNFA`: `NF_prob` (and binary `state == "NF Active"`) on `fitBool_baseline` and `fitBool_exposures`.
  - `fluke`: `fluken` on `fitBool_baseline & state != "Surface"` and `fitBool_exposures & state != "Surface"`.
  - `buzz`: `BUZZ_pres` on foraging states (`state not in {"Surface", "Resting", "NF Active"}`).
- **Model specification (pure-Python deterministic IRLS / OLS, no R dependency):**
  - Include tag fixed effects (whale intercepts) + cyclic `solarnoon` harmonics (`sin/cos(2π·h/24)`, `sin/cos(4π·h/24)`) + exposure covariates (`SEL_max_incr`, `SL_hrange_min`, `SEL_max_incr * SL_hrange_min`, `prev_hrange`, `prev_hrange_post` on `fitBool_exposures`) + `state` fixed effects (for `fluken`) + `depth_first` cubic basis (for `BUZZ_pres`), and compare the blackfish slope `β` across **`DW_2h_pub`**, **`DW_2h_dc_only`**, **`DW_2h_nodc_causal`**, and **`DW_2h_truebf_causal`**.
  - **Inference (respecting temporal autocorrelation and whale clustering):** Compute whale-clustered sandwich standard errors (CR2 / Liang-Zeger cluster-robust SE grouped by whale `ind`), PLUS an exact whale-level paired contrast (within-whale difference `mean(y | BF=1) - mean(y | BF=0)` on every whale that has both `BF=0` and `BF=1`, tested via exact sign-flip permutation across whales), PLUS leave-one-whale-out range!
- **Pre-registered C2a decision rule (focusing on Wensveen et al. 2025's paradoxical `pNFA` reduction):**
  - **Confirmed (`dc` explains paradox):** Under `DW_2h_pub`, `β_pNFA < 0` with whale-clustered `p < 0.05` (reproducing Wensveen et al.'s negative `BF_2h` sign), AND under `DW_2h_truebf_causal` (and `DW_2h_nodc_causal`) the negative `pNFA` effect disappears or reverses (`β >= 0` OR whale-clustered `p >= 0.05` and `|β| < 0.5 * |β_pub|`).
  - **Disconfirmed:** `DW_2h_truebf_causal` (or `DW_2h_nodc_causal`) STILL produces a negative `pNFA` effect (`β < 0`, whale-clustered `p < 0.05`, `|β| >= 0.5 * |β_pub|`).
  - **Inconclusive:** Report exact number of whales with `BF == 1` under `DW_2h_truebf_causal` (known from exploratory inventory to be `4` tags in `S160W`: `sw19_241b`, `244a`, `255b`, `255c`); if power on `4` whales leaves wide CIs covering both `0` and `β_pub`, explicitly state that true blackfish is underpowered in 2019 while `dc` drives the published significance!

#### Test C2b (`S2648R` Burslem, Miller & Isojunno 2026 `dtabs.rd` & `mtabs.rd`, ALL 29 whales `2009–2019`; `2009–2017` outcomes strictly unseen)
- **Step 1 — Exact reconstruction of `tt_reco_bf` formula & look-ahead check across ALL 29 whales (`2009–2019`):**
  - Align `mtabs.rd` (`sfromtot`, `ind`, combining double tags `248ab`, `250ab`, `253abc`, `255ab` using their component tags in `audit`) against `experiment_clean.RData` `audit` (`label == "DW"`).
  - Measure exact per-tag look-ahead `t_first_nonzero(tt_reco_bf) - ev_start` (in minutes) separately for `2009–2017` vs `2019`, and identify the exact decay horizon `H_reco` and functional form (`1 - dt/H_reco` or exponential) achieving `R^2 >= 0.99` against published `tt_reco_bf`.
  - Using that exact verified decay formula (replacing `[-7.5 min, +H_reco]` with strictly causal `[0, +H_reco]` and excluding `dc`), construct **`tt_reco_bf_nodc_causal`** and **`tt_reco_bf_truebf_causal`** on both `mtabs.rd` and `dtabs.rd` (aggregating per dive identically to `dtabs.rd`: verify whether `dtabs.rd` `tt_reco_bf` is the mean or max of minute `tt_reco_bf` over each dive!).
- **Step 2 — Dive-type paradox check (`dtabs.rd`, `dtab` and `base`, all 29 whales `2009–2019`):**
  - Response variables from Burslem et al. `4_model_dive_type.R`:
    - `p_deepgi = deep / (mid_active + shallow_sparse + deep)` (restricted to finite values where denominator `> 0`),
    - `Max_depth`,
    - `non_foraging`.
  - Fit whale-fixed-effects linear/quasi-binomial models with covariates (`Bathy`, `BD.mean`, `cos/sin(2π·ts_solno/24)`, plus `SEL_cum_prev` on `dtab`) and whale-clustered sandwich SEs (plus within-whale sign-flip test) comparing:
    1. Published `tt_reco_bf` on all 29 whales (`2009–2019`),
    2. `tt_reco_bf_truebf_causal` on all 29 whales (`2009–2019`),
    3. `tt_reco_bf_truebf_causal` on **`2009–2017` ONLY (`18` whales, `0` `dc` — 100% unseen!)**,
    4. `tt_reco_bf_nodc_causal` on all 29 whales (`2009–2019`).
  - **Pre-registered C2b-dive decision rule:**
    - **Confirmed (`dc` drives deep-dive paradox):** Published `tt_reco_bf` shows a significant positive slope on `p_deepgi` (and `Max_depth`) across all 29 whales (`β > 0`, whale-clustered `p < 0.05`), whereas `tt_reco_bf_truebf_causal` (both pooled `2009–2019` and `2009–2017` alone) fails to show a positive deep-dive effect (`β <= 0` OR whale-clustered `p >= 0.05`).
    - **Disconfirmed:** `tt_reco_bf_truebf_causal` in `2009–2017` alone STILL shows a significant positive effect on `p_deepgi` (`β > 0`, whale-clustered `p < 0.05`).
- **Step 3 — Causal wild true-blackfish onset & pre-onset placebo test (`mtabs.rd`, `2009–2019`):**
  - Identify clean baseline onsets of true blackfish (`ORCA`/`kw`/`pkw`/`pw`, no prior true blackfish in the preceding `60 min`, `Session == "Baseline"` across `[-30, +30 min]` around onset).
  - Measure change in `I[nBUZZ > 0]` and `NF Active` in `[0, +30 min]` vs `[-30, -1 min]`, AND run a **pre-onset look-ahead placebo check (`[-15, -1 min]` vs `[-45, -16 min]`)** contrasting published `tt_reco_bf` (which activates at `-7.5 min`) against strictly causal `tt_reco_bf_truebf_causal` (which is identically `0` on `[-15, -1 min]`).
  - Report exact count of independent whales with clean baseline true-blackfish onsets, whale-clustered CI, and explicit `inconclusive` verdict if fewer than `6` whales qualify or CI spans null and meaningful effect (`±0.10` probability shift).

### Test C3 — Strictly unseen `S148M` (`2005–2017`, Isojunno et al. 2020) `GMOO_tsince` audit

- **Scope:** All overlapping tags (`2005–2017`) present in both `S148M` `Manuscript_mtab_etab.Rd` (`mtab`) and `S2648R` `experiment_clean.RData` (`audit`).
- **Checks (100% unseen):**
  1. Confirm `0` `dc` rows in `2005–2017` `audit`.
  2. Verify clock sync between `S148M` `mtab$sfromtot` (and `Start_UTC`) and `S2648R` `audit$sfromtot` (and `GMTtime`) via `BUZZ` matching (`nBUZZ > 0` vs `label == "BUZZ"`).
  3. On every tag where `GMOO_tsince` transitions from inactive/ceiling (no recent blackfish) to active (`0` or finite time-since-detection), compute `Δ_onset = t_onset(GMOO_tsince) - ev_start` (in minutes) relative to the corresponding acoustic `DW` (`ORCA`/`kw`/`pkw`/`pw`) event.
- **Pre-registered C3 classification:**
  - **`leaked_pre2019`:** Median `Δ_onset <= -2.0 min` (proving the `-7.5 min` look-ahead already existed in Isojunno et al. 2020 `S148M`).
  - **`causal_in_S148M`:** `|median(Δ_onset)| <= 1.0 min` (proving `S148M` was causal and the `-7.5 min` look-ahead entered later in the `S160W`/`S2648R` pipeline).
  - **`uncertain`:** Fewer than `3` non-edge transitions or ambiguous definition of `GMOO_tsince` (report exact empirical distribution and per-tag transitions regardless).

### Test C4 — Repo-wide impact audit across all merged `whales2human` programs reading `S160W` `DW_2h`

- **Exact scope (9 merged programs):**
  1. `experiments/delayed_buzz.py` (`T-95` / `#160`)
  2. `experiments/buzz_recency.py` (`T-374`)
  3. `experiments/buzz_layer.py` (`T-163`)
  4. `experiments/stroke_dip.py` (`T-228`)
  5. `experiments/buzz_time_direction.py` (`T-1038`, BOTH default and `--strict-coverage`!)
  6. `experiments/buzz_issue_gates.py` (`T-1197`)
  7. `experiments/buzz_package_repeat.py` (`T-1495`)
  8. `experiments/norway_pair_separation.py` (`T-401`, `DW_2h` agreement table & `259a/b` timeline)
  9. `experiments/forecast-peeks/adapters/11.py` (`T-2611` future-peek audit)
- **Exact binary-patched replay protocol (zero edits to any merged script, zero redistribution of patched `.Rdata`):**
  - Locate the exact `17,710`-element big-endian `float64` (`>f8`) `DW_2h` vector inside decompressed `S160W` `Supplementary_data.Rdata` and verify byte-exact equality with the parsed `mtab$DW_2h` column.
  - Generate three temporary local `.Rdata` files (deleted after scoring, never committed) replacing ONLY the `DW_2h` vector with:
    - **R1 (`nodc_causal`):** `DW_2h_nodc_causal` (`dc` removed, bin-causal `[0, +120 min]`).
    - **R2 (`truebf_causal`):** `DW_2h_truebf_causal` (`pkw`/`pkw/dw?` only, bin-causal `[0, +120 min]`).
    - **R3 (`zero`):** `DW_2h = 0.0` everywhere.
  - Run each of the first `8` scripts FIRST untouched on original `Supplementary_data.Rdata` (**R0**) to confirm exact reproduction of every published repo metric, then run each script unmodified via a thin replay wrapper that substitutes ONLY the pinned SHA-256 check for the temporary patched path on **R1**, **R2**, and **R3**.
  - For **#9 (`T-2611` future-peek audit)**: on all `7` predictive programs (`delayed_buzz.py`, `buzz_recency.py`, `buzz_layer.py`, `stroke_dip.py`, `buzz_time_direction.py`, `buzz_issue_gates.py`, `buzz_package_repeat.py`), count the exact number of scored recipient forecast rows (`t = datetime[j]`) where `DW_2h[j-1] == 1` in published `S160W` **solely because of a future acoustic `DW` event occurring strictly AFTER prediction time `t`** (`ev_start > t` and zero `DW` events in `[t - 7650 s, t]`), and report both the leaked-row count and the share of `DW_2h[j-1] == 1` rows that are future leaks!
- **Pre-registered C4 outputs:** Complete before→after table (R0 vs R1 vs R2 vs R3) of sample size `n`, primary loss/score (`Brier` / `log loss` / `RMSE` / `MSE`), cue-vs-baseline gain, and pass/fail verdict for every program (explicitly highlighting whether `buzz_time_direction.py --strict-coverage` transitions from `1` pair `INCONCLUSIVE` to multi-pair scorable under R1/R2!), plus the exact `T-2611` future-peek count table.

## 4. Verification & independent check requirements

- **Primary scorer (`score.py`):** Includes `--self-test` verifying synthetic double-click vs control discrimination, exact bin-causal vs `-7.5 min` look-ahead math, future-peek detection, and cluster-robust inference before scoring real inputs.
- **Independent zero-shared-code verifier (`check.py`):** Pure Python stdlib (`python3 -I`, zero imports from `score.py` or `buzz_rdx.py` or `rdata`/`numpy`/`pandas`/`scipy`), independently parsing gzip/XDR `Rdata`/`rd` files and `clall.txt`, independently recomputing EVERY count, percentage, median, offset, regression coefficient, cluster SE, exact permutation p-value, and leaked-row count published in `results.json` to `< 1e-9` tolerance (failing loudly on any discrepancy or JSON mutation).
- **No redistribution:** Zero raw rows, click timestamps, coordinates, or downloaded `.Rdata`/`.rd`/`.txt` files are committed to the repository.
