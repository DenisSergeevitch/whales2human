# Recorded output · S62R seven-click ceiling

Verbatim output of the commands in [experiments/README.md](README.md#s62r-seven-click-ceiling), run on 22 December 2026 from the commit that added the scorer (`9f0c47664`). `$D` was the local data folder. Plan: [s62r-seven-ceiling-plan.md](s62r-seven-ceiling-plan.md). Result: [seven-ceiling.md](../theories/current/seven-ceiling.md).

## 1. Frozen scorer

```text
$ python3 -I experiments/s62r_seven_ceiling.py "$D/S62R" "$D/S62R/wav"
kept rows 1099, dropped duplicates 85, bad order 0

ELIGIBILITY by click count (ok / ipi unreliable / edge / window)
  n=3: rows 2, ok 0, ipi 2, edge 0, window 0
  n=4: rows 155, ok 103, ipi 52, edge 0, window 0
  n=5: rows 663, ok 529, ipi 133, edge 0, window 1
  n=6: rows 118, ok 83, ipi 34, edge 0, window 1
  n=7: rows 157, ok 92, ipi 65, edge 0, window 0
  n=9: rows 3, ok 3, ipi 0, edge 0, window 0
  n=10: rows 1, ok 1, ipi 0, edge 0, window 0

RECALL (hidden last click recovered; denominators exclude ipi/shared/outside)
  hidden click 5: recovered 403/447 = 0.902; not tried: ipi 81, shared 0, outside window 1
  hidden click 6: recovered 56/77 = 0.727; not tried: ipi 3, shared 0, outside window 3
  hidden click 7: recovered 76/88 = 0.864; not tried: ipi 1, shared 0, outside window 3
  gate (>= 0.5 on hidden 7th and 6th): PASS

CONTINUATION (>= 1 IPI-matched unannotated click after the last click) and DECOY (before the first)
  n=5: after 28/529 = 0.053; decoy 32/529 = 0.060
  n=6: after 31/83 = 0.373; decoy 38/83 = 0.458
  n=7: after 28/92 = 0.304; decoy 37/92 = 0.402
  n=4 (descriptive): after 42/103; decoy 41/103
  n=9 (descriptive): after 2/3; decoy 1/3
  n=10 (descriptive): after 1/1; decoy 1/1
  D = r7 - r6 = -0.0691; DiD = -0.0135; r7 - r5 = +0.2514
  bootstrap over 17 encounter groups (10000 usable draws): D 95% [-0.1997, +0.3121]
  leave-one-group-out D: -0.1115 (without CETI23-203..205) to +0.0556 (without CETI23-221..225)

PER GROUP (eligible sixes and sevens; continued counts)
  CETI22-027: six 0/0, seven 0/0, five 1/77
  CETI23-037..038: six 1/1, seven 1/2, five 2/32
  CETI23-070: six 0/0, seven 1/1, five 0/4
  CETI23-086: six 0/0, seven 0/2, five 0/2
  CETI23-093: six 0/1, seven 1/1, five 0/4
  CETI23-104..109: six 0/5, seven 1/3, five 1/10
  CETI23-116: six 0/0, seven 0/0, five 0/5
  CETI23-131: six 0/0, seven 0/0, five 0/5
  CETI23-157: six 0/5, seven 0/0, five 0/8
  CETI23-163..164: six 7/11, seven 2/9, five 0/2
  CETI23-181..184: six 1/4, seven 0/0, five 1/11
  CETI23-190..192: six 1/3, seven 0/2, five 0/11
  CETI23-203..205: six 1/4, seven 6/10, five 5/88
  CETI23-213: six 0/2, seven 1/3, five 1/17
  CETI23-221..225: six 17/41, seven 14/56, five 17/229
  CETI23-232: six 3/6, seven 0/2, five 0/2
  CETI23-239: six 0/0, seven 1/1, five 0/22
  groups with >= 3 eligible sixes and sevens: 4; D > 0 in 2

VERDICT: INCONCLUSIVE

SENSITIVITIES (do not change the verdict)
  no overlapping rows: six 22/59, seven 20/65, D -0.0652, DiD +0.0110
  without largest group CETI23-221..225: six 14/42, seven 14/36, D +0.0556, DiD +0.0397
  tolerance 0.05 ms, n=5: after 17/529, decoy 22/529
  tolerance 0.05 ms, n=6: after 28/83, decoy 34/83
  tolerance 0.05 ms, n=7: after 26/92, decoy 32/92
  tolerance 0.05 ms D = -0.0547
  chained extra clicks, n=5: {0: 501, 1: 17, 2: 4, 3: 3, 4: 2, 5: 2}
  chained extra clicks, n=6: {0: 52, 1: 17, 2: 7, 4: 1, 5: 6}
  chained extra clicks, n=7: {0: 64, 1: 13, 2: 3, 3: 4, 4: 2, 5: 6}

CONTINUED SEVENS AND SIXES (file:row, first match after last click in ms, last gap ms, ratio, decoy, chain)
  n=7 CETI23-038:9 first 81.1 gap 63.0 ratio 1.29 decoy 0 chain 1 overlap True
  n=6 CETI23-038:10 first 129.9 gap 94.0 ratio 1.38 decoy 0 chain 1 overlap True
  n=7 CETI23-070:6 first 48.5 gap 44.0 ratio 1.10 decoy 0 chain 1 overlap False
  n=7 CETI23-093b:3 first 170.9 gap 85.0 ratio 2.01 decoy 0 chain 1 overlap False
  n=7 CETI23-104:3 first 138.4 gap 50.0 ratio 2.77 decoy 0 chain 1 overlap False
  n=6 CETI23-163:5 first 118.3 gap 94.0 ratio 1.26 decoy 0 chain 1 overlap False
  n=6 CETI23-163c:5 first 165.8 gap 92.0 ratio 1.80 decoy 2 chain 1 overlap False
  n=6 CETI23-163c:7 first 150.2 gap 94.0 ratio 1.60 decoy 4 chain 1 overlap False
  n=6 CETI23-164:3 first 154.1 gap 13.0 ratio 11.85 decoy 5 chain 1 overlap False
  n=7 CETI23-164:4 first 190.9 gap 74.0 ratio 2.58 decoy 0 chain 1 overlap False
  n=7 CETI23-164:10 first 243.9 gap 226.0 ratio 1.08 decoy 0 chain 1 overlap False
  n=6 CETI23-164:13 first 95.5 gap 72.0 ratio 1.33 decoy 2 chain 1 overlap False
  n=6 CETI23-164:15 first 68.8 gap 57.0 ratio 1.21 decoy 3 chain 2 overlap True
  n=6 CETI23-164:16 first 68.8 gap 57.0 ratio 1.21 decoy 3 chain 2 overlap True
  n=6 CETI23-184:5 first 114.5 gap 127.0 ratio 0.90 decoy 0 chain 1 overlap False
  n=6 CETI23-190:5 first 41.7 gap 80.0 ratio 0.52 decoy 0 chain 5 overlap False
  n=7 CETI23-203:30 first 39.3 gap 39.0 ratio 1.01 decoy 1 chain 1 overlap False
  n=7 CETI23-203:32 first 41.7 gap 40.0 ratio 1.04 decoy 1 chain 4 overlap False
  n=7 CETI23-203:36 first 163.5 gap 87.0 ratio 1.88 decoy 0 chain 1 overlap True
  n=7 CETI23-203b:3 first 79.4 gap 44.0 ratio 1.80 decoy 1 chain 3 overlap True
  n=7 CETI23-203b:6 first 57.5 gap 50.0 ratio 1.15 decoy 0 chain 1 overlap False
  n=6 CETI23-203b:23 first 47.8 gap 45.0 ratio 1.06 decoy 0 chain 5 overlap False
  n=7 CETI23-205:4 first 87.7 gap 70.0 ratio 1.25 decoy 1 chain 1 overlap False
  n=7 CETI23-213:0 first 65.9 gap 50.0 ratio 1.32 decoy 1 chain 1 overlap False
  n=6 CETI23-221:0 first 157.6 gap 16.0 ratio 9.85 decoy 0 chain 2 overlap False
  n=6 CETI23-222:4 first 76.7 gap 39.0 ratio 1.97 decoy 1 chain 5 overlap True
  n=6 CETI23-222:21 first 21.1 gap 21.0 ratio 1.00 decoy 0 chain 4 overlap False
  n=7 CETI23-222:25 first 34.3 gap 32.0 ratio 1.07 decoy 0 chain 2 overlap False
  n=6 CETI23-222:50 first 120.9 gap 153.0 ratio 0.79 decoy 11 chain 2 overlap False
  n=7 CETI23-222:64 first 97.6 gap 89.0 ratio 1.10 decoy 0 chain 5 overlap False
  n=6 CETI23-222:65 first 201.3 gap 113.0 ratio 1.78 decoy 2 chain 1 overlap False
  n=7 CETI23-222:71 first 91.4 gap 91.0 ratio 1.00 decoy 0 chain 2 overlap False
  n=6 CETI23-222:80 first 74.3 gap 35.0 ratio 2.12 decoy 0 chain 1 overlap False
  n=7 CETI23-222:98 first 21.7 gap 39.0 ratio 0.56 decoy 3 chain 5 overlap False
  n=7 CETI23-222:101 first 45.5 gap 112.0 ratio 0.41 decoy 2 chain 5 overlap False
  n=6 CETI23-222:154 first 91.3 gap 89.0 ratio 1.03 decoy 1 chain 2 overlap False
  n=6 CETI23-222:167 first 88.1 gap 85.0 ratio 1.04 decoy 0 chain 2 overlap False
  n=6 CETI23-223:11 first 149.1 gap 149.0 ratio 1.00 decoy 0 chain 1 overlap False
  n=7 CETI23-223:66 first 47.8 gap 23.0 ratio 2.08 decoy 4 chain 5 overlap False
  n=7 CETI23-223:68 first 27.2 gap 78.0 ratio 0.35 decoy 1 chain 5 overlap True
  n=6 CETI23-223:70 first 24.6 gap 77.0 ratio 0.32 decoy 1 chain 5 overlap False
  n=6 CETI23-223:72 first 28.8 gap 49.0 ratio 0.59 decoy 1 chain 2 overlap False
  n=6 CETI23-223:110 first 38.2 gap 44.0 ratio 0.87 decoy 5 chain 1 overlap False
  n=7 CETI23-223:112 first 65.2 gap 50.0 ratio 1.30 decoy 1 chain 1 overlap False
  n=6 CETI23-223:127 first 100.3 gap 92.0 ratio 1.09 decoy 1 chain 1 overlap False
  n=6 CETI23-223:136 first 117.2 gap 68.0 ratio 1.72 decoy 0 chain 1 overlap False
  n=7 CETI23-223:137 first 108.7 gap 240.0 ratio 0.45 decoy 0 chain 2 overlap False
  n=7 CETI23-223:196 first 211.0 gap 126.0 ratio 1.67 decoy 0 chain 3 overlap True
  n=7 CETI23-224:5 first 67.6 gap 57.0 ratio 1.19 decoy 0 chain 4 overlap True
  n=7 CETI23-224:17 first 20.0 gap 21.0 ratio 0.95 decoy 1 chain 5 overlap False
  n=7 CETI23-224:29 first 201.5 gap 87.0 ratio 2.32 decoy 1 chain 3 overlap True
  n=6 CETI23-224:31 first 43.3 gap 125.0 ratio 0.35 decoy 0 chain 5 overlap True
  n=6 CETI23-224:33 first 46.0 gap 46.0 ratio 1.00 decoy 1 chain 5 overlap True
  n=7 CETI23-224:77 first 148.5 gap 140.0 ratio 1.06 decoy 1 chain 3 overlap True
  n=6 CETI23-225:5 first 141.7 gap 128.0 ratio 1.11 decoy 0 chain 1 overlap True
  n=6 CETI23-232:0 first 318.0 gap 110.0 ratio 2.89 decoy 1 chain 1 overlap False
  n=6 CETI23-232:7 first 95.2 gap 13.0 ratio 7.32 decoy 0 chain 1 overlap True
  n=6 CETI23-232:8 first 122.2 gap 13.0 ratio 9.40 decoy 0 chain 1 overlap True
  n=7 CETI23-239:31 first 39.3 gap 81.0 ratio 0.48 decoy 2 chain 1 overlap False
```

## 2. Separate recount

First run, as first written (equal envelope peaks keep the earlier time):

```text
$ python3 -I experiments/s62r_seven_ceiling_check.py "$D/S62R" "$D/S62R/wav"
kept 1099 of 1184
n=5: eligible 529, after 29, decoy 33, recall 403/447
n=6: eligible 83, after 31, decoy 38, recall 56/77
n=7: eligible 92, after 27, decoy 37, recall 77/88
D = -0.0800; DiD = -0.0244
gate PASS | D >= 0.15: False
```

Four cells differed by one row. The `--ties-later` flag, added after that run, keeps the later of two candidate times with an equal ±1 ms peak, as the scorer's `sort(reverse=True)` on (peak, time) does. With it every cell matches:

```text
$ python3 -I experiments/s62r_seven_ceiling_check.py "$D/S62R" "$D/S62R/wav" --ties-later
kept 1099 of 1184
n=5: eligible 529, after 28, decoy 32, recall 403/447
n=6: eligible 83, after 31, decoy 38, recall 56/77
n=7: eligible 92, after 28, decoy 37, recall 76/88
D = -0.0691; DiD = -0.0135
gate PASS | D >= 0.15: False
```

Both tie rules give a passing gate and a negative D below 0.15. These two runs do not recompute the bootstrap, so by themselves they cannot tell INCONCLUSIVE from NOT SUPPORTED. *(Corrected post hoc after review: this line first said both "give the same verdict". Section 4 recomputes the verdict.)*

## 3. Post hoc (written after the frozen verdict)

```text
$ python3 -I experiments/s62r_seven_ceiling_posthoc.py "$D/S62R" "$D/S62R/wav"
n=5: eligible 529, after 28, decoy 32, after only 22, decoy only 26, r-d -0.0076, group bootstrap 95% [-0.0199, +0.0173] (10000 draws)
n=6: eligible 83, after 31, decoy 38, after only 15, decoy only 22, r-d -0.0843, group bootstrap 95% [-0.1842, +0.0000] (10000 draws)
n=7: eligible 92, after 28, decoy 37, after only 14, decoy only 23, r-d -0.0978, group bootstrap 95% [-0.2258, +0.1053] (10000 draws)
```

## 4. Recount with the verdict (post hoc, after an independent review)

The `--full` option was added after a reviewer noted that the recount did not recompute the bootstrap that decides the verdict. It uses its own grouping, resampling, verdict and sensitivity code, with the plan's seed.

```text
$ python3 -I experiments/s62r_seven_ceiling_check.py "$D/S62R" "$D/S62R/wav" --ties-later --full
kept 1099 of 1184
n=5: eligible 529, after 28, decoy 32, recall 403/447
n=6: eligible 83, after 31, decoy 38, recall 56/77
n=7: eligible 92, after 28, decoy 37, recall 76/88
D = -0.0691; DiD = -0.0135
gate PASS | D >= 0.15: False
groups 17; D 95% [-0.1997, +0.3121] (10000 draws); leave one out -0.1115 to +0.0556; DiD -0.0135; groups D>0 2/4
VERDICT (recount): INCONCLUSIVE
no overlapping rows D -0.0652; without CETI23-221..225 D +0.0556; tolerance 0.05 ms D -0.0547
after minus decoy n=5: -0.0076 [-0.0199, +0.0173]
after minus decoy n=6: -0.0843 [-0.1842, +0.0000]
after minus decoy n=7: -0.0978 [-0.2258, +0.1053]
continued n=6: 31; earliest match shared with another row 4
continued n=7: 28; earliest match shared with another row 2
```

Every value equals the scorer's (section 1) and the post hoc script's (section 3). The chained-continuation sensitivity is not recounted.
