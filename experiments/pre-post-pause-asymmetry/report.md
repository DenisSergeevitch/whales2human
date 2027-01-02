# T-3593: gaps before and after a coda and the length of the coda, full report

- **Verdict by the plan:** `SYMMETRIC_OR_NULL`, see the [summary page](../../theories/failed/pre-post-pause-asymmetry.md). The plan gives this verdict to every result that does not meet its rule, also to an unclear one.
- **Owner:** @lebedevilya, plan and first version by an AI agent, corrected with an AI agent · [PR #3593](https://github.com/DenisSergeevitch/whales2human/pull/3593)
- **Plan:** [`plan.md`](plan.md), frozen in commit [`bfbe5d442`](https://github.com/DenisSergeevitch/whales2human/commit/bfbe5d4423c824da1fc97f5bcddf966654e32063) before `score.py` was written. Corrections are in section 7.
- **Recount:** [`check.py`](check.py), a second program of the same agent. It follows the same plan, so it does not test the plan.
- **Scope:** Exploratory. The tables are well known here, and S01 lists mostly the same codas as S19A.

`r_pre` is the correlation of the log gap before a coda with the log length of that coda. `r_post` is the same for the gap after it. `Delta_asym = r_pre - r_post`. A gap is the time between two codas labelled `Focal` on one tag. It need not be silent.

## 1. Main result

989 codas on 14 dates and 21 tags of S19A have a gap of at most 10 s on both sides. A difference between the two gaps is **not shown**. A moderate difference in either direction is not excluded.

- **Centred within date and tag:** `r_pre = -0.3004` (95% CI `[-0.3860, -0.1865]`), `r_post = -0.2424` (`[-0.3818, -0.0435]`), `Delta_asym = -0.0581` (`[-0.1673, +0.0197]`, `p_rev = 0.1894`).
- **Partial correlations.** Neighbouring codas have similar lengths (`r = +0.9159`), and so do neighbouring gaps (`r = +0.3616`). With the length of the neighbour held fixed: `r_pre_partial = -0.1503` (`[-0.2466, -0.0007]`), `r_post_partial = -0.0016` (`[-0.1865, +0.1427]`), `Delta_asym_partial = -0.1487` (`[-0.3787, +0.1842]`, `p_rev = 0.3893`).
- **Each date with equal weight (12 dates with at least 10 codas):** mean `Delta_asym = -0.0207` (7 positive, 5 negative), mean `Delta_asym_partial = +0.0497` (5 positive, 7 negative).
- **Click count instead of length:** `r_pre = -0.2093` (`[-0.2772, -0.0556]`), `r_post = -0.1410` (`[-0.1936, -0.0067]`), `Delta_asym_clicks = -0.0683` (`[-0.1586, -0.0250]`, `p_rev = 0.1014`). **This interval leaves out zero.** Partial: `-0.1159` (`[-0.2564, +0.0455]`, `p_rev = 0.2474`).
- **Centred within date, tag and coda type (`n = 961`):** `r_pre = -0.0024`, `r_post = -0.0224`, `Delta_asym = +0.0200` (`[-0.0949, +0.0615]`, `p_rev = 0.6667`), partial `-0.0384` (`[-0.1499, +0.0844]`, `p_rev = 0.5172`). Both correlations are near zero here, pooled over all types. Single types can differ (section 5.2). A mix of coda types is one explanation that fits. It is not shown to be the cause.

## 2. Input and exclusions

- **S19A** (SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`): 3,933 rows, 1,423 with `Focal == 1`, 1,423 usable. Same coda claimed by two tags (intervals within 0.002 s): 58 pairs in 52 groups, 57 rows marked under keep-one, 109 under drop-both. 1,401 neighbouring pairs, 0 with a gap of 0 s or less, 207 with a gap above 10 s, 1,194 valid, which gives 989 codas with a valid gap on both sides.
- **S01** `sperm-whale-dialogues.csv` (SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`): 3,840 rows, 1,394 with `Whale == 1`, 1,391 usable (3 dropped for length or clicks), 966 codas with a valid gap on both sides in 108 excerpts.
- **Not used:** `S01/DominicaCodas.csv`, S02, S03 and S782M have no column with the start time of a coda. The scripts do not open them.

## 3. All runs, coda length

### 3.1 Planned

| Analysis | `n` | Clusters | `r_pre` | `r_post` | `Delta_asym` (95% CI) | `p_rev` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` (95% CI) | `p_rev_partial` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: |
| `S19A_PRIMARY` | 989 | 14 | -0.3004 | -0.2424 | -0.0581 `[-0.1673, +0.0197]` | 0.1894 | -0.1503 | -0.0016 | -0.1487 `[-0.3787, +0.1842]` | 0.3893 |
| `S19A_CAP5` | 809 | 14 | -0.3897 | -0.3123 | -0.0774 `[-0.2054, +0.0276]` | 0.2344 | -0.2320 | +0.0515 | -0.2835 `[-0.5666, +0.2799]` | 0.4763 |
| `S19A_CAP20` | 1,107 | 14 | -0.2095 | -0.1777 | -0.0318 `[-0.0932, +0.0167]` | 0.2164 | -0.0677 | -0.0282 | -0.0395 `[-0.1915, +0.2215]` | 0.6572 |
| `S19A_DEDUP_KEEP_ONE` | 941 | 14 | -0.2908 | -0.2310 | -0.0598 `[-0.1745, +0.0276]` | 0.2224 | -0.1513 | +0.0009 | -0.1522 `[-0.3792, +0.1824]` | 0.3838 |
| `S19A_DEDUP_DROP_BOTH` | 907 | 14 | -0.2933 | -0.2307 | -0.0626 `[-0.1846, +0.0301]` | 0.2204 | -0.1591 | +0.0028 | -0.1619 `[-0.3803, +0.1493]` | 0.3423 |
| `S19A_NO_SKIP_TAGS` (faulty, removed nothing) | 989 | 14 | -0.3004 | -0.2424 | -0.0581 `[-0.1673, +0.0197]` | 0.1894 | -0.1503 | -0.0016 | -0.1487 `[-0.3787, +0.1842]` | 0.3893 |
| `S19A_WITHIN_TYPE` | 961 | 14 | -0.0024 | -0.0224 | +0.0200 `[-0.0949, +0.0615]` | 0.6667 | +0.0428 | +0.0811 | -0.0384 `[-0.1499, +0.0844]` | 0.5172 |
| `S01_OVERLAP_CAP10` (faulty clusters: excerpts, not dates) | 966 | 108 | +0.1553 | +0.0459 | +0.1093 `[-0.0111, +0.2297]` | 0.1254 | +0.1439 | -0.0544 | +0.1983 `[-0.0072, +0.4020]` | 0.1009 |
| `S01_OVERLAP_CAP5` (faulty clusters: excerpts, not dates) | 794 | 94 | +0.2182 | +0.1014 | +0.1168 `[-0.0314, +0.2815]` | 0.2229 | +0.1923 | -0.0144 | +0.2067 `[-0.0646, +0.4718]` | 0.2349 |
| `S01_OVERLAP_CAP20` (faulty clusters: excerpts, not dates) | 1,047 | 111 | +0.1186 | +0.0057 | +0.1129 `[+0.0166, +0.2112]` | 0.0575 | +0.1419 | -0.0794 | +0.2213 `[+0.0455, +0.3876]` | 0.0335 |

Clusters are the units drawn in the bootstrap and flipped in the permutation test. They are dates in S19A. In the three faulty S01 rows they are excerpts.

### 3.2 Added after scoring

| Analysis | `n` | Clusters | `r_pre` | `r_post` | `Delta_asym` (95% CI) | `p_rev` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` (95% CI) | `p_rev_partial` |
| --- | ---: | ---: | ---: | ---: | --- | ---: | ---: | ---: | --- | ---: |
| `S19A_WITHIN_TYPE_DROP_BOTH` (centred within coda type, codas claimed by two tags left out) | 883 | 14 | -0.0066 | -0.0267 | +0.0202 `[-0.1025, +0.0627]` | 0.6702 | +0.0390 | +0.0851 | -0.0462 `[-0.1581, +0.0652]` | 0.4328 |
| `S19A_NO_SKIP_TAGS_FIXED` (without `sw091a` and `sw078c`) | 937 | 14 | -0.2904 | -0.2394 | -0.0510 `[-0.1690, +0.0252]` | 0.2489 | -0.1553 | +0.0018 | -0.1571 `[-0.4023, +0.1879]` | 0.3868 |
| `S01_BY_EXCERPT_CAP10` (S01, centred by excerpt, 13 real dates) | 966 | 13 | +0.1553 | +0.0459 | +0.1093 `[-0.0665, +0.2295]` | 0.4068 | +0.1439 | -0.0544 | +0.1983 `[-0.1048, +0.4184]` | 0.3698 |
| `S01_BY_TAG_CAP10` (S01, centred by tag, 13 real dates) | 982 | 13 | -0.1539 | -0.1707 | +0.0168 `[-0.0922, +0.0842]` | 0.8936 | +0.0577 | -0.1483 | +0.2061 `[-0.0921, +0.4212]` | 0.3363 |
| `S01_BY_EXCERPT_CAP5` (the same, gaps up to 5 s) | 794 | 13 | +0.2182 | +0.1014 | +0.1168 `[-0.0942, +0.2701]` | 0.5117 | +0.1923 | -0.0144 | +0.2067 `[-0.1938, +0.5111]` | 0.5107 |
| `S01_BY_TAG_CAP5` (the same, gaps up to 5 s) | 810 | 13 | -0.1410 | -0.1740 | +0.0330 `[-0.0626, +0.1052]` | 0.7006 | +0.0738 | -0.1349 | +0.2087 `[-0.1744, +0.5056]` | 0.5137 |
| `S01_BY_EXCERPT_CAP20` (the same, gaps up to 20 s) | 1,047 | 13 | +0.1186 | +0.0057 | +0.1129 `[+0.0105, +0.1867]` | 0.0545 | +0.1419 | -0.0794 | +0.2213 `[+0.0519, +0.3586]` | 0.0410 |
| `S01_BY_TAG_CAP20` (the same, gaps up to 20 s) | 1,061 | 13 | -0.1078 | -0.1281 | +0.0203 `[-0.0521, +0.0595]` | 0.7701 | +0.0762 | -0.1331 | +0.2092 `[+0.0373, +0.3424]` | 0.0615 |
| `S19A_START_TO_START` (primary codas, start to start instead of the gap) | 989 | 14 | -0.0472 | +0.0587 | -0.1059 `[-0.2153, -0.0174]` | 0.0525 | -0.1577 | +0.1398 | -0.2974 `[-0.5625, +0.1006]` | 0.1689 |
| `S19A_END_TO_END` (primary codas, end to end instead of the gap) | 989 | 14 | -0.0016 | +0.0115 | -0.0131 `[-0.1115, +0.0532]` | 0.7451 | +0.0493 | -0.0855 | +0.1348 `[-0.0619, +0.3664]` | 0.3293 |
| `S19A_NO_LONG_CODA` (no coda of more than 10 clicks in the three) | 929 | 14 | -0.2863 | -0.2663 | -0.0200 `[-0.1218, +0.0444]` | 0.5807 | -0.0229 | -0.1168 | +0.0939 `[-0.1187, +0.3007]` | 0.4373 |
| `S19A_NO_OTHER_CODA` (no coda labelled `Focal == 0` starts during the three) | 252 | 10 | -0.4508 | -0.3910 | -0.0598 `[-0.2237, +0.0798]` | 0.4553 | -0.2371 | +0.0628 | -0.2999 `[-0.7088, +0.3616]` | 0.5712 |
| `S19A_SHARED_WITH_S01` (only cases that S01 lists in the same way) | 920 | 13 | -0.2775 | -0.2685 | -0.0090 `[-0.1056, +0.0464]` | 0.8271 | +0.0458 | -0.1722 | +0.2181 `[-0.0150, +0.3860]` | 0.1439 |

### 3.3 Intervals that leave out zero

23 runs with four differences each were looked at, without a correction for the number of looks. **None meets the planned p < .01 rule.** The smallest p of all is 0.0275. These intervals leave out zero:

| Run | Measure | Difference (95% CI) | `p_rev` | In the plan |
| --- | --- | --- | ---: | --- |
| `S19A_PRIMARY` | click count | -0.0683 `[-0.1586, -0.0250]` | 0.1014 | yes |
| `S19A_CAP5` | click count | -0.1850 `[-0.2741, -0.0883]` | 0.0500 | yes |
| `S19A_CAP5` | click count, partial | -0.3353 `[-0.4502, -0.0468]` | 0.1009 | yes |
| `S19A_DEDUP_KEEP_ONE` | click count | -0.0688 `[-0.1620, -0.0260]` | 0.0990 | yes |
| `S19A_DEDUP_DROP_BOTH` | click count | -0.0687 `[-0.1620, -0.0255]` | 0.1004 | yes |
| `S19A_NO_SKIP_TAGS` | click count | -0.0683 `[-0.1586, -0.0250]` | 0.1014 | faulty, removed nothing |
| `S01_OVERLAP_CAP20` | length | +0.1129 `[+0.0166, +0.2112]` | 0.0575 | faulty clusters: excerpts, not dates |
| `S01_OVERLAP_CAP20` | length, partial | +0.2213 `[+0.0455, +0.3876]` | 0.0335 | faulty clusters: excerpts, not dates |
| `S01_BY_EXCERPT_CAP5` | click count | -0.0582 `[-0.2371, -0.0279]` | 0.0275 | added after scoring |
| `S01_BY_TAG_CAP5` | click count | -0.0441 `[-0.1369, -0.0206]` | 0.0455 | added after scoring |
| `S01_BY_EXCERPT_CAP20` | length | +0.1129 `[+0.0105, +0.1867]` | 0.0545 | added after scoring |
| `S01_BY_EXCERPT_CAP20` | length, partial | +0.2213 `[+0.0519, +0.3586]` | 0.0410 | added after scoring |
| `S01_BY_TAG_CAP20` | length, partial | +0.2092 `[+0.0373, +0.3424]` | 0.0615 | added after scoring |
| `S19A_START_TO_START` | length | -0.1059 `[-0.2153, -0.0174]` | 0.0525 | added after scoring |
| `S19A_START_TO_START` | click count | -0.1155 `[-0.2583, -0.0340]` | 0.0850 | added after scoring |

The signs do not agree: negative for the click count in both tables and for start to start in S19A, positive for length at 20 s in S01.

## 4. One date left out at a time, primary run

`Delta_asym` goes from `-0.0928` to `-0.0298` and `Delta_asym_partial` from `-0.2118` to `-0.0241`. The date that moves the raw difference most is 2015-03-02 (to `-0.0928`). For the partial difference it is 2015-03-26 (to `-0.0241`).

| Date left out | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `2014-04-16` | 55 | -0.3240 | -0.2749 | -0.0491 | -0.1562 | -0.0118 | -0.1444 |
| `2014-04-24` | 19 | -0.2961 | -0.2352 | -0.0609 | -0.1517 | -0.0005 | -0.1513 |
| `2014-04-29` | 84 | -0.2983 | -0.2237 | -0.0745 | -0.1812 | +0.0306 | -0.2118 |
| `2015-03-02` | 303 | -0.2487 | -0.1559 | -0.0928 | -0.1541 | +0.0314 | -0.1854 |
| `2015-03-19` | 64 | -0.3135 | -0.2745 | -0.0390 | -0.1455 | -0.0235 | -0.1220 |
| `2015-03-26` | 139 | -0.3176 | -0.2877 | -0.0298 | -0.0932 | -0.0691 | -0.0241 |
| `2015-03-31` | 121 | -0.3155 | -0.2394 | -0.0760 | -0.1699 | +0.0178 | -0.1876 |
| `2015-04-01` | 77 | -0.2965 | -0.2480 | -0.0485 | -0.1505 | +0.0010 | -0.1516 |
| `2015-04-07` | 9 | -0.3018 | -0.2428 | -0.0589 | -0.1552 | +0.0009 | -0.1561 |
| `2015-04-10` | 62 | -0.2899 | -0.2372 | -0.0527 | -0.1424 | -0.0027 | -0.1397 |
| `2016-04-12` | 22 | -0.3037 | -0.2421 | -0.0616 | -0.1435 | +0.0019 | -0.1454 |
| `2016-04-24` | 3 | -0.3004 | -0.2424 | -0.0581 | -0.1503 | -0.0017 | -0.1486 |
| `2016-05-12` | 18 | -0.2894 | -0.2288 | -0.0606 | -0.1489 | -0.0008 | -0.1481 |
| `2016-05-13` | 13 | -0.3023 | -0.2426 | -0.0597 | -0.1526 | -0.0010 | -0.1516 |

Here `n` is the number of codas left out.

## 5. By whale and by coda type, primary run, `n >= 30`

### 5.1 By whale

Centred within date and tag. Each tag has one whale, so these are correlations.

| Whale | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `ATWOOD` | 303 | -0.4267 | -0.4453 | +0.0186 | -0.1443 | -0.0790 | -0.0653 |
| `FORK` | 212 | -0.1357 | +0.0740 | -0.2097 | -0.2256 | +0.2230 | -0.4486 |
| `PINCHY` | 95 | -0.1968 | -0.3178 | +0.1210 | +0.1426 | -0.3558 | +0.4984 |
| `TBB` | 90 | -0.5101 | -0.4571 | -0.0530 | +0.0445 | -0.1156 | +0.1601 |
| `SOPH` | 45 | -0.5094 | -0.2577 | -0.2517 | -0.3532 | +0.0190 | -0.3722 |
| `SALLY` | 43 | -0.3501 | -0.5446 | +0.1945 | +0.6249 | -0.7623 | +1.3872 |
| `JOCASTA` | 37 | -0.6270 | -0.6482 | +0.0212 | -0.0349 | +0.0035 | -0.0383 |
| `SAM` | 37 | -0.0160 | +0.5020 | -0.5180 | -0.4183 | +0.1007 | -0.5190 |
| `FRUIT` | 30 | +0.0201 | +0.2410 | -0.2209 | -0.3112 | +0.3004 | -0.6116 |
| `LAIUS` | 30 | -0.5219 | -0.6537 | +0.1318 | -0.0850 | -0.0297 | -0.0553 |

### 5.2 By coda type

**As planned.** Centred within date and tag over all types, then split by type without centring again. **These values are not correlations.** They also hold the distance of the type from the mean of its tag.

| Coda type | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 608 | -0.1131 | -0.1116 | -0.0015 | +0.1307 | -0.0229 | +0.1536 |
| `5R1` | 176 | -0.6641 | -0.6424 | -0.0217 | -0.2657 | -0.1973 | -0.0684 |
| `10i` | 36 | -0.5187 | -0.3087 | -0.2100 | -0.4654 | -0.1248 | -0.3406 |
| `6i` | 30 | +0.0604 | -0.1836 | +0.2440 | +0.6156 | -0.1226 | +0.7382 |

**Added after scoring, centred within date, tag and type.** Groups with one coda drop out.

| Coda type | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 606 | +0.0677 | +0.0065 | +0.0612 | +0.1819 | -0.0041 | +0.1861 |
| `5R1` | 175 | -0.1930 | -0.1195 | -0.0735 | -0.2066 | -0.1162 | -0.0904 |
| `10i` | 35 | -0.3317 | +0.1416 | -0.4732 | -0.3225 | +0.1217 | -0.4442 |
| `6i` | 27 | -0.0046 | -0.3496 | +0.3450 | +0.6281 | -0.2296 | +0.8577 |

**Added after scoring, planned values centred once more over the whole type.** Differences between dates and tags stay in.

| Coda type | `n` | `r_pre` | `r_post` | `Delta_asym` | `r_pre_partial` | `r_post_partial` | `Delta_asym_partial` |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `1+1+3` | 608 | -0.0368 | -0.0598 | +0.0230 | +0.1429 | -0.0153 | +0.1582 |
| `5R1` | 176 | -0.4505 | -0.4742 | +0.0236 | -0.2706 | -0.2203 | -0.0503 |
| `10i` | 36 | -0.3187 | +0.0188 | -0.3375 | -0.3359 | +0.1417 | -0.4777 |
| `6i` | 30 | +0.0610 | -0.1907 | +0.2517 | +0.5837 | -0.2721 | +0.8557 |

## 6. The rule of the plan

| Direction | Raw difference | Partial difference | Same sign in all sensitivity runs |
| --- | --- | --- | --- |
| Gap before (planning) | not met | not met | not met |
| Gap after (recovery) | not met | not met | met |

The first two columns ask for a 95% interval on one side of zero and p < .01. Verdict: **`SYMMETRIC_OR_NULL`**.

## 7. Corrections to the plan and to the first report, 27 December 2026

The [plan](plan.md) is frozen. Its only change since the freeze: commit `f6ea05c547` took out one local file path. A review on 27 December 2026 found these faults. All corrected numbers were computed after the outcomes were known.

1. **S01 excerpts were counted as days.** The plan took a date from `REC` by cutting a last letter. `REC` names an excerpt, so 108 excerpts passed for days. There are 13 dates. With gaps up to 10 s, p goes from 0.125 to 0.407, and for the partial difference from 0.101 to 0.370.
2. **The run without two tags removed nothing.** The plan used the S06 names `sw15_091a` and `sw15_078c`. S19A writes `sw091a` and `sw078c`. Without them 937 codas are left and the difference is -0.051 (95% interval -0.169 to +0.025, p 0.249).
3. **The planned rows per coda type are not correlations.** The values were centred within date and tag, then split by type and not centred again. The report now shows two centred versions beside them.
4. **The gap was called silent.** It is only the gap between two codas labelled `Focal`. In 735 of 989 cases a coda labelled as another whale's starts during the three codas, in 534 inside one of the two gaps. The other 254 cases are free of one. 252 of them are used, because 2 tags with a single case drop out.
5. **A wrong reason was given for S01.** The first report said that S01 has no codas of more than 10 clicks. It has. But 9 long codas of S19A stand in S01 as two or three shorter ones.

## 8. Matching rules

These rules are not in the plan. They were set after scoring. They use S19A rows with `Focal == 1` and S01 rows with `Whale == 1`.

- **Date of an S01 coda.** The first six characters of `REC` are the tag, for example `sw061b` in `sw061b001_124`. The date is the one S19A gives for that tag.
- **Listed in the same way (920 cases).** A case is a coda with the one before and the one after it, both gaps at most 10 s. It counts if S01 has a case with the same tag, the same click counts of the three codas, and the same gap before, gap after and length of the middle coda, each rounded to 0.01 s.
- **Long coda cut in S01 (9 codas).** Same tag, same start rounded to 0.01 s, and the coda is more than 0.1 s longer in S19A.
- **The recount matches in another way.** `check.py` first takes 7,446.3355 s off the S01 starts of `sw133a`, a known clock fault ([`dialogue-133a-clock`](../../tools/known-faults.csv)). It then pairs codas of the same tag whose starts differ by less than 0.005 s. For a case, all three codas need such a partner with the same click count. For a long coda, the 0.1 s rule is the same. Both ways give the same numbers.
