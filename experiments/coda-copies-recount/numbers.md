# Three studies with each coda counted once: all numbers

Written by [recount.py](recount.py) from the results. [Plan](plan.md) · [Values to full precision](numbers.json).

- **As published:** every row, as on the pages. The programs gave the published results again within 1e-9.
- **Each coda once:** the main count of the plan.
- **Without all listed rows:** the second count. It also loses codas whose other row the study had dropped.

## #3182: profile of a coda, forecast from other days

| | As published | Each coda once | Without all listed rows |
| --- | --- | --- | --- |
| Rows left out | none | 420 of DominicaCodas | 445 of DominicaCodas |
| `S01_ALL`: rule of the plan | `SUPPORTED` | `SUPPORTED` | `SUPPORTED` |
| `S01_ALL`: cells / dates | 604 / 97 | 601 / 97 | 601 / 97 |
| `S01_ALL`: error by form, by click count, zero | 0.060936, 0.114664, 0.151210 | 0.060479, 0.114391, 0.151260 | 0.060517, 0.114355, 0.151222 |
| `S01_ALL`: less error than click count / zero | +46.9% / +59.7% | +47.1% / +60.0% | +47.1% / +60.0% |
| `S01_ALL`: 95% interval against click count | [+0.040758, +0.066813] | [+0.041052, +0.066974] | [+0.040962, +0.066924] |
| `S01_ALL`: 95% interval against zero | [+0.074044, +0.107859] | [+0.074556, +0.108192] | [+0.074451, +0.108155] |
| `S01_ALL`: p of the shuffled labels | 0.0050 (0 of 199) | 0.0050 (0 of 199) | 0.0050 (0 of 199) |
| `S01_CROSS_CLAN`: rule of the plan | `FAILED_NULL` | `FAILED_NULL` | `FAILED_NULL` |
| `S01_CROSS_CLAN`: cells / dates | 307 / 76 | 305 / 76 | 305 / 76 |
| `S01_CROSS_CLAN`: error by form, by click count, zero | 0.095356, 0.083585, 0.080113 | 0.095287, 0.083684, 0.080262 | 0.095355, 0.083617, 0.080194 |
| `S01_CROSS_CLAN`: less error than click count / zero | -14.1% / -19.0% | -13.9% / -18.7% | -14.0% / -18.9% |
| `S01_CROSS_CLAN`: 95% interval against click count | [-0.024222, +0.000266] | [-0.024014, +0.000475] | [-0.024174, +0.000350] |
| `S01_CROSS_CLAN`: 95% interval against zero | [-0.028838, -0.001804] | [-0.028623, -0.001635] | [-0.028773, -0.001653] |
| `S01_CROSS_CLAN`: p of the shuffled labels | 0.9450 (188 of 199) | 0.9550 (190 of 199) | 0.9550 (190 of 199) |
| Day-to-day variation: true days | 0.060936 | 0.060479 | 0.060517 |
| Day-to-day variation: shuffled days | 0.039965 (0.034086 to 0.045712) | 0.040034 (0.035366 to 0.044286) | 0.040165 (0.035657 to 0.047161) |
| Day-to-day variation: difference | +0.020971 | +0.020445 | +0.020352 |
| Day-to-day variation: shuffles that reach the true value, p | 0 of 200, 0.0050 | 0 of 200, 0.0050 | 0 of 200, 0.0050 |
| Random labels on real codas: less error than click count, trials that pass | +54.9% (+47.7% to +62.0%), 20 of 20 | +53.4% (+46.0% to +60.6%), 20 of 20 | +53.5% (+45.1% to +61.0%), 20 of 20 |
| Random labels on shuffled gaps: less error than click count, trials that pass | +46.5% (+39.6% to +53.1%), 20 of 20 | +48.0% (+36.5% to +58.9%), 20 of 20 | +47.1% (+37.3% to +52.0%), 20 of 20 |
| `EC1` cells with 2 to 6 donor codas on 2 or 3 days | 189 of 256 | 188 of 254 | 188 of 254 |
| Small samples inside `EC1`: draws that pass | 27 of 300 | 29 of 300 | 28 of 300 |

## T-3551: evenness and number of clicks

| | As published | Each coda once | Without all listed rows |
| --- | --- | --- | --- |
| Rows left out | none | 417 of DominicaCodas, 51 of S19A | 445 of DominicaCodas, 454 of S19A |
| Verdict | `HETEROGENEOUS_OR_NULL` | `HETEROGENEOUS_OR_NULL` | `HETEROGENEOUS_OR_NULL` |
| `S01_EC1`: codas | 7173 | 6756 | 6749 |
| `S01_EC1`: whole coda | -0.02284 [-0.03486, -0.01135], p 0.0005, 74 dates, `NEGATIVE` | -0.02267 [-0.03385, -0.01155], p 0.0004, 74 dates, `NEGATIVE` | -0.02243 [-0.03379, -0.01113], p 0.0004, 74 dates, `NEGATIVE` |
| `S01_EC1`: last gap dropped, 5 clicks or more | -0.03117 [-0.03597, -0.02617], p 0.0001, 65 dates, `NEGATIVE` | -0.03654 [-0.04148, -0.03149], p 0.0001, 65 dates, `NEGATIVE` | -0.03036 [-0.03532, -0.02534], p 0.0001, 65 dates, `NEGATIVE` |
| `S01_EC1`: equal gaps, whole coda | -0.03780 | -0.03760 | -0.03731 |
| `S01_EC1`: equal gaps, last gap dropped | -0.03942 | -0.04470 | -0.03847 |
| `S01_EC1`: evenness itself, no baseline, whole coda | +0.01496 | +0.01492 | +0.01488 |
| `S01_EC1`: evenness itself, no baseline, last gap dropped | +0.00824 | +0.00816 | +0.00810 |
| `S01_EC1`: whole coda, 5 clicks or more | -0.01729 [-0.02359, -0.01086], p 0.0001, 65 dates | -0.02174 [-0.02799, -0.01506], p 0.0001, 65 dates | -0.02260 [-0.02893, -0.01601], p 0.0001, 65 dates |
| `S01_EC1`: last gap dropped, 4-click codas kept | -0.03295 [-0.04193, -0.02286], p 0.0001, 74 dates | -0.03014 [-0.03908, -0.02035], p 0.0001, 74 dates | -0.03076 [-0.03974, -0.02069], p 0.0001, 74 dates |
| `S01_EC1`: 4-click codas | 726 | 724 | 724 |
| `S01_EC2`: codas | 849 | 849 | 849 |
| `S01_EC2`: whole coda | -0.01220 [-0.01967, -0.00761], p 0.0314, 6 dates, `NEGATIVE` | -0.01220 [-0.01967, -0.00761], p 0.0314, 6 dates, `NEGATIVE` | -0.01220 [-0.01967, -0.00761], p 0.0314, 6 dates, `NEGATIVE` |
| `S01_EC2`: last gap dropped, 5 clicks or more | -0.01431 [-0.01707, -0.01241], p 0.0319, 6 dates, `NEGATIVE` | -0.01431 [-0.01707, -0.01241], p 0.0319, 6 dates, `NEGATIVE` | -0.01431 [-0.01707, -0.01241], p 0.0319, 6 dates, `NEGATIVE` |
| `S01_EC2`: equal gaps, whole coda | -0.00874 | -0.00874 | -0.00874 |
| `S01_EC2`: equal gaps, last gap dropped | -0.01284 | -0.01284 | -0.01284 |
| `S01_EC2`: evenness itself, no baseline, whole coda | -0.00346 | -0.00346 | -0.00346 |
| `S01_EC2`: evenness itself, no baseline, last gap dropped | -0.00147 | -0.00147 | -0.00147 |
| `S01_EC2`: whole coda, 5 clicks or more | -0.01259 [-0.01951, -0.00888], p 0.0317, 6 dates | -0.01259 [-0.01951, -0.00888], p 0.0317, 6 dates | -0.01259 [-0.01951, -0.00888], p 0.0317, 6 dates |
| `S01_EC2`: last gap dropped, 4-click codas kept | -0.01354 [-0.01637, -0.01113], p 0.0298, 6 dates | -0.01354 [-0.01637, -0.01113], p 0.0298, 6 dates | -0.01354 [-0.01637, -0.01113], p 0.0298, 6 dates |
| `S01_EC2`: 4-click codas | 40 | 40 | 40 |
| `S19A_FOCAL`: codas | 1353 | 1302 | 1232 |
| `S19A_FOCAL`: whole coda | -0.01977 [-0.03593, -0.00401], p 0.0328, 13 dates, `NEGATIVE` | -0.02004 [-0.03645, -0.00415], p 0.0312, 13 dates, `NEGATIVE` | -0.02070 [-0.03645, -0.00527], p 0.0211, 13 dates, `NEGATIVE` |
| `S19A_FOCAL`: last gap dropped, 5 clicks or more | -0.04291 [-0.06425, -0.02466], p 0.0005, 13 dates, `NEGATIVE` | -0.04856 [-0.07220, -0.02827], p 0.0002, 13 dates, `NEGATIVE` | -0.04148 [-0.06367, -0.02245], p 0.0008, 13 dates, `NEGATIVE` |
| `S19A_FOCAL`: equal gaps, whole coda | -0.03282 | -0.03346 | -0.03390 |
| `S19A_FOCAL`: equal gaps, last gap dropped | -0.03723 | -0.04319 | -0.03620 |
| `S19A_FOCAL`: evenness itself, no baseline, whole coda | +0.01305 | +0.01342 | +0.01321 |
| `S19A_FOCAL`: evenness itself, no baseline, last gap dropped | -0.00568 | -0.00537 | -0.00528 |
| `S19A_FOCAL`: whole coda, 5 clicks or more | -0.02414 [-0.03983, -0.00828], p 0.0116, 13 dates | -0.02460 [-0.04146, -0.00784], p 0.0139, 13 dates | -0.02557 [-0.04252, -0.00925], p 0.0095, 13 dates |
| `S19A_FOCAL`: last gap dropped, 4-click codas kept | -0.03945 [-0.05712, -0.02600], p 0.0004, 13 dates | -0.03888 [-0.05701, -0.02437], p 0.0012, 13 dates | -0.04220 [-0.06062, -0.02838], p 0.0004, 13 dates |
| `S19A_FOCAL`: 4-click codas | 41 | 41 | 41 |
| 12 groups, whole coda: slopes below zero, `NEGATIVE`, `POSITIVE`, mean | 8, 6, 1, +0.00235 | 8, 6, 1, +0.00237 | 8, 6, 1, +0.00239 |
| 12 groups, last gap dropped: slopes below zero, `NEGATIVE`, `POSITIVE`, mean | 11, 7, 0, -0.01997 | 11, 7, 0, -0.02042 | 11, 7, 0, -0.01991 |
| `S19A_FOCAL` codas that also stand in S01 | 1276 | 1186 | 1156 |

## T-3594: two tempos inside one coda type

| | As published | Each coda once | Without all listed rows |
| --- | --- | --- | --- |
| Rows left out | none | 419 of DominicaCodas | 445 of DominicaCodas |
| Verdict | `UNIMODAL_RUBATO` | `HETEROGENEOUS_OR_DATE_ARTIFACT` | `HETEROGENEOUS_OR_DATE_ARTIFACT` |
| Dominica rows kept | 8104 | 7685 | 7678 |
| Dominica: day averages removed | 0 of 14 (0.00%) | 0 of 14 (0.00%) | 0 of 14 (0.00%) |
| Dominica: dates pooled | 3 of 14 (21.43%) | 2 of 14 (14.29%) | 2 of 14 (14.29%) |
| Dominica: single dates | 12 of 55 (21.82%) | 13 of 54 (24.07%) | 13 of 54 (24.07%) |
| All three seas: day averages removed | 0 of 108 (0.00%) | 0 of 108 (0.00%) | 0 of 108 (0.00%) |
| All three seas: dates pooled | 7 of 108 (6.48%) | 6 of 108 (5.56%) | 6 of 108 (5.56%) |
| All three seas: single dates | 17 of 179 (9.50%) | 18 of 178 (10.11%) | 18 of 178 (10.11%) |
| Single dates, 20 other seeds | 15 to 18 | 16 to 19 | 16 to 19 |
| Seeds of the 20 that give 10% or more | 2 | 12 | 12 |
| Single dates that pass with some of the 20 seeds only (added after review) | `S02 REG 81 1989-05-01` 4, `S782M BAL 43 2019-05-15` 11, `S01 EC1 1+1+3 2007-02-15` 15, `S01 EC1 1+1+3 2008-04-19` 1, `S01 EC2 5R3 2008-04-25` 2 | `S02 REG 81 1989-05-01` 4, `S782M BAL 43 2019-05-15` 11, `S01 EC1 1+1+3 2007-02-15` 15, `S01 EC1 1+1+3 2008-04-19` 1, `S01 EC2 5R3 2008-04-25` 2 | `S02 REG 81 1989-05-01` 4, `S782M BAL 43 2019-05-15` 11, `S01 EC1 1+1+3 2007-02-15` 15, `S01 EC1 1+1+3 2008-04-19` 1, `S01 EC2 5R3 2008-04-25` 2 |
| Single dates, 4,000 resamples | 16 of 179 | 17 of 178 | 17 of 178 |
| `EC1 1+1+3`: single dates that pass | 12 of 25 | 13 of 25 | 13 of 25 |
| Dominica groups that pass with dates pooled | `EC1 1+1+3`, `EC1 9i`, `EC2 5R3` | `EC1 1+1+3`, `EC2 5R3` | `EC1 1+1+3`, `EC2 5R3` |
| Day averages removed, groups that reach `Delta_BIC`, `D`, the 10% share, `p` | 33, 25, 89, 18 | 32, 27, 88, 18 | 32, 27, 88, 18 |
| Variance held by the day averages, median | 34.13% | 34.13% | 34.13% |
| One whale on one date, groups that pass | 2 of 10 | 2 of 9 | 2 of 9 |
| Planted modes 3 widths apart, share 0.5: found with day averages removed, on single dates | 22 of 108, 18 of 179 | 23 of 108, 16 of 178 | 23 of 108, 16 of 178 |
| Planted modes 3 widths apart, share 0.2 to 0.8: found with day averages removed, on single dates | 5 of 108, 13 of 179 | 5 of 108, 12 of 178 | 5 of 108, 12 of 178 |
| Planted modes 3 widths apart, share 0 to 1: found with day averages removed, on single dates | 0 of 108, 5 of 179 | 0 of 108, 5 of 178 | 0 of 108, 5 of 178 |
| Planted modes 4 widths apart, share 0.5: found with day averages removed, on single dates | 55 of 108, 75 of 179 | 55 of 108, 73 of 178 | 55 of 108, 73 of 178 |
| Planted modes 4 widths apart, share 0.2 to 0.8: found with day averages removed, on single dates | 21 of 108, 67 of 179 | 22 of 108, 66 of 178 | 22 of 108, 66 of 178 |
| Planted modes 4 widths apart, share 0 to 1: found with day averages removed, on single dates | 1 of 108, 41 of 179 | 1 of 108, 40 of 178 | 1 of 108, 40 of 178 |
| Planted modes 5 widths apart in `EC1 1+1+3`, share 0 to 1: draws found with day averages removed, with dates pooled | 1 and 4 of 4 | 0 and 4 of 4 | 0 and 4 of 4 |

### Dominica groups that changed, dates pooled

Calls, `Delta_BIC`, `D`, share of the smaller mode, `p`, result.

| Group | As published | Each coda once | Without all listed rows |
| --- | --- | --- | --- |
| `EC1 1+1+3` | 3565 calls, +828.1, 3.58, 0.339, 0.0050, passes | 3329 calls, +718.0, 3.49, 0.347, 0.0050, passes | 3324 calls, +714.4, 3.49, 0.347, 0.0050, passes |
| `EC1 2+3` | 70 calls, -3.4, 3.75, 0.110, 0.4726, fails | 66 calls, -3.8, 3.72, 0.117, 0.4726, fails | 66 calls, -3.8, 3.72, 0.117, 0.4726, fails |
| `EC1 5R1` | 1507 calls, +145.6, 0.29, 0.259, 0.0498, fails | 1406 calls, +127.0, 0.21, 0.213, 0.0547, fails | 1406 calls, +127.0, 0.21, 0.213, 0.0547, fails |
| `EC1 5R2` | 283 calls, -16.9, 0.39, 0.385, 0.6219, fails | 238 calls, -15.3, 0.45, 0.279, 0.6915, fails | 238 calls, -15.3, 0.45, 0.279, 0.6915, fails |
| `EC1 6i` | 140 calls, +49.3, 0.91, 0.495, 0.2090, fails | 140 calls, +49.3, 0.91, 0.495, 0.2090, fails | 137 calls, +53.1, 0.90, 0.480, 0.1045, fails |
| `EC1 7i` | 106 calls, +2.2, 0.07, 0.168, 0.6020, fails | 99 calls, -13.8, 0.64, 0.248, 0.7065, fails | 99 calls, -13.8, 0.64, 0.248, 0.7065, fails |
| `EC1 8i` | 148 calls, +50.5, 0.53, 0.249, 0.0100, fails | 142 calls, +48.6, 0.55, 0.254, 0.0100, fails | 142 calls, +48.6, 0.55, 0.254, 0.0100, fails |
| `EC1 9i` | 97 calls, +18.7, 4.50, 0.152, 0.0199, passes | 91 calls, +17.8, 0.97, 0.340, 0.0249, fails | 91 calls, +17.8, 0.97, 0.340, 0.0249, fails |

### Dominica groups that changed, day averages removed

Calls, `Delta_BIC`, `D`, share of the smaller mode, `p`, result.

| Group | As published | Each coda once | Without all listed rows |
| --- | --- | --- | --- |
| `EC1 1+1+3` | 3565 calls, +140.6, 0.57, 0.222, 0.3333, fails | 3329 calls, +111.0, 2.63, 0.179, 0.0995, fails | 3324 calls, +110.9, 2.63, 0.180, 0.1144, fails |
| `EC1 2+3` | 70 calls, -6.9, 0.34, 0.324, 0.9005, fails | 66 calls, -6.9, 3.53, 0.097, 0.5323, fails | 66 calls, -6.9, 3.53, 0.097, 0.5323, fails |
| `EC1 5R1` | 1507 calls, +257.8, 0.27, 0.230, 0.7662, fails | 1406 calls, +232.5, 0.24, 0.231, 0.7512, fails | 1406 calls, +232.5, 0.24, 0.231, 0.7512, fails |
| `EC1 5R2` | 283 calls, +11.6, 0.03, 0.434, 0.2637, fails | 238 calls, +5.8, 0.03, 0.429, 0.2985, fails | 238 calls, +5.8, 0.03, 0.429, 0.2985, fails |
| `EC1 6i` | 140 calls, +10.3, 0.05, 0.352, 0.4776, fails | 140 calls, +10.3, 0.05, 0.352, 0.4776, fails | 137 calls, +12.0, 0.04, 0.376, 0.5124, fails |
| `EC1 7i` | 106 calls, +3.2, 0.58, 0.189, 0.3085, fails | 99 calls, +0.8, 0.64, 0.191, 0.3483, fails | 99 calls, +0.8, 0.64, 0.191, 0.3483, fails |
| `EC1 8i` | 148 calls, +24.6, 0.34, 0.434, 0.4527, fails | 142 calls, +17.7, 0.28, 0.482, 0.4129, fails | 142 calls, +17.7, 0.28, 0.482, 0.4129, fails |
| `EC1 9i` | 97 calls, -1.2, 1.00, 0.254, 0.6915, fails | 91 calls, -8.3, 0.68, 0.315, 0.6716, fails | 91 calls, -8.3, 0.68, 0.315, 0.6716, fails |

### Single dates in Dominica that changed

Calls, `Delta_BIC`, `D`, share of the smaller mode, `p`, result.

| Group | As published | Each coda once | Without all listed rows |
| --- | --- | --- | --- |
| `EC1 1+1+3` 2014-04-29 | 127 calls, +76.6, 3.73, 0.126, 0.0050, passes | 64 calls, +35.4, 4.00, 0.122, 0.0100, passes | 64 calls, +35.4, 4.00, 0.122, 0.0100, passes |
| `EC1 1+1+3` 2015-03-19 | 155 calls, +81.1, 4.81, 0.407, 0.0100, passes | 143 calls, +74.4, 4.70, 0.389, 0.0050, passes | 143 calls, +74.4, 4.70, 0.389, 0.0050, passes |
| `EC1 1+1+3` 2015-03-31 | 410 calls, +153.9, 5.37, 0.083, 0.0050, fails | 258 calls, +100.5, 5.15, 0.106, 0.0050, passes | 253 calls, +97.7, 5.13, 0.108, 0.0050, passes |
| `EC1 1+1+3` 2016-05-12 | 137 calls, +69.7, 4.01, 0.290, 0.0100, passes | 128 calls, +65.8, 3.92, 0.309, 0.0199, passes | 128 calls, +65.8, 3.92, 0.309, 0.0199, passes |
| `EC1 5R1` 2015-03-31 | 45 calls, +7.0, 1.92, 0.159, 0.3483, fails | fewer than 30 calls | fewer than 30 calls |
| `EC1 5R1` 2015-04-01 | 163 calls, +48.0, 5.66, 0.049, 0.0149, fails | 98 calls, +19.7, 5.59, 0.041, 0.0348, fails | 98 calls, +19.7, 5.59, 0.041, 0.0348, fails |
| `EC1 5R2` 2015-03-31 | 76 calls, -5.5, 3.84, 0.051, 0.4129, fails | 41 calls, -8.0, 3.58, 0.054, 0.5771, fails | 41 calls, -8.0, 3.58, 0.054, 0.5771, fails |
