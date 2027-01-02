# Report: Within-Coda Log-ICI Variance Profile Across Click Positions (`n = 4..10`)

- **Reanalysis qualification:** Pre-registered exploratory reanalysis of five familiar public catalogues ([S02](../../SOURCES.md#s02-pacific-codas), [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S01](../../SOURCES.md#s01-dominica-dialogues), [S03](../../SOURCES.md#s03-galapagos-codas), [S19A](../../SOURCES.md#s19a-retagged-deployment); `31,381` retained unique codas across 12 non-overlapping primary cohorts, `25,652` qualifying codas across `1,371` `(Date, CodaType, n)` / `(Date, n)` strata and `368` qualifying cohort-dates; `32,651` unique codas including `S19A_FOCAL`). **Not** an independent biological replication on new recordings and **not** evidence of listener response, caller intent, or linguistic encoding. Leaves `README.md` (discovery table) and `assets/progress.json` unchanged.
- **Pre-registered plan:** [`plan.md`](plan.md) (frozen standalone in `4baf19b8a3` / `4baf19b8a3d9bbe6d40bc1371ae2ddcf6d95ed50` before writing or running scoring code).
- **Verification & rendering:** [`results.json`](results.json) produced by stdlib-only [`score.py`](score.py), independently verified within `1e-9` by stdlib-only [`check.py`](check.py) (zero imports from `score.py`), and formatted programmatically by [`render_docs.py`](render_docs.py).
- **Parents & context:** [T-1762](../../theories/current/rhythm-universals.md), [T-5002](../../theories/current/coda-duration-allometry.md), [T-5003](../../theories/failed/terminal-gap-ratio-scaling.md), [T-3340](../../experiments/mediterranean-repeats/README.md), [T-5650](../../experiments/few-group-intervals/README.md).
- **Pre-registered verdict:** **`CONSISTENT_GRADIENT`** -> [`theories/current/coda-gap-variance-profile.md`](../../theories/current/coda-gap-variance-profile.md).

## 1. Executive Summary & Pooled Random-Effects Results

Within fixed `(Date, CodaType, n)` strata (and `(Date, n)` for untyped `S03_GAL`) of size `N_s >= 5` over `4 <= n <= 10` clicks, we measured position-specific relative timing jitter $L_{s,k} = \tfrac{1}{2}\ln(v_{s,k} + 10^{-6})$ (where $v_{s,k}$ is the sample variance of $\ln(\text{ICI}_k)$ at gap $k = 1 \dots n-1$):

- **Linear position slope (`slope_pos`, start $u=0$ to end $u=1$):** `mu_RE = -0.24453` (DL 95% CI `[-0.36951, -0.11955]`, `p_RE = 0.0001`, Bonferroni threshold `0.0167`; HKSJ 95% CI `[-0.43560, -0.05345]`, `p_HK = 0.0168`, `Q = 140.79`, `I^2 = 92.2%`, `tau^2 = 0.04041`). `11/12` primary cohorts are negative (`8/12` individually `NEG_GRADIENT`; `S782M_HEL` is the sole positive exception `+0.30208`), and `12/12` LOCO folds remain strictly `< 0` on both DL (`[-0.29322, -0.17815]`) and HKSJ.
- **Terminal vs. Interior (`delta_term`):** `mu_RE = -0.16465` (DL 95% CI `[-0.25938, -0.06992]`, `p_RE = 0.0007`; HKSJ 95% CI `[-0.31181, -0.01749]`, `p_HK = 0.0315`, `Q = 142.96`, `I^2 = 92.3%`). `9/12` cohorts are negative (`7/12` `NEG_GRADIENT`, `1` `POS_GRADIENT` `S782M_HEL`), and `12/12` LOCO folds exclude zero on DL (`[-0.19703, -0.10833]`).
- **Opening vs. Interior (`delta_open`):** `mu_RE = +0.06649` (DL 95% CI `[+0.01115, +0.12183]`, `p_RE = 0.0185`; HKSJ 95% CI `[-0.00657, +0.13955]`, `p_HK = 0.0704`, `I^2 = 79.3%`). `9/12` cohorts are positive (`4/12` `POS_GRADIENT`), failing Bonferroni and HKSJ consistency.
- **Descriptive Terminal vs. Opening (`delta_term_open`):** `mu_RE = -0.24068` (DL 95% CI `[-0.37492, -0.10644]`, `p_RE = 0.0004`; HKSJ 95% CI `[-0.44141, -0.03995]`, `11/12` negative).
- **Grouping & prediction-interval caveat (important):** Combining the 7 `S02` clans into 1 Pacific group (`k = 6`) leaves `slope_pos` negative on DL (`-0.19784`, `[-0.36657, -0.02912]`), but small-`df` HKSJ intervals cross zero in 6-group (`[-0.52790, +0.13222]`, `p_HK = 0.1840`) and 4-group (`-0.32008`, DL `[-0.56507, -0.07508]`, HKSJ `[-0.77843, +0.13828]`, `p_HK = 0.1128`) rollups, and the 12-cohort 95% prediction interval spans zero (`[-0.71445, +0.22539]` for `slope_pos`, `[-0.51614, +0.18684]` for `delta_term`) because `S782M_HEL` reverses the pattern (`I^2 = 92.2%`).
- **Separate `S19A_FOCAL` DTAG validation (Assayag et al. 2026 / DSWP, `Focal == 1.0` annotation role only):** On `1,270` codas (`1,181` in `36` strata across `13` of `14` canonical ISO dates), `slope_pos = -0.19239` (`[-0.45376, +0.15075]`, `p_perm = 0.0010`), `delta_term = -0.04118` (`p_perm = 0.4338`), `delta_open = +0.12501` (`p_perm = 0.0165`). Dual-focal `drop_both` (`1,219` codas, `13` dates): `slope_pos = -0.17921` (`p_perm = 0.0020`).

| Contrast (12 Primary Cohorts) | Neg / Pos Sign | Neg / Pos Sig | DL RE Mean [95% CI] | `p_RE` | HKSJ 95% CI | `p_HK` | 95% Pred. Interval | `Q` (`I^2`) | 6-Group HKSJ CI | 4-Group HKSJ CI |
| --- | --- | --- | --- | ---: | --- | ---: | --- | --- | --- | --- |
| `delta_term` (Terminal vs. Interior) | 9 / 3 | 7 / 1 | `-0.16465` `[-0.25938, -0.06992]` | `0.0007` | `[-0.31181, -0.01749]` | `0.0315` | `[-0.51614, +0.18684]` | `142.96` (`92.3%`) | `[-0.34798, +0.11119]` | `[-0.53238, +0.13219]` |
| `delta_open` (Opening vs. Interior) | 3 / 9 | 1 / 4 | `+0.06649` `[+0.01115, +0.12183]` | `0.0185` | `[-0.00657, +0.13955]` | `0.0704` | `[-0.12435, +0.25733]` | `53.01` (`79.3%`) | `[-0.08951, +0.20527]` | `[-0.09419, +0.27626]` |
| `slope_pos` (Linear Position Slope) | 11 / 1 | 8 / 1 | `-0.24453` `[-0.36951, -0.11955]` | `0.0001` | `[-0.43560, -0.05345]` | `0.0168` | `[-0.71445, +0.22539]` | `140.79` (`92.2%`) | `[-0.52790, +0.13222]` | `[-0.77843, +0.13828]` |
| `delta_term_open` (Terminal vs. Opening) | 11 / 1 | 8 / 1 | `-0.24068` `[-0.37492, -0.10644]` | `0.0004` | `[-0.44141, -0.03995]` | `0.0230` | `[-0.75032, +0.26896]` | `156.26` (`93.0%`) | `[-0.53231, +0.16191]` | `[-0.79778, +0.16880]` |

## 2. Pinned Inputs, Hygiene, and Deduplication

| Source ID | Filename | SHA-256 prefix | Total rows | Excluded | Dedup / pairs removed | Retained unique |
| --- | --- | --- | ---: | --- | --- | ---: |
| `S02` | `pacific_coda_data.csv` | `96bbf264286e...` | 24,237 | `clan`: 682, `date`: 36, `ici`: 47, `nclicks`: 4,566 | exact: 100 (coarse retained: 1,063) | 18,806 |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d...` | 5,291 | `contam`: 412, `ici`: 1, `nclicks`: 412, `t3340_second`: 27 | T-3340 listed second copies excluded: 27, exact: 0 | 4,439 |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb00...` | 8,719 | `codatype`: 600, `ici`: 13, `nclicks`: 82 | `coda-pairs`: 417 (420 pairs), exact: 2 | 7,605 |
| `S03` | `codasp.galapagos.20260423.csv` | `7836c5e6c051...` | 687 | `ici`: 6, `nclicks`: 150 | exact: 0 | 531 |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a...` | 3,933 | `ici`: 11, `nclicks`: 66, `non_focal`: 2,510, `sw106a_tag_off`: 25 | `coda-pairs` once: 51 (51 dual-focal pairs), exact: 0; drop-both: 1,219 | 1,270 |

`S19A` mixed numeric/Hebrew `Date` strings normalized cleanly to `14` canonical ISO dates (`23` tags, 1-tag-to-1-day assertion passed; `sw106a >= 30,625 s` cutoff removed `25` rows per `tools/s06.py`). `S782M` excluded all 33 T-3340 listed `codanum` second copies in the primary clean cohort (`27` clean `4..10`-click rows). `tools/coda-pairs.csv` SHA-256: `61ef598949fd...`.

## 3. Per-Cohort Primary Results (`4 <= n <= 10`, Within-Stratum `N_s >= 5`)

| Cohort | Unique / Qual. Codas | Strata / Qual. Dates | `delta_term` [95% Boot CI] (`p_perm`, Class) | `delta_open` [95% Boot CI] (`p_perm`, Class) | `slope_pos` [95% Boot CI] (`p_perm`, Class) | `slope_pos` LODO [min, max] | RE Wt (`slope_pos`) |
| --- | ---: | ---: | --- | --- | --- | --- | ---: |
| `S02_REG` | 8,037 / 7,014 | 280 / 49 | `+0.0237` `[-0.0082, +0.0588]` (`0.1444`, `NULL`) | `+0.0393` `[-0.0065, +0.0902]` (`0.0075`, `NULL`) | `-0.0269` `[-0.0763, +0.0242]` (`0.1104`, `NULL`) | `[-0.0367, -0.0154]` (same) | 9.9% |
| `S02_SH` | 2,449 / 1,364 | 126 / 37 | `-0.2060` `[-0.3601, -0.0564]` (`0.0005`, `NEG_GRADIENT`) | `+0.0645` `[-0.1232, +0.2177]` (`0.2044`, `NULL`) | `-0.3159` `[-0.5303, -0.0998]` (`0.0005`, `NEG_GRADIENT`) | `[-0.3558, -0.2791]` (same) | 7.8% |
| `S02_FP` | 2,182 / 1,694 | 103 / 24 | `-0.6867` `[-0.8398, -0.5300]` (`0.0005`, `NEG_GRADIENT`) | `+0.2052` `[+0.0873, +0.3240]` (`0.0005`, `POS_GRADIENT`) | `-0.8587` `[-1.0306, -0.6790]` (`0.0005`, `NEG_GRADIENT`) | `[-0.9026, -0.8274]` (same) | 8.3% |
| `S02_PALI` | 1,946 / 1,554 | 96 / 15 | `-0.2706` `[-0.4570, -0.1076]` (`0.0005`, `NEG_GRADIENT`) | `+0.0830` `[-0.0426, +0.1839]` (`0.0850`, `NULL`) | `-0.3318` `[-0.4904, -0.1531]` (`0.0005`, `NEG_GRADIENT`) | `[-0.3880, -0.2854]` (same) | 8.5% |
| `S02_PO` | 1,973 / 1,655 | 104 / 15 | `-0.0551` `[-0.2066, +0.0883]` (`0.1874`, `NULL`) | `+0.0374` `[-0.0664, +0.1231]` (`0.3808`, `NULL`) | `-0.0810` `[-0.1877, +0.0288]` (`0.0825`, `NULL`) | `[-0.1038, -0.0565]` (same) | 9.3% |
| `S02_RI` | 1,484 / 1,108 | 93 / 19 | `-0.2343` `[-0.4121, -0.0159]` (`0.0005`, `NEG_GRADIENT`) | `-0.0357` `[-0.2130, +0.1277]` (`0.5232`, `NULL`) | `-0.1981` `[-0.4745, +0.1155]` (`0.0030`, `NULL`) | `[-0.2890, -0.1277]` (same) | 6.4% |
| `S02_SI` | 735 / 421 | 39 / 13 | `-0.1159` `[-0.3042, +0.0927]` (`0.2134`, `NULL`) | `+0.1701` `[+0.0028, +0.3314]` (`0.0940`, `NULL`) | `-0.2809` `[-0.5204, -0.0100]` (`0.0130`, `NEG_GRADIENT`) | `[-0.3742, -0.2452]` (same) | 6.9% |
| `S782M_BAL` | 2,245 / 1,937 | 104 / 43 | `-0.3037` `[-0.4709, -0.1327]` (`0.0005`, `NEG_GRADIENT`) | `-0.0076` `[-0.0838, +0.0724]` (`0.8686`, `NULL`) | `-0.2960` `[-0.4646, -0.1249]` (`0.0005`, `NEG_GRADIENT`) | `[-0.3273, -0.2761]` (same) | 8.5% |
| `S782M_HEL` | 2,194 / 1,557 | 134 / 38 | `+0.1600` `[+0.0519, +0.2575]` (`0.0005`, `POS_GRADIENT`) | `-0.1708` `[-0.2558, -0.0771]` (`0.0005`, `NEG_GRADIENT`) | `+0.3021` `[+0.1430, +0.4498]` (`0.0005`, `POS_GRADIENT`) | `[+0.2608, +0.3294]` (same) | 8.7% |
| `S01_EC1` | 6,756 / 6,183 | 229 / 88 | `+0.0357` `[-0.0291, +0.1041]` (`0.1514`, `NULL`) | `+0.1313` `[+0.0593, +0.1974]` (`0.0005`, `POS_GRADIENT`) | `-0.1515` `[-0.2309, -0.0664]` (`0.0005`, `NEG_GRADIENT`) | `[-0.1639, -0.1381]` (same) | 9.6% |
| `S01_EC2` | 849 / 780 | 22 / 6 | `-0.1000` `[-0.1406, -0.0644]` (`0.0005`, `NEG_GRADIENT`) | `+0.0914` `[+0.0542, +0.1275]` (`0.0005`, `POS_GRADIENT`) | `-0.1873` `[-0.2538, -0.1350]` (`0.0005`, `NEG_GRADIENT`) | `[-0.2048, -0.1576]` (same) | 9.8% |
| `S03_GAL` | 531 / 385 | 41 / 21 | `-0.4576` `[-0.6886, -0.2378]` (`0.0005`, `NEG_GRADIENT`) | `+0.2915` `[+0.1460, +0.4738]` (`0.0010`, `POS_GRADIENT`) | `-0.7461` `[-1.0598, -0.4535]` (`0.0005`, `NEG_GRADIENT`) | `[-0.8200, -0.6548]` (same) | 6.2% |
| `S19A_FOCAL` | 1,270 / 1,181 | 36 / 13 | `-0.0412` `[-0.2164, +0.1417]` (`0.4338`, `NULL`) | `+0.1250` `[-0.1631, +0.3702]` (`0.0165`, `NULL`) | `-0.1924` `[-0.4538, +0.1508]` (`0.0010`, `NULL`) | `[-0.2917, -0.1150]` (same) | excl. |

## 4. Relative Position Profile & 5-Click (`m = 4`) Gap SD Profile

Equal-date mean centered log-SDs ($L_{s,k} - \bar{L}_s$) at opening, interior, and terminal positions, plus the 5-click (`n = 5`, 4 gaps) log-SD profile (`mean_sd` in log-ICI units):

| Cohort | Rel. `open` | Rel. `interior` | Rel. `terminal` | `n=5` Qual. Dates | `n=5` `SD_1` | `n=5` `SD_2` | `n=5` `SD_3` | `n=5` `SD_4` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `S02_REG` | `+0.0267` | `-0.0126` | `+0.0110` | 46 | `0.0913` | `0.0961` | `0.0985` | `0.1054` |
| `S02_SH` | `+0.0882` | `+0.0237` | `-0.1824` | 22 | `0.1589` | `0.1484` | `0.1704` | `0.1595` |
| `S02_FP` | `+0.3230` | `+0.1178` | `-0.5689` | 18 | `0.2677` | `0.2310` | `0.1816` | `0.1405` |
| `S02_PALI` | `+0.1517` | `+0.0687` | `-0.2018` | 6 | `0.1779` | `0.2247` | `0.1278` | `0.0893` |
| `S02_PO` | `+0.0511` | `+0.0138` | `-0.0413` | 14 | `0.0877` | `0.0834` | `0.0746` | `0.0650` |
| `S02_RI` | `+0.0589` | `+0.0947` | `-0.1396` | 9 | `0.2123` | `0.1960` | `0.2312` | `0.2853` |
| `S02_SI` | `+0.1502` | `-0.0199` | `-0.1358` | 7 | `0.1614` | `0.1457` | `0.2035` | `0.1522` |
| `S782M_BAL` | `+0.0984` | `+0.1059` | `-0.1978` | 5 | `0.1304` | `0.1127` | `0.1185` | `0.1763` |
| `S782M_HEL` | `-0.1727` | `-0.0019` | `+0.1580` | 21 | `0.3145` | `0.3299` | `0.2461` | `0.1777` |
| `S01_EC1` | `+0.0954` | `-0.0360` | `-0.0003` | 79 | `0.1388` | `0.1263` | `0.0930` | `0.1135` |
| `S01_EC2` | `+0.0938` | `+0.0024` | `-0.0976` | 6 | `0.1269` | `0.1180` | `0.1120` | `0.1024` |
| `S03_GAL` | `+0.3373` | `+0.0458` | `-0.4118` | 14 | `0.4606` | `0.4326` | `0.2967` | `0.1937` |
| `S19A_FOCAL` | `+0.1038` | `-0.0212` | `-0.0624` | 13 | `0.1492` | `0.1324` | `0.1065` | `0.1138` |

## 5. Pre-Registered Sensitivity Analyses (12 Primary Cohorts + `S19A_FOCAL`)

| Sensitivity | `k` | `delta_term` RE Mean [DL 95% CI] (`p_RE`, HKSJ CI) | `delta_open` RE Mean [DL 95% CI] (`p_RE`, HKSJ CI) | `slope_pos` RE Mean [DL 95% CI] (`p_RE`, HKSJ CI) | `slope_pos` `I^2` |
| --- | ---: | --- | --- | --- | ---: |
| Primary (`N_s >= 5`, `SD`) | 12 | `-0.16465` `[-0.25938, -0.06992]` (`0.0007`, `[-0.31181, -0.01749]`) | `+0.06649` `[+0.01115, +0.12183]` (`0.0185`, `[-0.00657, +0.13955]`) | `-0.24453` `[-0.36951, -0.11955]` (`0.0001`, `[-0.43560, -0.05345]`) | `92.2%` |
| `S02_FINE_GRID` (drop 1992–93 coarse) | 12 | `-0.16847` `[-0.26045, -0.07649]` (`0.0003`, `[-0.31485, -0.02209]`) | `+0.07232` `[+0.01559, +0.12905]` (`0.0125`, `[-0.00393, +0.14857]`) | `-0.26289` `[-0.39283, -0.13295]` (`7.333e-05`, `[-0.46233, -0.06344]`) | `92.9%` |
| `S02_POST1993` (`date >= 1994-01-01`) | 11 | `-0.19008` `[-0.29616, -0.08399]` (`0.0004`, `[-0.34990, -0.03025]`) | `+0.07808` `[+0.00932, +0.14685]` (`0.0260`, `[-0.00886, +0.16502]`) | `-0.28043` `[-0.41793, -0.14293]` (`6.404e-05`, `[-0.49521, -0.06565]`) | `91.1%` |
| `S02_REG_OMIT_20000409` | 12 | `-0.16473` `[-0.26061, -0.06885]` (`0.0008`, `[-0.31215, -0.01731]`) | `+0.06708` `[+0.01192, +0.12224]` (`0.0171`, `[-0.00587, +0.14003]`) | `-0.24466` `[-0.36942, -0.11989]` (`0.0001`, `[-0.43562, -0.05369]`) | `92.2%` |
| `MAD_ROBUST` (`1.4826 * MAD`) | 12 | `-0.13713` `[-0.25632, -0.01794]` (`0.0241`, `[-0.29661, +0.02235]`) | `+0.05613` `[+0.00869, +0.10357]` (`0.0204`, `[+0.00048, +0.11178]`) | `-0.20596` `[-0.35323, -0.05869]` (`0.0061`, `[-0.40369, -0.00823]`) | `89.3%` |
| `MIN_STRATUM_10` (`N_s >= 10`) | 12 | `-0.19973` `[-0.31894, -0.08051]` (`0.0010`, `[-0.39312, -0.00633]`) | `+0.05668` `[-0.00804, +0.12140]` (`0.0861`, `[-0.02831, +0.14167]`) | `-0.26127` `[-0.41282, -0.10973]` (`0.0007`, `[-0.50047, -0.02207]`) | `92.3%` |

Note: under `S02_POST1993`, `S02_PO` has `0` rows (`UNDERPOWERED`), leaving `k = 11` primary cohorts. Separate `S19A_FOCAL_DROP_BOTH` (`1,219` codas, `13` dates): `delta_term = -0.03378` (`[-0.21325, +0.15598]`, `p_perm = 0.5222`), `delta_open = +0.11566` (`[-0.16528, +0.37285]`, `p_perm = 0.0255`), `slope_pos = -0.17921` (`[-0.46475, +0.13956]`, `p_perm = 0.0020`).

## 6. Leave-One-Cohort-Out (LOCO) Meta-Analysis (`slope_pos` & `delta_term`)

| Omitted Cohort | `k` | `slope_pos` RE [DL 95% CI] | `slope_pos` HKSJ 95% CI | `slope_pos` `p_RE` | `delta_term` RE [DL 95% CI] | `delta_term` HKSJ 95% CI | `delta_term` `p_RE` |
| --- | ---: | --- | --- | ---: | --- | --- | ---: |
| `S02_REG` | 11 | `-0.27116` `[-0.41552, -0.12680]` | `[-0.47849, -0.06383]` | `0.0002` | `-0.19062` `[-0.30686, -0.07439]` | `[-0.34840, -0.03285]` | `0.0013` |
| `S02_SH` | 11 | `-0.23881` `[-0.36993, -0.10769]` | `[-0.44957, -0.02805]` | `0.0004` | `-0.16114` `[-0.26049, -0.06178]` | `[-0.32400, +0.00172]` | `0.0015` |
| `S02_FP` | 11 | `-0.17815` `[-0.27985, -0.07646]` | `[-0.33585, -0.02046]` | `0.0006` | `-0.10833` `[-0.18614, -0.03052]` | `[-0.22381, +0.00715]` | `0.0064` |
| `S02_PALI` | 11 | `-0.23674` `[-0.36829, -0.10519]` | `[-0.44794, -0.02554]` | `0.0004` | `-0.15580` `[-0.25380, -0.05780]` | `[-0.31675, +0.00515]` | `0.0018` |
| `S02_PO` | 11 | `-0.26315` `[-0.40126, -0.12504]` | `[-0.47291, -0.05339]` | `0.0002` | `-0.17535` `[-0.27616, -0.07453]` | `[-0.33670, -0.01399]` | `0.0007` |
| `S02_RI` | 11 | `-0.24806` `[-0.37847, -0.11765]` | `[-0.45763, -0.03849]` | `0.0002` | `-0.15941` `[-0.25778, -0.06104]` | `[-0.32087, +0.00205]` | `0.0015` |
| `S02_SI` | 11 | `-0.24213` `[-0.37277, -0.11148]` | `[-0.45240, -0.03185]` | `0.0003` | `-0.16880` `[-0.26809, -0.06951]` | `[-0.33061, -0.00699]` | `0.0009` |
| `S782M_BAL` | 11 | `-0.24025` `[-0.37269, -0.10781]` | `[-0.45217, -0.02832]` | `0.0004` | `-0.15230` `[-0.24961, -0.05499]` | `[-0.31224, +0.00763]` | `0.0022` |
| `S782M_HEL` | 11 | `-0.29322` `[-0.41285, -0.17360]` | `[-0.46449, -0.12196]` | `1.554e-06` | `-0.19703` `[-0.29474, -0.09931]` | `[-0.34204, -0.05201]` | `7.752e-05` |
| `S01_EC1` | 11 | `-0.25773` `[-0.40222, -0.11324]` | `[-0.47037, -0.04510]` | `0.0005` | `-0.18868` `[-0.29483, -0.08253]` | `[-0.34567, -0.03169]` | `0.0005` |
| `S01_EC2` | 11 | `-0.25554` `[-0.40693, -0.10416]` | `[-0.46922, -0.04187]` | `0.0009` | `-0.17858` `[-0.29991, -0.05725]` | `[-0.34221, -0.01495]` | `0.0039` |
| `S03_GAL` | 11 | `-0.21046` `[-0.33414, -0.08679]` | `[-0.39761, -0.02332]` | `0.0009` | `-0.14322` `[-0.23811, -0.04832]` | `[-0.29459, +0.00816]` | `0.0031` |

## 7. Pre-Registered Verdict Gates

| Contrast (Direction) | G1: DL Bonf & HKSJ | G2: LOCO 12/12 | G3: >=8 Sign & >=5 Sig | G4: `S02` Fine & Post93 | G5: Omit & MAD & Min10 | G6: `S19A` Not Opp. | Passed |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `delta_term` (`neg`) | `True` | `True` | `True` | `True` | `True` | `True` | **`True`** |
| `delta_term` (`pos`) | `False` | `False` | `False` | `False` | `False` | `True` | **`False`** |
| `delta_open` (`neg`) | `False` | `False` | `False` | `False` | `False` | `True` | **`False`** |
| `delta_open` (`pos`) | `False` | `False` | `False` | `True` | `False` | `True` | **`False`** |
| `slope_pos` (`neg`) | `True` | `True` | `True` | `True` | `True` | `True` | **`True`** |
| `slope_pos` (`pos`) | `False` | `False` | `False` | `False` | `False` | `True` | **`False`** |

**Final pre-registered verdict:** **`CONSISTENT_GRADIENT`** -> [`theories/current/coda-gap-variance-profile.md`](../../theories/current/coda-gap-variance-profile.md).

## 8. Replay & Independent Verification

```sh
D=/path/to/whales2human-inputs
python3 -I experiments/coda-gap-variance-profile/score.py --self-test
python3 -I experiments/coda-gap-variance-profile/score.py --data-dir "$D"
python3 -I experiments/coda-gap-variance-profile/check.py --data-dir "$D"
python3 -I experiments/coda-gap-variance-profile/render_docs.py --check
```

## 9. Sources & Credits

- [S02](../../SOURCES.md#s02-pacific-codas): Hersh et al. (2022) & Pacific survey teams (`pacific_coda_data.csv`, SHA-256 `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf`).
- [S782M](../../SOURCES.md#s782m-mediterranean-dialects): **Hersh et al. (2026) and the Balearic and Hellenic survey teams (`CC BY-SA 4.0`)** (`data_MedSpermWhales_AnalysedCodas.csv`, SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`; primary cohort excludes all 33 `T-3340` repeated `codanum` second copies).
- [S01](../../SOURCES.md#s01-dominica-dialogues): Sharma et al. (2024), Project CETI & Dominica Sperm Whale Project (`DominicaCodas.csv`, SHA-256 `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45`, deduplicated via `tools/coda-pairs.csv`).
- [S03](../../SOURCES.md#s03-galapagos-codas): Beguš (2026) (`codasp.galapagos.20260423.csv`, SHA-256 `7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d`, stratified within `(Date, nClicks)`).
- [S19A](../../SOURCES.md#s19a-retagged-deployment): **Maor Assayag, Shane Gero, Orr Paradise & Roee Diamant (2026)** (*Bioacoustics*) and DSWP (`dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; `Focal == 1.0` used strictly as table-level annotation role; `sw106a < 30,625 s` cutoff per `tools/s06.py`).
