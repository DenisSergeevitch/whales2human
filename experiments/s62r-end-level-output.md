# Recorded output: S62R end-click level margin

Printed output of the five commands in the [result](s62r-end-level-results.md), run 2026-12-23 on the hash-checked S62R inputs. The per-group table, the list of 36 crowded rows and the 57 rows at or below the floor are given in full by the scorer and are abbreviated here.

## Frozen scorer (`s62r_end_level.py`)

```
kept rows 1099, dropped duplicates 85, bad order 0; max clicks per kept row 10
EXCLUSIONS
  n<4: 2
  crowded end: 36  (listed by the script)
  abstain (no floor): 6 CETI23-131:0 CETI23-131:1 CETI23-131:2 CETI23-131:4 CETI23-131:5 CETI23-131:6
eligible rows 1061; by n: {4: 147, 5: 657, 6: 105, 7: 148, 9: 3, 10: 1}
PRIMARY (floor = 5th percentile of interior levels per file)
  all: rows 1055 (files 32, groups 16, drops 2382) E_end 0.0759  E_start 0.0630  trend 0.0777  below 0.0540  median M_end 9.2 dB  M_start 9.9 dB  M_end-M_start -0.5 dB
  bootstrap over 17 encounter groups: E_end 95% [0.0706, 0.0908]; E_end-E_start +0.0129 95% [-0.0045, +0.0233]
  leave-one-group-out E_end: 0.0740 (without CETI23-181..184) to 0.0806 (without CETI23-221..225)
VERDICT: FAINT TAIL RULED OUT on S62R
DESCRIPTIVE
  slowed ending: rows 64 (files 22, groups 12, drops 209) E_end 0.1035  E_start 0.0875  trend 0.1094  below 0.0625  median M_end 7.4 dB  M_start 7.6 dB
  other ending: rows 991 (files 32, groups 16, drops 2173) E_end 0.0740  E_start 0.0614  trend 0.0757  below 0.0535  median M_end 9.5 dB  M_start 10.1 dB
  n=4: rows 146 E_end 0.1024  E_start 0.1116  trend 0.0890
  n=5: rows 652 E_end 0.0603  E_start 0.0417  trend 0.0567
  n=6: rows 105 E_end 0.1219  E_start 0.1306  trend 0.1714
  n=7: rows 148 E_end 0.0772  E_start 0.0572  trend 0.0878
  n=9: rows 3 E_end 0.0000; n=10: rows 1 E_end 1.0000
SENSITIVITIES (do not change the verdict)
  S1 floor 1st percentile: E_end 0.0327  E_start 0.0235  trend 0.0370
  S1 floor minimum: E_end 0.0157  E_start 0.0102  trend 0.0190
  S2 local floor N_loc + 6 dB: E_end 0.0000  E_start 0.0000  trend 0.0000  median M_end 40.7 dB
  S3 no overlapping rows: rows 696 E_end 0.0847  E_start 0.0672  trend 0.0862
  S4 without largest group CETI23-221..225: rows 583 E_end 0.0806  E_start 0.0708  trend 0.0806
  S5 n >= 5: rows 909 E_end 0.0711  E_start 0.0542  trend 0.0759
INSTRUMENT: floor minus median local noise after the last click, per file: 29.4 (CETI23-104) to 46.2 dB (CETI23-116)
```

## Separate recount (`s62r_end_level_check.py`)

```
kept 1099 of 1184 rows
short 2, unmeasurable 0, crowded 36, eligible 1061
scored 1055, groups 16
E_end 0.0759 E_start 0.0630 trend 0.0777
bootstrap (4000 draws, numpy seed 7): E_end [0.0707, 0.0906], E_end-E_start [-0.0044, +0.0235]
leave-one-group-out max E_end 0.0806
VERDICT (recount): FAINT TAIL RULED OUT on S62R
SENSITIVITIES AND SPLITS (recount, post hoc after review)
  S1 floor 1st percentile: rows 1055 E_end 0.0327 E_start 0.0235 trend 0.0370
  S1 floor minimum: rows 1055 E_end 0.0157 E_start 0.0102 trend 0.0190
  S3 no overlapping rows: rows 696 E_end 0.0847 E_start 0.0672 trend 0.0862
  S4 without largest group (472 rows): rows 583 E_end 0.0806 E_start 0.0708 trend 0.0806
  S5 n >= 5: rows 909 E_end 0.0711 E_start 0.0542 trend 0.0759
  slowed ending: rows 64 E_end 0.1035 E_start 0.0875 trend 0.1094
  other ending: rows 991 E_end 0.0740 E_start 0.0614 trend 0.0757
  baseline: last click removed (n >= 5): rows 909 E_end 0.0775 E_start 0.0553 trend 0.0803
```

## Post hoc (`s62r_end_level_posthoc.py`, written after the verdict)

```
REAL
  as marked: rows 1055 E_end 0.0759  E_start 0.0630  trend 0.0777
  baseline: last click removed (n >= 5): rows 909 E_end 0.0775  E_start 0.0553  trend 0.0803
PLANTED FAINT TAIL (signed interior steps: n 2382, mean -0.097 dB)
  20 seeds: crossed 358 to 389 of 1055; E_end 0.1227 to 0.1393; trend 0.1555 to 0.1848; median M_end 7.0 to 7.8 dB
PLANTED AT A FIXED SHARE (point criteria only, 10 seeds each)
  share 0.05: mean E_end 0.0862  mean trend 0.0936  still 'ruled out' on point criteria in 10/10
  share 0.10: mean E_end 0.0942  mean trend 0.1039  still 'ruled out' on point criteria in 3/10
  share 0.15: mean E_end 0.1030  mean trend 0.1162  still 'ruled out' on point criteria in 0/10
  share 0.20: mean E_end 0.1107  mean trend 0.1286  still 'ruled out' on point criteria in 0/10
  share 0.30: mean E_end 0.1274  mean trend 0.1552  still 'ruled out' on point criteria in 0/10
  share 0.50: mean E_end 0.1627  mean trend 0.2166  still 'ruled out' on point criteria in 0/10
  share 1.00: mean E_end 0.2466  mean trend 0.3503  still 'ruled out' on point criteria in 0/10
```

## Post hoc after review (`s62r_end_level_review.py`)

```
R1 bootstrap over groups with scored rows
  groups 16, draws 10000: E_end 95% [0.0706, 0.0906]
R2 slowed endings
  slowed rows 64, groups 12: E_end 0.1035, trend 0.1094
  slowed E_end 95% [0.0388, 0.1650] (10000 draws)
  slowed trend 95% [0.0000, 0.1538] (10000 draws)
  slowed - other E_end +0.0296, 95% [-0.0487, +0.0891] (10000 draws)
R3 planted faint tails scored by the full frozen rule (1,000 bootstrap draws, 3 seeds)
  share 0.05: still 'ruled out' 3/3  (pass E 0.085 tr 0.096 hi 0.101 logo 0.090; pass E 0.084 tr 0.089 hi 0.095 logo 0.086; pass E 0.084 tr 0.092 hi 0.102 logo 0.091)
  share 0.10: still 'ruled out' 1/3  (fail E 0.093 tr 0.109 hi 0.109 logo 0.096; pass E 0.091 tr 0.099 hi 0.102 logo 0.094; fail E 0.097 tr 0.106 hi 0.112 logo 0.098)
  share 0.15: still 'ruled out' 0/3  (fail E 0.099 tr 0.107 hi 0.116 logo 0.105; fail E 0.104 tr 0.124 hi 0.115 logo 0.107; fail E 0.102 tr 0.115 hi 0.114 logo 0.105)
  share 0.20: still 'ruled out' 0/3  (fail E 0.111 tr 0.121 hi 0.125 logo 0.115; fail E 0.110 tr 0.126 hi 0.123 logo 0.112; fail E 0.109 tr 0.120 hi 0.123 logo 0.113)
```

## Post hoc after a second review (`s62r_end_level_review2.py`)

Written after the result and after a second independent review; not part of the frozen test.

```
REBUILT eligible 1061, crowded 36, scored 1055 (groups 16): E_end 0.0759  E_start 0.0630  trend 0.0777  (frozen: 0.0759 0.0630 0.0777)

V1 duplicate views dropped by #1058's rule (click count equal, every gap within 2 ms)
  same file: 83
  same encounter: 0  
  other encounter: 2  CETI23-184:2 (kept CETI23-131:2); CETI23-225:3 (kept CETI23-213:20)

V2 floor pool with the crowded rows' interior clicks put back
  rows 1055: E_end 0.0762  E_start 0.0614  trend 0.0777

V3 MARGINS (dB above F)
  M_end - M_start: median -0.53 dB, group bootstrap 95% [-0.81, -0.41] (10000 draws); group medians below 0 in 14 of 16; rows with last below first 0.602
  n >= 5 (909 rows): median margin last 9.64, followed (n-1) 9.71, first 10.27 dB; median last - followed -0.00, last - first -0.57 dB
  floor 5th percentile: all rows E_end 0.0759 E_start 0.0630 below-end 0.0540 | n >= 5: last click 0.0711, followed click 0.0775 (below 0.0495 vs 0.0572)
  floor 1st percentile: all rows E_end 0.0327 E_start 0.0235 below-end 0.0180 | n >= 5: last click 0.0302, followed click 0.0311 (below 0.0165 vs 0.0154)
  floor minimum: all rows E_end 0.0157 E_start 0.0102 below-end 0.0038 | n >= 5: last click 0.0139, followed click 0.0170 (below 0.0044 vs 0.0077)
  n=5 (652 rows) median level against the first click by position: +0.0 -0.3 -0.5 -0.6 -0.6
  n=6 (105 rows) median level against the first click by position: +0.0 +0.1 -0.0 +0.1 -0.0 -0.4
  n=7 (148 rows) median level against the first click by position: +0.0 -0.1 -0.2 -0.1 -0.2 -0.4 -0.5

V4 INSTRUMENT CHECK (dB, per file: F minus the file's median noise reading 20-220 ms after the last click)
  against the median absolute sample (as printed by the scorer): 29.4 (CETI23-104) to 46.2 (CETI23-116)
  against the median 6 ms block peak (like for like):           16.1 (CETI23-086) to 31.2 (CETI23-181); median per-file offset 13.6 dB, files 32
  per row: block peak minus median absolute sample, median 13.7 dB; S2 floor (N_loc + 6 dB) below the noise's median block peak in 1.000 of 1055 rows

V5 PLANTED FADES WITH A DRIFT (walk of pooled signed interior steps plus a drift per click,
   redrawn until it falls below F within 30 steps, cut at the last click above F; floors held fixed)
  pooled steps n 2382, mean -0.097 dB, sd 1.90, share of drops >= 6 dB 0.009
  point criteria (E_end <= 0.10 and trend <= 0.10), 10 seeds per share:
    drift +0 dB/click, share 0.05: E_end 0.0818-0.0887 (mean 0.0845), trend mean 0.0902; still 'ruled out' 10/10 | planted rows: median added clicks 15, crossing by one drop >= 6 dB 0.32, median margin of the new last click 1.6 dB
    drift +0 dB/click, share 0.10: E_end 0.0914-0.0978 (mean 0.0945), trend mean 0.1064; still 'ruled out' 1/10 | planted rows: median added clicks 16, crossing by one drop >= 6 dB 0.27, median margin of the new last click 1.5 dB
    drift +0 dB/click, share 0.15: E_end 0.0974-0.1124 (mean 0.1036), trend mean 0.1186; still 'ruled out' 0/10 | planted rows: median added clicks 15, crossing by one drop >= 6 dB 0.29, median margin of the new last click 1.5 dB
    drift +0 dB/click, share 0.20: E_end 0.1090-0.1138 (mean 0.1115), trend mean 0.1320; still 'ruled out' 0/10 | planted rows: median added clicks 15, crossing by one drop >= 6 dB 0.27, median margin of the new last click 1.6 dB
    drift +0 dB/click, share 1.00: E_end 0.2397-0.2594 (mean 0.2463), trend mean 0.3482; still 'ruled out' 0/10 | planted rows: median added clicks 15, crossing by one drop >= 6 dB 0.28, median margin of the new last click 1.5 dB
    drift -1 dB/click, share 0.05: E_end 0.0883-0.0916 (mean 0.0898), trend mean 0.1019; still 'ruled out' 2/10 | planted rows: median added clicks 8, crossing by one drop >= 6 dB 0.07, median margin of the new last click 0.9 dB
    drift -1 dB/click, share 0.10: E_end 0.1021-0.1128 (mean 0.1071), trend mean 0.1278; still 'ruled out' 0/10 | planted rows: median added clicks 8, crossing by one drop >= 6 dB 0.10, median margin of the new last click 1.0 dB
    drift -1 dB/click, share 0.15: E_end 0.1148-0.1281 (mean 0.1207), trend mean 0.1482; still 'ruled out' 0/10 | planted rows: median added clicks 8, crossing by one drop >= 6 dB 0.09, median margin of the new last click 1.0 dB
    drift -1 dB/click, share 0.20: E_end 0.1363-0.1499 (mean 0.1411), trend mean 0.1742; still 'ruled out' 0/10 | planted rows: median added clicks 8, crossing by one drop >= 6 dB 0.08, median margin of the new last click 1.0 dB
    drift -1 dB/click, share 1.00: E_end 0.4255-0.4529 (mean 0.4345), trend mean 0.5645; still 'ruled out' 0/10 | planted rows: median added clicks 8, crossing by one drop >= 6 dB 0.08, median margin of the new last click 1.0 dB
    drift -2 dB/click, share 0.05: E_end 0.0845-0.0910 (mean 0.0883), trend mean 0.1056; still 'ruled out' 1/10 | planted rows: median added clicks 4, crossing by one drop >= 6 dB 0.06, median margin of the new last click 1.3 dB
    drift -2 dB/click, share 0.10: E_end 0.1013-0.1148 (mean 0.1057), trend mean 0.1394; still 'ruled out' 0/10 | planted rows: median added clicks 4, crossing by one drop >= 6 dB 0.07, median margin of the new last click 1.2 dB
    drift -2 dB/click, share 0.15: E_end 0.1137-0.1259 (mean 0.1196), trend mean 0.1640; still 'ruled out' 0/10 | planted rows: median added clicks 4, crossing by one drop >= 6 dB 0.07, median margin of the new last click 1.2 dB
    drift -2 dB/click, share 0.20: E_end 0.1288-0.1409 (mean 0.1371), trend mean 0.1972; still 'ruled out' 0/10 | planted rows: median added clicks 4, crossing by one drop >= 6 dB 0.07, median margin of the new last click 1.2 dB
    drift -2 dB/click, share 1.00: E_end 0.4523-0.4737 (mean 0.4641), trend mean 0.6685; still 'ruled out' 0/10 | planted rows: median added clicks 4, crossing by one drop >= 6 dB 0.06, median margin of the new last click 1.2 dB
    drift -3 dB/click, share 0.05: E_end 0.0846-0.0898 (mean 0.0868), trend mean 0.1093; still 'ruled out' 0/10 | planted rows: median added clicks 3, crossing by one drop >= 6 dB 0.11, median margin of the new last click 1.7 dB
    drift -3 dB/click, share 0.10: E_end 0.0941-0.1037 (mean 0.0998), trend mean 0.1400; still 'ruled out' 0/10 | planted rows: median added clicks 3, crossing by one drop >= 6 dB 0.08, median margin of the new last click 1.6 dB
    drift -3 dB/click, share 0.15: E_end 0.1101-0.1184 (mean 0.1129), trend mean 0.1707; still 'ruled out' 0/10 | planted rows: median added clicks 3, crossing by one drop >= 6 dB 0.08, median margin of the new last click 1.7 dB
    drift -3 dB/click, share 0.20: E_end 0.1202-0.1327 (mean 0.1269), trend mean 0.2011; still 'ruled out' 0/10 | planted rows: median added clicks 3, crossing by one drop >= 6 dB 0.08, median margin of the new last click 1.7 dB
    drift -3 dB/click, share 1.00: E_end 0.4098-0.4312 (mean 0.4181), trend mean 0.7016; still 'ruled out' 0/10 | planted rows: median added clicks 3, crossing by one drop >= 6 dB 0.08, median margin of the new last click 1.6 dB
  full frozen rule (point criteria, bootstrap upper bound <= 0.15 with 1,000 draws, leave-one-group-out max <= 0.15), 3 seeds:
    drift -1, share 0.05: still 'ruled out' 1/3  (pass E 0.089 tr 0.100 hi 0.105 logo 0.095; fail E 0.089 tr 0.100 hi 0.112 logo 0.099; fail E 0.089 tr 0.102 hi 0.108 logo 0.097)
    drift -1, share 0.10: still 'ruled out' 0/3  (fail E 0.101 tr 0.125 hi 0.119 logo 0.106; fail E 0.101 tr 0.122 hi 0.120 logo 0.110; fail E 0.111 tr 0.137 hi 0.122 logo 0.112)
    drift -2, share 0.05: still 'ruled out' 0/3  (fail E 0.088 tr 0.109 hi 0.101 logo 0.092; fail E 0.090 tr 0.114 hi 0.112 logo 0.101; fail E 0.090 tr 0.100 hi 0.109 logo 0.098)
    drift -2, share 0.10: still 'ruled out' 0/3  (fail E 0.105 tr 0.138 hi 0.126 logo 0.114; fail E 0.106 tr 0.143 hi 0.125 logo 0.112; fail E 0.101 tr 0.134 hi 0.116 logo 0.107)
    drift -3, share 0.05: still 'ruled out' 0/3  (fail E 0.087 tr 0.111 hi 0.106 logo 0.094; fail E 0.085 tr 0.105 hi 0.103 logo 0.091; fail E 0.086 tr 0.108 hi 0.101 logo 0.090)
    drift -3, share 0.10: still 'ruled out' 0/3  (fail E 0.100 tr 0.146 hi 0.117 logo 0.104; fail E 0.100 tr 0.143 hi 0.121 logo 0.111; fail E 0.099 tr 0.134 hi 0.114 logo 0.102)
  'supported' criteria at share 1.00 (E_end >= 0.30, E_end - E_start >= 0.10, bootstrap lower bound of the difference > 0), 3 seeds:
    drift +0: supported 0/3  (no E 0.236 diff +0.179 lo +0.152; no E 0.251 diff +0.194 lo +0.180; no E 0.247 diff +0.190 lo +0.166)
    drift -1: supported 3/3  (yes E 0.441 diff +0.385 lo +0.351; yes E 0.445 diff +0.389 lo +0.364; yes E 0.433 diff +0.377 lo +0.363)
    drift -2: supported 3/3  (yes E 0.454 diff +0.397 lo +0.348; yes E 0.470 diff +0.413 lo +0.378; yes E 0.480 diff +0.423 lo +0.398)
    drift -3: supported 3/3  (yes E 0.407 diff +0.349 lo +0.302; yes E 0.418 diff +0.360 lo +0.324; yes E 0.421 diff +0.364 lo +0.321)

V6 BAND BETWEEN #1592's CANDIDATE THRESHOLD (row median click level - 6.02 dB) AND F
  threshold minus F: median +3.5 dB (quartiles -0.9, +8.5); threshold above F in 0.699 of 1055 rows

V7 NAMED ROWS
  CETI23-203:33 n=9 M_end +1.2 M_start +2.4 last step -0.3 dB, slowed True
  CETI23-203b:2 n=10 M_end -0.9 M_start +1.1 last step +0.1 dB, slowed False
  CETI23-224:15 n=9 M_end +25.3 M_start +21.7 last step +1.3 dB, slowed True
  CETI23-224:41 n=9 M_end +8.3 M_start +10.8 last step -1.6 dB, slowed False
  slowed (64 rows): median M_end 7.4, M_start 7.6, row median level 8.3 dB above F; median M_end - M_start -0.24 dB; E_end 0.1035 E_start 0.0875
  other (991 rows): median M_end 9.5, M_start 10.1, row median level 9.9 dB above F; median M_end - M_start -0.55 dB; E_end 0.0740 E_start 0.0614
```
