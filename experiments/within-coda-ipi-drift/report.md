# T-3546 · Experiment Report: Within-Coda Per-Click IPI Drift and Speed–Stability / Focal / Overlap Precision (`S19A`)

- **Track:** T-3546 · [#3546](https://github.com/DenisSergeevitch/whales2human/pull/3546) (`research/within-coda-ipi-drift`)
- **Owner:** `@lebedevilya` with Antigravity, corrected with an AI agent
- **Date:** 2026-12-26. Corrected 2026-12-27 after review: changed readings below, new runs in [section 9](#9-added-after-scoring-27-december-2026)
- **Frozen plan:** [`plan.md`](plan.md) (commit `294d743c9`)
- **Scorer:** [`score.py`](score.py) → [`results.json`](results.json)
- **Recount:** [`check.py`](check.py), a second program by the same agent. It recomputes counts and estimates and derives the verdicts from the stored values. It does not recompute p-values or intervals.
- **Summary note:** [`theories/current/within-coda-ipi-drift.md`](../../theories/current/within-coda-ipi-drift.md)

> **Scope & Reanalysis Qualification:** This is an **exploratory reanalysis** of a familiar Dominica DTAG catalogue ([`S19A`](../../SOURCES.md#s19a-retagged-deployment), all 14 dates previously examined in repository studies such as [`voice-marker.md`](../../theories/current/voice-marker.md), [`caller-audio.md`](../../theories/current/caller-audio.md), [`ipi-mirror.md`](../../theories/current/ipi-mirror.md), and [`opening-tempo-within-whale.md`](../../theories/current/opening-tempo-within-whale.md)). It characterizes within-coda acoustic/measurement structure and extraction precision only; it makes no claim about listener response, identity signaling, or translation, and does not change `README.md` or `assets/progress.json`.

> **Labels:** `Focal` and `Name` are labels of the table, not proof of the caller. `Focal == 1` means labelled as the tag wearer, `Focal == 0` labelled as another whale. Each tag has one `Name`, but there are 23 tags and 16 names. 51 of the 461 codas listed for two tags have `Focal == 1` on both, so at least one label of each such pair is wrong. The effect of wrong labels on Tests 1 and 2b is not tested.

## 1. Pre-registered Verdict Summary

| Test | Primary Question | Primary Metric | Pre-registered Verdict | Key Numbers |
| --- | --- | --- | --- | --- |
| **Test 1** | Within-coda per-click IPI slope (`Focal == 1`) | OLS slope `ms/click` | **`MIXED`** | Coda mean `-0.003666` (`p = 0.034`), equal-date `-0.004783` (`p = 0.026`, CI `[-0.009285, -0.001399]`), equal-whale `-0.004306` (`p = 0.159`, CI `[-0.011665, +0.001502]`); mean on interior clicks `+0.003056` (`p = 0.323`) |
| **Test 2a** | Speed–stability within `(Name, Date, nClicks)` (`Focal == 1`) | `MAD(IPI)` (primary) / `CV(IPI)` | **`NULL`** / **`NULL`** | `MAD`: pooled `r = +0.021638` (`p = 0.142`), equal-date `r = +0.086716` CI `[-0.023336, +0.183697]`; `CV`: pooled `r = +0.017187` (`p = 0.492`) |
| **Test 2b** | Matched `Focal == 1` vs `Focal == 0` within `(Tag, Date, nClicks)` | `MAD(IPI)` & `CV(IPI)` | **`SUPPORTED`** / **`SUPPORTED`** | `MAD`: `Delta_wt = -0.032665 ms`, `Delta_date = -0.023322 ms` CI `[-0.035340, -0.011584]`, `p = 0.001`, `12/13` dates `< 0`; `CV`: `Delta_wt = -0.067029`, `Delta_date = -0.046887`, `p = 0.001` |
| **Test 2c** | Matched `overlap_pair` vs `non_overlap_pair` within `(Tag, Date, Focal, nClicks)` | `MAD(IPI)` (primary) / `CV(IPI)` | **`NULL`** / **`MIXED`** | `MAD`: `Delta_wt = +0.002575 ms` (`p = 0.001`), `Delta_date = +0.000624 ms` CI `[-0.004388, +0.004704]` (`p = 0.864`); `CV`: `Delta_wt = +0.010435` (`p = 0.026`), `Delta_date = +0.012382` CI `[+0.000841, +0.026227]` |

## 2. Source Pinning & Eligibility Funnel

- **Input:** `S19A` (`dswp-2014-2016-retagged-maor-2025.csv`), SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
- **Date normalization:** All 18 raw date strings (including Hebrew month tokens `מרץ` → `03` and `מאי` → `05`) map to 14 unique ISO dates matching the 14 `Tag[:-1]` tag-days.
- **Funnel:**
  - Total data rows: `3,933`
  - Dropped (`nClicks < 3`): `0`
  - Dropped (`n_valid_IPI < 3` within `0.5–15.0 ms` across `IPI1..min(nClicks, 40)`): `36`
  - Sentinel `65535.0` IPI entries skipped: `342` (out-of-range non-sentinel IPI clicks skipped: `0`; rows with `nClicks > 40` truncated to 40 columns: `1`)
  - Eligible codas: `3,897` (`Focal == 1`: `1,422`; `Focal == 0`: `2,336`; missing `Focal`: `139`)
  - Look-alike rows, the rule of the plan (it ignores time, see [section 9](#9-added-after-scoring-27-december-2026)) (`Tag[:-1]` match, `Tag_a != Tag_b`, same `nClicks`, `|dICI1|, |dICI2| <= 0.005 s`, `|dDuration| <= 0.020 s`): `2,081` look-alike pairs involving `1,048` eligible rows (all `1,048` flagged rows were eligible).

## 3. Test 1: Within-Coda Per-Click IPI Drift

All values in `ms/click` unless noted; `p_perm` uses `999` exact within-coda click-order shuffles (seed `20261226`); 95% CIs use `1,999` cluster bootstrap resamples by date (seed `20261227`) and by tag-wearer `Name` (seed `20261228`).

| Stratum | Codas | Dates | Whales | Coda Mean (ms/click) | Coda Median | Equal-Date Mean [95% Boot CI] | Equal-Whale Mean [95% Boot CI] | `p_perm` (coda / date / whale) | LODO Range | LOWO Range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `Focal == 1` (primary) | 1,422 | 14 | 15 | -0.003666 | -0.000833 | -0.004783 [-0.009285, -0.001399] | -0.004306 [-0.011665, +0.001502] | 0.034 / 0.026 / 0.159 | [-0.005239, -0.002975] | [-0.005490, -0.001360] |
| `Focal == 0` (secondary) | 2,336 | 14 | 15 | -0.006148 | -0.000893 | -0.006427 [-0.017008, +0.005068] | -0.015819 [-0.032872, -0.001550] | 0.121 / 0.203 / 0.204 | [-0.010147, -0.003897] | [-0.018387, -0.008771] |
| `Focal == 1` (look-alike rows out) | 1,023 | 14 | 15 | -0.003970 | -0.000833 | -0.010655 [-0.023448, -0.002561] | -0.005539 [-0.012567, +0.000825] | 0.047 / 0.030 / 0.525 | [-0.011563, -0.005122] | [-0.006979, -0.003078] |
| `Focal == 0` (look-alike rows out) | 1,727 | 14 | 14 | -0.005950 | -0.000417 | +0.007252 [-0.015506, +0.040337] | -0.058197 [-0.174393, +0.007253] | 0.232 / 0.655 / 0.146 | [-0.006706, +0.011208] | [-0.065337, -0.001584] |
| `Focal == 1` (named only, excl. `UNID`) | 1,375 | 13 | 14 | -0.003743 | -0.000833 | -0.005042 [-0.009847, -0.001480] | -0.004512 [-0.012303, +0.001959] | 0.020 / 0.008 / 0.144 | [-0.005557, -0.003105] | [-0.005803, -0.001356] |
| `Focal == 1` (`nClicks == 5`) | 1,152 | 13 | 14 | -0.002705 | -0.000833 | -0.001819 [-0.008313, +0.004127] | -0.005377 [-0.021181, +0.006557] | 0.106 / 0.467 / 0.388 | [-0.003690, +0.000688] | [-0.007565, +0.000555] |
| `Focal == 1` (`nClicks >= 6`) | 217 | 13 | 14 | +0.000355 | -0.001144 | -0.000804 [-0.005395, +0.003615] | +0.000262 [-0.005037, +0.005774] | 0.930 / 0.872 / 0.980 | [-0.002302, +0.000725] | [-0.001765, +0.001755] |
| `Focal == 1` (interior clicks `1 < k < N`) | 1,369 | 13 | 14 | +0.003056 | +0.000000 | +0.006106 [-0.000962, +0.016239] | +0.011019 [+0.000574, +0.025080] | 0.323 / 0.190 / 0.118 | [+0.001698, +0.007134] | [+0.004864, +0.012385] |

### Key Diagnostics for Test 1 (`MIXED`)

1. **Fails pre-registered significance and whale-cluster thresholds:** In `Focal == 1` (`n = 1,422` codas, `527` positive / `806` negative / `89` exact zero; `39.53%` positive excluding ties), the coda-weighted mean slope is `-0.003666 ms/click` (`-0.1665%/click`, mean endpoint shift `-0.018158 ms`). However, both click-order permutation p-values fall short of `p < 0.01` (`p_perm_coda = 0.034`, `p_perm_date = 0.026`, `p_perm_whale = 0.159`), and the equal-whale cluster bootstrap 95% CI `[-0.011665, +0.001502]` straddles `0`.
2. **Interior clicks only:** without clicks $k = 1$ and $k = N$ (`focal_1_interior_only`, `n = 1,369` codas across `13` dates) the mean slope is `+0.003056 ms/click` (`equal_date = +0.006106`, `median = +0.000000`, `p_perm_coda = 0.323`, `p_perm_date = 0.190`). The first version read this as evidence against a drift. That is withdrawn: among interior clicks too, more codas fall (662) than rise (439).
3. **By number of clicks:** the mean slope is not significant for `nClicks == 5` (`n = 1,152`, `coda_mean = -0.002705`, `p_perm_coda = 0.106`, `p_perm_date = 0.467`) or `nClicks >= 6` (`n = 217`, `coda_mean = +0.000355`, `p_perm_coda = 0.930`). In both groups more codas fall than rise ([section 9](#9-added-after-scoring-27-december-2026)).
4. **Heavy-tail leverage by specific tags/dates:** The coda-level median slope (`-0.000833 ms/click`) is 4.4× smaller in magnitude than the mean (`-0.003666`), and a single whale/date (`SOPH` / `2015-04-10`, mean `-0.045547 ms/click` vs median `-0.002917 ms/click`) pulls the unweighted mean strongly negative. So the mean depends on a few stray clicks, in both directions.
5. **Codas labelled as another whale (`Focal == 0`): the mean slope is null and much noisier.** This group (`n = 2,336`) has `3.4×` larger per-coda slope SD (`0.210182` vs `0.061212 ms/click`) and its mean slope is null on all permutation tests (`p_perm_coda = 0.121`, `p_perm_date = 0.203`, `p_perm_whale = 0.204`). The group is not null by sign: here too more codas fall (1,218) than rise (1,061), see [section 9](#9-added-after-scoring-27-december-2026). So the fall is not specific to codas labelled as the wearer.

### Per-Date Breakdown (Test 1)

| Date | `Focal == 1` Codas | Mean Slope (ms/click) | Median Slope | `Focal == 0` Codas | `Focal == 0` Mean Slope |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 85 | -0.007218 | -0.002500 | 88 | -0.025454 |
| 2014-04-24 | 29 | -0.013395 | -0.000833 | 22 | -0.002992 |
| 2014-04-29 | 113 | -0.007510 | -0.000833 | 76 | -0.017807 |
| 2015-03-02 | 407 | +0.000256 | -0.000833 | 854 | -0.003420 |
| 2015-03-19 | 100 | +0.000560 | -0.000833 | 153 | -0.021945 |
| 2015-03-26 | 199 | -0.004227 | -0.000833 | 228 | -0.017870 |
| 2015-03-31 | 182 | -0.002057 | -0.001667 | 446 | +0.000521 |
| 2015-04-01 | 110 | +0.001035 | -0.000624 | 137 | -0.002415 |
| 2015-04-07 | 15 | -0.006078 | -0.005833 | 29 | -0.008597 |
| 2015-04-10 | 80 | -0.028289 | -0.002500 | 140 | +0.013086 |
| 2016-04-12 | 47 | -0.001416 | +0.000000 | 79 | -0.039314 |
| 2016-04-24 | 7 | +0.001143 | +0.000000 | 38 | +0.020134 |
| 2016-05-12 | 31 | -0.000872 | -0.000833 | 21 | -0.025839 |
| 2016-05-13 | 17 | +0.001110 | +0.000000 | 25 | +0.041940 |

### Per-Tag-Wearer Breakdown (Test 1)

| Tag-Wearer `Name` | `Focal == 1` Codas | Mean Slope (ms/click) | Median Slope | `Focal == 0` Codas (as listener tag) | `Focal == 0` Mean Slope |
| --- | ---: | ---: | ---: | ---: | ---: |
| `ATWOOD` | 407 | +0.000256 | -0.000833 | 854 | -0.003420 |
| `FORK` | 309 | -0.003257 | -0.000833 | 595 | -0.005495 |
| `FRUIT` | 50 | -0.018481 | -0.003333 | 55 | -0.032303 |
| `JOCASTA` | 59 | -0.001745 | -0.000833 | 43 | -0.014150 |
| `LADYO` | 7 | +0.001143 | +0.000000 | 38 | +0.020134 |
| `LAIUS` | 42 | -0.000146 | -0.000800 | 47 | +0.015562 |
| `NALGENE` | 8 | -0.011001 | -0.000417 | 5 | -0.114489 |
| `PINCHY` | 142 | -0.002360 | -0.001667 | 191 | -0.015170 |
| `SALLY` | 59 | +0.000338 | -0.000833 | 36 | -0.031088 |
| `SAM` | 54 | +0.005728 | -0.000417 | 74 | -0.006267 |
| `SOPH` | 56 | -0.045547 | -0.002917 | 118 | +0.018213 |
| `SOURSOP` | 35 | +0.008871 | +0.001667 | 33 | -0.014040 |
| `TBB` | 125 | -0.009242 | -0.001667 | 132 | -0.002655 |
| `TWEAK` | 22 | +0.012269 | -0.000833 | 36 | -0.012796 |
| `UNID` | 47 | -0.001416 | +0.000000 | 79 | -0.039314 |

## 4. Test 2a: Speed–Stability Within `(Name, Date, nClicks)`

Pace predictor is `x = mean(ln ICI)` (smaller = faster click production). Positive `r` means slower codas have larger IPI dispersion; negative `r` means faster codas have larger IPI dispersion. Cells require `>= 5` eligible codas and non-zero sample variance in both `x` and dispersion.

| Subset & Metric | Cells | Codas | Dates | Pooled `r` (`p_perm`) | Equal-Cell `r` (`p_perm`) | Equal-Cell Spearman `rho` | Equal-Date `r` [95% Boot CI] (`p_perm`) | LODO `r` Range | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `Focal == 1` · `MAD(IPI)` (primary) | 36 | 1,302 | 14 | +0.021638 (0.142) | +0.109065 (0.032) | +0.053073 | +0.086716 [-0.023336, +0.183697] (0.123) | [+0.056573, +0.119326] | **NULL** |
| `Focal == 1` · `CV(IPI)` (secondary) | 36 | 1,302 | 14 | +0.017187 (0.492) | +0.183859 (0.001) | +0.141505 | +0.159399 [+0.074298, +0.240338] (0.007) | [+0.136497, +0.184563] | **NULL** |
| `Focal == 0` · `MAD(IPI)` (secondary) | 47 | 2,143 | 14 | -0.008111 (0.691) | +0.063045 (0.206) | +0.077572 | +0.005849 [-0.146281, +0.142731] (0.924) | [-0.018596, +0.054105] | **—** |
| `Focal == 0` · `CV(IPI)` (secondary) | 47 | 2,143 | 14 | +0.020920 (0.312) | +0.095445 (0.045) | +0.027798 | +0.046265 [-0.067738, +0.152642] (0.386) | [+0.020345, +0.081862] | **—** |

- **Interpretation:** Primary `Focal == 1` `MAD(IPI)` is **`NULL`** by the pooled p (`pooled r = +0.021638`, `p = 0.142`; `equal-date r = +0.086716`, 95% CI `[-0.023336, +0.183697]`, `p = 0.123`). With every cell alike it is `r = +0.109065`, `p = 0.032`. Secondary `Focal == 1` `CV(IPI)` is also **`NULL`** by the pooled p (`pooled r = +0.017187`, `p = 0.492`), although averages with every cell or date alike are positive (`equal-cell r = +0.183859`, `p = 0.001`; `equal-date r = +0.159399`, 95% CI `[+0.074298, +0.240338]`, `12/14` dates positive). The plan did not say which p decides. With the equal-date p this would read `SUPPORTED`. Note that a positive sign would mean *slower* (not faster) codas have slightly higher `CV(IPI)` in smaller cells — the opposite of short-ICI reverberation bleed — and does not survive variance-weighted pooling across cells.

## 5. Test 2b: Matched `Focal == 1` vs `Focal == 0` Precision Within `(Tag, Date, nClicks)`

Negative `Delta` means codas labelled as the wearer (`Focal == 1`) have **lower** within-coda IPI dispersion than codas labelled as another whale (`Focal == 0`) recorded on the same tag, date, and click count.

| Contrast (`Focal == 1` minus `Focal == 0`) | Strata | `F1` / `F0` Codas | Dates | Mean `F1` / `F0` | Median `F1` / `F0` | `Delta_wt` (`p_perm`) | `Delta_date` [95% Boot CI] (`p_perm`) | Strata `<0` / Dates `<0` | LODO Range | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `MAD(IPI)` all eligible (primary) | 47 | 1,310 / 2,056 | 13 | 0.011105 / 0.045373 | 0.008333 / 0.016667 | -0.032665 (0.001) | -0.023322 [-0.035340, -0.011584] (0.001) | 42/47 / 12/13 | [-0.026331, -0.020266] | **SUPPORTED** |
| `CV(IPI)` all eligible (secondary) | 47 | 1,310 / 2,056 | 13 | 0.015109 / 0.084070 | 0.003110 / 0.010570 | -0.067029 (0.001) | -0.046887 [-0.067060, -0.026735] (0.001) | 43/47 / 12/13 | [-0.052299, -0.042372] | **SUPPORTED** |
| `MAD(IPI)` look-alike rows out | 38 | 908 / 1,465 | 12 | 0.011704 / 0.053640 | 0.008333 / 0.016667 | -0.039549 (0.001) | -0.027009 [-0.040236, -0.014475] (0.001) | 35/38 / 11/12 | [-0.030292, -0.024010] | **sensitivity** |
| `CV(IPI)` look-alike rows out | 38 | 908 / 1,465 | 12 | 0.014909 / 0.094518 | 0.002776 / 0.012138 | -0.077505 (0.001) | -0.054832 [-0.078860, -0.032200] (0.001) | 34/38 / 12/12 | [-0.059552, -0.047330] | **sensitivity** |

- **Interpretation (`SUPPORTED`):** Codas labelled as the wearer (`Focal == 1`) show roughly **4.1× lower mean `MAD(IPI)`** (`0.011105` vs `0.045373 ms`; 2.0× lower median `0.008333` vs `0.016667 ms`) and **5.6× lower mean `CV(IPI)`** (`0.015109` vs `0.084070`) than matched codas labelled as another whale (`Focal == 0`) on the same `(Tag, Date, nClicks)`. The direction holds in `42/47` strata and `12/13` dates (`p_perm = 0.001` across all weighting schemes; LODO stays strictly negative). Leaving out look-alike rows (`38` strata, `12` dates) slightly strengthens the contrast (`MAD`: `Delta_wt = -0.039549 ms`, `Delta_date = -0.027009 ms`, `p = 0.001`; `CV`: `Delta_wt = -0.077505`, `12/12` dates `< 0`). This is consistent with a measurement effect: a near whale is measured better. It is not proof. The rivals are different codas and whales in the two groups, clicks entered in both rows where codas overlap (about one pair in five, [S19A](../../SOURCES.md#s19a-retagged-deployment)), and `Focal` labels that may have been given with the help of the IPI ([plan of the voice marker](../ipi-roles-plan.md)).

## 6. Test 2c: Matched Overlap vs Non-Overlap Precision Within `(Tag, Date, Focal, nClicks)`

Positive `Delta` means overlapping codas have **higher** within-coda IPI dispersion than non-overlapping codas in the same `(Tag, Date, Focal, nClicks)` stratum.

| Contrast (`overlap` minus `non_overlap`) | Strata | Ov / Non-Ov Codas | Dates | Mean Ov / Non-Ov | `Delta_wt` (`p_perm`) | `Delta_date` [95% Boot CI] (`p_perm`) | Strata `>0` / Dates `>0` | LODO Range | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Primary `overlap_pair` vs `non_overlap_pair` · `MAD(IPI)` | 21 | 283 / 366 | 12 | 0.007315 / 0.004848 | +0.002575 (0.001) | +0.000624 [-0.004388, +0.004704] (0.864) | 15/21 / 9/12 | [-0.000456, +0.002827] | **NULL** |
| Primary `overlap_pair` vs `non_overlap_pair` · `CV(IPI)` | 21 | 283 / 366 | 12 | 0.017458 / 0.007995 | +0.010435 (0.026) | +0.012382 [+0.000841, +0.026227] (0.023) | 12/21 / 6/12 | [+0.008127, +0.014258] | **MIXED** |
| All `overlap` + `reverse_overlap` vs `non_overlap` · `MAD(IPI)` | 41 | 556 / 722 | 13 | 0.032290 / 0.022056 | +0.007779 (0.117) | +0.002553 [-0.004891, +0.008954] (0.348) | 28/41 / 9/13 | [+0.001036, +0.005171] | **secondary** |
| All `overlap` + `reverse_overlap` vs `non_overlap` · `CV(IPI)` | 41 | 556 / 722 | 13 | 0.072400 / 0.045152 | +0.026182 (0.001) | +0.020340 [+0.009426, +0.031957] (0.001) | 26/41 / 11/13 | [+0.016614, +0.022708] | **secondary** |

- **Data-structure note:** In `S19A`, `pair_category` labels `"overlap_pair"` and `"non_overlap_pair"` appear exclusively on `Focal == 1` rows (`0` matched `Focal == 0` strata), while `"reverse_overlap_pair"` and `"reverse_non_overlap_pair"` appear on `Focal == 0` rows. So the `Focal == 1` subset of the plan is the primary run itself (`21` strata, `12` dates) and the `Focal == 0` subset has no strata. Both were removed from the table and from `results.json` on 27 December 2026.
- **Interpretation:** On primary `MAD(IPI)`, the overlap contrast is **`NULL`**: although harmonic-weighted `Delta_wt = +0.002575 ms` has `p_perm_weighted = 0.001`, the equal-date effect is tiny (`Delta_date = +0.000624 ms`, `p_perm_equal_date = 0.864`) and its cluster bootstrap 95% CI `[-0.004388, +0.004704]` straddles `0`. On `CV(IPI)`, primary is **`MIXED`** (`Delta_wt = +0.010435`, `p = 0.026`, `Delta_date = +0.012382`, CI `[+0.000841, +0.026227]`), and pooling `reverse_*` pairs (`41` strata, `13` dates) yields a stronger tail-sensitive `CV(IPI)` increase (`Delta_wt = +0.026182`, `Delta_date = +0.020340`, CI `[+0.009426, +0.031957]`, `p = 0.001`, `11/13` dates `> 0`). This pattern (small/null `MAD` shift paired with larger `CV` shift) is consistent with occasional single-click IPI estimation outliers during acoustic overlap inflating sample SD more than the robust median absolute deviation. A rival is a click entered in both overlapping rows, which [S19A](../../SOURCES.md#s19a-retagged-deployment) has in about one overlapping pair in five: a click of the other whale in the row would also raise the `CV`.

## 7. Honest Limitations & Next Steps

1. **The order of the IPI columns is not documented** as the checked order of the clicks ([T-1958](../../theories/failed/ipi-octave-recurrence.md#limits-and-next-evidence)). This is the main limit of Test 1.
   **Table-level automated IPIs only:** `S19A` provides automated per-click IPI estimates (`IPI1..IPI40`) without raw DTAG waveforms, click SNR, or 3D tag-orientation time series here. Any residual per-click slope or dispersion difference reflects the joint product of vocal production and automated IPI extraction under recording geometry/SNR.
2. **Familiar catalogue (`S19A`):** All 14 dates have been studied previously in this repository; this work is an exploratory within-catalogue characterization and cannot serve as a held-out or cross-ocean transfer claim.
3. **No receiver or meaning claim:** These analyses examine within-coda click-level acoustic dispersion and measurement precision only.
4. **Next step:** If per-click IPI drift is pursued further, test it on raw DTAG waveforms with click-level SNR and 3D orientation (pitch/roll/heading) controls on unseen multi-tag deployments; for downstream `S19A` IPI modeling, expect more scatter in the IPIs of `Focal == 0` codas (their `MAD` is 2.0 times as large by the median and 4.1 times by the mean).

## 8. Exact Replay Commands

Keep `S19A` outside the repository checkout (let `$D` point to the inputs directory):

```sh
python3 -I experiments/within-coda-ipi-drift/score.py \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv" \
  --out experiments/within-coda-ipi-drift/results.json

python3 -I experiments/within-coda-ipi-drift/check.py \
  --s19a "$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
```

## 9. Added after scoring, 27 December 2026

None of this is in the plan. It answers the review. All values are in `added_after_scoring` of [`results.json`](results.json).

**Prior work.** The plan says that no one had tested the IPI from click to click. That is wrong. [T-295](../../theories/current/ntp-rangefinder-controls.md) measured last minus first IPI in 1,421 codas (median `-0.0083 ms`, `p = 5e-13`) and on both tags of 375 shared codas. [T03](../../theories/current/closing-voice.md#why-this-does-not-settle-the-question) gave the gap in scatter of Test 2b (median spread `0.009` against `0.028 ms`). Tests 1 and 2b are rechecks.

**Signs of the slope.** A slope within `0.00001 ms/click` of 0 counts as none, because the table is rounded at the sixth or seventh decimal. Section 3 counts such rounding as a slope (`806 / 527 / 89`).

| Codas | Falls | Rises | None |
| --- | ---: | ---: | ---: |
| `Focal == 1` | 801 | 514 | 107 |
| 3 or 4 clicks | 31 | 18 | 4 |
| 5 clicks | 633 | 426 | 93 |
| 6 clicks or more | 137 | 70 | 10 |
| interior clicks only | 662 | 439 | 268 |
| `Focal == 0` | 1,218 | 1,061 | 57 |

One test, on the first row: falls minus rises against 999 random orders inside each coda (seed `20261235`), `p = 0.001`. More codas fall than rise on 11 of 14 dates. The median of last minus first is `-0.008333 ms`, as in T-295.

**Without far clicks.** Leaving out the 342 clicks that lie `0.05 ms` or more from the median of their coda (1,386 `Focal == 1` codas stay): coda mean `-0.001033 ms/click` (`p = 0.001`), equal-date `-0.001200` (`p = 0.001`, 95% CI `[-0.002136, -0.000501]`), equal-whale `-0.000975` (`p = 0.005`, 95% CI `[-0.001430, -0.000505]`). This is below the `0.002 ms/click` of the plan.

**Copies by the list.** The look-alike rule finds 2,081 pairs. Only 406 are among the 461 pairs of [`coda-pairs.csv`](../../tools/coda-pairs.md), which were found by time. It takes out 212 rows that are not listed and misses 70 that are. With all rows of listed pairs out:

| Test | Size | Result |
| --- | --- | --- |
| 1, `Focal == 1` | 1,097 codas, 14 dates | equal-date `-0.005414 ms/click`, `p = 0.017`, 95% CI `[-0.009634, -0.002168]`; coda mean `-0.004096`, `p = 0.031`; equal-whale `-0.005068`, `p = 0.100` |
| 2b, `MAD` | 37 strata, 12 dates | `Delta_wt = -0.036626 ms`, `p = 0.001`; `Delta_date = -0.022766`, 95% CI `[-0.036080, -0.010624]` |
| 2b, `CV` | 37 strata, 12 dates | `Delta_wt = -0.071642`, `p = 0.001`; `Delta_date = -0.048157`, 95% CI `[-0.074077, -0.024281]` |

**Choices made in the program, not in the plan.** Test 1 reads `NULL` only if the coda p and the date p are both 0.05 or more. By the whale p (`0.159`) it would read `NULL`. Test 2 takes the pooled or weighted p. With the equal-date p only one verdict changes: 2a `CV` from `NULL` to `SUPPORTED`. `Delta_date` weights the strata inside a date by their harmonic size. With all strata of a date alike:

| Contrast | `Delta_date` | 95% CI | `p` (equal-date) |
| --- | ---: | --- | ---: |
| 2b `MAD` | -0.031370 | [-0.053571, -0.014287] | 0.002 |
| 2b `CV` | -0.048377 | [-0.064291, -0.032028] | 0.001 |
| 2c `MAD` | +0.000247 | [-0.004675, +0.004235] | 0.941 |
| 2c `CV` | +0.009111 | [-0.002182, +0.021860] | 0.087 |

So 2c `CV` would read `NULL` instead of `MIXED`.

**One coda, two labels.** In 213 listed pairs one tag has `Focal == 1` and the other `Focal == 0`. `MAD` on the `Focal == 1` tag is lower in 120, higher in 39 and equal in 54. `CV` is lower in 166 and higher in 47.

| Date | `MAD` lower | Higher | Equal |
| --- | ---: | ---: | ---: |
| 2014-04-29 | 28 | 4 | 6 |
| 2015-03-19 | 8 | 1 | 1 |
| 2015-03-31 | 50 | 22 | 31 |
| 2015-04-01 | 34 | 12 | 16 |

Here both sides are the same coda, so different codas or whales do not make this gap. It cannot tell a better measurement of a near whale from a `Focal` label that was given with the help of the IPI.
