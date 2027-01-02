# T-4568 · Coda-Type Novelty Timing Across Oceans: Full Report

- **Verdict:** `HETEROGENEOUS_OR_NULL` → summary note in [`theories/failed/coda-type-novelty-timing.md`](../../theories/failed/coda-type-novelty-timing.md)
- **Frozen Plan:** [`plan.md`](plan.md) (committed at `dd43195411` before writing or running `score.py`)
- **Inputs:** `S19A` (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`; provisional focal/caller labels), `S782M` (SHA-256 `67148f6eed6d8373755eabe9409941e4fc033d34c365949d3a77897f5ebe2d71`), and [`tools/coda-pairs.csv`](../../tools/coda-pairs.csv)
- **Resampling:** deterministic seed `20261228`, `B = 2000` date-cluster bootstrap draws, `P = 2000` within-stratum permutations, bout gap `<= 10.0 s`
- **Centroid Definition Note:** Section 3 reports the originally scored **contrast-specific centroid** (`r_bar` computed over tokens retained in the contrast, excluding `pos == 0` tokens from `A1` and `switch_in_within` tokens from `A3`; identical to full-stratum on `A2`). Section 4 reports the post-hoc **full-stratum centroid** sensitivity matching [`plan.md`](plan.md) line 16 literally (`r_bar` over all kept tokens in `(Date, Tag/File, CodaType, nClicks)`, while still excluding `pos == 0` from the `A1` comparison) and the post-hoc **S19A 51-pair dual-credited wearer drop-both** sensitivity.
- **Framing:** Exploratory reanalysis of familiar public catalogues (`S19A`, `S782M`); no discovery status or progress bar is changed.

## 1. Sample Hygiene and Deduplication Counts

- **`S19A` (Dominica DTAG; provisional `Focal == 1` caller labels):** `3933` total rows → dropped `2510` non-focal, `124` multi-tag duplicates (`tools/coda-pairs.csv`), `0` single-tag duplicates, `1` `< 3`-click rows, `1` invalid-ICI rows → **`1297` kept focal codas** across **`14` normalized dates**, `21` tags, and `219` bouts.
- **`S19A` post-hoc dual-credited wearer drop-both sensitivity:** additionally removing the remaining row of all `51` `tools/coda-pairs.csv` (`table == "S19A"`) pairs where both rows have `Focal == 1` (`175` multi-tag rows dropped total) → **`1246` kept focal codas** across `14` dates, `21` tags, and `211` bouts.
- **`S782M` (Mediterranean clean, primary exact-dup dedup):** `5291` total rows → dropped `412` contaminated, `17` exact-duplicate clean Balearic rows (2 of the 19 exact-duplicate rows were already in `contam`), `1` invalid-ICI row → **`4861` kept clean codas** across **`110` dates** and `354` recording files (`BAL`: `2562` codas / `71` dates; `HEL`: `2299` codas / `41` dates; `codamax >= 0.80`: `3487` codas / `106` dates).
- **`S782M` `T-3340` 33-row dedup sensitivity:** dropped `30` clean `T-3340` duplicate rows (3 of the 33 were already `contam`) → **`4848` kept codas** across `110` dates.

## 2. Pre-Registered Decision Checklist (Primary Contrast A1)

| Criterion (Primary A1) | Tempo (`ln Dur`) | Rhythm Deviation (contrast-specific centroid) | Rhythm Deviation (post-hoc full-stratum centroid, `plan.md:16`) |
| --- | :---: | :---: | :---: |
| C1: Same sign in `S19A` and `S782M_ALL` | FAIL | PASS | PASS |
| C2: 95% date-bootstrap CI excludes 0 & perm `p < 0.01` in both | FAIL | FAIL | FAIL |
| C3: Bout/file-position OLS (`ln(1+pos)`) same sign & 95% CI excludes 0 in both | FAIL | FAIL | FAIL |
| C4: LODO range does not cross 0 in either ocean | FAIL | PASS | PASS |
| C5: `S782M` `codamax >= 0.80` 95% CI excludes 0 & no opposite-sign `BAL`/`HEL` | FAIL | PASS | FAIL |
| **Outcome Supported** | FAIL | FAIL | FAIL |

**Gate comparison:** Switching from the contrast-specific centroid to the literal `plan.md:16` full-stratum centroid changes gate(s) `c5_med_sub` (`S782M` `codamax >= 0.80` A1 rhythm deviation shifts from `+0.00402` `[+0.00018, +0.00795]` to `+0.00381` `[-0.00014, +0.00771]`, so C5 flips from PASS to FAIL). The overall verdict remains **`HETEROGENEOUS_OR_NULL`** under both centroid definitions and under the `S19A` 51-pair drop-both sensitivity.

## 3.1. Primary Contrast A1: Mid-Bout / Mid-File Switch-In vs. Immediate Repeat (`pos >= 1`)

### Tempo (`ln Dur`)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 13 | 47 | 144 / 791 | -0.02467 | [-0.04646, +0.00790] | 0.1664 | [-0.02868, -0.01600] | -0.00386 | -0.02640 [-0.04310, +0.00572] | 3/7 |
| Mediterranean pooled (`S782M`, clean) | 81 | 462 | 1522 / 1681 | +0.00100 | [-0.00852, +0.01057] | 0.8691 | [-0.00102, +0.00272] | -0.00420 | +0.00257 [-0.00676, +0.01241] | 13/21 |
| Mediterranean Balearic (`BAL`) | 42 | 235 | 707 / 1010 | +0.00069 | [-0.00844, +0.01136] | 0.9075 | [-0.00111, +0.00413] | +0.00438 | +0.00251 [-0.00719, +0.01444] | 4/9 |
| Mediterranean Hellenic (`HEL`) | 41 | 227 | 815 / 671 | +0.00132 | [-0.01670, +0.01589] | 0.8901 | [-0.00301, +0.00393] | -0.01121 | +0.00263 [-0.01497, +0.01686] | 9/18 |
| Mediterranean `codamax >= 0.80` | 71 | 321 | 913 / 1141 | -0.00985 | [-0.02284, +0.00146] | 0.2349 | [-0.01221, -0.00788] | -0.01796 | -0.00909 [-0.02144, +0.00182] | 12/21 |
| Mediterranean `T-3340` 33-row dedup | 81 | 462 | 1521 / 1669 | +0.00093 | [-0.00837, +0.01084] | 0.8816 | [-0.00109, +0.00265] | -0.00427 | +0.00247 [-0.00667, +0.01273] | 13/21 |

### Rhythm Deviation (`||r_i - r_bar||_2`, contrast-specific centroid)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 13 | 41 | 135 / 770 | +0.00803 | [+0.00444, +0.01103] | 0.0010 | [+0.00744, +0.00878] | +0.00966 | +0.00823 [+0.00437, +0.01120] | 4/5 |
| Mediterranean pooled (`S782M`, clean) | 75 | 373 | 1433 / 1592 | +0.00206 | [-0.00063, +0.00446] | 0.0855 | [+0.00172, +0.00256] | +0.00187 | +0.00198 [-0.00068, +0.00435] | 12/21 |
| Mediterranean Balearic (`BAL`) | 36 | 191 | 663 / 966 | +0.00243 | [-0.00088, +0.00518] | 0.0660 | [+0.00183, +0.00331] | +0.00344 | +0.00246 [-0.00076, +0.00505] | 5/9 |
| Mediterranean Hellenic (`HEL`) | 41 | 182 | 770 / 626 | +0.00164 | [-0.00236, +0.00592] | 0.4433 | [+0.00079, +0.00271] | +0.00058 | +0.00151 [-0.00247, +0.00586] | 10/18 |
| Mediterranean `codamax >= 0.80` | 66 | 254 | 846 / 1074 | +0.00402 | [+0.00018, +0.00795] | 0.0125 | [+0.00327, +0.00504] | +0.00415 | +0.00403 [+0.00018, +0.00791] | 15/21 |
| Mediterranean `T-3340` 33-row dedup | 75 | 373 | 1432 / 1580 | +0.00204 | [-0.00057, +0.00434] | 0.1044 | [+0.00170, +0.00256] | +0.00185 | +0.00197 [-0.00065, +0.00429] | 12/21 |

## 3.2. Secondary Contrast A2: All Novel / Switch-In vs. Immediate Repeat (`pos == 0` or switch-in)

### Tempo (`ln Dur`)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 14 | 60 | 334 / 886 | +0.01261 | [-0.00325, +0.03553] | 0.2669 | [+0.00911, +0.02081] | +0.02236 | -0.02011 [-0.03625, +0.00840] | 5/9 |
| Mediterranean pooled (`S782M`, clean) | 103 | 546 | 1722 / 1904 | +0.00185 | [-0.00772, +0.01118] | 0.7441 | [+0.00026, +0.00387] | -0.00329 | +0.00541 [-0.00381, +0.01492] | 13/21 |
| Mediterranean Balearic (`BAL`) | 64 | 304 | 851 / 1200 | +0.00217 | [-0.00852, +0.01272] | 0.6837 | [+0.00023, +0.00600] | -0.00061 | +0.00615 [-0.00420, +0.01917] | 4/10 |
| Mediterranean Hellenic (`HEL`) | 41 | 242 | 871 / 704 | +0.00145 | [-0.01503, +0.01697] | 0.8896 | [-0.00225, +0.00470] | -0.00635 | +0.00421 [-0.01162, +0.01900] | 9/18 |
| Mediterranean `codamax >= 0.80` | 98 | 416 | 1092 / 1443 | -0.00720 | [-0.01948, +0.00389] | 0.3248 | [-0.00918, -0.00446] | -0.01426 | -0.00620 [-0.01699, +0.00404] | 12/21 |
| Mediterranean `T-3340` 33-row dedup | 103 | 546 | 1721 / 1892 | +0.00177 | [-0.00760, +0.01095] | 0.7471 | [+0.00018, +0.00379] | -0.00335 | +0.00537 [-0.00422, +0.01491] | 13/21 |

### Rhythm Deviation (`||r_i - r_bar||_2`, contrast-specific centroid)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 14 | 57 | 322 / 878 | +0.00450 | [+0.00134, +0.00756] | 0.0030 | [+0.00362, +0.00540] | +0.00455 | +0.00781 [+0.00405, +0.01046] | 6/8 |
| Mediterranean pooled (`S782M`, clean) | 93 | 442 | 1618 / 1800 | +0.00240 | [+0.00033, +0.00441] | 0.0325 | [+0.00213, +0.00285] | +0.00316 | +0.00209 [-0.00006, +0.00408] | 13/21 |
| Mediterranean Balearic (`BAL`) | 54 | 242 | 789 / 1138 | +0.00256 | [-0.00020, +0.00493] | 0.0260 | [+0.00208, +0.00324] | +0.00483 | +0.00256 [-0.00021, +0.00490] | 6/9 |
| Mediterranean Hellenic (`HEL`) | 41 | 200 | 829 / 662 | +0.00221 | [-0.00157, +0.00569] | 0.2694 | [+0.00145, +0.00321] | +0.00121 | +0.00176 [-0.00196, +0.00534] | 12/18 |
| Mediterranean `codamax >= 0.80` | 87 | 330 | 1006 / 1357 | +0.00371 | [+0.00039, +0.00730] | 0.0085 | [+0.00320, +0.00448] | +0.00413 | +0.00359 [+0.00025, +0.00716] | 19/21 |
| Mediterranean `T-3340` 33-row dedup | 93 | 442 | 1617 / 1788 | +0.00238 | [+0.00021, +0.00441] | 0.0355 | [+0.00210, +0.00284] | +0.00314 | +0.00207 [-0.00012, +0.00411] | 13/21 |

## 3.3. Secondary Contrast A3: First-in-Bout / First-in-File vs. Immediate Repeat (`pos == 0` vs. repeat)

### Tempo (`ln Dur`)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 14 | 49 | 190 / 821 | +0.03171 | [+0.00466, +0.06775] | 0.0200 | [+0.02343, +0.04272] | +0.03481 | -0.04402 [-0.06537, +0.01891] | 3/7 |
| Mediterranean pooled (`S782M`, clean) | 91 | 200 | 200 / 851 | +0.00578 | [-0.02163, +0.03128] | 0.5662 | [+0.00066, +0.01308] | +0.00085 | +0.01342 [-0.01998, +0.04438] | 5/13 |
| Mediterranean Balearic (`BAL`) | 60 | 144 | 144 / 640 | +0.00621 | [-0.01309, +0.02461] | 0.4608 | [+0.00150, +0.01186] | +0.00275 | +0.02805 [+0.00136, +0.05879] | 3/7 |
| Mediterranean Hellenic (`HEL`) | 33 | 56 | 56 / 211 | +0.00464 | [-0.07597, +0.07981] | 0.8671 | [-0.01471, +0.03204] | -0.00009 | -0.02347 [-0.11381, +0.05922] | 2/6 |
| Mediterranean `codamax >= 0.80` | 86 | 179 | 179 / 830 | +0.00344 | [-0.02676, +0.03364] | 0.7261 | [-0.00328, +0.01149] | -0.00874 | +0.00323 [-0.02657, +0.03143] | 6/11 |
| Mediterranean `T-3340` 33-row dedup | 91 | 200 | 200 / 846 | +0.00567 | [-0.02068, +0.03091] | 0.5682 | [+0.00055, +0.01296] | +0.00069 | +0.01412 [-0.01904, +0.04731] | 5/13 |

### Rhythm Deviation (`||r_i - r_bar||_2`, contrast-specific centroid)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 14 | 39 | 175 / 800 | +0.00152 | [-0.00211, +0.00594] | 0.3398 | [+0.00010, +0.00229] | +0.00128 | +0.00876 [+0.00111, +0.01347] | 3/6 |
| Mediterranean pooled (`S782M`, clean) | 72 | 136 | 136 / 787 | +0.00654 | [+0.00249, +0.01110] | 0.0015 | [+0.00538, +0.00732] | +0.00673 | +0.00679 [-0.00044, +0.01277] | 7/9 |
| Mediterranean Balearic (`BAL`) | 47 | 98 | 98 / 594 | +0.00432 | [+0.00050, +0.00799] | 0.0280 | [+0.00351, +0.00509] | +0.00469 | +0.00618 [-0.00069, +0.01192] | 5/7 |
| Mediterranean Hellenic (`HEL`) | 27 | 38 | 38 / 193 | +0.01249 | [+0.00228, +0.02341] | 0.0170 | [+0.00838, +0.01418] | +0.00877 | +0.00923 [-0.00621, +0.02493] | 3/3 |
| Mediterranean `codamax >= 0.80` | 68 | 124 | 124 / 775 | +0.00433 | [-0.00044, +0.00995] | 0.0220 | [+0.00304, +0.00516] | +0.00502 | +0.00430 [-0.00137, +0.00946] | 5/7 |
| Mediterranean `T-3340` 33-row dedup | 72 | 136 | 136 / 782 | +0.00652 | [+0.00247, +0.01095] | 0.0015 | [+0.00536, +0.00730] | +0.00670 | +0.00674 [-0.00019, +0.01322] | 7/9 |

## 4. Post-Hoc Sensitivities

### 4.1. Full-Stratum Centroid Sensitivity (`plan.md` line 16 literal definition)

Computes the stratum centroid `r_bar` across **all kept tokens** in `(Date, Tag/File, CodaType, nClicks)` before filtering to the contrast, while still restricting the `A1` comparison to `pos >= 1` (`switch_in_within` vs. `repeat`) and requiring `n1 >= 1, n0 >= 1, n1 + n0 >= 3`. Tempo does not use a centroid and is unchanged; `A2` (`novel_all` vs. `repeat`) includes every kept token in the contrast so its full-stratum and contrast-specific centroids are identical.

#### Rhythm Deviation (`||r_i - r_bar||_2`, full-stratum centroid) — A1 (Mid-Bout / Mid-File Switch-In vs. Repeat, `pos >= 1`)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 13 | 41 | 135 / 770 | +0.00879 | [+0.00511, +0.01223] | 0.0015 | [+0.00816, +0.00962] | +0.01057 | +0.00907 [+0.00516, +0.01258] | 4/5 |
| Mediterranean pooled (`S782M`, clean) | 75 | 373 | 1433 / 1592 | +0.00195 | [-0.00067, +0.00409] | 0.1124 | [+0.00162, +0.00245] | +0.00184 | +0.00188 [-0.00072, +0.00399] | 13/21 |
| Mediterranean Balearic (`BAL`) | 36 | 191 | 663 / 966 | +0.00231 | [-0.00104, +0.00516] | 0.0790 | [+0.00174, +0.00317] | +0.00380 | +0.00236 [-0.00088, +0.00504] | 5/9 |
| Mediterranean Hellenic (`HEL`) | 41 | 182 | 770 / 626 | +0.00155 | [-0.00259, +0.00546] | 0.4453 | [+0.00068, +0.00260] | +0.00026 | +0.00140 [-0.00279, +0.00526] | 11/18 |
| Mediterranean `codamax >= 0.80` | 66 | 254 | 846 / 1074 | +0.00381 | [-0.00014, +0.00771] | 0.0230 | [+0.00316, +0.00480] | +0.00372 | +0.00381 [-0.00016, +0.00768] | 17/21 |
| Mediterranean `T-3340` 33-row dedup | 75 | 373 | 1432 / 1580 | +0.00192 | [-0.00081, +0.00414] | 0.1224 | [+0.00160, +0.00244] | +0.00182 | +0.00186 [-0.00085, +0.00407] | 12/21 |

#### Rhythm Deviation (`||r_i - r_bar||_2`, full-stratum centroid) — A3 (First-in-Bout / First-in-File vs. Repeat, `pos == 0` vs. repeat)

| Dataset | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Dominica DTAG (`S19A`, provisional `Focal=1`) | 14 | 39 | 175 / 800 | +0.00183 | [-0.00186, +0.00621] | 0.2474 | [+0.00039, +0.00243] | +0.00137 | +0.00877 [+0.00147, +0.01367] | 4/6 |
| Mediterranean pooled (`S782M`, clean) | 72 | 136 | 136 / 787 | +0.00617 | [+0.00247, +0.01020] | 0.0070 | [+0.00548, +0.00683] | +0.00619 | +0.00462 [-0.00310, +0.01097] | 6/9 |
| Mediterranean Balearic (`BAL`) | 47 | 98 | 98 / 594 | +0.00426 | [+0.00009, +0.00823] | 0.0345 | [+0.00330, +0.00510] | +0.00432 | +0.00506 [-0.00234, +0.01125] | 4/7 |
| Mediterranean Hellenic (`HEL`) | 27 | 38 | 38 / 193 | +0.01131 | [+0.00150, +0.02021] | 0.0655 | [+0.00893, +0.01334] | +0.00870 | +0.00432 [-0.01166, +0.01873] | 3/3 |
| Mediterranean `codamax >= 0.80` | 68 | 124 | 124 / 775 | +0.00478 | [+0.00027, +0.00988] | 0.0195 | [+0.00363, +0.00554] | +0.00599 | +0.00363 [-0.00164, +0.00849] | 5/7 |
| Mediterranean `T-3340` 33-row dedup | 72 | 136 | 136 / 782 | +0.00610 | [+0.00198, +0.01007] | 0.0045 | [+0.00541, +0.00676] | +0.00615 | +0.00451 [-0.00302, +0.01088] | 6/9 |

### 4.2. Dominica `S19A` Drop-Both Dual-Credited Wearer Sensitivity (51 pairs)

Because `S19A` `Focal == 1` caller labels are provisional, this post-hoc sensitivity drops **both** rows of the `51` `tools/coda-pairs.csv` (`table == "S19A"`) pairs where both rows carry `Focal == 1` (leaving `1246` kept focal codas across `14` dates, `21` tags, and `211` bouts). Neither centroid definition changes any decision gate or the `HETEROGENEOUS_OR_NULL` verdict.

| Outcome & Centroid Definition (Primary A1, `S19A` drop-both) | Dates | Strata | Novel / Repeat | CMH | 95% Date-Boot CI | Perm `p` | LODO Range | Equal-Date | Pos-OLS `beta_novel` (95% CI) | Types Same Sign |
| --- | ---: | ---: | ---: | ---: | :---: | ---: | :---: | ---: | :---: | ---: |
| Tempo (`ln Dur`) | 13 | 45 | 142 / 753 | -0.02441 | [-0.04570, +0.00854] | 0.1679 | [-0.02847, -0.01552] | -0.00948 | -0.02581 [-0.04164, +0.00490] | 3/7 |
| Rhythm Deviation (contrast-specific centroid) | 13 | 40 | 134 / 733 | +0.00788 | [+0.00399, +0.01109] | 0.0015 | [+0.00726, +0.00862] | +0.00979 | +0.00806 [+0.00391, +0.01141] | 4/5 |
| Rhythm Deviation (full-stratum centroid) | 13 | 40 | 134 / 733 | +0.00866 | [+0.00509, +0.01211] | 0.0005 | [+0.00801, +0.00949] | +0.01080 | +0.00892 [+0.00519, +0.01245] | 4/5 |

## 5. Per-Type Heterogeneity on Primary Contrast A1 (Contrast-Specific Centroid for Rhythm)

### Dominica (`S19A`, provisional `Focal=1`) — A1 Tempo (types with `>= 2` dates and `>= 10` matched tokens)

| CodaType | Dates | Strata | Novel | Repeat | CMH Estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 11 | 14 | 59 | 576 | -0.06371 |
| `5R1` | 8 | 9 | 21 | 112 | +0.00703 |
| `10i` | 2 | 2 | 5 | 25 | +0.26758 |
| `6i` | 4 | 4 | 22 | 4 | -0.17667 |
| `4R2` | 2 | 3 | 5 | 19 | -0.07945 |
| `5R2` | 2 | 2 | 3 | 18 | +0.01293 |
| `9i` | 3 | 3 | 7 | 5 | +0.00687 |

### Dominica (`S19A`, provisional `Focal=1`) — A1 Rhythm Deviation (contrast-specific centroid) (types with `>= 2` dates and `>= 10` matched tokens)

| CodaType | Dates | Strata | Novel | Repeat | CMH Estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 10 | 12 | 57 | 574 | +0.00780 |
| `5R1` | 8 | 9 | 21 | 112 | +0.00949 |
| `6i` | 3 | 3 | 21 | 3 | +0.04828 |
| `5R2` | 2 | 2 | 3 | 18 | -0.00296 |
| `9i` | 3 | 3 | 7 | 5 | +0.00344 |

### Mediterranean (`S782M_ALL`) — A1 Tempo (types with `>= 2` dates and `>= 10` matched tokens)

| CodaType | Dates | Strata | Novel | Repeat | CMH Estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| `43` | 27 | 65 | 212 | 474 | -0.01503 |
| `49` | 28 | 43 | 216 | 243 | +0.01104 |
| `47` | 23 | 35 | 165 | 122 | -0.01575 |
| `41` | 15 | 30 | 86 | 166 | +0.00420 |
| `42` | 20 | 36 | 121 | 128 | -0.00605 |
| `46` | 20 | 36 | 108 | 94 | +0.06160 |
| `45` | 27 | 38 | 86 | 111 | -0.03043 |
| `54` | 23 | 27 | 112 | 44 | +0.03857 |
| `33` | 14 | 19 | 60 | 52 | -0.01137 |
| `71` | 13 | 15 | 54 | 30 | +0.03345 |
| `31` | 17 | 19 | 41 | 40 | +0.01758 |
| `61` | 13 | 20 | 48 | 32 | +0.01332 |

### Mediterranean (`S782M_ALL`) — A1 Rhythm Deviation (contrast-specific centroid) (types with `>= 2` dates and `>= 10` matched tokens)

| CodaType | Dates | Strata | Novel | Repeat | CMH Estimate |
| --- | ---: | ---: | ---: | ---: | ---: |
| `43` | 25 | 57 | 204 | 466 | +0.00506 |
| `49` | 26 | 39 | 212 | 239 | -0.00004 |
| `47` | 21 | 30 | 160 | 117 | -0.00347 |
| `41` | 13 | 26 | 82 | 162 | -0.00074 |
| `42` | 16 | 23 | 108 | 115 | +0.00318 |
| `46` | 18 | 29 | 101 | 87 | -0.00368 |
| `45` | 24 | 32 | 80 | 105 | +0.00065 |
| `54` | 17 | 20 | 105 | 37 | +0.01006 |
| `33` | 13 | 17 | 58 | 50 | +0.00025 |
| `71` | 10 | 12 | 51 | 27 | -0.00107 |
| `31` | 12 | 13 | 35 | 34 | +0.00341 |
| `61` | 8 | 12 | 40 | 24 | +0.01029 |

## 6. Reproduction Commands

```bash
python3 -I experiments/coda-type-novelty-timing/score.py --self-test
python3 -I experiments/coda-type-novelty-timing/score.py --data-dir "$WHALES2HUMAN_INPUTS"
python3 -I experiments/coda-type-novelty-timing/check.py --data-dir "$WHALES2HUMAN_INPUTS"
```
