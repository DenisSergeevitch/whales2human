# Output: S62R seven-click merge check

Verbatim output, 22 December 2026. Inputs: the 33 S62R XLS sheets and 33 WAVs, all verified against [paired-opening.sha256](paired-opening.sha256) by the scripts. [Plan](s62r-seven-merge-plan.md) (amendment 1 made after a synthetic self-test, before any real row was measured).

## Frozen scorer

```text
$ python3 -I experiments/s62r_seven_merge.py --self-test
self-test ok: single-source / two-source

$ python3 -I experiments/s62r_seven_merge.py "$D/S62R" "$D/S62R/wav"
kept rows 1099; sharp sevens 9; eligible mild sevens 4: CETI23-203:82, CETI23-222:22, CETI23-222:64, CETI23-225:40; matched peers 8: CETI23-203:100, CETI23-203:44, CETI23-203:48, CETI23-203:54, CETI23-223:159, CETI23-223:202, CETI23-223:41, CETI23-223:77
direct-pulse offset from annotated time: median -0.01 ms, IQR -0.28 to 0.24 ms, n 5785

CONTROLS (synthetic merges: R1 clicks 1-3 + R2 clicks 1-4, same file, no overlap)
  diff-voice pairs: pool 42816, used 200; two-source 163/200 (IPI break 139, level break 86), single 0, unresolved 37
  same-voice pairs: pool 5032, used 200; two-source 92/200 (IPI break 0, level break 92), single 94, unresolved 14
  power gate (diff-voice two-source >= 0.5): PASS; same-voice-like over-call rate 0.460 (plan: weak if >= 0.25)

PRIMARY: sharp sevens (splits k=3,4)
  CETI23-104:5 [487, 384, 123, 179, 149, 168] -> single-source: k=3: IPI 3.181|3.196 d=0.015 rel=11 uniq=0 lev d=1.4 uniq=0; k=4: IPI 3.188|3.195 d=0.007 rel=11 uniq=0 lev d=1.1 uniq=0
  CETI23-104:6 [507, 416, 137, 153, 161, 184] -> unresolved: k=3: IPI 1.972|1.879 d=0.093 rel=00 uniq=0 lev d=1.1 uniq=0; k=4: IPI 1.962|1.868 d=0.093 rel=00 uniq=0 lev d=1.0 uniq=0
  CETI23-203b:18 [465, 392, 132, 156, 157, 166] -> two-source: k=3: IPI 3.144|2.962 d=0.182 rel=11 uniq=0 lev d=0.8 uniq=0; k=4: IPI 3.145|2.959 d=0.186 rel=11 uniq=1 lev d=0.0 uniq=0 IPI-BREAK
  CETI23-203b:31 [472, 404, 141, 112, 143, 190] -> unresolved: k=3: IPI 3.008|3.070 d=0.063 rel=01 uniq=0 lev d=2.4 uniq=1; k=4: IPI 3.123|3.065 d=0.058 rel=11 uniq=0 lev d=1.7 uniq=0
  CETI23-222:57 [528, 250, 49, 194, 39, 280] -> unresolved: k=3: IPI 2.767|2.613 d=0.153 rel=10 uniq=0 lev d=0.1 uniq=0; k=4: IPI 2.761|2.514 d=0.247 rel=10 uniq=0 lev d=0.4 uniq=0
  CETI23-223:35 [246, 233, 71, 160, 167, 211] -> unresolved: k=3: IPI 4.688|4.746 d=0.058 rel=00 uniq=0 lev d=2.7 uniq=0; k=4: IPI 4.689|4.747 d=0.058 rel=00 uniq=0 lev d=2.5 uniq=0
  CETI23-223:47 [257, 390, 89, 149, 68, 56] -> unresolved: k=3: IPI 1.833|3.372 d=1.539 rel=10 uniq=0 lev d=0.2 uniq=0; k=4: IPI 1.837|3.371 d=1.534 rel=00 uniq=0 lev d=0.0 uniq=0
  CETI23-223:52 [232, 395, 67, 60, 94, 140] -> unresolved: k=3: IPI 3.591|2.765 d=0.826 rel=01 uniq=0 lev d=0.7 uniq=0; k=4: IPI 3.591|2.759 d=0.832 rel=01 uniq=0 lev d=0.2 uniq=0
  CETI23-223:205 [246, 230, 28, 149, 48, 161] -> unresolved: k=3: IPI 2.850|2.842 d=0.008 rel=00 uniq=0 lev d=2.9 uniq=0; k=4: IPI 2.852|2.842 d=0.009 rel=00 uniq=0 lev d=0.1 uniq=0
  tally: two-source 1, single-source 1, unresolved 7 -> UNRESOLVED

SECONDARY 1: eligible mild sevens
  CETI23-203:82 [258, 221, 156, 162, 220, 145] -> unresolved: k=3: IPI 2.638|2.643 d=0.005 rel=10 uniq=0 lev d=1.5 uniq=0; k=4: IPI 2.639|2.646 d=0.007 rel=10 uniq=1 lev d=1.6 uniq=1
  CETI23-222:22 [244, 223, 127, 117, 111, 123] -> single-source: k=3: IPI 2.887|2.884 d=0.003 rel=11 uniq=0 lev d=1.3 uniq=1; k=4: IPI 2.886|2.884 d=0.002 rel=11 uniq=0 lev d=1.0 uniq=0
  CETI23-222:64 [222, 295, 107, 96, 92, 89] -> single-source: k=3: IPI 1.826|1.827 d=0.001 rel=11 uniq=0 lev d=0.2 uniq=0; k=4: IPI 1.828|1.824 d=0.003 rel=11 uniq=0 lev d=0.0 uniq=0
  CETI23-225:40 [224, 222, 144, 10, 104, 108] -> single-source: k=3: IPI 2.969|2.985 d=0.015 rel=11 uniq=0 lev d=1.0 uniq=0; k=4: IPI 2.970|2.988 d=0.018 rel=11 uniq=0 lev d=0.5 uniq=0

SECONDARY 2: mirror (unannotated IPI-matched clicks after the last click; decoy before the first)
  CETI23-203:100: abstain (no reliable row IPI)
  CETI23-203:44: n=5, window 720 ms, after 0, decoy 0
  CETI23-203:48: n=5, window 742 ms, after 0, decoy 0
  CETI23-203:54: abstain (no reliable row IPI)
  CETI23-223:159: abstain (no reliable row IPI)
  CETI23-223:202: n=4, window 800 ms, after 0, decoy 0
  CETI23-223:41: n=5, window 486 ms, after 0, decoy 0
  CETI23-223:77: n=5, window 476 ms, after 1, decoy 0
  CETI23-203:43: abstain (no reliable row IPI)
  CETI23-203:56: n=5, window 778 ms, after 0, decoy 0
  rows measured 6; candidates after 1, decoy 0; rows reaching seven 0

SECONDARY 3: frozen W04 score with corrected outcomes
as annotated: matched 6/7 vs 0.00 expected on 2 keys (up 2, down 0); without CETI23-223: 2 vs 0.00 -> INCONCLUSIVE
corrected (unresolved as annotated): matched 5/7 vs 0.00 expected on 2 keys (up 2, down 0); without CETI23-223: 1 vs 0.00 -> INCONCLUSIVE
corrected (unresolved sevens fail): matched 0/7 vs 0.00 expected on 2 keys (up 0, down 0); without CETI23-223: 0 vs 0.00 -> FAILS

SECONDARY 4: all kept rows (descriptive)
  7-click (k=3,4): 157 rows; two-source 9, single 75, unresolved 73
  6-click (k=3): 118 rows; two-source 0, single 73, unresolved 45
  7-click, break at k=3 only: 2/157
  per recording key: sevens two-source/n | sixes two-source/n
    CETI22-027: 0/1 | 0/2
    CETI23-037: 0/3 | 0/0
    CETI23-038: 0/4 | 0/5
    CETI23-070: 0/1 | 0/1
    CETI23-086: 0/2 | 0/1
    CETI23-093: 0/2 | 0/1
    CETI23-104: 0/4 | 0/0
    CETI23-109: 0/4 | 0/5
    CETI23-116: 0/1 | 0/0
    CETI23-157: 0/0 | 0/5
    CETI23-163: 2/11 | 0/11
    CETI23-164: 0/4 | 0/11
    CETI23-181: 0/1 | 0/0
    CETI23-184: 0/0 | 0/4
    CETI23-190: 0/3 | 0/5
    CETI23-203: 2/14 | 0/4
    CETI23-205: 0/1 | 0/2
    CETI23-213: 0/4 | 0/3
    CETI23-221: 0/0 | 0/1
    CETI23-222: 0/34 | 0/18
    CETI23-223: 5/45 | 0/19
    CETI23-224: 0/9 | 0/7
    CETI23-225: 0/6 | 0/7
    CETI23-232: 0/2 | 0/6
    CETI23-239: 0/1 | 0/0
  two-source fraction 7 minus 6: +0.057; key bootstrap 95% +0.000 to +0.097 (2000 valid draws)

SECONDARY 5: short later gaps (< 70 ms) in primary rows: level after minus before (dB)
  CETI23-222:57 gap 5 = 39 ms: +2.4 dB; click IPIs 2.1581 -> 4.5061
  CETI23-223:47 gap 5 = 68 ms: -0.4 dB; click IPIs 3.3748 -> 2.4859
  CETI23-223:47 gap 6 = 56 ms: -0.2 dB; click IPIs 2.4859 -> 4.8826
  CETI23-223:52 gap 4 = 60 ms: +0.4 dB; click IPIs 2.7775 -> 3.5944
  CETI23-223:205 gap 5 = 48 ms: -10.3 dB; click IPIs 3.4512 -> 2.8407
```

## Post hoc (written after the frozen score; section 4 added after seeing sections 1–3)

```text
$ python3 -I experiments/s62r_seven_merge_posthoc.py "$D/S62R" "$D/S62R/wav"
1. per-click single-click IPI (ms) / level (dB) for eligible sevens
  sharp CETI23-104:5: row IPI 3.190 agree 1.00 | clicks 3.17 3.18 3.18 3.20 3.20 3.21 3.18 | levels -25 -26 -25 -27 -26 -27 -28 | frozen single-source
  sharp CETI23-104:6: row IPI 1.882 agree 0.43 | clicks 2.07 1.83 1.99 1.92 1.87 3.16 3.15 | levels -21 -21 -22 -22 -23 -22 -23 | frozen unresolved
  sharp CETI23-203b:18: row IPI 3.142 agree 0.57 | clicks 3.16 3.13 3.14 3.15 2.97 2.96 2.95 | levels -40 -39 -39 -41 -40 -40 -40 | frozen two-source
  sharp CETI23-203b:31: row IPI 3.066 agree 0.71 | clicks 3.13 3.00 3.07 3.09 3.07 3.06 3.06 | levels -36 -37 -37 -34 -34 -34 -34 | frozen unresolved
  sharp CETI23-222:57: row IPI 2.760 agree 0.43 | clicks 2.74 2.14 2.77 2.76 2.16 4.51 2.82 | levels -23 -24 -24 -25 -24 -22 -25 | frozen unresolved
  sharp CETI23-223:35: row IPI 4.703 agree 0.29 | clicks 2.90 4.69 4.89 2.88 4.75 2.77 2.84 | levels -33 -39 -36 -34 -35 -30 -34 | frozen unresolved
  sharp CETI23-223:47: row IPI 1.830 agree 0.29 | clicks 1.83 4.90 2.42 4.96 3.37 2.49 4.88 | levels -43 -38 -38 -39 -39 -40 -40 | frozen unresolved
  sharp CETI23-223:52: row IPI 2.774 agree 0.43 | clicks 3.59 4.62 3.59 2.78 3.59 2.76 2.76 | levels -34 -32 -33 -34 -34 -34 -33 | frozen unresolved
  sharp CETI23-223:205: row IPI 2.844 agree 0.29 | clicks 3.50 2.77 2.85 3.44 3.45 2.84 1.91 | levels -22 -26 -30 -32 -21 -31 -31 | frozen unresolved
  mild CETI23-203:82: row IPI 2.641 agree 0.71 | clicks 2.63 2.64 2.64 2.64 2.64 2.73 2.73 | levels -16 -18 -17 -16 -15 -16 -15 | frozen unresolved
  mild CETI23-222:22: row IPI 2.885 agree 0.86 | clicks 2.88 2.90 2.89 2.88 4.36 2.89 2.88 | levels -37 -37 -37 -38 -38 -38 -38 | frozen single-source
  mild CETI23-222:64: row IPI 1.827 agree 1.00 | clicks 1.82 1.83 1.85 1.83 1.83 1.83 1.81 | levels -39 -41 -41 -41 -40 -41 -40 | frozen single-source
  mild CETI23-225:40: row IPI 2.977 agree 1.00 | clicks 2.97 2.97 2.99 2.97 2.94 3.02 3.01 | levels -23 -23 -25 -25 -24 -25 -24 | frozen single-source

2. unresolved: sharp sevens 7/9, other sevens 66/148; Fisher p 0.083 (rows not independent)

3. level-free reading
  sharp sevens: two-source 1, single 1, unresolved 7
  all 7-click rows: two-source 8, single 75, unresolved 74
  two-source rows (frozen / level-free):
    CETI23-163:1: two-source / two-source
    CETI23-163c:0: two-source / two-source
    CETI23-203b:18: two-source / two-source
    CETI23-203b:4: two-source / two-source
    CETI23-223:113: two-source / two-source
    CETI23-223:120: two-source / two-source
    CETI23-223:133: two-source / two-source
    CETI23-223:207: two-source / unresolved
    CETI23-223:54: two-source / two-source

4. second consistent voice (post hoc, descriptive; rows within a file are not independent)
  sharp 7 (W04 eligible): 5/9 flagged; median main-cluster share 0.43
  mild 7 (W04 eligible): 0/4 flagged; median main-cluster share 0.93
  all other 5-click rows: 68/663 flagged; median main-cluster share 0.80
  all other 6-click rows: 23/118 flagged; median main-cluster share 0.83
  all other 7-click rows: 43/144 flagged; median main-cluster share 0.71
  flagged eligible sevens: CETI23-104:6, CETI23-203b:18, CETI23-222:57, CETI23-223:52, CETI23-223:205
  5-click by key (keys with >= 10 rows): CETI22-027 3/84, CETI23-037 6/34, CETI23-038 5/28, CETI23-109 1/12, CETI23-157 1/10, CETI23-203 15/112, CETI23-213 1/21, CETI23-222 8/100, CETI23-223 19/109, CETI23-224 2/29, CETI23-225 0/28, CETI23-239 3/27
  6-click by key (keys with >= 10 rows): CETI23-163 4/11, CETI23-164 2/11, CETI23-222 3/18, CETI23-223 7/19
  7-click by key (keys with >= 10 rows): CETI23-163 4/11, CETI23-203 6/11, CETI23-222 4/31, CETI23-223 16/41
```

## Separate recount (written after the score, without importing the scorer, w04_remote.py or remote_shortage.py)

Its first run kept 1,093 rows and found 8 matched cases, because it compared unrounded gaps with the 2 ms duplicate tolerance. On the 1 ms click grid, a 2 ms difference then falls just below 2 ms. #1058 rounds gaps to 1 µs first. After that one change:

```text
$ python3 -I experiments/s62r_seven_merge_check.py "$D/S62R" "$D/S62R/wav"
kept 1099; sharp sevens 9; mild sevens 4; matched cases 7
  sharp CETI23-104:5: single-source
  sharp CETI23-104:6: unresolved
  sharp CETI23-203b:18: two-source
  sharp CETI23-203b:31: unresolved
  sharp CETI23-222:57: unresolved
  sharp CETI23-223:205: unresolved
  sharp CETI23-223:35: unresolved
  sharp CETI23-223:47: unresolved
  sharp CETI23-223:52: unresolved
  mild CETI23-203:82: unresolved
  mild CETI23-222:22: single-source
  mild CETI23-222:64: single-source
  mild CETI23-225:40: single-source
primary: two-source 1, single 1, unresolved 7 -> UNRESOLVED
rescore (unresolved as annotated): 5/7 vs 0.00
rescore (unresolved fail): 0/7 vs 0.00
```

The recount does not cover the synthetic controls, the mirror check, the all-rows description or the post hoc sections. None of these decides the primary verdict. The power gate only affects single-source calls, and with 1 single-source row the verdict is UNRESOLVED whether the gate passes or fails.
