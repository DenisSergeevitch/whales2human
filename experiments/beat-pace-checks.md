# T-1171 recorded outputs · Do whales that forage side by side keep time with each other?

[Plan](beat-pace-plan.md) · [scorer](beat_pace.py) · [click tables](beat_clicks.py) · [#1171](https://github.com/DenisSergeevitch/whales2human/pull/1171). Outputs are verbatim.

## Before scoring

`python3 -I experiments/beat_pace.py --test`

```text
self-tests passed
```

### Gate and power on the three scored days

`python3 -I experiments/beat_pace.py "$D" --power 100 --procs 11`. Only pairs of whales 2 to 10 minutes apart. The columns of the last part follow the order of the names in its header.

```text
== Whales followed by direction. Nothing here pairs two whales at the same time
  2017-07-16: 705 tracks, 560 whale-minutes, median 6 and at most 11 at once
    interval 0.611 s (5-95%: 0.42 to 0.95); changes by 22 ms from one to the next (SD; quartiles 16 and 29)
    correlation with the changes one to 6 clicks later: +0.18 -0.04 -0.11 -0.08 -0.06 -0.05
    change of pace per 10 s 10.4% (SD); 1548 kept, 105 jumps left out
  2017-09-18: 837 tracks, 523 whale-minutes, median 4 and at most 10 at once
    interval 0.549 s (5-95%: 0.44 to 0.89); changes by 30 ms from one to the next (SD; quartiles 21 and 40)
    correlation with the changes one to 6 clicks later: -0.06 -0.25 -0.06 +0.03 +0.03 -0.01
    change of pace per 10 s 8.2% (SD); 1488 kept, 58 jumps left out
  2017-10-28: 2020 tracks, 1167 whale-minutes, median 5 and at most 16 at once
    interval 0.528 s (5-95%: 0.42 to 0.89); changes by 36 ms from one to the next (SD; quartiles 27 and 46)
    correlation with the changes one to 6 clicks later: +0.00 -0.30 -0.12 +0.01 +0.05 +0.01
    change of pace per 10 s 9.7% (SD); 3252 kept, 159 jumps left out
== 999 moves of 2 to 10 minutes: mean (SD), pooled; by encounter
  beat: +4.2527 (2.0639); +1.5090 (2.0466); +9.9663 (9.2533); +24.7405 (13.3825)
  follow: +0.0008 (0.0108); +0.0023 (0.0221); -0.0004 (0.0228); +0.0002 (0.0132)
  converge: +0.0063 (0.0060); +0.0080 (0.0100); -0.0048 (0.0143); +0.0047 (0.0082)
  beat, nearest only: +6.2437 (3.6555); +2.2076 (3.9151); +12.4822 (12.0331); +28.5114 (15.2285)
  together: -0.0002 (0.0162); +0.0031 (0.0353); -0.0009 (0.0288); -0.0021 (0.0178)
  forecast gain: -0.0003 (0.0007); -0.0001 (0.0013); -0.0005 (0.0010); -0.0003 (0.0009)
== 100 planted data sets per size: share with p <= 0.017 for beat, follow, converge, beat, nearest only, together, forecast gain; its estimate, 5-95%
  beat, 1 ms from every whale heard: 0.06 0.04 0.00 0.04 0.01 0.00; +5.2405, +1.5398 to +8.9998
  beat, 1.5 ms from every whale heard: 0.22 0.01 0.00 0.12 0.00 0.02; +6.3942, +2.5580 to +11.1812
  beat, 2 ms from every whale heard: 0.33 0.00 0.02 0.14 0.00 0.03; +7.6721, +3.9656 to +11.9020
  beat, 2.5 ms from every whale heard: 0.64 0.04 0.02 0.31 0.01 0.04; +9.4515, +5.0362 to +15.7673
  beat, 3 ms from every whale heard: 0.79 0.04 0.01 0.42 0.01 0.02; +11.9130, +5.7369 to +17.0617
  beat, 4 ms from every whale heard: 1.00 0.03 0.03 0.79 0.00 0.02; +16.6418, +10.7574 to +22.9264
  follow, 0.02 from every whale heard: 0.00 0.18 0.00 0.01 0.00 0.07; +0.0176, -0.0029 to +0.0321
  follow, 0.03 from every whale heard: 0.03 0.60 0.04 0.04 0.00 0.30; +0.0278, +0.0118 to +0.0436
  follow, 0.04 from every whale heard: 0.02 0.94 0.07 0.01 0.00 0.54; +0.0374, +0.0243 to +0.0526
  follow, 0.06 from every whale heard: 0.01 0.98 0.13 0.02 0.02 0.92; +0.0542, +0.0354 to +0.0688
  converge, 0.01 from every whale heard: 0.00 0.01 0.23 0.01 0.02 0.26; +0.0168, +0.0069 to +0.0260
  converge, 0.02 from every whale heard: 0.03 0.08 0.86 0.04 0.04 0.79; +0.0289, +0.0191 to +0.0374
  converge, 0.03 from every whale heard: 0.02 0.09 1.00 0.01 0.12 0.97; +0.0379, +0.0288 to +0.0491
  converge, 0.04 from every whale heard: 0.01 0.16 1.00 0.02 0.19 1.00; +0.0482, +0.0366 to +0.0598
```

### Development day

`python3 -I experiments/beat_pace.py "$D" --only 2017-07-31 --procs 10`. This day served to build the method and is no evidence. With one encounter, the forecast gain is not defined and prints as zero.

```text
== Whales followed by direction. Nothing here pairs two whales at the same time
  2017-07-31: 549 tracks, 362 whale-minutes, median 4 and at most 11 at once
    interval 0.494 s (5-95%: 0.41 to 0.91); changes by 14 ms from one to the next (SD; quartiles 10 and 17)
    correlation with the changes one to 6 clicks later: +0.14 -0.06 -0.16 -0.08 -0.02 +0.01
    change of pace per 10 s 7.9% (SD); 923 kept, 42 jumps left out
== Real pairs, copies left out
  2017-07-31: beat 318 pair-minutes and 6778 changes, pace 811 rows; 0 copies
== Real pairs against pairs 2 to 10 minutes apart: value; mean (SD) of the moves; z and p
  beat, pooled: -0.6329; +0.3711 (3.1479); z -0.32, p 0.6410
  beat, 2017-07-31: -0.6329; +0.3711 (3.1479); z -0.32, p 0.6410
  follow, pooled: +0.0075; +0.0040 (0.0307); z +0.11, p 0.9510
  follow, 2017-07-31: +0.0075; +0.0040 (0.0307); z +0.11, p 0.9510
  converge, pooled: -0.0215; +0.0152 (0.0209); z -1.75, p 0.0740
  converge, 2017-07-31: -0.0215; +0.0152 (0.0209); z -1.75, p 0.0740
  beat, nearest only, pooled: +2.0718; +1.2190 (4.2471); z +0.20, p 0.4420
  beat, nearest only, 2017-07-31: +2.0718; +1.2190 (4.2471); z +0.20, p 0.4420
  together, pooled: +0.0552; +0.0032 (0.0498); z +1.04, p 0.2730
  together, 2017-07-31: +0.0552; +0.0032 (0.0498); z +1.04, p 0.2730
  forecast gain, pooled: +0.0000; +0.0000 (0.0000); z +0.00, p 1.0000
  forecast gain, 2017-07-31: +0.0000; +0.0000 (0.0000); z +0.00, p 1.0000
  largest effects left at 95%: a push of 2.27 ms, following 0.0636, converging 0.0777
READING, beat: too small to forecast
READING, follow: undetermined
READING, converge: undetermined
```

## Scored run

`python3 -I experiments/beat_pace.py "$D" --procs 11`, once, from 08:05:45 to 08:13:12 UTC. The first lines repeat the gate. `python3 -I experiments/beat_trains.py --moves 999 --procs 8` repeats everything after the gate from [text in this repository](beat-pace-trains.txt). On [GitHub's Linux machine](https://github.com/lemonleks/whales2human/actions/runs/51030452504) it printed the same lines, except +0.0003 instead of +0.0002 for the moved pairs of following on 28 October.

```text
== Whales followed by direction. Nothing here pairs two whales at the same time
  2017-07-16: 705 tracks, 560 whale-minutes, median 6 and at most 11 at once
    interval 0.611 s (5-95%: 0.42 to 0.95); changes by 22 ms from one to the next (SD; quartiles 16 and 29)
    correlation with the changes one to 6 clicks later: +0.18 -0.04 -0.11 -0.08 -0.06 -0.05
    change of pace per 10 s 10.4% (SD); 1548 kept, 105 jumps left out
  2017-09-18: 837 tracks, 523 whale-minutes, median 4 and at most 10 at once
    interval 0.549 s (5-95%: 0.44 to 0.89); changes by 30 ms from one to the next (SD; quartiles 21 and 40)
    correlation with the changes one to 6 clicks later: -0.06 -0.25 -0.06 +0.03 +0.03 -0.01
    change of pace per 10 s 8.2% (SD); 1488 kept, 58 jumps left out
  2017-10-28: 2020 tracks, 1167 whale-minutes, median 5 and at most 16 at once
    interval 0.528 s (5-95%: 0.42 to 0.89); changes by 36 ms from one to the next (SD; quartiles 27 and 46)
    correlation with the changes one to 6 clicks later: +0.00 -0.30 -0.12 +0.01 +0.05 +0.01
    change of pace per 10 s 9.7% (SD); 3252 kept, 159 jumps left out
== Real pairs, copies left out
  2017-07-16: beat 744 pair-minutes and 15717 changes, pace 1971 rows; 0 copies
  2017-09-18: beat 510 pair-minutes and 10744 changes, pace 1598 rows; 2 copies
  2017-10-28: beat 935 pair-minutes and 19176 changes, pace 3923 rows; 0 copies
== Real pairs against pairs 2 to 10 minutes apart: value; mean (SD) of the moves; z and p
  beat, pooled: +9.1166; +4.2527 (2.0639); z +2.36, p 0.0100
  beat, 2017-07-16: +4.0460; +1.5090 (2.0466); z +1.24, p 0.1010
  beat, 2017-09-18: +32.7346; +9.9663 (9.2533); z +2.46, p 0.0310
  beat, 2017-10-28: +36.8887; +24.7405 (13.3825); z +0.91, p 0.1710
  follow, pooled: +0.0153; +0.0008 (0.0108); z +1.35, p 0.1850
  follow, 2017-07-16: +0.0081; +0.0023 (0.0221); z +0.26, p 0.7390
  follow, 2017-09-18: +0.0356; -0.0004 (0.0228); z +1.58, p 0.1060
  follow, 2017-10-28: +0.0136; +0.0002 (0.0132); z +1.01, p 0.3950
  converge, pooled: -0.0026; +0.0063 (0.0060); z -1.47, p 0.1500
  converge, 2017-07-16: +0.0019; +0.0080 (0.0100); z -0.61, p 0.5570
  converge, 2017-09-18: -0.0023; -0.0048 (0.0143); z +0.18, p 0.8300
  converge, 2017-10-28: -0.0112; +0.0047 (0.0082); z -1.95, p 0.0800
  beat, nearest only, pooled: +12.1248; +6.2437 (3.6555); z +1.61, p 0.0600
  beat, nearest only, 2017-07-16: +4.7028; +2.2076 (3.9151); z +0.64, p 0.2440
  beat, nearest only, 2017-09-18: +46.0337; +12.4822 (12.0331); z +2.79, p 0.0240
  beat, nearest only, 2017-10-28: +32.8770; +28.5114 (15.2285); z +0.29, p 0.3680
  together, pooled: -0.0017; -0.0002 (0.0162); z -0.09, p 0.9190
  together, 2017-07-16: +0.0389; +0.0031 (0.0353); z +1.01, p 0.3210
  together, 2017-09-18: -0.0422; -0.0009 (0.0288); z -1.43, p 0.1210
  together, 2017-10-28: -0.0153; -0.0021 (0.0178); z -0.74, p 0.4580
  forecast gain, pooled: -0.0002; -0.0003 (0.0007); z +0.19, p 0.4520
  forecast gain, 2017-07-16: -0.0016; -0.0001 (0.0013); z -1.21, p 0.9050
  forecast gain, 2017-09-18: +0.0009; -0.0005 (0.0010); z +1.28, p 0.0810
  forecast gain, 2017-10-28: +0.0002; -0.0003 (0.0009); z +0.56, p 0.2640
  largest effects left at 95%: a push of 2.98 ms, following 0.0356, converging 0.0207
READING, beat: found
READING, follow: too small to forecast
READING, converge: too small to forecast
```

## Control: recordings added to themselves

The plan names this control for a beat that is found. `python3 -I experiments/beat_pace_posthoc.py "$D" --control --moves 499 --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51030452504).

```text
== Tracks with at most 10% of their clicks from the other half
  2017-07-16 plus itself 13 min later: 397 and 434 tracks from the two halves, 338 unclear
  2017-07-16 plus itself 17 min later: 418 and 478 tracks from the two halves, 263 unclear
  2017-07-16 plus itself 21 min later: 436 and 508 tracks from the two halves, 182 unclear
  2017-07-16 plus itself 25 min later: 404 and 483 tracks from the two halves, 154 unclear
  2017-09-18 plus itself 13 min later: 545 and 536 tracks from the two halves, 328 unclear
  2017-09-18 plus itself 17 min later: 561 and 569 tracks from the two halves, 270 unclear
  2017-09-18 plus itself 21 min later: 569 and 604 tracks from the two halves, 239 unclear
  2017-09-18 plus itself 25 min later: 601 and 593 tracks from the two halves, 208 unclear
  2017-10-28 plus itself 13 min later: 1009 and 956 tracks from the two halves, 826 unclear
  2017-10-28 plus itself 17 min later: 996 and 980 tracks from the two halves, 671 unclear
  2017-10-28 plus itself 21 min later: 1047 and 967 tracks from the two halves, 495 unclear
  2017-10-28 plus itself 25 min later: 1071 and 982 tracks from the two halves, 406 unclear
  Whales of different halves at the same time in the mixture, against moves of 2 to 10 minutes:
  2664 pair-minutes, 10683 pace rows
  beat: +0.2603; +1.6695 (1.9354); z -0.73, p 0.7580
  follow: +0.0211; -0.0009 (0.0090); z +2.45, p 0.0220
  converge: +0.0030; +0.0023 (0.0049); z +0.14, p 0.8660
  follow by the minutes between the halves: +0.017 +0.026 +0.022 +0.019
== Tracks with at most 30% of their clicks from the other half
  2017-07-16 plus itself 13 min later: 471 and 514 tracks from the two halves, 184 unclear
  2017-07-16 plus itself 17 min later: 468 and 536 tracks from the two halves, 155 unclear
  2017-07-16 plus itself 21 min later: 490 and 542 tracks from the two halves, 94 unclear
  2017-07-16 plus itself 25 min later: 448 and 510 tracks from the two halves, 83 unclear
  2017-09-18 plus itself 13 min later: 607 and 619 tracks from the two halves, 183 unclear
  2017-09-18 plus itself 17 min later: 603 and 639 tracks from the two halves, 158 unclear
  2017-09-18 plus itself 21 min later: 609 and 643 tracks from the two halves, 160 unclear
  2017-09-18 plus itself 25 min later: 636 and 633 tracks from the two halves, 133 unclear
  2017-10-28 plus itself 13 min later: 1133 and 1086 tracks from the two halves, 572 unclear
  2017-10-28 plus itself 17 min later: 1112 and 1103 tracks from the two halves, 432 unclear
  2017-10-28 plus itself 21 min later: 1127 and 1073 tracks from the two halves, 309 unclear
  2017-10-28 plus itself 25 min later: 1145 and 1069 tracks from the two halves, 245 unclear
  Whales of different halves at the same time in the mixture, against moves of 2 to 10 minutes:
  3385 pair-minutes, 13573 pace rows
  beat: +1.2992; +2.3504 (1.7247); z -0.61, p 0.7100
  follow: +0.0117; -0.0005 (0.0082); z +1.48, p 0.1420
  converge: +0.0005; +0.0024 (0.0043); z -0.42, p 0.6680
  follow by the minutes between the halves: +0.006 +0.003 +0.026 +0.007
== The same moments with each half processed alone
  follow -0.0037 over 55270 rows; by the minutes between the halves: -0.006 -0.005 -0.005 +0.002
```

- **Beat.** No sign of a push between whales that never heard each other. The first round leaves out tracks that mix both halves, so it tests the detector, not the tracker straying onto another whale. The second round lets in tracks with up to 30% of their clicks from the other half.
- **Follow.** A slope appears without any listening, at all four offsets. The same moments with each half processed alone do not show it, so it comes from two whales sharing one recording. We did not test which step makes it.

## Independent recount

`python3 -I experiments/beat_pace_check.py "$D" --moves 999 --procs 4`. Written from the plan by a separate agent (OpenAI GPT-6.2) that did not read the scorer or its outputs.

```text
Independent recount; self-checks passed; 999 moves, seed 894221, threshold 0.0167
Track ends: cut at the ends. Beat tested in signed ms².
Pair-minutes and changes used are ordered beat contributions; whale-minutes are normalized before pairing.
2017-07-16: clicks=64605 tracks=807 occupied whale-minutes=1597 whale-minutes=560 normalized changes=16697 pair-minutes=745 changes used=15734 pace rows=1971 echo pairs=0
  Compared with moves:
  beat     real=+3.9931539 moves=+1.4077707 SD=1.969616 z=+1.3126331 p=0.113 upper95=2.5366181 ms: too small to forecast
  follow   real=+0.0075895914 moves=-0.00018174079 SD=0.023717792 z=+0.32765833 p=0.702 upper95=0.05250999: undetermined
  converge real=+0.0012326337 moves=+0.0077976419 SD=0.010336068 z=-0.63515531 p=0.517 upper95=0.026682587: too small to forecast
  beat ratio (descriptive)=0.95724061 moves=0.96662365 SD=0.041482466
  together (descriptive)=+0.0088929345 moves=+0.0014978792 SD=0.021469847
  nearest beat ratio (descriptive)=1.0623005 moves=0.98667023 SD=0.11610047
2017-09-18: clicks=87228 tracks=1077 occupied whale-minutes=2099 whale-minutes=523 normalized changes=15535 pair-minutes=511 changes used=10759 pace rows=1598 echo pairs=3
  Compared with moves:
  beat     real=+32.745885 moves=+10.518456 SD=8.8561927 z=+2.5098177 p=0.034 upper95=5.7464331 ms: undetermined
  follow   real=+0.038052979 moves=-7.1132819e-05 SD=0.022299538 z=+1.7096368 p=0.092 upper95=0.086455676: undetermined
  converge real=-0.0075541729 moves=-0.0043152986 SD=0.014033064 z=-0.23080308 p=0.809 upper95=0.033441194: undetermined
  beat ratio (descriptive)=0.99627846 moves=0.97726187 SD=0.052632657
  together (descriptive)=-0.043626583 moves=-0.00049688435 SD=0.023070208
  nearest beat ratio (descriptive)=0.79836778 moves=0.95008286 SD=0.17087996
2017-10-28: clicks=165133 tracks=2321 occupied whale-minutes=4488 whale-minutes=1167 normalized changes=32600 pair-minutes=936 changes used=19187 pace rows=3923 echo pairs=2
  Compared with moves:
  beat     real=+35.978623 moves=+24.585458 SD=13.12176 z=+0.86826502 p=0.199 upper95=5.5291027 ms: undetermined
  follow   real=+0.020783588 moves=-0.0022568419 SD=0.013639823 z=+1.689203 p=0.097 upper95=0.048419151: too small to forecast
  converge real=-0.015159852 moves=+0.0052244646 SD=0.0081920826 z=-2.4882948 p=0.009 upper95=0.034399478: found
  beat ratio (descriptive)=1.0475633 moves=1.0369474 SD=0.045398046
  together (descriptive)=-0.0055930868 moves=-0.00058059858 SD=0.012730069
  nearest beat ratio (descriptive)=1.0721732 moves=1.0024737 SD=0.1249377
Pooled:
  beat     real=+9.0365044 moves=+4.1730789 SD=2.0065196 z=+2.4238116 p=0.008 upper95=2.8744796 ms: found (conditional on detector control)
  follow   real=+0.017457017 moves=-0.0018559769 SD=0.010885371 z=+1.7742154 p=0.074 upper95=0.039323325: too small to forecast
  converge real=-0.0050827277 moves=+0.0064765077 SD=0.0061455907 z=-1.880899 p=0.063 upper95=0.022983385: too small to forecast
  beat ratio (descriptive)=1.0050555 moves=1.0000938 SD=0.027053359
  together (descriptive)=-0.0071765236 moves=+0.00016897868 SD=0.010140042
  nearest beat ratio (descriptive)=0.98852547 moves=0.98329071 SD=0.077753905
Pooled forecast gain (descriptive)=-0.0003107632 moves=-0.00028637644 SD=0.00075206237
2017-07-16 forecast gain (descriptive)=-0.0016326155 moves=-8.3197577e-05 SD=0.0012415584
2017-09-18 forecast gain (descriptive)=+0.0008692967 moves=-0.00047649909 SD=0.0010178266
2017-10-28 forecast gain (descriptive)=+0.00017383071 moves=-0.00035536319 SD=0.00084536169
Detector control requires superposed audio and rerunning the detector; not done with click tables.
```

**Two places of the plan were ambiguous.** In its first version the recount read them differently, and both changed the picture:
- "The median of the 11 intervals around it" does not say what happens at the ends of a track. The scorer uses the intervals that exist. The recount left out the first and last five.
- The plan did not say that the p-value of the beat belongs to its size. The recount used the ratio of the two sums.

That first version, with 199 moves, gave p 0.33 for the beat and p 0.010 for following. We then told the agent how the scorer reads both places. The output above is the result. The strict treatment of track ends stays as an option, because the tracker does sometimes stray there:

`python3 -I experiments/beat_pace_check.py "$D" --moves 999 --procs 4 --strict-ends`

```text
Independent recount; self-checks passed; 999 moves, seed 894221, threshold 0.0167
Track ends: strict 11 intervals. Beat tested in signed ms².
Pair-minutes and changes used are ordered beat contributions; whale-minutes are normalized before pairing.
2017-07-16: clicks=64605 tracks=807 occupied whale-minutes=1597 whale-minutes=477 normalized changes=14265 pair-minutes=552 changes used=11698 pace rows=1442 echo pairs=0
  Compared with moves:
  beat     real=+3.5888885 moves=+1.6049328 SD=2.2921411 z=+0.86554691 p=0.203 upper95=2.2410859 ms: too small to forecast
  follow   real=+0.029871409 moves=+0.00052039122 SD=0.024275285 z=+1.2090906 p=0.2 upper95=0.077487399: undetermined
  converge real=+0.0072072791 moves=+0.0064496508 SD=0.011499632 z=+0.065882835 p=0.971 upper95=0.02731583: too small to forecast
  beat ratio (descriptive)=0.9759521 moves=0.96304493 SD=0.050804403
  together (descriptive)=+0.0019200922 moves=+0.0011422185 SD=0.022595168
  nearest beat ratio (descriptive)=1.1493757 moves=0.97823036 SD=0.14318903
2017-09-18: clicks=87228 tracks=1077 occupied whale-minutes=2099 whale-minutes=439 normalized changes=13358 pair-minutes=384 changes used=8101 pace rows=1176 echo pairs=3
  Compared with moves:
  beat     real=+17.1316 moves=+11.756028 SD=9.2511509 z=+0.58107057 p=0.25 upper95=4.082525 ms: undetermined
  follow   real=+0.011592064 moves=+0.00024802867 SD=0.031013227 z=+0.36578054 p=0.717 upper95=0.066851578: undetermined
  converge real=-0.012776828 moves=-0.0032368307 SD=0.016499629 z=-0.57819467 p=0.532 upper95=0.041463015: undetermined
  beat ratio (descriptive)=0.98033533 moves=0.97930351 SD=0.060584737
  together (descriptive)=-0.034127294 moves=-0.00011793853 SD=0.030499902
  nearest beat ratio (descriptive)=0.7884294 moves=0.95297058 SD=0.18651768
2017-10-28: clicks=165133 tracks=2321 occupied whale-minutes=4488 whale-minutes=980 normalized changes=27700 pair-minutes=702 changes used=14401 pace rows=2669 echo pairs=2
  Compared with moves:
  beat     real=+50.833945 moves=+24.634233 SD=14.878197 z=+1.7609468 p=0.038 upper95=6.9699562 ms: undetermined
  follow   real=+0.030936495 moves=-0.0028647703 SD=0.016479334 z=+2.0511306 p=0.034 upper95=0.063827546: undetermined
  converge real=-0.019900062 moves=+0.0047520647 SD=0.0087912934 z=-2.8041524 p=0.011 upper95=0.041654227: found
  beat ratio (descriptive)=1.0798259 moves=1.0439945 SD=0.053888455
  together (descriptive)=-0.0034810784 moves=-0.0016379166 SD=0.015480044
  nearest beat ratio (descriptive)=1.094278 moves=1.0117462 SD=0.15404973
Pooled:
  beat     real=+7.7355338 moves=+4.4509651 SD=2.2889072 z=+1.4349943 p=0.083 upper95=2.5984158 ms: too small to forecast
  follow   real=+0.025152828 moves=-0.0020620229 SD=0.012635673 z=+2.1538108 p=0.031 upper95=0.051152679: undetermined
  converge real=-0.0045106969 moves=+0.0060279314 SD=0.0070238956 z=-1.5003965 p=0.141 upper95=0.024157557: too small to forecast
  beat ratio (descriptive)=1.0220028 moves=1.0023637 SD=0.032243512
  together (descriptive)=-0.0063787552 moves=-0.00061280263 SD=0.011937636
  nearest beat ratio (descriptive)=1.0191259 moves=0.9845462 SD=0.092080864
Pooled forecast gain (descriptive)=-0.00074014426 moves=-0.00039222818 SD=0.00090919027
2017-07-16 forecast gain (descriptive)=-0.0024230116 moves=-0.00021892397 SD=0.0015287255
2017-09-18 forecast gain (descriptive)=-0.00044847442 moves=-0.00048103349 SD=0.0014024736
2017-10-28 forecast gain (descriptive)=+0.00022626088 moves=-0.00047376145 SD=0.0010319808
Detector control requires superposed audio and rerunning the detector; not done with click tables.
```

## Post hoc

The parts on few pair-minutes and on the difference of pace were added after an internal review and the maintainer's review. Independent whales with nearly the same pace can look coupled, and a move to other minutes need not keep such pairs. So the last part compares real pairs only with moved pairs of the same encounter and the same difference of pace.

`python3 -I experiments/beat_pace_posthoc.py "$D" --moves 499 --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51030452504)

```text
== 30 ms instead of 15 ms around coinciding clicks
  1590 pair-minutes, 7492 pace rows
  beat: +12.5292; +4.8812 (2.7078); z +2.82, p 0.0080
  follow: +0.0153; +0.0011 (0.0103); z +1.37, p 0.1780
  converge: -0.0026; +0.0063 (0.0060); z -1.48, p 0.1520
== whales at least 1 ms apart instead of 0.5
  2012 pair-minutes, 6780 pace rows
  beat: +8.1059; +4.4442 (2.1030); z +1.74, p 0.0400
  follow: +0.0109; +0.0013 (0.0110); z +0.87, p 0.3780
  converge: -0.0062; +0.0054 (0.0061); z -1.89, p 0.0580
== Echoes: share of B's clicks with a click of A at one common lag, 3 ms wide, up to 15 s either way
  median, 99th percentile and largest: real [0.063 0.143 0.554], moved [0.062 0.138 0.281]
  without the 2 pair-minutes at 0.2 or more: beat +9.12 instead of +9.12
== How much the beat rests on a few pair-minutes
  the most informative 1%, 5% and 20% of 2189 pair-minutes hold 36%, 69%, 91% of the information
  score over expectation, median: real 0.63, moved 0.62; rank test z +0.39
  the largest pair-minute adds 1.82 ms2; its score is 20 times the expected one
  all pair-minutes: +9.12; +4.27 (2.05); z +2.36, p 0.0080
  without the largest of each data set: +7.29; +3.28 (1.91); z +2.10, p 0.0140
  without the five largest: +4.84; +1.14 (1.67); z +2.21, p 0.0120
  information capped at its 95th percentile: +10.60; +6.41 (2.65); z +1.58, p 0.0660
  information capped at its 90th percentile: +9.19; +8.01 (3.18); z +0.37, p 0.3580
== Two whales that share a pace can look coupled: real against moved pairs with the same difference of pace
  difference of the two paces, real: median 11.8%, quartiles 5.8 and 23.5%
  difference of the two paces, moved: median 11.5%, quartiles 5.2 and 22.8%
  beat by that difference, moved: 0-1% +11.9, 1-2% +12.4, 2-3% +16.0, 3-5% +13.2, 5-8% +6.9, 8-12% +4.4, 12-20% +2.0, 20-35% +1.0, over 35% +2.2
  beat by that difference, real: 0-1% +15.1, 1-2% +42.8, 2-3% +18.1, 3-5% +34.0, 5-8% +36.9, 8-12% +6.4, 12-20% +8.6, 20-35% -2.3, over 35% +3.7
  moved pairs with the real differences give +3.74
  excess over them: +5.37; +0.03 (2.13); z +2.51, p 0.0060
```

## Largest push left

The plan's formula gives 2.98 ms at 95%. It takes the estimate for unbiased and as steady as chance, and the power table above shows that planted pushes are neither. So we planted pushes of several sizes and counted how often they give a beat as small as the real one.

`python3 -I experiments/beat_pace_posthoc.py "$D" --limit --procs 11`

```text
== Planted pushes, 200 data sets each: how many give a beat no larger than the real +9.1166?
  3.00 ms: 20.5% (median +11.61)
  3.25 ms: 13.5% (median +12.68)
  3.50 ms: 10.5% (median +14.35)
  3.75 ms: 6.0% (median +15.45)
  4.00 ms: 2.5% (median +16.93)
```

## Push times (fork activity log)

```text
2026-12-22T07:40:09Z branch_creation 1cb72a355
2026-12-22T08:05:45Z push 2eae55fac
```

The plan, scorer, tables, gate and power table are `2eae55fac`. Nothing in them changed afterwards.
