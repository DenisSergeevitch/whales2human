# Structural Audit, T-5076 / W01 Transfer, and Synthetic Filter Null on OpenWhale Coda Library v1

- **Verdicts (frozen before scoring in [plan.md](plan.md)):**
  - **`HYGIENE_VERDICT = MATERIAL_CONCENTRATION_AND_ARTIFACTS`**
  - **`T5076_VERDICT = FILTER_CONFOUNDED`**
  - **`W01_VERDICT = UNDERPOWERED`**
  - **`OVERALL_VERDICT = FILTER_CONFOUNDED`**
- **Framing:** Exploratory structural and transfer audit of OpenWhale Coda Library v1 ([PR #5634](https://github.com/DenisSergeevitch/whales2human/pull/5634), revision `c1c4d3a796f801c2a478df1eff87da6c0a18c134`). Keeps the 85 expert-aligned Dominica rows (`expert.csv`) strictly separate from the 2,906 machine detections (`candidates.csv`). Makes **zero** translation, semantic, caller-identity, or biological-replication claims, and leaves every discovery-table row and progress bar unchanged.
- **Files:** [plan.md](plan.md) (frozen before scoring, unchanged since commit `a761522643`), [analyze.py](analyze.py) (primary scorer), [recount.py](recount.py) (independent verifier, zero shared imports, `186 / 186` data lines verified), [summary.txt](summary.txt) (full machine-readable output).
- **Pinned external inputs (never committed to Git; fetched via [openwhale.py](../../tools/coda-library/openwhale.py)):**
  - `expert.csv`: `39,731` bytes, SHA-256 `f04990179fdc7a223f92126f06fd890723385af310ca9d84881e0d4b80f37143` (`85` rows).
  - `candidates.csv`: `1,750,393` bytes, SHA-256 `0e4746bcbe43fe72223e57e7db46643cbf7da5f1e4c625e9835d7dde8171afc1` (`2,906` rows).
  - Checked against [tools/known-faults.csv](../../tools/known-faults.csv) (`sha256: 5623f18ec56dea2cff0082851dd6a1e25cb30c48bc6730cbcb64ba75ce413361`) and [WIL2020-371.csv.gz](../whale-minutes/recordings/WIL2020-371.csv.gz).

---

## Executive Summary

1. **Catalogue structure shows substantial regularity, concentration, candidate overlaps, and conservative known-fault flags (`MATERIAL_CONCENTRATION_AND_ARTIFACTS`).**
   - `candidates.csv` mixes **33 distinct `detector_version` strings** across 7 `method` labels and 6 NOAA archives (`2,906` rows, `377` recordings, `331` dates, `20` places, `25` recorders).
   - **Nearly a quarter of all candidates are ultra-regular:** **`701 / 2,906` rows (`24.12%`)** have population gap `CV < 5%` (`600` under sample `CV < 5%`, `846` under `6.5%`), including **`442 / 1,065` (`41.50%`) of `trust=likely, level=B`** rows (`75/76` in `pacific_repeat v1` and `63/72` in `reef_cadence v1`). By contrast, **`0 / 85` (`0.00%`)** of the expert-aligned Dominica rows in `expert.csv` have `CV < 5%`.
   - **55 within-recording interval-overlap pairs (`66` rows, `2.27%`)** form `24` overlap clusters (max size `6`), removing `42` **candidate overlaps / putative duplicates** under deterministic deduplication. Only `18 / 55` overlap pairs share any click within `<= 5 ms` (`0` nested pairs; `28` same-detector and `27` cross-detector), so interval overlap mixes duplicate proposals with potentially distinct adjacent bursts. In `expert.csv`, one clip (`dswp_106`) contains two overlapping rows (`coda-49580121ab` and `coda-4017441977`, zero clicks within `5 ms`, inferred clip alignment), which does not by itself prove two simultaneous calls.
   - **35 rows are flagged by the conservative known-faults screen (two distinct tiers):** **`23` rows** come from 10 kHz `PHR_A_05` files flagged under `islands-dropouts` (including `trust=likely, level=C` row `coda-e85a45d44f` on `PHR_A_05_111007_200000`), and **`12` rows** come from a date-range flag on 5 AEON `WIL2020-371` files (`2021-03-16`: `1`, `2021-05-18`: `9`, `2021-07-04`: `2`). Direct cross-check against [WIL2020-371.csv.gz](../whale-minutes/recordings/WIL2020-371.csv.gz) shows that only `234 / 645` recordings in the `2021-01-09` through `2021-07-21` window exceed `-40 dB`, the two 4 July files measure `-77.4 dB` and `-83.4 dB`, and the other three files are absent from that recordings table, so **none of the 5 `WIL2020-371` files is confirmed defective by that source**. Keeping those `WIL2020-371` rows (`cand_clean_keep_wil2020`, `1,737` rows, `1,621` eligible) leaves every `T-5076` and `W01` result virtually identical (`r = +0.5155` vs `+0.5156`, `R^2_LODO = +0.3027` vs `+0.3029`, `W01` eligible = `21`). (`0` known-fault flags in `expert.csv`.)
   - **Extreme concentration:** 100% of `trust=likely` (`1,286` rows) sit in just 3 sites (Pearl and Hermes Reef `791` = `61.51%`, Saipan `332` = `25.82%`, Gulf of Mexico `163` = `12.68%`). Just two PHR recordings (`PHR_A_04_110617_141230` with `338` rows and `PHR_A_04_110618_123345` with `274` rows) supply **`612` rows (`21.06%` of all candidates, `499` = `38.80%` of `trust=likely`)**, and one date (`2011-06-18`) holds `614` rows (`21.13%`).
2. **`T-5076` passes every hygiene subset on `candidates.csv`, but the synthetic `find_groups.py` filter null reaches `r = +0.4978` (`FILTER_CONFOUNDED`).**
   - After deduplication and removal of `CV < 5%`, top-2 PHR recordings, and all `35` known-fault-flagged rows (`cand_clean`, `1,613` eligible rows, `1,281` in-cell codas across `93` contributing dates), `T-5076` yields `r = +0.5156` (95% date-cluster bootstrap CI `[+0.3388, +0.6239]`, `p_perm = 0.0005`, `R^2_LODO = +0.3029`), surviving leave-largest-date-out (`r = +0.5083`), keeping `WIL2020-371` (`r = +0.5155`), and holding in both `trust=likely_clean` (`r = +0.5164`) and `trust=weak_clean` (`r = +0.4974`).
   - **However**, passing purely structureless i.i.d. gaps (true `r = 0`, unfiltered baselines `-0.0366` to `+0.0118`) through the exact [find_groups.py](../../tools/coda-library/find_groups.py) `uneven()` screen produces **`r = +0.4978` (`[+0.4749, +0.5196]`, `R^2_LODO = +0.2470`, `p_perm = 0.0005`)** on broad log-uniform gaps (`D1_uneven`), **`r = +0.3638` (`R^2_LODO = +0.1313`)** on a wide segmented stationary stream (`D3_uneven`, clearing both published `T-5076` bars from zero-coupling noise), and **`r = +0.1773`** (`D5_uneven`) to **`+0.2777`** (`D5_ratio_26_only`, `R^2_LODO = +0.0750`) on empirical-marginal i.i.d. draws.
   - **Interpreting the `96.55%` ratio honestly:** The frozen verdict metric `mech_share_clean = r(D1_uneven) / r(cand_clean) = 0.9655` (and `0.8622` relative to `cand_clean_uneven_pass`'s `+0.5773`) is a **ratio of two correlations computed on different samples**, not a direct estimate of the true artifact share inside `candidates.csv`. As [FINDING.md](../../tools/coda-library/FINDING.md) notes, `find_groups.py` is a simplified demonstration, and there is no confirmation that its exact rule generated all 33 `detector_version` strings.
   - **Clause-by-clause sensitivity ablations (`D5`):** On empirical-marginal i.i.d. draws, `D5_cv_065_only` (`CV_pop >= 0.065` alone) yields `r = -0.0074` (95% CI `[-0.0561, +0.0523]`, `p = 0.7545`, consistent with no strong positive bias from the CV floor alone, without proving an exact zero). By contrast, `D5_ratio_26_only` (`max(gap) < 2.6 * min(gap)` alone, a condition satisfied by `2,575 / 2,906` = `88.61%` of `candidates.csv`) yields `r = +0.2777` (`R^2_LODO = +0.0750`, `p = 0.0005`), echoing the ratio-truncation effect documented in [T-1427](../../theories/current/weber-openwhale-audit.md) (whose tighter `max <= 1.45 * min` bound yields `r = +0.8783`, `R^2_LODO = +0.7748` in `D5_ratio_145_weber`). Consistent with detector heterogeneity, `CodaSeg-v1.4-two-strengths` (`0/54` rows passing `find_groups_full`) yields `r = -0.1017` (`p = 0.7605`, `R^2_LODO = -0.3165`).
3. **`W01` cannot be tested on OpenWhale v1 (`UNDERPOWERED`), and raw hit rates (`92.3%`) match memoryless 12-click-capped noise (`90.7%` to `92.4%`).**
   - In `expert.csv`, only `3/85` rows have `>= 9` clicks and `0/3` issue a forecast.
   - In `candidates.csv`, `2,507/2,906` rows have `< 9` clicks and `353/399` (`88.5%`) of `>= 9`-click rows fail `W01`'s `30-60 ms` opening screen because `pace > 60 ms`. Only `21` rows qualify (identical across `cand_raw`, `cand_clean`, and `cand_clean_keep_wil2020`), yielding `13` forecasts across `11` dates (`12/13 = 92.31%` raw hits, `10/13` arithmetically unmissable in `<= 11`-click rows, `0` triggering at click `>= 12`) and **only `1` matched forecast on `1` date (`1/1 vs 1.00`)**.
   - Even the secondary pace-adapted diagnostic (`W01_rel2x`) produces `50/52` raw hits (`47/52` unmissable `<= 11` clicks) and `12/12 vs 12.00` (`+0.00%` excess) on both `cand_clean` and `cand_clean_keep_wil2020`.
   - Module D (`D6`) confirms that capping a 100% memoryless stationary click stream at `<= 12` clicks lifts raw `W01` hit rate from `22.21%` (`D6a_stream_uncapped`) to `90.72%` (`D6b_stream_cap12`) and `92.31%` (`D6c_stream_uneven`), matching the observed `92.31%` without any biological ending structure.

---

## Module A: Structural Census and Data Hygiene

### Table 1: Volume, Candidate Overlaps, Regularity, Filter Compliance, and Conservative Known-Fault Flags

| Metric | `expert.csv` (Dominica S01/S07 reference) | `candidates.csv` (NOAA machine detections) |
| :--- | ---: | ---: |
| Total rows | `85` | `2,906` |
| Unique recordings / dates / places | `84` / `4` / `1` | `377` / `331` / `20` |
| Recorders / sources / methods / `detector_version` | `1` / `1` / `2` / `7` | `25` / `6` / `7` / `33` |
| `min(gap) < 15 ms` | `1` | `2` |
| `T-5076` eligible (`4..10` clicks, `min >= 15 ms`) | `84` | `2,264` |
| Rows with `>= 9` clicks / `>= 12` clicks | `3` / `0` | `399` / `35` |
| Overlap pairs / components / rows in overlap | `1` / `1` / `2` (`2.35%`) | `55` / `24` / `66` (`2.27%`) |
| Shared-click (`<= 5 ms`) / nested / cross-detector pairs | `0` / `0` / `1` | `18` / `0` / `27` (same-det: `28`) |
| Candidate overlaps removed by deterministic dedup (max comp size) | `1` (`2`) | `42` (`6`) |
| Exact timing copies `(date, clicks, gaps rounded 4 dp)` | `0` | `0` |
| Ultra-regular `CV_pop < 5%` (`CV_sample < 5%`) | `0` (`0.00%`) / `0` | **`701` (`24.12%`)** / `600` |
| Below `find_groups.py` CV floor (`CV_pop < 6.5%`) | `1` | `846` (`29.11%`) |
| `coda_rank.py` flags: `nearly_fixed_beat` / `grid_20ms_fit` | `0` / `0` | `0` / `2` |
| Pass `min >= 45 ms` / `max < 2.6 * min` / `med in [60, 220] ms` (float s) | `74` / `72` / `35` | `2,797` / `2,575` (`88.61%`) / `2,626` |
| Pass `step2 >= 6 ms` / full `find_groups.py` timing (float s) | `85` / `29` (`34.12%`) | `2,274` / `1,118` (`38.47%`) |
| Alternative 10 kHz integer-sample grid (`min >= 450` / `step2 >= 60` / full) | - | `2,798` / `2,276` / `1,119` (`+1`: `coda-81b0eb0449`) |
| Flagged by conservative known-faults screen (`tools/known-faults.csv`) | `0` (`0` mismatch, `0` flat-top) | **`35`** (`23` `islands-dropouts`, `12` `WIL2020-371` date-range) |

### Table 2A: Standalone `trust`, Standalone `level`, `trust x level`, and `source` Census (`candidates.csv`)

| Dimension / Stratum | Rows | `trust=likely` | Dates | `CV_pop < 5%` | `find_groups_full` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `trust=weak` (total) | `1,620` | `0` | `319` | `197` (`12.16%`) | `592` |
| `trust=likely` (total) | `1,286` | `1,286` | `35` | `504` (`39.19%`) | `526` |
| `level=B` (total) | `1,065` | `1,065` | `29` | `442` (`41.50%`) | `437` |
| `level=C` (total) | `678` | `188` | `37` | `117` (`17.26%`) | `362` |
| `level=D` (total) | `1,163` | `33` | `310` | `142` (`12.21%`) | `319` |
| `trust=likely`, `level=B` | `1,065` | `1,065` | - | `442` (`41.50%`) | `437` |
| `trust=likely`, `level=C` | `188` | `188` | - | `61` (`32.45%`) | `81` |
| `trust=likely`, `level=D` | `33` | `33` | - | `1` (`3.03%`) | `8` |
| `trust=weak`, `level=C` | `490` | `0` | - | `56` (`11.43%`) | `281` |
| `trust=weak`, `level=D` | `1,130` | `0` | - | `141` (`12.48%`) | `311` |
| Source `PIFSC` | `2,285` | `1,123` | `267` | `668` | - |
| Source `BOEM` (Gulf of Mexico) | `326` | `163` | `3` | `6` | - |
| Source `ADEON` | `139` | `0` | `43` | `16` | - |
| Source `SANCTSOUND` | `94` | `0` | `15` | `5` | - |
| Source `SWFSC` | `49` | `0` | `2` | `2` | - |
| Source `AEON` | `13` | `0` | `4` | `4` | - |

### Table 2B: Complete `method` Census (all 7 values in `candidates.csv`)

| `method` | Rows | `trust=likely` | Dates | `CV_pop < 5%` | `find_groups_full` |
| :--- | ---: | ---: | ---: | ---: | ---: |
| `peaks in 1.8-4.8 kHz` | `1,989` | `675` | `309` | `449` | `763` |
| `peaks in 2-10 kHz` | `312` | `149` | `3` | `5` | `190` |
| `PIPAN high-band peaks, local waveform checked` | `263` | `263` | `19` | `148` | `101` |
| `PIPAN spectral template ranked peaks, local waveform checked` | `171` | `171` | `3` | `91` | `42` |
| `detector` | `143` | `0` | `17` | `7` | `1` |
| `CodaSeg clicks` | `14` | `14` | `1` | `1` | `7` |
| `PIPAN broadband contrast peaks, local waveform checked` | `14` | `14` | `1` | `0` | `14` |

### Table 2C: Top-10 Places, Top-10 Recordings, and Top-10 Dates (`candidates.csv`)

| Rank | Top-10 Places (`rows / likely / dates / CV<5%`) | Top-10 Recordings (`rows / likely / CV<5%`) | Top-10 Dates (`rows / likely / recs / CV<5%`) |
| ---: | :--- | :--- | :--- |
| `1` | `Pearl and Hermes Reef` (`1,122 / 791 / 60 / 371`) | `PHR_A_04_110617_141230` (`338 / 329 / 108`) | `2011-06-18` (`614 / 501 / 3 / 199`) |
| `2` | `Saipan` (`845 / 332 / 106 / 268`) | `PHR_A_04_110618_123345` (`274 / 170 / 90`) | `2018-02-26` (`223 / 116 / 1 / 17`) |
| `3` | `Gulf of Mexico` (`326 / 163 / 3 / 6`) | `Saipan_A_08_180225_212130_df20` (`224 / 116 / 17`) | `2019-08-10` (`174 / 115 / 4 / 6`) |
| `4` | `Ladd Seamount, Hawaii` (`105 / 0 / 13 / 5`) | `dep03_s3_20190515T061311` (`120 / 30 / 0`) | `2019-05-15` (`151 / 48 / 5 / 0`) |
| `5` | `Wake` (`96 / 0 / 33 / 4`) | `PHR_A_04_110706_013000` (`115 / 71 / 2`) | `2011-07-06` (`125 / 80 / 2 / 6`) |
| `6` | `US East Coast (Hatteras)` (`92 / 0 / 31 / 10`) | `dep03_s6_20190810T015712` (`108 / 61 / 3`) | `2011-06-19` (`91 / 81 / 1 / 63`) |
| `7` | `Papahanaumokuakea (SanctSound PM05)` (`67 / 0 / 4 / 2`) | `PHR_A_04_110618_183345` (`93 / 83 / 64`) | `2017-03-20` (`71 / 0 / 5 / 29`) |
| `8` | `US West Coast` (`49 / 0 / 2 / 2`) | `Saipan_A_08_180316_023615_df20` (`59 / 47 / 39`) | `2018-03-17` (`59 / 47 / 1 / 39`) |
| `9` | `US East Coast (Jacksonville)` (`35 / 0 / 8 / 5`) | `Saipan_A_06_150905_190930` (`56 / 40 / 42`) | `2015-09-06` (`56 / 40 / 1 / 42`) |
| `10` | `Cross Seamount, Hawaii` (`28 / 0 / 5 / 1`) | `PHR_A_04_110705_030845` (`42 / 36 / 13`) | `2018-11-30` (`47 / 0 / 3 / 2`) |

- **`trust=likely` site concentration (`1,286` rows total):** Pearl and Hermes Reef `791` (`61.51%`), Saipan `332` (`25.82%`), Gulf of Mexico `163` (`12.68%`); all other 17 sites have `0` `trust=likely` rows. Top-2 PHR recordings supply `612 / 2,906` (`21.06%`) of all candidates and `499 / 1,286` (`38.80%`) of `trust=likely`.
- **Concrete counterexamples and known-fault verification:**
  - *10 kHz `PHR_A_05` dropout flags (`23` rows):* all 23 sit on 10 kHz `PHR_A_05` files (`PHR_A_05_111229_162400`: 10 rows; `PHR_A_05_111023_134515`: 7 rows; `PHR_A_05_111231_040915`: 2 rows; plus 1 each on `111007`, `111116`, `111117`, `111214`), including `trust=likely, level=C` row `coda-e85a45d44f`.
  - *`WIL2020-371` date-range flags (`12` rows across 5 AEON files):* `2021-03-16` (`1` row on `WIL2020-371_210316_051102`), `2021-05-18` (`9` rows on `021103` and `041102`), and `2021-07-04` (`2` rows on `002101` and `032103`). In [WIL2020-371.csv.gz](../whale-minutes/recordings/WIL2020-371.csv.gz), `234 / 645` recordings between `2021-01-09` and `2021-07-21` exceed `-40 dB`; direct lookup matches only the two 4 July files, which read `-77.4 dB` and `-83.4 dB` (quiet, not dead), while the other three files are absent from that recordings table. Thus `0 / 5` files are confirmed defective by that source, and Table 3 / Table 5 include the `cand_clean_keep_wil2020` sensitivity retaining those rows.
  - *Multi-detector overlap clusters:* two size-6 clusters in `SanctSound_PM05_01_671125544_200609042359` (`448.39..450+ s` and `591.22..592+ s`) split the same 1 to 2 s stretches across `CodaSeg-v1.4-two-strengths` and `mined letters v2, 5+ sure clicks`.

---

## Module B: `T-5076` Transfer (`ln(ICI_1)` vs `ln(Dur_rem)`)

Benchmark bars from `T-5076` / `T-5492`: `r >= +0.3302`, `R^2_LODO >= +0.0493`, `>= 8` contributing dates, `>= 300` in-cell codas.

### Table 3: Core Ablation Ladder, `WIL2020-371` Sensitivity, Trust, Source, and `uneven()` Stratification

| Subset | `n_elig` | Contrib dates | In-cell codas | Primary `r` (95% date-boot CI) | `p_perm` | `R^2_LODO` | `R^2_within` | `r_uncond` | `R^2_uncond` | `r(x, ln m)` |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `expert_raw` (Dominica ref) | `84` | `3` | `82` | `+0.7090` `[-0.7973, +0.9854]` | `0.0005` | `+0.5267` | `+0.2450` | `+0.7884` | `+0.5714` | `-0.5823` |
| `expert_dedup` | `83` | `3` | `81` | `+0.7089` `[-0.7973, +0.9854]` | `0.0005` | `+0.5250` | `+0.2448` | `+0.7881` | `+0.5708` | `-0.5815` |
| `cand_raw` | `2,264` | `110` | `1,896` | `+0.4399` `[+0.2783, +0.5992]` | `0.0005` | `+0.2808` | `+0.1538` | `+0.2115` | `+0.0764` | `-0.1082` |
| `cand_dedup` | `2,240` | `110` | `1,870` | `+0.4705` `[+0.3341, +0.6173]` | `0.0005` | `+0.2959` | `+0.1727` | `+0.2350` | `+0.0840` | `-0.0999` |
| `cand_dedup_no_cv5` | `1,988` | `97` | `1,646` | `+0.4462` `[+0.3021, +0.6033]` | `0.0005` | `+0.2668` | `+0.1455` | `+0.2252` | `+0.0811` | `-0.0861` |
| `cand_dedup_no_top2phr` | `1,886` | `109` | `1,515` | `+0.5391` `[+0.3833, +0.6401]` | `0.0005` | `+0.3359` | `+0.2793` | `+0.2570` | `+0.1223` | `-0.1783` |
| **`cand_clean` (primary)** | **`1,613`** | **`93`** | **`1,281`** | **`+0.5156` `[+0.3388, +0.6239]`** | **`0.0005`** | **`+0.3029`** | **`+0.2509`** | **`+0.2463`** | **`+0.1175`** | **`-0.1719`** |
| `cand_clean_keep_wil2020` | `1,621` | `94` | `1,283` | `+0.5155` `[+0.3435, +0.6237]` | `0.0005` | `+0.3027` | `+0.2508` | `+0.2446` | `+0.1164` | `-0.1722` |
| `cand_drop_all_ovl_clean` | `1,596` | `93` | `1,266` | `+0.5065` `[+0.3247, +0.6077]` | `0.0005` | `+0.2975` | `+0.2414` | `+0.2228` | `+0.1060` | `-0.1918` |
| `cand_clean` no top date (`2018-02-26`) | `1,412` | `92` | `1,080` | `+0.5083` `[+0.3108, +0.6293]` | `0.0005` | `+0.3240` | `+0.2397` | `+0.2548` | `+0.1245` | `-0.1813` |
| `trust_likely_clean` | `445` | `13` | `426` | `+0.5164` `[+0.4268, +0.7201]` | `0.0005` | `+0.4391` | `+0.2607` | `+0.3549` | `+0.2701` | `-0.0632` |
| `trust_weak_clean` | `1,168` | `89` | `836` | `+0.4974` `[+0.3044, +0.6613]` | `0.0005` | `+0.2918` | `+0.2271` | `+0.2166` | `+0.0917` | `-0.1914` |
| `cand_clean_uneven_pass` | `770` | `43` | `615` | `+0.5773` `[+0.4212, +0.7454]` | `0.0005` | `+0.3256` | `+0.3247` | `+0.4161` | `+0.2402` | `-0.0626` |
| `cand_clean_uneven_fail` | `843` | `67` | `585` | `+0.4098` `[+0.1232, +0.5889]` | `0.0005` | `+0.2540` | `+0.1288` | `+0.1997` | `+0.0675` | `-0.1652` |
| `src_PIFSC_clean` | `1,124` | `76` | `860` | `+0.6082` `[+0.5114, +0.6899]` | `0.0005` | `+0.2142` | `+0.3655` | `+0.2032` | `+0.0410` | `-0.2452` |
| `src_BOEM_clean` | `310` | `2` | `307` | `+0.5764` `[+0.3053, +0.6379]` | `0.0005` | `+0.2627` | `+0.2828` | `+0.4419` | `+0.2423` | `+0.0626` |
| `src_ADEON_clean` | `114` | `10` | `66` | `+0.7018` `[+0.4310, +0.9539]` | `0.0005` | `+0.4074` | `+0.3555` | `+0.2791` | `+0.1618` | `-0.3426` |
| `src_SANCTSOUND_clean` | `37` | `4` | `21` | `+0.1124` `[-0.4359, +0.8700]` | `0.7290` | `-0.0320` | `-0.2275` | `+0.2025` | `+0.0316` | `-0.1584` |
| `src_SWFSC_clean` | `28` | `1` | `26` | `-0.4829` `[NA, NA]` | `0.0400` | `-4.3655` | `NA` | `-0.2840` | `-2.2057` | `-0.1477` |

### Table 4: Exact `detector_version` Heterogeneity on `cand_clean` (`>= 20` in-cell codas)

| `detector_version` | `n_elig` | Contrib dates | In-cell codas | Primary `r` (95% CI) | `p_perm` | `R^2_LODO` |
| :--- | ---: | ---: | ---: | :--- | ---: | ---: |
| `coda-like groups on 10 kHz sound (coda-ocean/calls/pacific_more.py)` | `374` | `15` | `339` | `+0.6733` `[+0.5790, +0.8211]` | `0.0005` | `+0.3910` |
| `wider call shape, read by pieces, coda-ocean/calls/sweep` | `445` | `46` | `261` | `+0.6640` `[+0.5081, +0.8043]` | `0.0005` | `+0.3959` |
| `coda-like groups (coda-ocean/calls/rank.py)` | `237` | `2` | `236` | `+0.6573` `[+0.2703, +0.7686]` | `0.0005` | `+0.1743` |
| `lone groups on 10 kHz sound (pacific-history)` | `63` | `6` | `49` | `+0.4737` `[+0.0928, +0.8048]` | `0.0090` | `+0.2022` |
| `coda-like groups, coda-ocean/calls/small` | `76` | `12` | `41` | `+0.2825` `[-0.0058, +0.6066]` | `0.2415` | `+0.4860` |
| `reef_ends v1` | `36` | `1` | `36` | `+0.2175` `[NA, NA]` | `0.2300` | `NA` |
| `open call shape, read by pieces, coda-ocean/calls/sweep` | `72` | `8` | `23` | `+0.8325` `[+0.4998, +0.9158]` | `0.0030` | `+0.0585` |
| `CodaSeg-v1.4-two-strengths` | `31` | `4` | `22` | `-0.1017` `[-0.6045, +0.1402]` | `0.7605` | `-0.3165` |

Two structural patterns stand out across detectors:
1. Removing `PHR_A_04_110617_141230` and `PHR_A_04_110618_123345` raises overall `r` (`+0.4705 -> +0.5391`). Across **all** deduplicated `lone groups on 10 kHz sound (pacific-history)` rows (`290` eligible across `8` contributing dates), within-cell coupling is weak (`r = +0.1239`, `R^2_LODO = -0.3577`); restricted specifically to those two PHR files (`pacific_history_top2phr_dedup`), `pacific-history` has `208` eligible rows on `1` contributing date with `r = -0.0677` (`R^2_LODO = NA`). The exact cause of the rise upon dropping those two files is not isolated here.
2. Strong `T-5076` correlation concentrates in most `coda-ocean/calls/*` detectors (`r = +0.6573` to `+0.8325`, with the exception of `coda-like groups, coda-ocean/calls/small`, which gives `r = +0.2825`, `p = 0.2415`), whereas the neural detector `CodaSeg-v1.4-two-strengths` (`r = -0.1017`) and `reef_ends v1` (`r = +0.2175`) do not show it.

---

## Module C: `W01` Transfer (`100 ms` Slowdown Ending Forecast)

### Table 5: Frozen `W01` Attrition and Peer Comparison (plus Secondary `W01_rel2x` Diagnostic)

| Subset | Total | Fail `< 9` clicks | Fail `pace > 60 ms` | Eligible | Issued | Hits (raw rate) | Unmissable (`<= 11` clk) | `trig >= 12` | Matched (`dates`) | Matched hits vs exp | Excess (95% CI) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- |
| `expert_raw` | `85` | `82` | `0` | `3` | `0` | `0` (`NA`) | `0` | `0` | `0` (`0`) | `0` vs `0.00` | `NA` |
| `cand_raw` | `2,906` | `2,507` | `353` | `21` | `13` | `12` (`92.31%`) | `10` | `0` | `1` (`1`) | `1` vs `1.00` | `+0.00%` `[NA, NA]` |
| `cand_dedup` | `2,864` | `2,469` | `353` | `21` | `13` | `12` (`92.31%`) | `10` | `0` | `1` (`1`) | `1` vs `1.00` | `+0.00%` `[NA, NA]` |
| **`cand_clean`** | **`1,728`** | **`1,497`** | **`189`** | **`21`** | **`13`** | **`12` (`92.31%`)** | **`10`** | **`0`** | **`1` (`1`)** | **`1` vs `1.00`** | **`+0.00%` `[NA, NA]`** |
| `cand_clean_keep_wil2020` | `1,737` | `1,505` | `190` | `21` | `13` | `12` (`92.31%`) | `10` | `0` | `1` (`1`) | `1` vs `1.00` | `+0.00%` `[NA, NA]` |
| `trust_likely_dedup` | `1,285` | `1,108` | `174` | `2` | `1` | `1` (`100.00%`) | `0` | `0` | `1` (`1`) | `1` vs `1.00` | `+0.00%` `[NA, NA]` |
| `trust_weak_dedup` | `1,579` | `1,361` | `179` | `19` | `12` | `11` (`91.67%`) | `10` | `0` | `0` (`0`) | `0` vs `0.00` | `NA` |
| `W01_rel2x` (`cand_clean`, diag) | `1,728` | - | - | `231` | `52` | `50` (`96.15%`) | `47` | - | `12` (`7`) | `12` vs `12.00` | `+0.00%` `[+0.00%, +0.00%]` |
| `W01_rel2x` (`cand_clean_keep_wil2020`, diag) | `1,737` | - | - | `232` | `52` | `50` (`96.15%`) | `47` | - | `12` (`7`) | `12` vs `12.00` | `+0.00%` `[+0.00%, +0.00%]` |

- Zero exact `detector_version` in `cand_dedup` reaches `>= 10` W01-eligible rows.
- Because `matched = 1 < 20` and `matched_dates = 1 < 4`, `W01_VERDICT = UNDERPOWERED`.

---

## Module D: Synthetic Filter Null Suite (Key Control)

### Table 6: `T-5076` on Zero-Coupling Synthetic i.i.d. Sequences Before and After `find_groups.py` Filters

| Scenario (true coda coupling = `0`, except `D0`) | Accept rate | `n_elig` | Primary `r` (95% CI) | `p_perm` | `R^2_LODO` | `r_uncond` | Ratio `max(0, r) / r_clean` (`+0.5156`) |
| :--- | ---: | ---: | :--- | ---: | ---: | ---: | ---: |
| `D0_unfiltered` (positive calibration, true tempo) | `100.0%` | `4,000` | `+0.8469` `[+0.8371, +0.8558]` | `0.0005` | `+0.7164` | `+0.5577` | (calibration) |
| `D0_uneven` (positive calibration + `uneven()`) | `91.3%` | `4,000` | `+0.8006` `[+0.7903, +0.8101]` | `0.0005` | `+0.6446` | `+0.4921` | (calibration) |
| `D1_unfiltered` (log-uniform `[45, 255] ms`, i.i.d.) | `100.0%` | `4,000` | `-0.0303` `[-0.0644, +0.0009]` | `0.0625` | `+0.0003` | `-0.0381` | `0.0%` |
| **`D1_uneven` (same i.i.d. + `find_groups_full`)** | **`16.1%`** | **`4,000`** | **`+0.4978` `[+0.4749, +0.5196]`** | **`0.0005`** | **`+0.2470`** | **`+0.3266`** | **`96.55%`** |
| `D2_seg_only` (log-normal `sigma=0.45`, cut `>255 ms`) | `99.98%` | `4,000` | `+0.0057` `[-0.0298, +0.0396]` | `0.7440` | `-0.0007` | `-0.0213` | `1.1%` |
| `D2_uneven` (same stream + `find_groups_full`) | `51.3%` | `4,000` | `+0.2143` `[+0.1890, +0.2396]` | `0.0005` | `+0.0470` | `+0.1189` | `41.6%` |
| `D3_seg_only` (log-normal `sigma=0.70`, cut `>255 ms`) | `99.4%` | `4,000` | `+0.0118` `[-0.0157, +0.0397]` | `0.4600` | `-0.0002` | `+0.0225` | `2.3%` |
| **`D3_uneven` (same stream + `find_groups_full`)** | **`23.3%`** | **`4,000`** | **`+0.3638` `[+0.3378, +0.3893]`** | **`0.0005`** | **`+0.1313`** | **`+0.2490`** | **`70.6%`** |
| `D4_unfiltered` (steady `120 +/- 20 ms`, i.i.d.) | `100.0%` | `4,000` | `+0.0009` `[-0.0214, +0.0235]` | `0.9590` | `-0.0003` | `-0.0254` | `0.2%` |
| `D4_uneven` (steady `120 +/- 20 ms` + `find_groups_full`) | `95.3%` | `4,000` | `-0.0077` `[-0.0344, +0.0194]` | `0.6580` | `-0.0004` | `-0.0083` | `0.0%` |
| `D5_unfiltered` (empirical-marginal i.i.d. of `cand_dedup`) | `100.0%` | `2,240` | `-0.0366` `[-0.0873, +0.0176]` | `0.1395` | `-0.0006` | `-0.0151` | `0.0%` |
| `D5_cv_065_only` (`CV_pop >= 0.065` only) | `98.8%` | `2,240` | `-0.0074` `[-0.0561, +0.0523]` | `0.7545` | `-0.0013` | `+0.0422` | `0.0%` |
| **`D5_ratio_26_only` (`max < 2.6 * min` only)** | **`41.9%`** | **`2,240`** | **`+0.2777` `[+0.2388, +0.3161]`** | **`0.0005`** | **`+0.0750`** | **`+0.1242`** | **`53.9%`** |
| `D5_uneven` (empirical-marginal i.i.d. + `find_groups_full`) | `36.7%` | `1,758` | `+0.1773` `[+0.1267, +0.2360]` | `0.0005` | `+0.0285` | `+0.1039` | `34.4%` |
| `D5_ratio_145_weber` (`#2220` `max <= 1.45 * min` benchmark) | `0.21%` | `1,758` | `+0.8783` `[+0.8680, +0.8867]` | `0.0005` | `+0.7748` | `+0.6163` | `170.3%` |

### Table 7: `W01` on Memoryless Stationary Renewal Streams (`D6`, `150,000` emitted groups across `30` dates)

| Regime (zero ending slowdown) | Groups | Eligible | Issued | Hits (raw rate) | Unmissable (`<= 11` clk) | Matched | Matched hits vs exp | Excess (95% CI) | `ge12` excess |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :--- | ---: |
| `D6a_stream_uncapped` (`<= 100` clicks) | `149,948` | `62,238` | `33,688` | `7,482` (`22.21%`) | `2,232` | `33,473` | `7,436` vs `7,395.50` | `+0.12%` `[-0.44%, +0.69%]` | `-5.41%` |
| `D6b_stream_cap12` (`5..12` clicks) | `56,729` | `17,549` | `3,362` | `3,050` (`90.72%`) | `2,232` | `3,342` | `3,031` vs `3,006.67` | `+0.73%` `[-0.34%, +1.74%]` | `-22.11%` |
| `D6c_stream_uneven` (`find_groups_full`) | `4,481` | `310` | `26` | `24` (`92.31%`) | `19` | `23` | `21` vs `22.00` | `-4.35%` `[-17.33%, +5.00%]` | `-23.81%` |
| `D6d_stream_ratio26_cv065_cap12` | `31,413` | `9,103` | `223` | `206` (`92.38%`) | `158` | `222` | `205` vs `208.00` | `-1.35%` `[-5.01%, +2.22%]` | `-23.08%` |

---

## Reproduction Boundaries, Limitations, and Next Steps

1. **Exact reproduction boundaries noted during audit:**
   - **10 kHz integer-sample grid vs floating-point seconds (`find_groups.py`):** In [find_groups.py](../../tools/coda-library/find_groups.py) (lines 13–18, 36–54), `uneven()` operates on integer 10 kHz sample differences (`450`, `600`, `2200`, `60`). Evaluating `candidates.csv` on rounded 10 kHz integer sample counts gives `find_groups_full = 1,119` instead of `1,118` (`min >= 450`: `2,798` vs `2,797`; `step2 >= 60`: `2,276` vs `2,274`), solely because `coda-81b0eb0449` (`PHR_A_04_110617_141230`, outside `cand_clean`) has a minimum gap of exactly `450` samples (`0.04499999999825377 s` in IEEE-754 float).
   - **LODO zero-training-variance convention:** Following [plan.md](plan.md) and [experiments/watkins-opening-gap-test/score.py](../watkins-opening-gap-test/score.py) (line 168), held-out dates with training `Sxx <= 1e-12` are skipped (producing `R^2_within = NA` for `src_SWFSC_clean`, where only 1 date holds `k >= 2` cells), whereas [experiments/first-gap-duration-predictability/score.py](../first-gap-duration-predictability/score.py) (lines 706, 806) substitutes slope `0.0`. All `cand_clean` and subsets with at least two contributing dates agree under both conventions.
   - **Recordings spanning multiple UTC dates:** Inside `cand_clean`, **`391 / 1,613`** `T-5076`-eligible rows (`418 / 1,728` across all click counts) come from **`19` recordings** (`21` across all click counts) that cross midnight and span multiple calendar dates. Accordingly, date-level LODO and date-cluster bootstrap do not guarantee strict recording-level independence.
2. **What this audit establishes:**
   - OpenWhale v1 `candidates.csv` cannot serve directly as an unconfounded benchmark for within-coda tempo coupling (`T-5076`) or rapid ending forecasts (`W01`).
   - On `T-5076`, the frozen `uneven()` synthetic null reaches `r = +0.4978` (`R^2_LODO = +0.2470`, `D1_uneven`, a ratio of `96.55%` relative to `cand_clean`'s `+0.5156` across different samples) and `r = +0.3638` (`R^2_LODO = +0.1313`, `D3_uneven`), showing that ratio-bounded screens (`max < 2.6 * min`; `D5_ratio_26_only` `r = +0.2777`, `R^2_LODO = +0.0750`) can manufacture `T-5076`-scale correlations from zero-coupling i.i.d. sequences, whereas the CV floor alone (`D5_cv_065_only`: `r = -0.0074`, 95% CI `[-0.0561, +0.0523]`) shows no strong positive shift.
   - On `candidates.csv` hygiene, `24.12%` ultra-regular rows (`41.50%` of `trust=likely, level=B`), `23` rows on 10 kHz `PHR_A_05` dropout recordings, `42` candidate overlaps, and `38.80%` `trust=likely` concentration in two PHR files require explicit handling before downstream quantitative use (while the `12` date-range-flagged `WIL2020-371` rows are unconfirmed as defective and do not alter any conclusion).
3. **What this audit does NOT claim:**
   - **It does not prove that true within-coda tempo coupling is zero in OpenWhale recordings.** Under the narrower empirical marginal pool (`D5_uneven`, `r = +0.1773`), the synthetic correlation ratio is `34.4%` rather than `96.55%`, `find_groups.py` is a simplified demonstration ([FINDING.md](../../tools/coda-library/FINDING.md)) not verified as the generator for all 33 `detector_version` strings, and `cand_clean_uneven_fail` still retains `r = +0.4098` (though `88.61%` of all rows satisfy `max < 2.6 * min`). What fails is identifiability: without removing ratio-bounded selection at click extraction time, genuine tempo coupling cannot be separated from the detector's multiplicative window.
   - **The 85 rows in `expert.csv`** are alignments of familiar Dominica `S01`/`S07` codas across only `4` dates (`3` contributing dates for `T-5076`, wide date-bootstrap CI `[-0.7973, +0.9854]`, `0` `W01` forecasts); they serve strictly as a hygiene reference (`0%` `CV < 5%`, `0` known-fault flags), not a new biological sample.
4. **Concrete next steps:**
   - Quarantine or explicitly flag the `23` 10 kHz `PHR_A_05` dropout rows, the `42` candidate overlap exclusions, and regular-beat (`CV < 5%`) trains before downstream use of OpenWhale v1 (and verify the three unlisted `WIL2020-371` recordings directly in raw audio if those 10 rows are ever needed).
   - To test `T-5076` or `W01` on raw NOAA recordings without selection confounding, extract click trains using a **ratio-free, length-uncapped** single-caller acoustic tracker (no `max/min` ratio ceiling and no `<= 12` click cap), verify a blind sample against multi-channel or human labels, and run the same synthetic null benchmark on the new extraction pipeline.

---

## Replay Commands

Keep external OpenWhale CSVs outside the Git checkout (e.g. via `WHALES_DATA_DIR`):

```sh
# 1. Fetch pinned OpenWhale v1 CSVs outside the checkout
mkdir -p "$WHALES_DATA_DIR"
python3 -I -B tools/coda-library/openwhale.py expert "$WHALES_DATA_DIR"
python3 -I -B tools/coda-library/openwhale.py candidates "$WHALES_DATA_DIR"

# 2. Verify primary scorer matches committed summary.txt with zero diffs
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 \
nice -n 10 python3 -I -B experiments/openwhale-coda-audit/analyze.py --no-write

# 3. Run completely independent verifier (zero imports from analyze.py, 186/186 data lines)
OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 NUMEXPR_MAX_THREADS=1 \
nice -n 10 python3 -I -B experiments/openwhale-coda-audit/recount.py
```
