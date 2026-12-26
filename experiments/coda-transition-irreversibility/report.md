# Time-Irreversibility and Off-Diagonal Markov Structure in Sperm Whale Coda Sequences

**Owner:** `@lebedevilya` · **Date:** 2026-12-26 · **Frozen plan:** `2e1b1c598` (`plan.md`)
**Pre-registered verdict:** `PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV` -> [`theories/current/coda-transition-irreversibility.md`](../../theories/current/coda-transition-irreversibility.md)

> **Scope note:** Exploratory reanalysis of four familiar public catalogues (`S19A`, `S782M`, `S01`, `S02`). No discovery-table row or progress bar changes; no listener or semantic-meaning claim is made.

## 1. Executive Summary

Once self-repetition (`A -> A`) is removed by collapsing consecutive identical coda types into the run-collapsed jump chain (`X_t != X_{t+1}`), the two primary cross-ocean sequential catalogues (`S19A_FOCAL_DEDUP` in Dominica and `S782M_CLEAN_DEDUP` in the Mediterranean) show a **clean split between symmetric 1st-order Markov structure and time-irreversibility**:

1. **Off-diagonal 1st-order Markov mutual information (`I_off`) strongly passes in BOTH oceans** (and in every sensitivity and dialect split): `S19A_FOCAL_DEDUP` yields `I_off = 1.2947` bits (`excess_run = +0.2059` bits over the 1000-draw within-bout run-collapsed permutation null, `p_mi_run = 0.0010`, LODO drop-top `p = 0.0030`); `S782M_CLEAN_DEDUP` yields `I_off = 1.1581` bits (`excess_run = +0.2437` bits, `p_mi_run = 0.0010`, LODO drop-top `p = 0.0010`).
2. **Time-irreversibility (`P(A -> B) != P(B -> A)`, broken detailed balance) FAILS in BOTH primary oceans** under the exact date-cluster time-reversal sign-flip null: `S19A_FOCAL_DEDUP` (`13` dates, `222` off-diagonal transitions) gives `TV_asym = 0.3243` (`excess_TV = +0.0375`, date-cluster bootstrap 95% CI `[-0.0381, +0.0896]`, `p_rev_tv = 0.0769`, `p_rev_chi2 = 0.0539`); `S782M_CLEAN_DEDUP` (`92` dates, `2603` transitions) gives `TV_asym = 0.1879` (`excess_TV = +0.0097`, 95% CI `[-0.0236, +0.0350]`, `p_rev_tv = 0.1698`, `p_rev_chi2 = 0.1788`). Exploratory Pacific encounter-level sequences (`S02_ALL`, `195` dates, `14722` transitions) are likewise time-reversible (`TV_asym = 0.2126`, `excess_TV = -0.0025`, `p_rev_tv = 0.7313`, `p_rev_chi2 = 0.6803`) while still carrying positive off-diagonal MI (`excess_run = +0.2822` bits, `p = 0.0010`).
3. **Critical catalogue-order warning in secondary `S01` (`DominicaCodas.csv`):** `S01_PRE2014` (`74` dates, `1055` transitions) shows an apparent massive asymmetry (`TV_asym = 0.3991`, `excess_TV = +0.1819`, `p = 0.0010`), but the per-pair breakdown exposes why: its top asymmetric pairs are strictly ascending click counts (`8i -> 9i`: `34/0`, `5R1 -> 6i`: `30/1`, `6i -> 7i`: `30/2`, `7i -> 8i`: `26/1`). Because `DominicaCodas.csv` lacks `TsTo` timestamps and `codaNUM2018` is ordered by ascending click count within encounters, its row order is **not** chronological time order and must never be used to infer transition directionality.

## 2. Pinned Inputs and Hygiene Summary

| Source | File | Verified SHA-256 | Hygiene / Dedup Summary |
| --- | --- | --- | --- |
| `S19A` | `dswp-2014-2016-retagged-maor-2025.csv` | `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856` | 3933 rows -> 1410 valid focal -> 1353 keep-one (57 removed across 58 cross-tag pairs), 1301 drop-both |
| `S782M` | `data_MedSpermWhales_AnalysedCodas.csv` | `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71` | 5291 rows -> 412 contaminated dropped -> 4878 valid clean -> 17 exact dups removed -> 4861 clean dedup (3487 with `codamax >= 0.80`; `BAL` 2562, `HEL` 2299) |
| `S01` | `DominicaCodas.csv` | `53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45` | 8719 rows -> 8106 valid non-noise (4581 pre-2014); lacks `TsTo` timestamps |
| `S02` | `pacific_coda_data.csv` | `96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf` | 24237 rows -> 725 exact dups removed -> 22021 valid dedup across 7 clans; encounter-level order only |

## 3. Main Cohort Results (Off-Diagonal Transitions `X_t != X_{t+1}`)

| Cohort | Dates | Bouts w/ jumps | Off-diag `N` | Self rate | `TV_asym` | Excess `TV` [95% CI] | `p_rev_tv` | `p_rev_chi2` | `I_off` (bits) | Excess `I_off` run [95% CI] | `p_mi_run` | `p_mi_raw` |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: | ---: |
| `S19A_FOCAL_DEDUP` | 13 | 61 | 222 | 82.11% | 0.3243 | +0.0375 [-0.0381, +0.0896] | 0.0769 | 0.0539 | 1.2947 | +0.2059 [+0.0689, +0.5524] | 0.0010 | 0.0010 |
| `S19A_FOCAL_DROP_BOTH` | 13 | 60 | 219 | 81.63% | 0.3242 | +0.0370 [-0.0385, +0.0820] | 0.0809 | 0.0280 | 1.2962 | +0.2172 [+0.0795, +0.5609] | 0.0010 | 0.0010 |
| `S19A_FOCAL_RAW` | 13 | 64 | 226 | 82.55% | 0.3274 | +0.0377 [-0.0411, +0.0903] | 0.1009 | 0.0629 | 1.3019 | +0.2145 [+0.1095, +0.5706] | 0.0010 | 0.0010 |
| `S19A_FOCAL_GAP15S` | 13 | 81 | 202 | 82.68% | 0.3267 | +0.0270 [-0.0496, +0.0782] | 0.1279 | 0.0569 | 1.3728 | +0.1808 [+0.0401, +0.5490] | 0.0030 | 0.0010 |
| `S782M_CLEAN_DEDUP` | 92 | 277 | 2603 | 42.25% | 0.1879 | +0.0097 [-0.0236, +0.0350] | 0.1698 | 0.1788 | 1.1581 | +0.2437 [+0.2621, +0.4168] | 0.0010 | 0.0010 |
| `S782M_CLEAN_CONF80` | 79 | 229 | 1710 | 45.77% | 0.2327 | +0.0047 [-0.0333, +0.0340] | 0.3526 | 0.3497 | 1.1835 | +0.1999 [+0.2423, +0.4423] | 0.0010 | 0.0010 |
| `S782M_BAL` | 53 | 161 | 1140 | 51.28% | 0.1702 | +0.0231 [-0.0231, +0.0553] | 0.0430 | 0.0390 | 0.7962 | +0.1920 [+0.1530, +0.3842] | 0.0010 | 0.0010 |
| `S782M_HEL` | 41 | 116 | 1463 | 32.49% | 0.2344 | -0.0010 [-0.0400, +0.0413] | 0.5345 | 0.3277 | 0.8652 | +0.1559 [+0.2242, +0.4112] | 0.0010 | 0.0010 |
| `S01_ALL` | 88 | 97 | 1712 | 78.59% | 0.2757 | +0.1057 [+0.0398, +0.1591] | 0.0010 | 0.0010 | 1.2574 | +0.5711 [+0.5610, +0.7984] | 0.0010 | 0.0010 |
| `S01_PRE2014` | 74 | 80 | 1055 | 76.50% | 0.3991 | +0.1819 [+0.0765, +0.2372] | 0.0010 | 0.0010 | 1.5810 | +0.6953 [+0.6212, +0.9863] | 0.0010 | 0.0010 |
| `S02_ALL` | 195 | 196 | 14722 | 32.55% | 0.2126 | -0.0025 [-0.0145, +0.0095] | 0.7313 | 0.6803 | 1.5762 | +0.2822 [+0.3710, +0.4837] | 0.0010 | 0.0010 |

> **Bootstrap bias note for `excess_I_off`:** In large multi-date cohorts (`S782M_CLEAN_DEDUP`, `S02_ALL`), the date-cluster bootstrap CI for `excess_I_off_run` sits slightly above the full-sample point estimate because resampling dates with replacement duplicates ~37% of bouts (elevating empirical `I_off` relative to independent per-bout shuffles). The exact full-sample permutation p-values (`p_mi_run = 0.0010`) and LODO drop-top-date permutation p-values (`p = 0.0010`–`0.0030`) below do not duplicate bouts and confirm the positive excess cleanly.

## 4. Leave-One-Date-Out (LODO) Sensitivity

| Cohort | `TV_asym` LODO `[min, max]` | Top `TV` date | Drop-top `p_rev_tv` | Drop-top `p_rev_chi2` | `I_off` LODO `[min, max]` | Top `I_off` date | Drop-top excess `I_off` | Drop-top `p_mi_run` |
| --- | --- | --- | ---: | ---: | --- | --- | ---: | ---: |
| `S19A_FOCAL_DEDUP` | [0.3089, 0.3971] | `2014-04-16` | 0.1109 | 0.0220 | [1.2577, 1.5710] | `2016-04-12` | +0.1903 | 0.0030 |
| `S19A_FOCAL_DROP_BOTH` | [0.3085, 0.3985] | `2014-04-16` | 0.1289 | 0.0120 | [1.2596, 1.5714] | `2016-04-12` | +0.2032 | 0.0010 |
| `S782M_CLEAN_DEDUP` | [0.1841, 0.1974] | `2007-07-27` | 0.2697 | 0.2108 | [1.1190, 1.1906] | `2005-07-19` | +0.2246 | 0.0010 |
| `S782M_CLEAN_CONF80` | [0.2271, 0.2442] | `2009-08-07` | 0.5664 | 0.4256 | [1.1172, 1.2149] | `2005-07-19` | +0.1729 | 0.0010 |
| `S782M_BAL` | [0.1627, 0.1850] | `2019-05-15` | 0.0739 | 0.0829 | [0.7489, 0.8529] | `2019-05-15` | +0.1713 | 0.0010 |
| `S782M_HEL` | [0.2299, 0.2532] | `2009-08-11` | 0.6444 | 0.3556 | [0.8415, 0.9077] | `2019-07-24` | +0.1563 | 0.0010 |
| `S01_PRE2014` | [0.3915, 0.4247] | `2010-01-26` | 0.0010 | 0.0010 | [1.5492, 1.6262] | `2011-03-05` | +0.7112 | 0.0010 |
| `S02_ALL` | [0.2116, 0.2254] | `2003-07-01` | 0.7932 | 0.7682 | [1.5167, 1.5947] | `2000-04-09` | +0.2543 | 0.0010 |

## 5. Secondary Exploratory `S02` Per-Clan Breakdown

| Clan | Dates | Off-diag `N` | `TV_asym` | Excess `TV` | `p_rev_tv` | `p_rev_chi2` | `I_off` (bits) | Excess `I_off` run | `p_mi_run` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `FP` | 27 | 1465 | 0.3474 | -0.0027 | 0.6214 | 0.4595 | 1.4892 | +0.0738 | 0.0030 |
| `PALI` | 15 | 1340 | 0.3403 | -0.0211 | 0.9780 | 0.9520 | 1.1314 | +0.0450 | 0.0260 |
| `PO` | 15 | 1428 | 0.2857 | -0.0055 | 0.6424 | 0.7213 | 0.7482 | +0.0395 | 0.0160 |
| `REG` | 50 | 5063 | 0.1566 | -0.0023 | 0.6593 | 0.2418 | 0.9814 | +0.1937 | 0.0010 |
| `RI` | 19 | 1313 | 0.3785 | -0.0059 | 0.7333 | 0.7902 | 1.6336 | +0.0762 | 0.0040 |
| `SH` | 53 | 3273 | 0.3492 | +0.0070 | 0.1958 | 0.1818 | 1.2914 | +0.1756 | 0.0010 |
| `SI` | 16 | 840 | 0.4071 | +0.0263 | 0.0260 | 0.0529 | 1.5558 | +0.1974 | 0.0010 |

## 6. Top Asymmetric Transition Pairs (Per-Cohort Breakdown)

### `S19A_FOCAL_DEDUP`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `5R1` <-> `8R` | 0 | 5 | 5.00 | 0 / 5 / 0 |
| `1+1+3` <-> `8R` | 3 | 0 | 3.00 | 2 / 0 / 0 |
| `10R` <-> `5R2` | 0 | 2 | 2.00 | 0 / 1 / 0 |
| `7D2` <-> `9R` | 2 | 0 | 2.00 | 2 / 0 / 0 |
| `8R` <-> `9R` | 2 | 0 | 2.00 | 2 / 0 / 0 |

### `S782M_CLEAN_DEDUP`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `41` <-> `52` | 0 | 6 | 6.00 | 0 / 4 / 0 |
| `31` <-> `32` | 0 | 5 | 5.00 | 0 / 4 / 0 |
| `42` <-> `53` | 1 | 7 | 4.50 | 0 / 4 / 1 |
| `54` <-> `81` | 0 | 4 | 4.00 | 0 / 4 / 0 |
| `54` <-> `55` | 3 | 10 | 3.77 | 1 / 7 / 2 |

### `S782M_BAL`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `41` <-> `52` | 0 | 6 | 6.00 | 0 / 4 / 0 |
| `41` <-> `46` | 8 | 2 | 3.60 | 5 / 1 / 1 |
| `33` <-> `42` | 0 | 3 | 3.00 | 0 / 3 / 0 |
| `43` <-> `54` | 1 | 5 | 2.67 | 0 / 3 / 1 |
| `31` <-> `43` | 16 | 26 | 2.38 | 4 / 10 / 4 |

### `S01_PRE2014`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `8i` <-> `9i` | 34 | 0 | 34.00 | 27 / 0 / 0 |
| `5R1` <-> `6i` | 30 | 1 | 27.13 | 21 / 0 / 1 |
| `6i` <-> `7i` | 30 | 2 | 24.50 | 24 / 1 / 1 |
| `1+1+3` <-> `6i` | 24 | 0 | 24.00 | 15 / 0 / 0 |
| `7i` <-> `8i` | 26 | 1 | 23.15 | 18 / 0 / 0 |

### `S02_ALL`

| Pair (`A <-> B`) | `N(A -> B)` | `N(B -> A)` | Pair `Chi2` | Dates (`A->B` / `B->A` / tie) |
| --- | ---: | ---: | ---: | --- |
| `108` <-> `66` | 0 | 7 | 7.00 | 0 / 7 / 0 |
| `109` <-> `62` | 0 | 6 | 6.00 | 0 / 6 / 0 |
| `311` <-> `72` | 0 | 6 | 6.00 | 0 / 6 / 0 |
| `33` <-> `55` | 6 | 0 | 6.00 | 4 / 0 / 0 |
| `53` <-> `71` | 0 | 6 | 6.00 | 0 / 6 / 0 |

## 7. Pre-Registered Verdict Checklist

- `S19A_FOCAL_DEDUP` passes Time-Irreversibility: **`False`**
- `S782M_CLEAN_DEDUP` passes Time-Irreversibility: **`False`**
- `S19A_FOCAL_DEDUP` passes Off-Diagonal Markov MI: **`True`**
- `S782M_CLEAN_DEDUP` passes Off-Diagonal Markov MI: **`True`**
- Final pre-registered verdict: **`PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV`** -> [`theories/current/coda-transition-irreversibility.md`](../../theories/current/coda-transition-irreversibility.md)

## 8. Independent Replay

From the repository root with `$D` pointing to the external verified catalogues directory:

```sh
python3 -I experiments/coda-transition-irreversibility/score.py --inputs-dir "$D" --json-out experiments/coda-transition-irreversibility/results.json
python3 -I experiments/coda-transition-irreversibility/check.py --inputs-dir "$D" --results experiments/coda-transition-irreversibility/results.json
```
