# T-1056 · Self-tests and gate, recorded before scoring

The [plan](remote-shortage-plan.md) was frozen at a08bccc1. The scorer is
[remote_shortage.py](remote_shortage.py). `DATA_DIR` holds `Remote/`, `S04/` and
`t465/own_cycle.py` (SHA-256 `d73c77da…`); every input is checked against its manifest.
Python 3.13.3, numpy 2.3.5, scipy 1.16.3, soundfile 0.13.1, xlrd 2.0.2.

## Self-tests

```sh
python3 -I experiments/remote_shortage.py "$DATA_DIR" --test
```

They cover the IPI estimator on synthetic three-pulse clicks with IPIs of 2.1234, 3.2468 and 4.4321 ms,
recovered within 0.005 ms. A click too close to the file start is skipped. The identity rule is tested on
hand-made IPI lists, as are encounters and the reported grouping. Censoring at an unknown coda applies only
when E < s < stop. The tests also cover the verdict rule and two synthetic listener worlds built from
`make_row` rows. The first line comes from T-465's own self-tests. Output, 30 s:

```
self-tests passed
  synthetic withhold: events 681, O 0, E_own 346.32, beta -4.992
  synthetic ignore: events 809, O 365, E_own 356.34, beta 0.050
self-tests passed
```

## Choices where the plan is silent

Each was fixed before scoring. None depends on timing between whales.

1. The envelope is the Hilbert transform of the −0.5 to +8 ms segment itself. (An earlier version added "as in the plan author's reference", a scratch script that is not in the repository; the phrase was dropped after the internal review.)
2. Lags are whole samples from ceil(1.8 ms × rate) to floor(5.0 ms × rate), inclusive.
3. Pulse and envelope windows are rounded to whole samples. A click whose windows leave the file is not used.
4. Click agreement counts the clicks that were used. "At least 4 clicks" counts annotated clicks.
5. In the split-half check, odd clicks are the 1st, 3rd and so on. A coda with no IPI on one half is counted and left out (none here).
6. A listener's timeline is named `<recording> <centre to 3 decimals>`. Timelines therefore sort by recording and then by ascending centre, and this order sets T-465's rotation draw order.
7. A censoring is attributed to the cluster end when the stop equals the cluster's end, to an unknown coda when the plan's rule applies, and otherwise to "other" (the 60 s cap).
8. The reported encounter grouping chains numbers within one year (CETI22 or CETI23). Every chain here spans at most 5, so chaining gives the same groups as a span limit. The grouping recomputes the held-out gain, the jackknife, the per-group β and β without the largest group, and it reuses the rotation p values, because the strata do not change.
9. Strict identity keeps the cue rule at ≥ 0.10 ms. When unknown codas become cues, the remaining unknown codas, those within 0.10 ms with an IPI, still censor.
10. The 19 S04 clips are T-738's sample clips. `sw140b_Coda_19.flac` is present but not among them. Gate 4 also prints a reliable-only line.

## Gate output, printed before scoring

No β, O or E_own was computed. E_rot comes from T-465's 499 seeded rotations. Runtime was 13 s.

```sh
python3 -I experiments/remote_shortage.py "$DATA_DIR" --gate
```

```
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; worksheets 33, codas (rows with >= 2 clicks) 1184, encounters 27
codas with an IPI 1184, reliable (>= 4 clicks, click agreement >= 0.6) 877
== Gate 1: instrument precision (reliable codas with >= 6 clicks, odd against even clicks)
  CETI23-038: codas 3, median |odd - even| 0.0041 ms
  CETI23-070: codas 1, median |odd - even| 0.0096 ms
  CETI23-086: codas 3, median |odd - even| 0.0115 ms
  CETI23-093b: codas 2, median |odd - even| 0.0046 ms
  CETI23-104: codas 3, median |odd - even| 0.0024 ms
  CETI23-109: codas 5, median |odd - even| 0.0056 ms
  CETI23-157: codas 5, median |odd - even| 0.0113 ms
  CETI23-163: codas 3, median |odd - even| 0.0022 ms
  CETI23-163b: codas 3, median |odd - even| 0.0021 ms
  CETI23-163c: codas 4, median |odd - even| 0.0044 ms
  CETI23-164: codas 10, median |odd - even| 0.0194 ms
  CETI23-184: codas 4, median |odd - even| 0.0209 ms
  CETI23-190: codas 5, median |odd - even| 0.0085 ms
  CETI23-203: codas 7, median |odd - even| 0.0016 ms
  CETI23-203b: codas 6, median |odd - even| 0.0059 ms
  CETI23-205: codas 3, median |odd - even| 0.0349 ms
  CETI23-213: codas 5, median |odd - even| 0.0028 ms
  CETI23-221: codas 1, median |odd - even| 0.0103 ms
  CETI23-222: codas 42, median |odd - even| 0.0052 ms
  CETI23-223: codas 29, median |odd - even| 0.0041 ms
  CETI23-224: codas 23, median |odd - even| 0.0089 ms
  CETI23-225: codas 10, median |odd - even| 0.0071 ms
  CETI23-232: codas 8, median |odd - even| 0.0057 ms
  CETI23-239: codas 1, median |odd - even| 0.0070 ms
  all: codas 186 (0 more lack an IPI on one half), median |odd - even| 0.0055 ms, within 0.02 ms 0.855; limit 0.02 ms: pass
== Gate 2: coverage (identity rule per recording)
  CETI22-027: codas 91, reliable 79; voices 2.394 (n 41, width 0.0142), 3.101 (n 8, width 0.0031), 3.199 (n 30, width 0.0162)
    listener 2.394 (width 0.0142): own 36, cue 38, unknown 17
  CETI23-037: codas 80, reliable 43; voices 2.813 (n 10, width 0.0229), 3.145 (n 17, width 0.0139)
    listener 2.813 (width 0.0229): own 10, cue 33, unknown 37
    listener 3.145 (width 0.0139): own 17, cue 24, unknown 39
  CETI23-038: codas 44, reliable 17; voices none
  CETI23-070: codas 7, reliable 6; voices none
  CETI23-086: codas 7, reliable 6; voices none
  CETI23-093: codas 11, reliable 9; voices none
  CETI23-093b: codas 5, reliable 5; voices none
  CETI23-104: codas 8, reliable 4; voices none
  CETI23-109: codas 26, reliable 17; voices 2.693 (n 9, width 0.0272)
    listener 2.693 (width 0.0272): own 8, cue 8, unknown 10
  CETI23-116: codas 8, reliable 5; voices none
  CETI23-131: codas 7, reliable 7; voices none
  CETI23-157: codas 18, reliable 14; voices 3.117 (n 14, width 0.0183)
    listener 3.117 (width 0.0183): own 14, cue 0, unknown 4
  CETI23-163: codas 12, reliable 6; voices none
  CETI23-163b: codas 7, reliable 3; voices none
  CETI23-163c: codas 8, reliable 4; voices none
  CETI23-164: codas 17, reliable 10; voices 3.644 (n 8, width 0.0127)
    listener 3.644 (width 0.0127): own 8, cue 2, unknown 7
  CETI23-181: codas 7, reliable 5; voices none
  CETI23-184: codas 13, reliable 13; voices 3.124 (n 12, width 0.0087)
    listener 3.124 (width 0.0087): own 11, cue 0, unknown 2
  CETI23-190: codas 16, reliable 12; voices none
  CETI23-192: codas 8, reliable 7; voices none
  CETI23-203: codas 102, reliable 69; voices 2.652 (n 27, width 0.0130), 3.122 (n 27, width 0.0174)
    listener 2.652 (width 0.0130): own 25, cue 42, unknown 35
    listener 3.122 (width 0.0174): own 24, cue 42, unknown 36
  CETI23-203b: codas 41, reliable 32; voices 3.162 (n 17, width 0.0285)
    listener 3.162 (width 0.0285): own 10, cue 18, unknown 13
  CETI23-203c: codas 19, reliable 15; voices none
  CETI23-205: codas 11, reliable 10; voices 2.728 (n 9, width 0.0169)
    listener 2.728 (width 0.0169): own 9, cue 0, unknown 2
  CETI23-213: codas 25, reliable 21; voices 2.901 (n 18, width 0.0294)
    listener 2.901 (width 0.0294): own 13, cue 3, unknown 9
  CETI23-213b: codas 9, reliable 7; voices none
  CETI23-221: codas 6, reliable 6; voices none
  CETI23-222: codas 172, reliable 147; voices 1.825 (n 21, width 0.0133), 2.176 (n 18, width 0.0179), 2.753 (n 94, width 0.0656), 3.491 (n 8, width 0.0030)
    listener 1.825 (width 0.0133): own 19, cue 126, unknown 27
    listener 2.176 (width 0.0179): own 17, cue 129, unknown 26
    listener 3.491 (width 0.0030): own 9, cue 138, unknown 25
  CETI23-223: codas 208, reliable 129; voices 2.867 (n 43, width 0.0312), 3.495 (n 12, width 0.0201), 4.520 (n 9, width 0.0133), 4.698 (n 16, width 0.0361), 4.962 (n 8, width 0.0179)
    listener 2.867 (width 0.0312): own 28, cue 98, unknown 82
    listener 3.495 (width 0.0201): own 11, cue 117, unknown 80
    listener 4.520 (width 0.0133): own 8, cue 120, unknown 80
    listener 4.962 (width 0.0179): own 8, cue 120, unknown 80
  CETI23-224: codas 97, reliable 89; voices 2.712 (n 20, width 0.0206), 2.884 (n 10, width 0.0217), 3.269 (n 18, width 0.0153), 3.417 (n 35, width 0.0247)
    listener 2.712 (width 0.0206): own 14, cue 67, unknown 16
    listener 2.884 (width 0.0217): own 10, cue 77, unknown 10
    listener 3.269 (width 0.0153): own 16, cue 71, unknown 10
    listener 3.417 (width 0.0247): own 22, cue 58, unknown 17
  CETI23-225: codas 52, reliable 45; voices 2.879 (n 15, width 0.0134), 3.481 (n 21, width 0.0269)
    listener 2.879 (width 0.0134): own 13, cue 30, unknown 9
    listener 3.481 (width 0.0269): own 14, cue 26, unknown 12
  CETI23-232: codas 10, reliable 10; voices 3.343 (n 10, width 0.0135)
    listener 3.343 (width 0.0135): own 10, cue 0, unknown 0
  CETI23-239: codas 32, reliable 25; voices 3.404 (n 21, width 0.0340)
    listener 3.404 (width 0.0340): own 16, cue 5, unknown 11
  listeners 27 in 16 recordings; own 400, cue 1392, unknown 696; encounters with a listener 15 (CETI22-027, CETI23-037, CETI23-109, CETI23-157, CETI23-164, CETI23-184, CETI23-203, CETI23-205, CETI23-213, CETI23-222, CETI23-223, CETI23-224, CETI23-225, CETI23-232, CETI23-239); at least 3: pass
== Gate 3: volume
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 321; sum 400
silences 321, events 192, censored 129 (cluster end 4, unknown coda 124, other 1); activity clusters 34
-- by encounter: silences, events, E_rot
   CETI22-027: 36, 31, 8.819639
   CETI23-037: 13, 0, 0.000000
   CETI23-109: 8, 3, 0.563126
   CETI23-157: 11, 8, 0.000000
   CETI23-164: 7, 4, 0.282565
   CETI23-184: 6, 5, 0.000000
   CETI23-203: 52, 32, 8.597194
   CETI23-205: 7, 6, 0.000000
   CETI23-213: 9, 5, 0.484970
   CETI23-222: 43, 22, 11.673347
   CETI23-223: 53, 27, 10.410822
   CETI23-224: 29, 15, 5.292585
   CETI23-225: 25, 18, 6.995992
   CETI23-232: 8, 8, 0.000000
   CETI23-239: 14, 8, 0.657315
-- by listener: silences, events, E_rot
   CETI22-027 2.394: 36, 31, 8.819639
   CETI23-037 2.813: 5, 0, 0.000000
   CETI23-037 3.145: 8, 0, 0.000000
   CETI23-109 2.693: 8, 3, 0.563126
   CETI23-157 3.117: 11, 8, 0.000000
   CETI23-164 3.644: 7, 4, 0.282565
   CETI23-184 3.124: 6, 5, 0.000000
   CETI23-203 2.652: 24, 16, 4.026052
   CETI23-203 3.122: 20, 12, 3.210421
   CETI23-203b 3.162: 8, 4, 1.360721
   CETI23-205 2.728: 7, 6, 0.000000
   CETI23-213 2.901: 9, 5, 0.484970
   CETI23-222 1.825: 17, 9, 4.631263
   CETI23-222 2.176: 17, 7, 3.725451
   CETI23-222 3.491: 9, 6, 3.316633
   CETI23-223 2.867: 27, 18, 6.669339
   CETI23-223 3.495: 11, 4, 1.699399
   CETI23-223 4.520: 7, 3, 1.218437
   CETI23-223 4.962: 8, 2, 0.823647
   CETI23-224 2.712: 7, 2, 0.745491
   CETI23-224 2.884: 5, 2, 0.703407
   CETI23-224 3.269: 8, 4, 1.521042
   CETI23-224 3.417: 9, 7, 2.322645
   CETI23-225 2.879: 12, 8, 3.408818
   CETI23-225 3.481: 13, 10, 3.587174
   CETI23-232 3.343: 8, 8, 0.000000
   CETI23-239 3.404: 14, 8, 0.657315
rotations 499: E_rot 53.777555; evidence floor (events >= 100, E_rot >= 30): met
== Gate 4, reported and not a gate: the estimator on 19 S04 clips against `IPI [ms]`
  wearer codas, all: n 274, median |audio - sheet| 0.0400 ms, within 0.05 ms 0.569, within 0.10 ms 0.788
  wearer codas, reliable: n 256, median |audio - sheet| 0.0377 ms, within 0.05 ms 0.590, within 0.10 ms 0.816
  wearer codas, split-half (reliable, >= 6 clicks): n 95, median |odd - even| 0.0037 ms
  other codas, all: n 241, median |audio - sheet| 0.0889 ms, within 0.05 ms 0.349, within 0.10 ms 0.523
  other codas, reliable: n 170, median |audio - sheet| 0.0590 ms, within 0.05 ms 0.418, within 0.10 ms 0.612
  other codas, split-half (reliable, >= 6 clicks): n 29, median |odd - even| 0.0044 ms
  rows with no Focal label: 0; rows 515
GATE: precision pass, coverage pass
```

## Independent recount: gate output, printed before scoring

[remote_shortage_check.py](remote_shortage_check.py) was written by a separate agent from the plan, T-465's plan and result page and T-738's plan, without reading the scorer. Its gate matches the scorer's on every count above and on E_rot to six decimals.

```text
python3 -I experiments/remote_shortage_check.py "$DATA_DIR" --gate
codas (rows with >= 2 clicks): 1184 in 33 recordings; reliable 877
== gate 1: instrument precision (reliable codas with >= 6 clicks, odd vs even clicks)
   CETI23-038: codas 3, median |odd - even| 0.0041 ms
   CETI23-070: codas 1, median |odd - even| 0.0096 ms
   CETI23-086: codas 3, median |odd - even| 0.0115 ms
   CETI23-093b: codas 2, median |odd - even| 0.0046 ms
   CETI23-104: codas 3, median |odd - even| 0.0024 ms
   CETI23-109: codas 5, median |odd - even| 0.0056 ms
   CETI23-157: codas 5, median |odd - even| 0.0113 ms
   CETI23-163: codas 3, median |odd - even| 0.0022 ms
   CETI23-163b: codas 3, median |odd - even| 0.0021 ms
   CETI23-163c: codas 4, median |odd - even| 0.0044 ms
   CETI23-164: codas 10, median |odd - even| 0.0194 ms
   CETI23-184: codas 4, median |odd - even| 0.0209 ms
   CETI23-190: codas 5, median |odd - even| 0.0085 ms
   CETI23-203: codas 7, median |odd - even| 0.0016 ms
   CETI23-203b: codas 6, median |odd - even| 0.0059 ms
   CETI23-205: codas 3, median |odd - even| 0.0349 ms
   CETI23-213: codas 5, median |odd - even| 0.0028 ms
   CETI23-221: codas 1, median |odd - even| 0.0103 ms
   CETI23-222: codas 42, median |odd - even| 0.0052 ms
   CETI23-223: codas 29, median |odd - even| 0.0041 ms
   CETI23-224: codas 23, median |odd - even| 0.0089 ms
   CETI23-225: codas 10, median |odd - even| 0.0071 ms
   CETI23-232: codas 8, median |odd - even| 0.0057 ms
   CETI23-239: codas 1, median |odd - even| 0.0070 ms
gate 1: codas 186 (a half without a peak: 0); median |difference| 0.005484 ms; limit 0.02 -> PASS
== gate 2: coverage per recording (voices: centre/width/n; listeners: own, cue, unknown)
   CETI22-027 (CETI22-027): codas 91, reliable 79, voices [2.3944/0.0142/41, 3.1015/0.0031/8, 3.1990/0.0162/30]
      CETI22-027:L1 centre 2.3944 ms: own 36, cue 38, unknown 17
   CETI23-037 (CETI23-037): codas 80, reliable 43, voices [2.8132/0.0229/10, 3.1446/0.0139/17]
      CETI23-037:L1 centre 2.8132 ms: own 10, cue 33, unknown 37
      CETI23-037:L2 centre 3.1446 ms: own 17, cue 24, unknown 39
   CETI23-038 (CETI23-038): codas 44, reliable 17, voices [-]
   CETI23-070 (CETI23-070): codas 7, reliable 6, voices [-]
   CETI23-086 (CETI23-086): codas 7, reliable 6, voices [-]
   CETI23-093 (CETI23-093): codas 11, reliable 9, voices [-]
   CETI23-093b (CETI23-093): codas 5, reliable 5, voices [-]
   CETI23-104 (CETI23-104): codas 8, reliable 4, voices [-]
   CETI23-109 (CETI23-109): codas 26, reliable 17, voices [2.6928/0.0272/9]
      CETI23-109:L1 centre 2.6928 ms: own 8, cue 8, unknown 10
   CETI23-116 (CETI23-116): codas 8, reliable 5, voices [-]
   CETI23-131 (CETI23-131): codas 7, reliable 7, voices [-]
   CETI23-157 (CETI23-157): codas 18, reliable 14, voices [3.1170/0.0183/14]
      CETI23-157:L1 centre 3.1170 ms: own 14, cue 0, unknown 4
   CETI23-163 (CETI23-163): codas 12, reliable 6, voices [-]
   CETI23-163b (CETI23-163): codas 7, reliable 3, voices [-]
   CETI23-163c (CETI23-163): codas 8, reliable 4, voices [-]
   CETI23-164 (CETI23-164): codas 17, reliable 10, voices [3.6438/0.0127/8]
      CETI23-164:L1 centre 3.6438 ms: own 8, cue 2, unknown 7
   CETI23-181 (CETI23-181): codas 7, reliable 5, voices [-]
   CETI23-184 (CETI23-184): codas 13, reliable 13, voices [3.1237/0.0087/12]
      CETI23-184:L1 centre 3.1237 ms: own 11, cue 0, unknown 2
   CETI23-190 (CETI23-190): codas 16, reliable 12, voices [-]
   CETI23-192 (CETI23-192): codas 8, reliable 7, voices [-]
   CETI23-203 (CETI23-203): codas 102, reliable 69, voices [2.6524/0.0130/27, 3.1223/0.0174/27]
      CETI23-203:L1 centre 2.6524 ms: own 25, cue 42, unknown 35
      CETI23-203:L2 centre 3.1223 ms: own 24, cue 42, unknown 36
   CETI23-203b (CETI23-203): codas 41, reliable 32, voices [3.1618/0.0285/17]
      CETI23-203b:L1 centre 3.1618 ms: own 10, cue 18, unknown 13
   CETI23-203c (CETI23-203): codas 19, reliable 15, voices [-]
   CETI23-205 (CETI23-205): codas 11, reliable 10, voices [2.7275/0.0169/9]
      CETI23-205:L1 centre 2.7275 ms: own 9, cue 0, unknown 2
   CETI23-213 (CETI23-213): codas 25, reliable 21, voices [2.9012/0.0294/18]
      CETI23-213:L1 centre 2.9012 ms: own 13, cue 3, unknown 9
   CETI23-213b (CETI23-213): codas 9, reliable 7, voices [-]
   CETI23-221 (CETI23-221): codas 6, reliable 6, voices [-]
   CETI23-222 (CETI23-222): codas 172, reliable 147, voices [1.8252/0.0133/21, 2.1757/0.0179/18, 2.7527/0.0656/94, 3.4910/0.0030/8]
      CETI23-222:L1 centre 1.8252 ms: own 19, cue 126, unknown 27
      CETI23-222:L2 centre 2.1757 ms: own 17, cue 129, unknown 26
      CETI23-222:L3 centre 3.4910 ms: own 9, cue 138, unknown 25
   CETI23-223 (CETI23-223): codas 208, reliable 129, voices [2.8673/0.0312/43, 3.4951/0.0201/12, 4.5200/0.0133/9, 4.6978/0.0361/16, 4.9617/0.0179/8]
      CETI23-223:L1 centre 2.8673 ms: own 28, cue 98, unknown 82
      CETI23-223:L2 centre 3.4951 ms: own 11, cue 117, unknown 80
      CETI23-223:L3 centre 4.5200 ms: own 8, cue 120, unknown 80
      CETI23-223:L4 centre 4.9617 ms: own 8, cue 120, unknown 80
   CETI23-224 (CETI23-224): codas 97, reliable 89, voices [2.7121/0.0206/20, 2.8837/0.0217/10, 3.2688/0.0153/18, 3.4172/0.0247/35]
      CETI23-224:L1 centre 2.7121 ms: own 14, cue 67, unknown 16
      CETI23-224:L2 centre 2.8837 ms: own 10, cue 77, unknown 10
      CETI23-224:L3 centre 3.2688 ms: own 16, cue 71, unknown 10
      CETI23-224:L4 centre 3.4172 ms: own 22, cue 58, unknown 17
   CETI23-225 (CETI23-225): codas 52, reliable 45, voices [2.8793/0.0134/15, 3.4810/0.0269/21]
      CETI23-225:L1 centre 2.8793 ms: own 13, cue 30, unknown 9
      CETI23-225:L2 centre 3.4810 ms: own 14, cue 26, unknown 12
   CETI23-232 (CETI23-232): codas 10, reliable 10, voices [3.3426/0.0135/10]
      CETI23-232:L1 centre 3.3426 ms: own 10, cue 0, unknown 0
   CETI23-239 (CETI23-239): codas 32, reliable 25, voices [3.4042/0.0340/21]
      CETI23-239:L1 centre 3.4042 ms: own 16, cue 5, unknown 11
gate 2: listeners 27 in 16 recordings, 15 encounters ['CETI22-027', 'CETI23-037', 'CETI23-109', 'CETI23-157', 'CETI23-164', 'CETI23-184', 'CETI23-203', 'CETI23-205', 'CETI23-213', 'CETI23-222', 'CETI23-223', 'CETI23-224', 'CETI23-225', 'CETI23-232', 'CETI23-239']; own 400, cue 1392, unknown 696; need >= 3 encounters -> PASS
== gate 3: volume
candidate own codas: own overlap 69, no follow-up 10, retained 321; sum 400
silences 321, events 192, censored 129: cluster end 4, unknown coda 124, other 1
E_rot 53.777555 (499 rotations); evidence floor (events >= 100, E_rot >= 30): met
gate 4 (S04 instrument check, reported only): not run by this recount
```

## Scored run (verbatim), run once after the gate push

Run at 20:53 UTC on 21 December 2026, after the gate and the recount were pushed at 20:52:58 ([febfb205](https://github.com/lemonleks/whales2human/commit/febfb205)). The gate lines repeat the gate above unchanged.

```text
python3 -I experiments/remote_shortage.py "$DATA_DIR"
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; worksheets 33, codas (rows with >= 2 clicks) 1184, encounters 27
codas with an IPI 1184, reliable (>= 4 clicks, click agreement >= 0.6) 877
== Gate 1: instrument precision (reliable codas with >= 6 clicks, odd against even clicks)
  CETI23-038: codas 3, median |odd - even| 0.0041 ms
  CETI23-070: codas 1, median |odd - even| 0.0096 ms
  CETI23-086: codas 3, median |odd - even| 0.0115 ms
  CETI23-093b: codas 2, median |odd - even| 0.0046 ms
  CETI23-104: codas 3, median |odd - even| 0.0024 ms
  CETI23-109: codas 5, median |odd - even| 0.0056 ms
  CETI23-157: codas 5, median |odd - even| 0.0113 ms
  CETI23-163: codas 3, median |odd - even| 0.0022 ms
  CETI23-163b: codas 3, median |odd - even| 0.0021 ms
  CETI23-163c: codas 4, median |odd - even| 0.0044 ms
  CETI23-164: codas 10, median |odd - even| 0.0194 ms
  CETI23-184: codas 4, median |odd - even| 0.0209 ms
  CETI23-190: codas 5, median |odd - even| 0.0085 ms
  CETI23-203: codas 7, median |odd - even| 0.0016 ms
  CETI23-203b: codas 6, median |odd - even| 0.0059 ms
  CETI23-205: codas 3, median |odd - even| 0.0349 ms
  CETI23-213: codas 5, median |odd - even| 0.0028 ms
  CETI23-221: codas 1, median |odd - even| 0.0103 ms
  CETI23-222: codas 42, median |odd - even| 0.0052 ms
  CETI23-223: codas 29, median |odd - even| 0.0041 ms
  CETI23-224: codas 23, median |odd - even| 0.0089 ms
  CETI23-225: codas 10, median |odd - even| 0.0071 ms
  CETI23-232: codas 8, median |odd - even| 0.0057 ms
  CETI23-239: codas 1, median |odd - even| 0.0070 ms
  all: codas 186 (0 more lack an IPI on one half), median |odd - even| 0.0055 ms, within 0.02 ms 0.855; limit 0.02 ms: pass
== Gate 2: coverage (identity rule per recording)
  CETI22-027: codas 91, reliable 79; voices 2.394 (n 41, width 0.0142), 3.101 (n 8, width 0.0031), 3.199 (n 30, width 0.0162)
    listener 2.394 (width 0.0142): own 36, cue 38, unknown 17
  CETI23-037: codas 80, reliable 43; voices 2.813 (n 10, width 0.0229), 3.145 (n 17, width 0.0139)
    listener 2.813 (width 0.0229): own 10, cue 33, unknown 37
    listener 3.145 (width 0.0139): own 17, cue 24, unknown 39
  CETI23-038: codas 44, reliable 17; voices none
  CETI23-070: codas 7, reliable 6; voices none
  CETI23-086: codas 7, reliable 6; voices none
  CETI23-093: codas 11, reliable 9; voices none
  CETI23-093b: codas 5, reliable 5; voices none
  CETI23-104: codas 8, reliable 4; voices none
  CETI23-109: codas 26, reliable 17; voices 2.693 (n 9, width 0.0272)
    listener 2.693 (width 0.0272): own 8, cue 8, unknown 10
  CETI23-116: codas 8, reliable 5; voices none
  CETI23-131: codas 7, reliable 7; voices none
  CETI23-157: codas 18, reliable 14; voices 3.117 (n 14, width 0.0183)
    listener 3.117 (width 0.0183): own 14, cue 0, unknown 4
  CETI23-163: codas 12, reliable 6; voices none
  CETI23-163b: codas 7, reliable 3; voices none
  CETI23-163c: codas 8, reliable 4; voices none
  CETI23-164: codas 17, reliable 10; voices 3.644 (n 8, width 0.0127)
    listener 3.644 (width 0.0127): own 8, cue 2, unknown 7
  CETI23-181: codas 7, reliable 5; voices none
  CETI23-184: codas 13, reliable 13; voices 3.124 (n 12, width 0.0087)
    listener 3.124 (width 0.0087): own 11, cue 0, unknown 2
  CETI23-190: codas 16, reliable 12; voices none
  CETI23-192: codas 8, reliable 7; voices none
  CETI23-203: codas 102, reliable 69; voices 2.652 (n 27, width 0.0130), 3.122 (n 27, width 0.0174)
    listener 2.652 (width 0.0130): own 25, cue 42, unknown 35
    listener 3.122 (width 0.0174): own 24, cue 42, unknown 36
  CETI23-203b: codas 41, reliable 32; voices 3.162 (n 17, width 0.0285)
    listener 3.162 (width 0.0285): own 10, cue 18, unknown 13
  CETI23-203c: codas 19, reliable 15; voices none
  CETI23-205: codas 11, reliable 10; voices 2.728 (n 9, width 0.0169)
    listener 2.728 (width 0.0169): own 9, cue 0, unknown 2
  CETI23-213: codas 25, reliable 21; voices 2.901 (n 18, width 0.0294)
    listener 2.901 (width 0.0294): own 13, cue 3, unknown 9
  CETI23-213b: codas 9, reliable 7; voices none
  CETI23-221: codas 6, reliable 6; voices none
  CETI23-222: codas 172, reliable 147; voices 1.825 (n 21, width 0.0133), 2.176 (n 18, width 0.0179), 2.753 (n 94, width 0.0656), 3.491 (n 8, width 0.0030)
    listener 1.825 (width 0.0133): own 19, cue 126, unknown 27
    listener 2.176 (width 0.0179): own 17, cue 129, unknown 26
    listener 3.491 (width 0.0030): own 9, cue 138, unknown 25
  CETI23-223: codas 208, reliable 129; voices 2.867 (n 43, width 0.0312), 3.495 (n 12, width 0.0201), 4.520 (n 9, width 0.0133), 4.698 (n 16, width 0.0361), 4.962 (n 8, width 0.0179)
    listener 2.867 (width 0.0312): own 28, cue 98, unknown 82
    listener 3.495 (width 0.0201): own 11, cue 117, unknown 80
    listener 4.520 (width 0.0133): own 8, cue 120, unknown 80
    listener 4.962 (width 0.0179): own 8, cue 120, unknown 80
  CETI23-224: codas 97, reliable 89; voices 2.712 (n 20, width 0.0206), 2.884 (n 10, width 0.0217), 3.269 (n 18, width 0.0153), 3.417 (n 35, width 0.0247)
    listener 2.712 (width 0.0206): own 14, cue 67, unknown 16
    listener 2.884 (width 0.0217): own 10, cue 77, unknown 10
    listener 3.269 (width 0.0153): own 16, cue 71, unknown 10
    listener 3.417 (width 0.0247): own 22, cue 58, unknown 17
  CETI23-225: codas 52, reliable 45; voices 2.879 (n 15, width 0.0134), 3.481 (n 21, width 0.0269)
    listener 2.879 (width 0.0134): own 13, cue 30, unknown 9
    listener 3.481 (width 0.0269): own 14, cue 26, unknown 12
  CETI23-232: codas 10, reliable 10; voices 3.343 (n 10, width 0.0135)
    listener 3.343 (width 0.0135): own 10, cue 0, unknown 0
  CETI23-239: codas 32, reliable 25; voices 3.404 (n 21, width 0.0340)
    listener 3.404 (width 0.0340): own 16, cue 5, unknown 11
  listeners 27 in 16 recordings; own 400, cue 1392, unknown 696; encounters with a listener 15 (CETI22-027, CETI23-037, CETI23-109, CETI23-157, CETI23-164, CETI23-184, CETI23-203, CETI23-205, CETI23-213, CETI23-222, CETI23-223, CETI23-224, CETI23-225, CETI23-232, CETI23-239); at least 3: pass
== Gate 3: volume
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 321; sum 400
silences 321, events 192, censored 129 (cluster end 4, unknown coda 124, other 1); activity clusters 34
-- by encounter: silences, events, E_rot
   CETI22-027: 36, 31, 8.819639
   CETI23-037: 13, 0, 0.000000
   CETI23-109: 8, 3, 0.563126
   CETI23-157: 11, 8, 0.000000
   CETI23-164: 7, 4, 0.282565
   CETI23-184: 6, 5, 0.000000
   CETI23-203: 52, 32, 8.597194
   CETI23-205: 7, 6, 0.000000
   CETI23-213: 9, 5, 0.484970
   CETI23-222: 43, 22, 11.673347
   CETI23-223: 53, 27, 10.410822
   CETI23-224: 29, 15, 5.292585
   CETI23-225: 25, 18, 6.995992
   CETI23-232: 8, 8, 0.000000
   CETI23-239: 14, 8, 0.657315
-- by listener: silences, events, E_rot
   CETI22-027 2.394: 36, 31, 8.819639
   CETI23-037 2.813: 5, 0, 0.000000
   CETI23-037 3.145: 8, 0, 0.000000
   CETI23-109 2.693: 8, 3, 0.563126
   CETI23-157 3.117: 11, 8, 0.000000
   CETI23-164 3.644: 7, 4, 0.282565
   CETI23-184 3.124: 6, 5, 0.000000
   CETI23-203 2.652: 24, 16, 4.026052
   CETI23-203 3.122: 20, 12, 3.210421
   CETI23-203b 3.162: 8, 4, 1.360721
   CETI23-205 2.728: 7, 6, 0.000000
   CETI23-213 2.901: 9, 5, 0.484970
   CETI23-222 1.825: 17, 9, 4.631263
   CETI23-222 2.176: 17, 7, 3.725451
   CETI23-222 3.491: 9, 6, 3.316633
   CETI23-223 2.867: 27, 18, 6.669339
   CETI23-223 3.495: 11, 4, 1.699399
   CETI23-223 4.520: 7, 3, 1.218437
   CETI23-223 4.962: 8, 2, 0.823647
   CETI23-224 2.712: 7, 2, 0.745491
   CETI23-224 2.884: 5, 2, 0.703407
   CETI23-224 3.269: 8, 4, 1.521042
   CETI23-224 3.417: 9, 7, 2.322645
   CETI23-225 2.879: 12, 8, 3.408818
   CETI23-225 3.481: 13, 10, 3.587174
   CETI23-232 3.343: 8, 8, 0.000000
   CETI23-239 3.404: 14, 8, 0.657315
rotations 499: E_rot 53.777555; evidence floor (events >= 100, E_rot >= 30): met
== Gate 4, reported and not a gate: the estimator on 19 S04 clips against `IPI [ms]`
  wearer codas, all: n 274, median |audio - sheet| 0.0400 ms, within 0.05 ms 0.569, within 0.10 ms 0.788
  wearer codas, reliable: n 256, median |audio - sheet| 0.0377 ms, within 0.05 ms 0.590, within 0.10 ms 0.816
  wearer codas, split-half (reliable, >= 6 clicks): n 95, median |odd - even| 0.0037 ms
  other codas, all: n 241, median |audio - sheet| 0.0889 ms, within 0.05 ms 0.349, within 0.10 ms 0.523
  other codas, reliable: n 170, median |audio - sheet| 0.0590 ms, within 0.05 ms 0.418, within 0.10 ms 0.612
  other codas, split-half (reliable, >= 6 clicks): n 29, median |odd - even| 0.0044 ms
  rows with no Focal label: 0; rows 515
GATE: precision pass, coverage pass
== Primary
O 20; E_own 33.029998 (O/E_own 0.605510); E_rot 53.777555 (O/E_rot 0.371902)
full fit beta (cue, other activity, own activity) = -0.826986, -0.245751, 0.125807; HR cue 0.437366; encounter jackknife SE 0.328319, HR 0.229812 to 0.832369
without the encounter with the most events (CETI23-203, 32 events): beta cue -0.718259
held-out gain 0.020329 nats/event; CETI22-027: events 31, gain 0.015537, CETI23-109: events 3, gain 0.084638 (not scored), CETI23-157: events 8, gain -0.000689 (not scored), CETI23-164: events 4, gain -0.001003 (not scored), CETI23-184: events 5, gain -0.002673 (not scored), CETI23-203: events 32, gain 0.050049, CETI23-205: events 6, gain 0.000246 (not scored), CETI23-213: events 5, gain 0.001140 (not scored), CETI23-222: events 22, gain 0.079909, CETI23-223: events 27, gain -0.103259, CETI23-224: events 15, gain 0.102605, CETI23-225: events 18, gain 0.057882, CETI23-232: events 8, gain 0.000860 (not scored), CETI23-239: events 8, gain 0.002988 (not scored)
rotations 499: median rotated beta 0.008007, p_lower 0.0020, p_upper 1.0000
VERDICT: supported
-- reported, never in the verdict
per encounter: events, O, E_own, beta cue
   CETI22-027: 31, 1, 2.913751, -0.838780
   CETI23-109: 3, 0, 0.500000, -0.391614
   CETI23-157: 8, 0, 0.000000, 0.000000
   CETI23-164: 4, 0, 0.000000, 0.000000
   CETI23-184: 5, 0, 0.000000, 0.000000
   CETI23-203: 32, 1, 3.905396, -0.997037
   CETI23-205: 6, 0, 0.000000, 0.000000
   CETI23-213: 5, 0, 0.000000, 0.000000
   CETI23-222: 22, 9, 12.859524, -0.786706
   CETI23-223: 27, 6, 5.122409, 0.079269
   CETI23-224: 15, 1, 3.513889, -0.836082
   CETI23-225: 18, 2, 4.143601, -0.531794
   CETI23-232: 8, 0, 0.000000, 0.000000
   CETI23-239: 8, 0, 0.071429, -0.074610
  cue window (0.25, 2]: silences 321, events 192, O 18, E_own 29.069345, beta -0.779393, HR 0.458684 (encounter jackknife 0.207415 to 1.014349)
  strict identity (width <= 0.02, >= 15 own, own within 0.03 ms): listeners 5 in 4 encounters; own 105, cue 319, unknown 140; censored: cluster end 0, unknown coda 35, other 0
  strict identity (width <= 0.02, >= 15 own, own within 0.03 ms): silences 92, events 57, O 4, E_own 9.288394, beta -0.965490, HR 0.380797 (encounter jackknife 0.244033 to 0.594205)
  unknown codas with no IPI or >= 0.10 ms from the centre as cues: listeners 27 in 15 encounters; own 400, cue 1918, unknown 170; censored: cluster end 4, unknown coda 74, other 14
  unknown codas with no IPI or >= 0.10 ms from the centre as cues: silences 322, events 230, O 38, E_own 58.145958, beta -0.770673, HR 0.462702 (encounter jackknife 0.321531 to 0.665855)
  encounter grouping (numbers at most 5 apart): CETI22-027, CETI23-037, CETI23-109, CETI23-157, CETI23-164, CETI23-184, CETI23-203..205, CETI23-213, CETI23-222..225, CETI23-232, CETI23-239
full fit beta (cue, other activity, own activity) = -0.826986, -0.245751, 0.125807; HR cue 0.437366; encounter jackknife SE 0.221610, HR 0.283274 to 0.675278
without the encounter with the most events (CETI23-222..225, 82 events): beta cue -1.034346
held-out gain 0.027252 nats/event; CETI22-027: events 31, gain 0.015537, CETI23-109: events 3, gain 0.084638 (not scored), CETI23-157: events 8, gain -0.000689 (not scored), CETI23-164: events 4, gain -0.001003 (not scored), CETI23-184: events 5, gain -0.002673 (not scored), CETI23-203..205: events 38, gain 0.042216, CETI23-213: events 5, gain 0.001140 (not scored), CETI23-222..225: events 82, gain 0.035110, CETI23-232: events 8, gain 0.000860 (not scored), CETI23-239: events 8, gain 0.002988 (not scored)
rotations 499: median rotated beta 0.008007, p_lower 0.0020, p_upper 1.0000
  beta cue per group: CETI22-027 -0.838780, CETI23-109 -0.391614, CETI23-157 0.000000, CETI23-164 0.000000, CETI23-184 0.000000, CETI23-203..205 -1.001918, CETI23-213 0.000000, CETI23-222..225 -0.673741, CETI23-232 0.000000, CETI23-239 -0.074610
  verdict under this grouping: supported
```

## Independent recount: scored run (verbatim)

```text
python3 -I experiments/remote_shortage_check.py "$DATA_DIR"
codas (rows with >= 2 clicks): 1184 in 33 recordings; reliable 877
== gate 1: instrument precision (reliable codas with >= 6 clicks, odd vs even clicks)
   CETI23-038: codas 3, median |odd - even| 0.0041 ms
   CETI23-070: codas 1, median |odd - even| 0.0096 ms
   CETI23-086: codas 3, median |odd - even| 0.0115 ms
   CETI23-093b: codas 2, median |odd - even| 0.0046 ms
   CETI23-104: codas 3, median |odd - even| 0.0024 ms
   CETI23-109: codas 5, median |odd - even| 0.0056 ms
   CETI23-157: codas 5, median |odd - even| 0.0113 ms
   CETI23-163: codas 3, median |odd - even| 0.0022 ms
   CETI23-163b: codas 3, median |odd - even| 0.0021 ms
   CETI23-163c: codas 4, median |odd - even| 0.0044 ms
   CETI23-164: codas 10, median |odd - even| 0.0194 ms
   CETI23-184: codas 4, median |odd - even| 0.0209 ms
   CETI23-190: codas 5, median |odd - even| 0.0085 ms
   CETI23-203: codas 7, median |odd - even| 0.0016 ms
   CETI23-203b: codas 6, median |odd - even| 0.0059 ms
   CETI23-205: codas 3, median |odd - even| 0.0349 ms
   CETI23-213: codas 5, median |odd - even| 0.0028 ms
   CETI23-221: codas 1, median |odd - even| 0.0103 ms
   CETI23-222: codas 42, median |odd - even| 0.0052 ms
   CETI23-223: codas 29, median |odd - even| 0.0041 ms
   CETI23-224: codas 23, median |odd - even| 0.0089 ms
   CETI23-225: codas 10, median |odd - even| 0.0071 ms
   CETI23-232: codas 8, median |odd - even| 0.0057 ms
   CETI23-239: codas 1, median |odd - even| 0.0070 ms
gate 1: codas 186 (a half without a peak: 0); median |difference| 0.005484 ms; limit 0.02 -> PASS
== gate 2: coverage per recording (voices: centre/width/n; listeners: own, cue, unknown)
   CETI22-027 (CETI22-027): codas 91, reliable 79, voices [2.3944/0.0142/41, 3.1015/0.0031/8, 3.1990/0.0162/30]
      CETI22-027:L1 centre 2.3944 ms: own 36, cue 38, unknown 17
   CETI23-037 (CETI23-037): codas 80, reliable 43, voices [2.8132/0.0229/10, 3.1446/0.0139/17]
      CETI23-037:L1 centre 2.8132 ms: own 10, cue 33, unknown 37
      CETI23-037:L2 centre 3.1446 ms: own 17, cue 24, unknown 39
   CETI23-038 (CETI23-038): codas 44, reliable 17, voices [-]
   CETI23-070 (CETI23-070): codas 7, reliable 6, voices [-]
   CETI23-086 (CETI23-086): codas 7, reliable 6, voices [-]
   CETI23-093 (CETI23-093): codas 11, reliable 9, voices [-]
   CETI23-093b (CETI23-093): codas 5, reliable 5, voices [-]
   CETI23-104 (CETI23-104): codas 8, reliable 4, voices [-]
   CETI23-109 (CETI23-109): codas 26, reliable 17, voices [2.6928/0.0272/9]
      CETI23-109:L1 centre 2.6928 ms: own 8, cue 8, unknown 10
   CETI23-116 (CETI23-116): codas 8, reliable 5, voices [-]
   CETI23-131 (CETI23-131): codas 7, reliable 7, voices [-]
   CETI23-157 (CETI23-157): codas 18, reliable 14, voices [3.1170/0.0183/14]
      CETI23-157:L1 centre 3.1170 ms: own 14, cue 0, unknown 4
   CETI23-163 (CETI23-163): codas 12, reliable 6, voices [-]
   CETI23-163b (CETI23-163): codas 7, reliable 3, voices [-]
   CETI23-163c (CETI23-163): codas 8, reliable 4, voices [-]
   CETI23-164 (CETI23-164): codas 17, reliable 10, voices [3.6438/0.0127/8]
      CETI23-164:L1 centre 3.6438 ms: own 8, cue 2, unknown 7
   CETI23-181 (CETI23-181): codas 7, reliable 5, voices [-]
   CETI23-184 (CETI23-184): codas 13, reliable 13, voices [3.1237/0.0087/12]
      CETI23-184:L1 centre 3.1237 ms: own 11, cue 0, unknown 2
   CETI23-190 (CETI23-190): codas 16, reliable 12, voices [-]
   CETI23-192 (CETI23-192): codas 8, reliable 7, voices [-]
   CETI23-203 (CETI23-203): codas 102, reliable 69, voices [2.6524/0.0130/27, 3.1223/0.0174/27]
      CETI23-203:L1 centre 2.6524 ms: own 25, cue 42, unknown 35
      CETI23-203:L2 centre 3.1223 ms: own 24, cue 42, unknown 36
   CETI23-203b (CETI23-203): codas 41, reliable 32, voices [3.1618/0.0285/17]
      CETI23-203b:L1 centre 3.1618 ms: own 10, cue 18, unknown 13
   CETI23-203c (CETI23-203): codas 19, reliable 15, voices [-]
   CETI23-205 (CETI23-205): codas 11, reliable 10, voices [2.7275/0.0169/9]
      CETI23-205:L1 centre 2.7275 ms: own 9, cue 0, unknown 2
   CETI23-213 (CETI23-213): codas 25, reliable 21, voices [2.9012/0.0294/18]
      CETI23-213:L1 centre 2.9012 ms: own 13, cue 3, unknown 9
   CETI23-213b (CETI23-213): codas 9, reliable 7, voices [-]
   CETI23-221 (CETI23-221): codas 6, reliable 6, voices [-]
   CETI23-222 (CETI23-222): codas 172, reliable 147, voices [1.8252/0.0133/21, 2.1757/0.0179/18, 2.7527/0.0656/94, 3.4910/0.0030/8]
      CETI23-222:L1 centre 1.8252 ms: own 19, cue 126, unknown 27
      CETI23-222:L2 centre 2.1757 ms: own 17, cue 129, unknown 26
      CETI23-222:L3 centre 3.4910 ms: own 9, cue 138, unknown 25
   CETI23-223 (CETI23-223): codas 208, reliable 129, voices [2.8673/0.0312/43, 3.4951/0.0201/12, 4.5200/0.0133/9, 4.6978/0.0361/16, 4.9617/0.0179/8]
      CETI23-223:L1 centre 2.8673 ms: own 28, cue 98, unknown 82
      CETI23-223:L2 centre 3.4951 ms: own 11, cue 117, unknown 80
      CETI23-223:L3 centre 4.5200 ms: own 8, cue 120, unknown 80
      CETI23-223:L4 centre 4.9617 ms: own 8, cue 120, unknown 80
   CETI23-224 (CETI23-224): codas 97, reliable 89, voices [2.7121/0.0206/20, 2.8837/0.0217/10, 3.2688/0.0153/18, 3.4172/0.0247/35]
      CETI23-224:L1 centre 2.7121 ms: own 14, cue 67, unknown 16
      CETI23-224:L2 centre 2.8837 ms: own 10, cue 77, unknown 10
      CETI23-224:L3 centre 3.2688 ms: own 16, cue 71, unknown 10
      CETI23-224:L4 centre 3.4172 ms: own 22, cue 58, unknown 17
   CETI23-225 (CETI23-225): codas 52, reliable 45, voices [2.8793/0.0134/15, 3.4810/0.0269/21]
      CETI23-225:L1 centre 2.8793 ms: own 13, cue 30, unknown 9
      CETI23-225:L2 centre 3.4810 ms: own 14, cue 26, unknown 12
   CETI23-232 (CETI23-232): codas 10, reliable 10, voices [3.3426/0.0135/10]
      CETI23-232:L1 centre 3.3426 ms: own 10, cue 0, unknown 0
   CETI23-239 (CETI23-239): codas 32, reliable 25, voices [3.4042/0.0340/21]
      CETI23-239:L1 centre 3.4042 ms: own 16, cue 5, unknown 11
gate 2: listeners 27 in 16 recordings, 15 encounters ['CETI22-027', 'CETI23-037', 'CETI23-109', 'CETI23-157', 'CETI23-164', 'CETI23-184', 'CETI23-203', 'CETI23-205', 'CETI23-213', 'CETI23-222', 'CETI23-223', 'CETI23-224', 'CETI23-225', 'CETI23-232', 'CETI23-239']; own 400, cue 1392, unknown 696; need >= 3 encounters -> PASS
== gate 3: volume
candidate own codas: own overlap 69, no follow-up 10, retained 321; sum 400
silences 321, events 192, censored 129: cluster end 4, unknown coda 124, other 1
E_rot 53.777555 (499 rotations); evidence floor (events >= 100, E_rot >= 30): met
gate 4 (S04 instrument check, reported only): not run by this recount
== scored run
events 192; beta (cue, other activity, own activity) -0.826986, -0.245751, 0.125807; HR 0.437366
O 20; E_own 33.029998; E_rot 53.777555; p_lower 0.0020; p_upper 1.0000
held-out gain 0.02032882 nats/event
-- per encounter: events, O, E_own, beta alone, held-out gain
   CETI22-027: 31, 1, 2.913751, -0.838780, 0.01553676
   CETI23-109: 3, 0, 0.500000, -0.391614, 0.08463778 (not scored)
   CETI23-157: 8, 0, 0.000000, 0.000000, -0.00068935 (not scored)
   CETI23-164: 4, 0, 0.000000, 0.000000, -0.00100344 (not scored)
   CETI23-184: 5, 0, 0.000000, 0.000000, -0.00267281 (not scored)
   CETI23-203: 32, 1, 3.905396, -0.997037, 0.05004851
   CETI23-205: 6, 0, 0.000000, 0.000000, 0.00024646 (not scored)
   CETI23-213: 5, 0, 0.000000, 0.000000, 0.00113968 (not scored)
   CETI23-222: 22, 9, 12.859524, -0.786706, 0.07990898
   CETI23-223: 27, 6, 5.122409, 0.079269, -0.10325860
   CETI23-224: 15, 1, 3.513889, -0.836082, 0.10260481
   CETI23-225: 18, 2, 4.143601, -0.531794, 0.05788172
   CETI23-232: 8, 0, 0.000000, 0.000000, 0.00086018 (not scored)
   CETI23-239: 8, 0, 0.071429, -0.074610, 0.00298797 (not scored)
without dominant encounter CETI23-203: beta -0.718259
encounter jackknife SE 0.328319; HR 95% interval 0.229812 to 0.832369
VERDICT: supported
```

## Post hoc checks (verbatim), run once after the plan in remote-shortage-posthoc-plan.md

Run at 20:58:40 UTC on 21 December 2026, after the post hoc plan was committed ([31a4a762](https://github.com/lemonleks/whales2human/commit/31a4a762)). Runtime 83 s. The self-tests ran first.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR"
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
scored run reproduced (no re-roling): events 192, O 20, E_own 33.029998, beta cue -0.826986
-- Rival 1: the censoring rule removes quick starts
== A. Reliability by timing: codas in the 16 recordings with a listener
  (0, 0.25] s: codas 43, without a reliable IPI 13, share 0.302326
  (0.25, 2] s: codas 304, without a reliable IPI 72, share 0.236842
  (2, 4] s: codas 481, without a reliable IPI 119, share 0.247401
  (4, 10] s: codas 126, without a reliable IPI 28, share 0.222222
  (10, inf] s: codas 21, without a reliable IPI 6, share 0.285714
  no earlier end (or zero gap): codas 20, without a reliable IPI 4
  criterion: share in (0.25, 2] 0.236842 against 1.5 x share in (2, 10] (147/607 = 0.242175; limit 0.363262): does not count against the result
== B1. Unknown codas with an IPI within 0.10 ms of the centre as own: listeners 27; own 570, cue 1392, unknown 526
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 101, origin blocked 0, no follow-up 14, retained 455; sum 570
silences 455, events 328, censored 127 (cluster end 5, unknown coda 121, other 1)
O 39; E_own 64.259974 (O/E_own 0.606910); E_rot 90.785571 (O/E_rot 0.429584)
full fit beta (cue, other activity, own activity) = -0.810903, -0.131326, 0.164794; HR cue 0.444456; encounter jackknife SE 0.170175, HR 0.318400 to 0.620419
without the encounter with the most events (CETI23-203, 59 events): beta cue -0.729400
held-out gain 0.027702 nats/event; CETI22-027: events 40, gain 0.001513, CETI23-037: events 4, gain 0.012010 (not scored), CETI23-109: events 10, gain 0.068664, CETI23-157: events 14, gain 0.000097, CETI23-164: events 7, gain 0.022614 (not scored), CETI23-184: events 8, gain -0.000950 (not scored), CETI23-203: events 59, gain 0.046908, CETI23-205: events 7, gain 0.000069 (not scored), CETI23-213: events 14, gain 0.018366, CETI23-222: events 36, gain 0.041365, CETI23-223: events 46, gain 0.012328, CETI23-224: events 32, gain 0.097037, CETI23-225: events 26, gain -0.011753, CETI23-232: events 8, gain 0.001361 (not scored), CETI23-239: events 17, gain 0.014533
rotations 499: median rotated beta 0.024854, p_lower 0.0020, p_upper 1.0000
frozen decision rule applied to this variant (reported only): supported
  criterion: HR 0.444456 (counts against if >= 0.90), p_lower 0.0020 (counts against if > 0.05): does not count against the result
== B2. Every unknown coda as own (a bound, reported only): listeners 27; own 1096, cue 1392, unknown 0
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 206, origin blocked 0, no follow-up 19, retained 871; sum 1096
silences 871, events 853, censored 18 (cluster end 13, unknown coda 0, other 5)
O 196; E_own 264.526377 (O/E_own 0.740947); E_rot 284.270541 (O/E_rot 0.689484)
full fit beta (cue, other activity, own activity) = -0.504585, -0.055380, 0.142995; HR cue 0.603756; encounter jackknife SE 0.123326, HR 0.474116 to 0.768845
without the encounter with the most events (CETI23-223, 342 events): beta cue -0.598721
held-out gain 0.015136 nats/event; CETI22-027: events 49, gain 0.001790, CETI23-037: events 42, gain 0.075964, CETI23-109: events 16, gain 0.057071, CETI23-157: events 14, gain 0.000003, CETI23-164: events 12, gain 0.023297, CETI23-184: events 8, gain 0.000541 (not scored), CETI23-203: events 108, gain 0.024596, CETI23-205: events 9, gain 0.000229 (not scored), CETI23-213: events 16, gain 0.011405, CETI23-222: events 115, gain -0.006546, CETI23-223: events 342, gain 0.010755, CETI23-224: events 51, gain 0.013162, CETI23-225: events 42, gain 0.042826, CETI23-232: events 8, gain -0.000797 (not scored), CETI23-239: events 21, gain 0.009811
rotations 499: median rotated beta 0.035775, p_lower 0.0020, p_upper 1.0000
frozen decision rule applied to this variant (reported only): supported
-- Rival 2: missing or merged annotations
== C. Unannotated click groups in the 16 recordings with a listener (threshold: 10th percentile of annotated clicks' +-2 ms peak levels)
  CETI22-027: duration 398.1 s, picks 605, candidates 10; per bin 0 in 16.6 s, 1 in 106.9 s, 2 in 50.4 s, 2 in 43.6 s; outside the bins 5
  CETI23-037: duration 150.0 s, picks 292, candidates 4; per bin 0 in 8.2 s, 0 in 48.3 s, 2 in 26.8 s, 1 in 18.5 s; outside the bins 1
  CETI23-109: duration 99.0 s, picks 304, candidates 2; per bin 0 in 5.8 s, 1 in 32.9 s, 0 in 17.3 s, 0 in 9.2 s; outside the bins 1
  CETI23-157: duration 82.0 s, picks 154, candidates 6; per bin 0 in 3.6 s, 2 in 24.5 s, 1 in 25.5 s, 2 in 13.4 s; outside the bins 1
  CETI23-164: duration 66.0 s, picks 114, candidates 0; per bin 0 in 3.5 s, 0 in 23.7 s, 0 in 16.2 s, 0 in 8.7 s; outside the bins 0
  CETI23-184: duration 40.0 s, picks 77, candidates 0; per bin 0 in 2.2 s, 0 in 14.2 s, 0 in 13.4 s, 0 in 4.1 s; outside the bins 0
  CETI23-203: duration 305.0 s, picks 724, candidates 5; per bin 0 in 17.9 s, 2 in 109.6 s, 1 in 56.7 s, 0 in 30.2 s; outside the bins 2
  CETI23-203b: duration 100.0 s, picks 289, candidates 1; per bin 0 in 6.4 s, 0 in 39.6 s, 1 in 18.0 s, 0 in 2.8 s; outside the bins 0
  CETI23-205: duration 45.0 s, picks 97, candidates 0; per bin 0 in 2.5 s, 0 in 15.7 s, 0 in 11.8 s, 0 in 7.9 s; outside the bins 0
  CETI23-213: duration 70.0 s, picks 145, candidates 1; per bin 0 in 4.3 s, 1 in 25.6 s, 0 in 22.2 s, 0 in 6.7 s; outside the bins 0
  CETI23-222: duration 406.0 s, picks 1862, candidates 11; per bin 0 in 36.9 s, 4 in 171.4 s, 5 in 52.0 s, 2 in 32.7 s; outside the bins 0
  CETI23-223: duration 602.3 s, picks 2205, candidates 16; per bin 0 in 43.1 s, 6 in 217.4 s, 5 in 89.9 s, 5 in 44.5 s; outside the bins 0
  CETI23-224: duration 155.0 s, picks 379, candidates 1; per bin 0 in 8.6 s, 1 in 50.0 s, 0 in 30.1 s, 0 in 21.8 s; outside the bins 0
  CETI23-225: duration 130.0 s, picks 352, candidates 2; per bin 0 in 10.3 s, 2 in 51.7 s, 0 in 25.8 s, 0 in 6.3 s; outside the bins 0
  CETI23-232: duration 46.0 s, picks 52, candidates 0; per bin 0 in 2.2 s, 0 in 15.3 s, 0 in 12.3 s, 0 in 11.7 s; outside the bins 0
  CETI23-239: duration 121.0 s, picks 201, candidates 1; per bin 0 in 5.8 s, 0 in 40.0 s, 0 in 22.3 s, 0 in 13.7 s; outside the bins 1
  (0, 0.25] s: candidates 0, exposure 178.139 s, rate 0.000000 per s
  (0.25, 2] s: candidates 20, exposure 986.726 s, rate 0.020269 per s
  (2, 4] s: candidates 17, exposure 490.563 s, rate 0.034654 per s
  (4, 10] s: candidates 12, exposure 275.734 s, rate 0.043520 per s
  candidates outside the bins (no earlier end, or more than 10 s after it): 11
  criterion: (0.25, 2] holds 20 candidates (needs >= 13) and its rate is 0.584897 times that of (2, 4] (needs >= 1.5): does not count against the result
== D. Possible merged rows: largest inter-click gap > 1 s or > 3 x the row's median gap (reported only)
  CETI23-037 (has a listener): rows 2 of 80 (sheet rows 30, 70); own codas of a listener 0, of which end that listener's silence 0
  CETI23-093b: rows 2 of 5 (sheet rows 4, 3); own codas of a listener 0, of which end that listener's silence 0
  CETI23-109 (has a listener): rows 1 of 26 (sheet rows 14); own codas of a listener 0, of which end that listener's silence 0
  CETI23-164 (has a listener): rows 4 of 17 (sheet rows 12, 9, 8, 4); own codas of a listener 1, of which end that listener's silence 0
  CETI23-184 (has a listener): rows 1 of 13 (sheet rows 11); own codas of a listener 0, of which end that listener's silence 0
  CETI23-203b (has a listener): rows 3 of 41 (sheet rows 38, 8, 3); own codas of a listener 1, of which end that listener's silence 0
  CETI23-221: rows 1 of 6 (sheet rows 1); own codas of a listener 0, of which end that listener's silence 0
  CETI23-222 (has a listener): rows 6 of 172 (sheet rows 172, 165, 152, 102, 72, 67); own codas of a listener 3, of which end that listener's silence 0
  CETI23-223 (has a listener): rows 10 of 208 (sheet rows 138, 121, 117, 68, 67, 63, 53, 48, 29, 23); own codas of a listener 0, of which end that listener's silence 0
  CETI23-224 (has a listener): rows 6 of 97 (sheet rows 23, 71, 18, 66, 16, 64); own codas of a listener 4, of which end that listener's silence 0
  CETI23-232 (has a listener): rows 5 of 10 (sheet rows 8, 6, 4, 3, 2); own codas of a listener 5, of which end that listener's silence 5
  all: rows 41 of 1184, 38 in the recordings with a listener; own codas of a listener 14, of which end a silence (event) 5
READING: survives (no criterion counts against the result); the frozen verdict stays supported
```

## Addendum C2, written after the post hoc run and before running it

Check C groups all picks first and then drops any group that touches an annotated row. A missed coda that starts within 0.7 s of an annotated coda's clicks therefore merges with that coda and can never become a candidate, so C cannot see the first part of the (0.25, 2] window. C2 removes that blind spot with T-404's click-by-click rule:

- Drop every pick within ±50 ms of an annotated row.
- Regroup the remaining picks with gaps ≤ 0.7 s, never across an annotated row.
- Candidates are groups of 3–15 picks, at most 3 s long. Binning, exposure and the criterion are the same as C.

C2 *counts against the result* if (0.25, 2] holds at least 13 candidates **and** its rate per second is at least 1.5 times that of (2, 4]. It is added after the post hoc run and never changes the frozen verdict.

## Addendum C2 output (verbatim)

Run at 21:01:53 UTC on 21 December 2026, after the addendum was committed ([1ed0ad8f](https://github.com/lemonleks/whales2human/commit/1ed0ad8f)). Runtime 17 s. The self-tests ran first.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --c2
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== C2. Unannotated click groups, click by click (addendum) in the 16 recordings with a listener (threshold: 10th percentile of annotated clicks' +-2 ms peak levels)
  CETI22-027: duration 398.1 s, picks 605, candidates 11; per bin 1 in 16.6 s, 1 in 106.9 s, 2 in 50.4 s, 2 in 43.6 s; outside the bins 5
  CETI23-037: duration 150.0 s, picks 292, candidates 12; per bin 2 in 8.2 s, 5 in 48.3 s, 3 in 26.8 s, 1 in 18.5 s; outside the bins 1
  CETI23-109: duration 99.0 s, picks 304, candidates 19; per bin 10 in 5.8 s, 4 in 32.9 s, 3 in 17.3 s, 1 in 9.2 s; outside the bins 1
  CETI23-157: duration 82.0 s, picks 154, candidates 15; per bin 3 in 3.6 s, 5 in 24.5 s, 3 in 25.5 s, 3 in 13.4 s; outside the bins 1
  CETI23-164: duration 66.0 s, picks 114, candidates 5; per bin 1 in 3.5 s, 1 in 23.7 s, 2 in 16.2 s, 0 in 8.7 s; outside the bins 1
  CETI23-184: duration 40.0 s, picks 77, candidates 2; per bin 1 in 2.2 s, 1 in 14.2 s, 0 in 13.4 s, 0 in 4.1 s; outside the bins 0
  CETI23-203: duration 305.0 s, picks 724, candidates 21; per bin 7 in 17.9 s, 8 in 109.6 s, 3 in 56.7 s, 0 in 30.2 s; outside the bins 3
  CETI23-203b: duration 100.0 s, picks 289, candidates 9; per bin 3 in 6.4 s, 4 in 39.6 s, 1 in 18.0 s, 1 in 2.8 s; outside the bins 0
  CETI23-205: duration 45.0 s, picks 97, candidates 2; per bin 0 in 2.5 s, 1 in 15.7 s, 0 in 11.8 s, 0 in 7.9 s; outside the bins 1
  CETI23-213: duration 70.0 s, picks 145, candidates 2; per bin 0 in 4.3 s, 2 in 25.6 s, 0 in 22.2 s, 0 in 6.7 s; outside the bins 0
  CETI23-222: duration 406.0 s, picks 1862, candidates 62; per bin 37 in 36.9 s, 14 in 171.4 s, 8 in 52.0 s, 3 in 32.7 s; outside the bins 0
  CETI23-223: duration 602.3 s, picks 2205, candidates 92; per bin 31 in 43.1 s, 41 in 217.4 s, 13 in 89.9 s, 6 in 44.5 s; outside the bins 1
  CETI23-224: duration 155.0 s, picks 379, candidates 7; per bin 3 in 8.6 s, 3 in 50.0 s, 0 in 30.1 s, 0 in 21.8 s; outside the bins 1
  CETI23-225: duration 130.0 s, picks 352, candidates 13; per bin 1 in 10.3 s, 10 in 51.7 s, 2 in 25.8 s, 0 in 6.3 s; outside the bins 0
  CETI23-232: duration 46.0 s, picks 52, candidates 0; per bin 0 in 2.2 s, 0 in 15.3 s, 0 in 12.3 s, 0 in 11.7 s; outside the bins 0
  CETI23-239: duration 121.0 s, picks 201, candidates 3; per bin 1 in 5.8 s, 1 in 40.0 s, 0 in 22.3 s, 0 in 13.7 s; outside the bins 1
  (0, 0.25] s: candidates 101, exposure 178.139 s, rate 0.566973 per s
  (0.25, 2] s: candidates 101, exposure 986.726 s, rate 0.102359 per s
  (2, 4] s: candidates 40, exposure 490.563 s, rate 0.081539 per s
  (4, 10] s: candidates 17, exposure 275.734 s, rate 0.061654 per s
  candidates outside the bins (no earlier end, or more than 10 s after it): 16
  criterion: (0.25, 2] holds 101 candidates (needs >= 13) and its rate is 1.255335 times that of (2, 4] (needs >= 1.5): does not count against the result
READING C2: survives C2; the frozen verdict stays supported
```

## Addendum C3, written after C2 and before running it

C2 passed its frozen criterion (rate ratio 1.255 against 1.5), but its count matters. It found 101 unannotated groups in (0.25, 2]. At the (2, 4] rate that window would hold about 80, so the surplus of about 21 is larger than the deficit of 13 starts. So C2 alone cannot rule out missed quick codas. C3 asks whether those groups look like a listener.

- For each C2 candidate with at least 4 picks, compute the IPI with the plan's estimator, using the candidate's picks as click times.
- A candidate is listener-like if it is reliable (click agreement ≥ 0.6) and within 0.05 ms of the centre of a listener in its recording.
- Print listener-like candidates by bin, with rates per second of exposure (C's exposure), and the same counts for all reliable candidates.

C3 *counts against the result* if (0.25, 2] holds at least 13 listener-like candidates, enough to fill the deficit. It is added after the post hoc run and never changes the frozen verdict.

## Addendum C3 output (verbatim)

Run at 21:04:04 UTC on 21 December 2026, after the addendum was committed ([78a851f9](https://github.com/lemonleks/whales2human/commit/78a851f9)). Runtime 16 s. The self-tests ran first.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --c3
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== C3. Are C2's candidates listener-like? Candidates with >= 4 picks; reliable: click agreement >= 0.6; listener-like: reliable and within 0.05 ms of a listener centre
  CETI22-027: centres 2.394; candidates 11, short 4, unreliable 7, reliable 0 (listener-like 0); per bin listener-like/reliable 0/0, 0/0, 0/0, 0/0
  CETI23-037: centres 2.813, 3.145; candidates 12, short 4, unreliable 7, reliable 1 (listener-like 0); per bin listener-like/reliable 0/0, 0/1, 0/0, 0/0
  CETI23-109: centres 2.693; candidates 19, short 4, unreliable 11, reliable 4 (listener-like 1); per bin listener-like/reliable 1/4, 0/0, 0/0, 0/0
  CETI23-157: centres 3.117; candidates 15, short 5, unreliable 9, reliable 1 (listener-like 1); per bin listener-like/reliable 0/0, 1/1, 0/0, 0/0
  CETI23-164: centres 3.644; candidates 5, short 4, unreliable 1, reliable 0 (listener-like 0); per bin listener-like/reliable 0/0, 0/0, 0/0, 0/0
  CETI23-184: centres 3.124; candidates 2, short 1, unreliable 1, reliable 0 (listener-like 0); per bin listener-like/reliable 0/0, 0/0, 0/0, 0/0
  CETI23-203: centres 2.652, 3.122; candidates 21, short 5, unreliable 12, reliable 4 (listener-like 0); per bin listener-like/reliable 0/3, 0/1, 0/0, 0/0
  CETI23-203b: centres 3.162; candidates 9, short 3, unreliable 3, reliable 3 (listener-like 1); per bin listener-like/reliable 1/1, 0/2, 0/0, 0/0
  CETI23-205: centres 2.728; candidates 2, short 1, unreliable 1, reliable 0 (listener-like 0); per bin listener-like/reliable 0/0, 0/0, 0/0, 0/0
  CETI23-213: centres 2.901; candidates 2, short 0, unreliable 1, reliable 1 (listener-like 1); per bin listener-like/reliable 0/0, 1/1, 0/0, 0/0
  CETI23-222: centres 1.825, 2.176, 3.491; candidates 62, short 10, unreliable 29, reliable 23 (listener-like 8); per bin listener-like/reliable 5/14, 3/7, 0/1, 0/1
  CETI23-223: centres 2.867, 3.495, 4.520, 4.962; candidates 92, short 11, unreliable 52, reliable 29 (listener-like 9); per bin listener-like/reliable 4/13, 0/8, 3/5, 2/2
  CETI23-224: centres 2.712, 2.884, 3.269, 3.417; candidates 7, short 2, unreliable 2, reliable 3 (listener-like 2); per bin listener-like/reliable 1/1, 1/2, 0/0, 0/0
  CETI23-225: centres 2.879, 3.481; candidates 13, short 3, unreliable 4, reliable 6 (listener-like 2); per bin listener-like/reliable 1/1, 0/4, 1/1, 0/0
  CETI23-232: centres 3.343; candidates 0, short 0, unreliable 0, reliable 0 (listener-like 0); per bin listener-like/reliable 0/0, 0/0, 0/0, 0/0
  CETI23-239: centres 3.404; candidates 3, short 3, unreliable 0, reliable 0 (listener-like 0); per bin listener-like/reliable 0/0, 0/0, 0/0, 0/0
  (0, 0.25] s: exposure 178.139 s; listener-like 13, rate 0.072977 per s; all reliable 37, rate 0.207703 per s
  (0.25, 2] s: exposure 986.726 s; listener-like 6, rate 0.006081 per s; all reliable 27, rate 0.027363 per s
  (2, 4] s: exposure 490.563 s; listener-like 4, rate 0.008154 per s; all reliable 7, rate 0.014269 per s
  (4, 10] s: exposure 275.734 s; listener-like 2, rate 0.007253 per s; all reliable 3, rate 0.010880 per s
  all candidates: short 60, unreliable 140, reliable 75 (listener-like 25); outside the bins: listener-like 0, other reliable 1
  criterion: (0.25, 2] holds 6 listener-like candidates (counts against if >= 13): does not count against the result
READING C3: survives C3; the frozen verdict stays supported
```

## Added after an internal review before merging (21 December 2026)

An internal review before merging found that the post hoc checks above did not test the first 0.25 s after an end, although the primary cue window is (t − 2, t]. It also pointed to S120's documented recording dates, to own overlaps concentrated in a few listeners and to the plan's per-coda IPI requirement for the recount. The reviewer's figures came first; these four modes reproduce or reconcile them. They have no criterion, never change the frozen verdict ("supported") and each was run once, at about 21:22 UTC, in parallel (26–43 s each). `remote_shortage_posthoc.py` was refactored for them (`primary()` now takes timelines, rotations moved to `rotated()`). Afterwards the default run, `--c2` and `--c3` were rerun and reproduce the outputs recorded above line for line. `--dates` also needs openpyxl 3.1.5 and S120's `IPI_dataset.xlsx` in `$DATA_DIR/S120`.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

### Insertion of C3's listener-like groups (`--insert`)

Each of C3's 25 listener-like groups, in every bin including (0, 0.25], becomes a coda through the scorer's `coda()` (picks as click times) and gets its role for each listener through the scorer's `role()`, so it is that listener's own coda where it lies within 0.05 ms of the centre. Listeners still come from the annotated codas alone. The second block leaves out groups that start within 0.3 s after the end of an annotated coda of the same voice (IPI within 0.05 ms), as possible tails or echoes.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --insert
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Insertion, added after an internal review before merging; the reviewer's figures came first. C3's listener-like groups in every bin enter the timelines as codas through the scorer's coda() and role(); tail: starts within 0.3 s after the end of an annotated coda with an IPI within 0.05 ms
  CETI23-109 at 87.499 s: picks 6, IPI 2.6587 ms (listener 2.693), 0.200 s after the latest annotated end, tail no
  CETI23-157 at 72.487 s: picks 5, IPI 3.0891 ms (listener 3.117), 0.791 s after the latest annotated end, tail no
  CETI23-203b at 39.096 s: picks 4, IPI 3.1557 ms (listener 3.162), 0.144 s after the latest annotated end, tail no
  CETI23-213 at 27.846 s: picks 4, IPI 2.9411 ms (listener 2.901), 0.656 s after the latest annotated end, tail no
  CETI23-222 at 18.073 s: picks 5, IPI 1.8053 ms (listener 1.825), 0.087 s after the latest annotated end, tail no
  CETI23-222 at 29.426 s: picks 5, IPI 1.8584 ms (listener 1.825), 0.059 s after the latest annotated end, tail no
  CETI23-222 at 147.337 s: picks 4, IPI 3.4827 ms (listener 3.491), 0.078 s after the latest annotated end, tail no
  CETI23-222 at 152.551 s: picks 7, IPI 1.8323 ms (listener 1.825), 0.100 s after the latest annotated end, tail no
  CETI23-222 at 163.825 s: picks 8, IPI 1.8579 ms (listener 1.825), 0.102 s after the latest annotated end, tail no
  CETI23-222 at 182.108 s: picks 12, IPI 1.7980 ms (listener 1.825), 0.764 s after the latest annotated end, tail no
  CETI23-222 at 215.402 s: picks 5, IPI 2.1966 ms (listener 2.176), 1.272 s after the latest annotated end, tail no
  CETI23-222 at 277.818 s: picks 5, IPI 2.1337 ms (listener 2.176), 0.312 s after the latest annotated end, tail no
  CETI23-223 at 9.184 s: picks 4, IPI 2.8698 ms (listener 2.867), 0.148 s after the latest annotated end, tail no
  CETI23-223 at 12.943 s: picks 5, IPI 2.8799 ms (listener 2.867), 0.170 s after the latest annotated end, tail no
  CETI23-223 at 17.514 s: picks 5, IPI 2.8728 ms (listener 2.867), 0.123 s after the latest annotated end, tail yes
  CETI23-223 at 21.342 s: picks 5, IPI 2.8889 ms (listener 2.867), 0.066 s after the latest annotated end, tail yes
  CETI23-223 at 148.611 s: picks 5, IPI 2.9169 ms (listener 2.867), 4.419 s after the latest annotated end, tail no
  CETI23-223 at 313.137 s: picks 7, IPI 4.5389 ms (listener 4.520), 3.674 s after the latest annotated end, tail no
  CETI23-223 at 327.140 s: picks 10, IPI 4.9996 ms (listener 4.962), 2.627 s after the latest annotated end, tail no
  CETI23-223 at 347.799 s: picks 4, IPI 4.9328 ms (listener 4.962), 2.046 s after the latest annotated end, tail no
  CETI23-223 at 388.584 s: picks 6, IPI 3.5346 ms (listener 3.495), 4.032 s after the latest annotated end, tail no
  CETI23-224 at 76.026 s: picks 5, IPI 2.7258 ms (listener 2.712), 0.061 s after the latest annotated end, tail no
  CETI23-224 at 89.290 s: picks 4, IPI 3.4162 ms (listener 3.417), 0.342 s after the latest annotated end, tail no
  CETI23-225 at 32.886 s: picks 4, IPI 3.4921 ms (listener 3.481), 0.132 s after the latest annotated end, tail no
  CETI23-225 at 96.566 s: picks 7, IPI 3.5193 ms (listener 3.481), 3.624 s after the latest annotated end, tail no
== all listener-like groups added (25 groups): listeners 27; own 425, cue 1443, unknown 696
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 346; sum 425
silences 346, events 212, censored 134 (cluster end 4, unknown coda 129, other 1)
O 32; E_own 42.558748 (O/E_own 0.751902); E_rot 62.867735 (O/E_rot 0.509005)
full fit beta (cue, other activity, own activity) = -0.492140, -0.211493, 0.127161; HR cue 0.611317; encounter jackknife SE 0.364577, HR 0.299180 to 1.249111
without the encounter with the most events (CETI23-223, 34 events): beta cue -0.669085
held-out gain -0.000400 nats/event; CETI22-027: events 31, gain 0.016284, CETI23-109: events 4, gain 0.046557 (not scored), CETI23-157: events 9, gain -0.002459 (not scored), CETI23-164: events 4, gain -0.001439 (not scored), CETI23-184: events 5, gain -0.006160 (not scored), CETI23-203: events 32, gain 0.030629, CETI23-205: events 6, gain 0.000690 (not scored), CETI23-213: events 5, gain 0.001089 (not scored), CETI23-222: events 29, gain -0.076919, CETI23-223: events 34, gain -0.046427, CETI23-224: events 17, gain 0.064496, CETI23-225: events 20, gain 0.047907, CETI23-232: events 8, gain 0.002545 (not scored), CETI23-239: events 8, gain 0.003430 (not scored)
rotations 499: median rotated beta 0.018889, p_lower 0.0080, p_upper 0.9940
frozen decision rule applied to this variant (reported only): inconclusive
== tails left out (23 groups): listeners 27; own 423, cue 1437, unknown 696
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 344; sum 423
silences 344, events 210, censored 134 (cluster end 4, unknown coda 129, other 1)
O 31; E_own 41.662054 (O/E_own 0.744082); E_rot 61.991984 (O/E_rot 0.500065)
full fit beta (cue, other activity, own activity) = -0.511721, -0.186958, 0.114969; HR cue 0.599463; encounter jackknife SE 0.370467, HR 0.290011 to 1.239111
without the encounter with the most events (CETI23-203, 32 events): beta cue -0.403468
held-out gain 0.000515 nats/event; CETI22-027: events 31, gain 0.017028, CETI23-109: events 4, gain 0.048965 (not scored), CETI23-157: events 9, gain -0.002835 (not scored), CETI23-164: events 4, gain -0.001593 (not scored), CETI23-184: events 5, gain -0.006944 (not scored), CETI23-203: events 32, gain 0.031301, CETI23-205: events 6, gain 0.000714 (not scored), CETI23-213: events 5, gain 0.001168 (not scored), CETI23-222: events 29, gain -0.082713, CETI23-223: events 32, gain -0.042084, CETI23-224: events 17, gain 0.067380, CETI23-225: events 20, gain 0.049406, CETI23-232: events 8, gain 0.002786 (not scored), CETI23-239: events 8, gain 0.003601 (not scored)
rotations 499: median rotated beta 0.006622, p_lower 0.0080, p_upper 0.9940
frozen decision rule applied to this variant (reported only): supported
```

### Grouping by documented recording date (`--dates`)

Dates come from S120's `IPI_dataset.xlsx` by exact recording name, and from the WAV header's `TAPE` field (CETI22-027 only). A recording with no documented date stays its own encounter and is marked undated. The reviewer's mapping inferred some dates from neighbouring file numbers (203 as 11 March; 213 and 222–224 as 13 March; 037, 164 and 239 also). It is printed second, for reconciliation only. Rotation p values are reused, because the strata do not change.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --dates
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Dates, added after an internal review before merging; the reviewer's figures came first. S120's IPI_dataset.xlsx matches its SHA-256. Per recording: S120 rows with exactly this name (date, unit sheet), the WAV header's TAPE date, and the grouping key; a recording with no documented date stays its own encounter
  CETI22-027 (has a listener): S120 none; WAV header TAPE 2022-07-09 -> 2022-07-09
  CETI23-037 (has a listener): S120 none -> CETI23-037 (undated)
  CETI23-038: S120 none -> CETI23-038 (undated)
  CETI23-070: S120 2023-03-01 sheet A -> 2023-03-01
  CETI23-086: S120 2023-03-02 sheet A -> 2023-03-02
  CETI23-093: S120 none -> CETI23-093 (undated)
  CETI23-093b: S120 none -> CETI23-093 (undated)
  CETI23-104: S120 2023-03-03 sheet A -> 2023-03-03
  CETI23-109 (has a listener): S120 2023-03-04 sheet A -> 2023-03-04
  CETI23-116: S120 2023-03-04 sheet A -> 2023-03-04
  CETI23-131: S120 none; S120 also lists CETI23-131_FW (another name, not used) -> CETI23-131 (undated)
  CETI23-157 (has a listener): S120 2023-03-07 sheet A -> 2023-03-07
  CETI23-163: S120 none -> CETI23-163 (undated)
  CETI23-163b: S120 none -> CETI23-163 (undated)
  CETI23-163c: S120 none -> CETI23-163 (undated)
  CETI23-164 (has a listener): S120 none -> CETI23-164 (undated)
  CETI23-181: S120 none -> CETI23-181 (undated)
  CETI23-184 (has a listener): S120 2023-03-10 sheet A -> 2023-03-10
  CETI23-190: S120 none -> CETI23-190 (undated)
  CETI23-192: S120 2023-03-10 sheet A -> 2023-03-10
  CETI23-203 (has a listener): S120 none -> CETI23-203 (undated)
  CETI23-203b (has a listener): S120 none -> CETI23-203 (undated)
  CETI23-203c: S120 none -> CETI23-203 (undated)
  CETI23-205 (has a listener): S120 2023-03-13 sheet R -> 2023-03-13
  CETI23-213 (has a listener): S120 none -> CETI23-213 (undated)
  CETI23-213b: S120 none -> CETI23-213 (undated)
  CETI23-221: S120 2023-03-13 sheet R -> 2023-03-13
  CETI23-222 (has a listener): S120 none -> CETI23-222 (undated)
  CETI23-223 (has a listener): S120 none -> CETI23-223 (undated)
  CETI23-224 (has a listener): S120 none -> CETI23-224 (undated)
  CETI23-225 (has a listener): S120 2023-03-13 sheet R -> 2023-03-13
  CETI23-232 (has a listener): S120 2023-03-15 sheet F&U -> 2023-03-15
  CETI23-239 (has a listener): S120 none -> CETI23-239 (undated)
-- grouped by documented date (S120 or WAV header), undated recordings as their own encounter: groups 13 (printed 'encounter' below means this group)
full fit beta (cue, other activity, own activity) = -0.826986, -0.245751, 0.125807; HR cue 0.437366; encounter jackknife SE 0.327343, HR 0.230252 to 0.830778
without the encounter with the most events (CETI23-203 (undated), 32 events): beta cue -0.718259
held-out gain 0.020348 nats/event; 2022-07-09: events 31, gain 0.015537, 2023-03-04: events 3, gain 0.084638 (not scored), 2023-03-07: events 8, gain -0.000689 (not scored), 2023-03-10: events 5, gain -0.002673 (not scored), 2023-03-13: events 24, gain 0.043625, 2023-03-15: events 8, gain 0.000860 (not scored), CETI23-164 (undated): events 4, gain -0.001003 (not scored), CETI23-203 (undated): events 32, gain 0.050049, CETI23-213 (undated): events 5, gain 0.001140 (not scored), CETI23-222 (undated): events 22, gain 0.079909, CETI23-223 (undated): events 27, gain -0.103259, CETI23-224 (undated): events 15, gain 0.102605, CETI23-239 (undated): events 8, gain 0.002988 (not scored)
rotations 499: median rotated beta 0.008007, p_lower 0.0020, p_upper 1.0000
  per group: events, O, E_own, beta cue
   2022-07-09: 31, 1, 2.913751, -0.838780
   2023-03-04: 3, 0, 0.500000, -0.391614
   2023-03-07: 8, 0, 0.000000, 0.000000
   2023-03-10: 5, 0, 0.000000, 0.000000
   2023-03-13: 24, 2, 4.143601, -0.565842
   2023-03-15: 8, 0, 0.000000, 0.000000
   CETI23-164 (undated): 4, 0, 0.000000, 0.000000
   CETI23-203 (undated): 32, 1, 3.905396, -0.997037
   CETI23-213 (undated): 5, 0, 0.000000, 0.000000
   CETI23-222 (undated): 22, 9, 12.859524, -0.786706
   CETI23-223 (undated): 27, 6, 5.122409, 0.079269
   CETI23-224 (undated): 15, 1, 3.513889, -0.836082
   CETI23-239 (undated): 8, 0, 0.071429, -0.074610
  without CETI23-203 (undated): events 160, O 19, E_own 29.124601, beta cue -0.718259, HR 0.487601
  frozen decision rule under this grouping (reported only): supported
-- grouped by the reviewer's dates, some inferred from file numbers (reconciliation only): groups 8 (printed 'encounter' below means this group)
full fit beta (cue, other activity, own activity) = -0.826986, -0.245751, 0.125807; HR cue 0.437366; encounter jackknife SE 0.213111, HR 0.288032 to 0.664123
without the encounter with the most events (2023-03-13, 93 events): beta cue -1.027917
held-out gain 0.027923 nats/event; 2022-07-09: events 31, gain 0.015537, 2023-03-04: events 3, gain 0.084638 (not scored), 2023-03-07: events 8, gain -0.000689 (not scored), 2023-03-07/08: events 4, gain -0.001003 (not scored), 2023-03-10: events 5, gain -0.002673 (not scored), 2023-03-11: events 32, gain 0.050049, 2023-03-13: events 93, gain 0.032430, 2023-03-15: events 16, gain 0.001947
rotations 499: median rotated beta 0.008007, p_lower 0.0020, p_upper 1.0000
  per group: events, O, E_own, beta cue
   2022-07-09: 31, 1, 2.913751, -0.838780
   2023-03-04: 3, 0, 0.500000, -0.391614
   2023-03-07: 8, 0, 0.000000, 0.000000
   2023-03-07/08: 4, 0, 0.000000, 0.000000
   2023-03-10: 5, 0, 0.000000, 0.000000
   2023-03-11: 32, 1, 3.905396, -0.997037
   2023-03-13: 93, 18, 25.639422, -0.672506
   2023-03-15: 16, 0, 0.071429, -0.075023
  without 2023-03-13: events 99, O 2, E_own 7.390576, beta cue -1.027917, HR 0.357751
  frozen decision rule under this grouping (reported only): supported
```

### Own overlaps per listener (`--overlap`)

An overlap is an own coda that starts at or before the end of the listener's previous own coda. Their total is printed beside the count of T-465's own-overlap exclusions. Two sensitivities: without the listeners with at least 2 overlaps, and separately without the listeners whose own window (centre ± 0.05 ms) crosses an edge of the 1.8–5.0 ms lag window.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --overlap
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Own overlaps, added after an internal review before merging; the reviewer's figures came first. Per listener: own codas, own codas starting at or before the end of the previous own coda
  CETI22-027 2.394: own 36, overlaps 0
  CETI23-037 2.813: own 10, overlaps 5
  CETI23-037 3.145: own 17, overlaps 8
  CETI23-109 2.693: own 8, overlaps 0
  CETI23-157 3.117: own 14, overlaps 2
  CETI23-164 3.644: own 8, overlaps 1
  CETI23-184 3.124: own 11, overlaps 4
  CETI23-203 2.652: own 25, overlaps 0
  CETI23-203 3.122: own 24, overlaps 4
  CETI23-203b 3.162: own 10, overlaps 1
  CETI23-205 2.728: own 9, overlaps 1
  CETI23-213 2.901: own 13, overlaps 3
  CETI23-222 1.825: own 19, overlaps 2
  CETI23-222 2.176: own 17, overlaps 0
  CETI23-222 3.491: own 9, overlaps 0
  CETI23-223 2.867: own 28, overlaps 1
  CETI23-223 3.495: own 11, overlaps 0
  CETI23-223 4.520: own 8, overlaps 0
  CETI23-223 4.962: own 8, overlaps 0
  CETI23-224 2.712: own 14, overlaps 7
  CETI23-224 2.884: own 10, overlaps 5
  CETI23-224 3.269: own 16, overlaps 8
  CETI23-224 3.417: own 22, overlaps 13
  CETI23-225 2.879: own 13, overlaps 1
  CETI23-225 3.481: own 14, overlaps 1
  CETI23-232 3.343: own 10, overlaps 1
  CETI23-239 3.404: own 16, overlaps 1
  all: overlaps 69; T-465's own-overlap exclusions 69
== without the listeners with >= 2 own overlaps (11: CETI23-037 2.813, CETI23-037 3.145, CETI23-157 3.117, CETI23-184 3.124, CETI23-203 3.122, CETI23-213 2.901, CETI23-222 1.825, CETI23-224 2.712, CETI23-224 2.884, CETI23-224 3.269, CETI23-224 3.417): listeners 16; own 230, cue 891, unknown 489
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 8, origin blocked 0, no follow-up 6, retained 216; sum 230
silences 216, events 138, censored 78 (cluster end 2, unknown coda 75, other 1)
O 16; E_own 22.577105 (O/E_own 0.708683); E_rot 40.156313 (O/E_rot 0.398443)
full fit beta (cue, other activity, own activity) = -0.524463, -0.214194, 0.209003; HR cue 0.591873; encounter jackknife SE 0.309089, HR 0.322943 to 1.084753
without the encounter with the most events (CETI22-027, 31 events): beta cue -0.493221
held-out gain 0.002837 nats/event; CETI22-027: events 31, gain 0.009307, CETI23-109: events 3, gain 0.061012 (not scored), CETI23-164: events 4, gain -0.001401 (not scored), CETI23-203: events 20, gain 0.017526, CETI23-205: events 6, gain 0.000900 (not scored), CETI23-222: events 13, gain 0.043472, CETI23-223: events 27, gain -0.066574, CETI23-225: events 18, gain 0.042521, CETI23-232: events 8, gain 0.002434 (not scored), CETI23-239: events 8, gain 0.002143 (not scored)
rotations 499: median rotated beta 0.009732, p_lower 0.0120, p_upper 0.9900
frozen decision rule applied to this variant (reported only): supported
== without the listeners whose own window crosses the 1.8-5 ms lag edges (2: CETI23-222 1.825, CETI23-223 4.962): listeners 25; own 373, cue 1146, unknown 589
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 67, origin blocked 0, no follow-up 10, retained 296; sum 373
silences 296, events 181, censored 115 (cluster end 4, unknown coda 110, other 1)
O 16; E_own 27.265929 (O/E_own 0.586813); E_rot 48.450902 (O/E_rot 0.330231)
full fit beta (cue, other activity, own activity) = -0.800628, -0.228639, 0.144684; HR cue 0.449047; encounter jackknife SE 0.305758, HR 0.246618 to 0.817632
without the encounter with the most events (CETI23-203, 32 events): beta cue -0.673234
held-out gain 0.018557 nats/event; CETI22-027: events 31, gain 0.013550, CETI23-109: events 3, gain 0.082057 (not scored), CETI23-157: events 8, gain 0.000259 (not scored), CETI23-164: events 4, gain -0.000176 (not scored), CETI23-184: events 5, gain 0.000679 (not scored), CETI23-203: events 32, gain 0.047787, CETI23-205: events 6, gain -0.000151 (not scored), CETI23-213: events 5, gain 0.000824 (not scored), CETI23-222: events 13, gain 0.047604, CETI23-223: events 25, gain -0.078550, CETI23-224: events 15, gain 0.098993, CETI23-225: events 18, gain 0.055498, CETI23-232: events 8, gain -0.000669 (not scored), CETI23-239: events 8, gain 0.002719 (not scored)
rotations 499: median rotated beta 0.014394, p_lower 0.0020, p_upper 1.0000
frozen decision rule applied to this variant (reported only): supported
```

### Per-coda IPI against the independent recount (`--ipi-agree`)

The plan requires IPIs within 0.001 ms. The recount's own parser and estimator (`remote_shortage_check.py`, imported unchanged) run on every coda, and codas are matched by recording and worksheet row.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --ipi-agree
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Per-coda IPI, scorer against the independent recount (added after an internal review before merging; the plan requires agreement within 0.001 ms)
  codas 1184; IPI from both 1184, from one only 0; max |difference| 8.882e-16 ms; over 0.001 ms 0; same reliable flag 1184
```

## Addendum E, written after the review checks and before running it: are the inserted groups echoes?

The `--insert` sensitivity treats the 25 listener-like unannotated groups as missed codas of the listener. An echo of an annotated coda would carry its click pattern, delayed. If the source coda is the listener's own, the echo would also carry the listener's pulse interval. E asks how many of the 25 are such replicas.

- **Replica rule.** A candidate is a replica if its pick gaps match the gaps of an annotated coda of any voice that started 0.01–3.0 s earlier. At least 3 consecutive gaps must each agree within 2 ms at a single alignment; the candidate may match a contiguous part of the source's gaps.
- **Printout.** For each candidate:
  - recording, start, bin, number of picks and IPI;
  - the latest annotated end before it, with that coda's voice role for the listener;
  - replica or not, with the source row and delay if it is one.
- **Re-run.** The `--insert` primary block, with only the non-replica candidates added.
- **Reading (reported only, frozen verdict unchanged).** Say at least half of the candidates in the cue window, (0, 2] after an end, are replicas. Then the page reports the non-replica insertion as the main missed-coda sensitivity. Otherwise it keeps the full insertion.

## Addendum E output (verbatim)

Run at 21:35:24 UTC on 21 December 2026, after the addendum was committed ([e3657821](https://github.com/lemonleks/whales2human/commit/e3657821)). Runtime 21 s. The self-tests ran first, and `--insert` was rerun first to confirm that its output is unchanged after its candidate loop moved into `listener_like()`, which `--echo` shares.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --echo
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Addendum E: are the inserted groups echoes? A replica repeats >= 3 consecutive pick gaps, each within 2 ms, of an annotated coda of any voice that started 0.01-3.0 s earlier. Per candidate: bin, picks, IPI; the latest annotated end before it and that coda's role for the listener; replica, source row and delay
  CETI23-109 at 87.499 s: bin (0, 0.25], picks 6, IPI 2.6587 ms (listener 2.693); latest end 0.200 s before, sheet row 5, own for the listener; not a replica (longest run 0 gaps)
  CETI23-157 at 72.487 s: bin (0.25, 2], picks 5, IPI 3.0891 ms (listener 3.117); latest end 0.791 s before, sheet row 3, own for the listener; not a replica (longest run 0 gaps)
  CETI23-203b at 39.096 s: bin (0, 0.25], picks 4, IPI 3.1557 ms (listener 3.162); latest end 0.144 s before, sheet row 23, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-213 at 27.846 s: bin (0.25, 2], picks 4, IPI 2.9411 ms (listener 2.901); latest end 0.656 s before, sheet row 16, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-222 at 18.073 s: bin (0, 0.25], picks 5, IPI 1.8053 ms (listener 1.825); latest end 0.087 s before, sheet row 162, own for the listener; not a replica (longest run 1 gaps)
  CETI23-222 at 29.426 s: bin (0, 0.25], picks 5, IPI 1.8584 ms (listener 1.825); latest end 0.059 s before, sheet row 156, cue for the listener; not a replica (longest run 1 gaps)
  CETI23-222 at 147.337 s: bin (0, 0.25], picks 4, IPI 3.4827 ms (listener 3.491); latest end 0.078 s before, sheet row 104, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-222 at 152.551 s: bin (0, 0.25], picks 7, IPI 1.8323 ms (listener 1.825); latest end 0.100 s before, sheet row 101, cue for the listener; not a replica (longest run 1 gaps)
  CETI23-222 at 163.825 s: bin (0, 0.25], picks 8, IPI 1.8579 ms (listener 1.825); latest end 0.102 s before, sheet row 94, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-222 at 182.108 s: bin (0.25, 2], picks 12, IPI 1.7980 ms (listener 1.825); latest end 0.764 s before, sheet row 83, cue for the listener; REPLICA of sheet row 84 (3 gaps), delay 2.875 s
  CETI23-222 at 215.402 s: bin (0.25, 2], picks 5, IPI 2.1966 ms (listener 2.176); latest end 1.272 s before, sheet row 66, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-222 at 277.818 s: bin (0.25, 2], picks 5, IPI 2.1337 ms (listener 2.176); latest end 0.312 s before, sheet row 46, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 9.184 s: bin (0, 0.25], picks 4, IPI 2.8698 ms (listener 2.867); latest end 0.148 s before, sheet row 204, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 12.943 s: bin (0, 0.25], picks 5, IPI 2.8799 ms (listener 2.867); latest end 0.170 s before, sheet row 201, cue for the listener; not a replica (longest run 1 gaps)
  CETI23-223 at 17.514 s: bin (0, 0.25], picks 5, IPI 2.8728 ms (listener 2.867); latest end 0.123 s before, sheet row 198, own for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 21.342 s: bin (0, 0.25], picks 5, IPI 2.8889 ms (listener 2.867); latest end 0.066 s before, sheet row 197, own for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 148.611 s: bin (4, 10], picks 5, IPI 2.9169 ms (listener 2.867); latest end 4.419 s before, sheet row 143, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 313.137 s: bin (2, 4], picks 7, IPI 4.5389 ms (listener 4.520); latest end 3.674 s before, sheet row 66, own for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 327.140 s: bin (2, 4], picks 10, IPI 4.9996 ms (listener 4.962); latest end 2.627 s before, sheet row 63, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 347.799 s: bin (2, 4], picks 4, IPI 4.9328 ms (listener 4.962); latest end 2.046 s before, sheet row 57, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-223 at 388.584 s: bin (4, 10], picks 6, IPI 3.5346 ms (listener 3.495); latest end 4.032 s before, sheet row 39, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-224 at 76.026 s: bin (0, 0.25], picks 5, IPI 2.7258 ms (listener 2.712); latest end 0.061 s before, sheet row 18, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-224 at 89.290 s: bin (0.25, 2], picks 4, IPI 3.4162 ms (listener 3.417); latest end 0.342 s before, sheet row 9, cue for the listener; not a replica (longest run 0 gaps)
  CETI23-225 at 32.886 s: bin (0, 0.25], picks 4, IPI 3.4921 ms (listener 3.481); latest end 0.132 s before, sheet row 40, unknown for the listener; not a replica (longest run 0 gaps)
  CETI23-225 at 96.566 s: bin (2, 4], picks 7, IPI 3.5193 ms (listener 3.481); latest end 3.624 s before, sheet row 13, own for the listener; not a replica (longest run 0 gaps)
  (0, 0.25]: candidates 13, replicas 0
  (0.25, 2]: candidates 6, replicas 1
  (2, 4]: candidates 4, replicas 0
  (4, 10]: candidates 2, replicas 0
== non-replica candidates added (24 groups): listeners 27; own 424, cue 1441, unknown 696
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 345; sum 424
silences 345, events 211, censored 134 (cluster end 4, unknown coda 129, other 1)
O 30; E_own 42.358910 (O/E_own 0.708234); E_rot 62.282565 (O/E_rot 0.481676)
full fit beta (cue, other activity, own activity) = -0.606615, -0.237631, 0.134056; HR cue 0.545193; encounter jackknife SE 0.306014, HR 0.299272 to 0.993196
without the encounter with the most events (CETI23-223, 34 events): beta cue -0.817892
held-out gain 0.008789 nats/event; CETI22-027: events 31, gain 0.017661, CETI23-109: events 4, gain 0.052526 (not scored), CETI23-157: events 9, gain -0.002514 (not scored), CETI23-164: events 4, gain -0.001565 (not scored), CETI23-184: events 5, gain -0.006393 (not scored), CETI23-203: events 32, gain 0.038653, CETI23-205: events 6, gain 0.000743 (not scored), CETI23-213: events 5, gain 0.001293 (not scored), CETI23-222: events 28, gain -0.023412, CETI23-223: events 34, gain -0.059302, CETI23-224: events 17, gain 0.081164, CETI23-225: events 20, gain 0.057566, CETI23-232: events 8, gain 0.002633 (not scored), CETI23-239: events 8, gain 0.003684 (not scored)
rotations 499: median rotated beta 0.025779, p_lower 0.0040, p_upper 0.9980
frozen decision rule applied to this variant (reported only): supported
READING E (reported only; the frozen verdict stays supported): 1 of 19 candidates in the cue window (0, 2] are replicas; fewer than half, so the page keeps the full insertion
```

## Addendum F, written before running it: does the shortage need cues close to the listener's interval?

If the shortage came from the listener's own codas being misread as another whale's, it would sit in cue codas whose interval is just past the 0.10 ms separation. The pre-review reported, without a committed command, that larger separations keep the shortage. F records that check.

- Re-score the primary with the cue separation raised to 0.15, 0.20, 0.30 and 0.50 ms. Codas between 0.10 ms and the new separation become unknown, so they censor, as in the primary rule.
- Print events, O, E_own, HR with the encounter jackknife, and p_lower from 499 rotations.
- **Reading (reported only).** If HR stays below 0.70 at 0.30 and 0.50 ms, cue codas close to the listener's interval do not carry the result.

## Addendum F output (verbatim)

Run at 22:09:06 UTC on 21 December 2026, after the addendum was committed ([89e81f69](https://github.com/lemonleks/whales2human/commit/89e81f69)). Runtime 31 s. The self-tests ran first.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --sep
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Addendum F: cue separation raised from 0.10 ms; a cue closer than the new separation to the listener's centre becomes unknown and censors. Listeners are unchanged
== cue separation 0.15 ms: listeners 27; own 400, cue 1309, unknown 779
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 12, retained 319; sum 400
silences 319, events 190, censored 129 (cluster end 4, unknown coda 124, other 1)
O 20; E_own 31.451823 (O/E_own 0.635893); E_rot 51.577154 (O/E_rot 0.387769)
full fit beta (cue, other activity, own activity) = -0.744982, -0.231398, 0.128933; HR cue 0.474743; encounter jackknife SE 0.308857, HR 0.259152 to 0.869686
without the encounter with the most events (CETI22-027, 31 events): beta cue -0.731976
held-out gain 0.015550 nats/event; CETI22-027: events 31, gain 0.014762, CETI23-109: events 3, gain 0.079467 (not scored), CETI23-157: events 8, gain -0.001202 (not scored), CETI23-164: events 4, gain -0.001472 (not scored), CETI23-184: events 5, gain -0.004485 (not scored), CETI23-203: events 31, gain 0.034379, CETI23-205: events 6, gain 0.000486 (not scored), CETI23-213: events 5, gain 0.000682 (not scored), CETI23-222: events 22, gain 0.075027, CETI23-223: events 27, gain -0.090677, CETI23-224: events 14, gain 0.071464, CETI23-225: events 18, gain 0.055909, CETI23-232: events 8, gain 0.001771 (not scored), CETI23-239: events 8, gain 0.000134 (not scored)
rotations 499: median rotated beta 0.004901, p_lower 0.0040, p_upper 0.9980
frozen decision rule applied to this variant (reported only): supported
== cue separation 0.20 ms: listeners 27; own 400, cue 1243, unknown 845
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 13, retained 318; sum 400
silences 318, events 186, censored 132 (cluster end 4, unknown coda 127, other 1)
O 18; E_own 29.782108 (O/E_own 0.604390); E_rot 48.488978 (O/E_rot 0.371218)
full fit beta (cue, other activity, own activity) = -0.820102, -0.231334, 0.146374; HR cue 0.440387; encounter jackknife SE 0.309953, HR 0.239881 to 0.808485
without the encounter with the most events (CETI22-027, 31 events): beta cue -0.812081
held-out gain 0.019155 nats/event; CETI22-027: events 31, gain 0.015283, CETI23-109: events 2, gain 0.045116 (not scored), CETI23-157: events 8, gain -0.001296 (not scored), CETI23-164: events 4, gain -0.001505 (not scored), CETI23-184: events 5, gain -0.005112 (not scored), CETI23-203: events 30, gain 0.049089, CETI23-205: events 6, gain 0.000621 (not scored), CETI23-213: events 5, gain 0.000825 (not scored), CETI23-222: events 22, gain 0.078833, CETI23-223: events 26, gain -0.085502, CETI23-224: events 14, gain 0.077746, CETI23-225: events 17, gain 0.055428, CETI23-232: events 8, gain 0.002073 (not scored), CETI23-239: events 8, gain 0.000201 (not scored)
rotations 499: median rotated beta 0.016158, p_lower 0.0020, p_upper 1.0000
frozen decision rule applied to this variant (reported only): supported
== cue separation 0.30 ms: listeners 27; own 400, cue 1173, unknown 915
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 14, retained 317; sum 400
silences 317, events 186, censored 131 (cluster end 4, unknown coda 126, other 1)
O 18; E_own 29.932108 (O/E_own 0.601361); E_rot 47.979960 (O/E_rot 0.375157)
full fit beta (cue, other activity, own activity) = -0.813734, -0.213883, 0.144881; HR cue 0.443200; encounter jackknife SE 0.308574, HR 0.242067 to 0.811454
without the encounter with the most events (CETI22-027, 31 events): beta cue -0.792789
held-out gain 0.019035 nats/event; CETI22-027: events 31, gain 0.018949, CETI23-109: events 2, gain 0.056057 (not scored), CETI23-157: events 8, gain -0.001592 (not scored), CETI23-164: events 4, gain -0.001430 (not scored), CETI23-184: events 5, gain -0.006229 (not scored), CETI23-203: events 30, gain 0.047902, CETI23-205: events 6, gain 0.000768 (not scored), CETI23-213: events 5, gain 0.001019 (not scored), CETI23-222: events 22, gain 0.077095, CETI23-223: events 26, gain -0.085827, CETI23-224: events 14, gain 0.071982, CETI23-225: events 17, gain 0.055685, CETI23-232: events 8, gain 0.002581 (not scored), CETI23-239: events 8, gain 0.000514 (not scored)
rotations 499: median rotated beta 0.030158, p_lower 0.0020, p_upper 1.0000
frozen decision rule applied to this variant (reported only): supported
== cue separation 0.50 ms: listeners 27; own 400, cue 950, unknown 1138
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 16, retained 315; sum 400
silences 315, events 180, censored 135 (cluster end 5, unknown coda 129, other 1)
O 16; E_own 24.304722 (O/E_own 0.658308); E_rot 37.763527 (O/E_rot 0.423689)
full fit beta (cue, other activity, own activity) = -0.646580, -0.238416, 0.148249; HR cue 0.523834; encounter jackknife SE 0.295459, HR 0.293558 to 0.934745
without the encounter with the most events (CETI22-027, 31 events): beta cue -0.618084
held-out gain 0.009075 nats/event; CETI22-027: events 31, gain 0.013970, CETI23-109: events 1, gain 0.139264 (not scored), CETI23-157: events 8, gain -0.001023 (not scored), CETI23-164: events 4, gain -0.001166 (not scored), CETI23-184: events 5, gain -0.004006 (not scored), CETI23-203: events 28, gain 0.023237, CETI23-205: events 6, gain 0.000492 (not scored), CETI23-213: events 5, gain 0.000651 (not scored), CETI23-222: events 19, gain 0.058117, CETI23-223: events 26, gain -0.067494, CETI23-224: events 14, gain 0.017362, CETI23-225: events 17, gain 0.048886, CETI23-232: events 8, gain 0.001645 (not scored), CETI23-239: events 8, gain 0.000069 (not scored)
rotations 499: median rotated beta 0.011061, p_lower 0.0040, p_upper 0.9980
frozen decision rule applied to this variant (reported only): supported
READING F (reported only; the frozen verdict stays supported): HR 0.474743 at 0.15 ms, 0.440387 at 0.20 ms, 0.443200 at 0.30 ms, 0.523834 at 0.50 ms; below 0.7 at 0.30 and 0.50 ms, so cue codas close to the listener's interval do not carry the result
```

## Addendum G, written before running it: is the insertion sensitivity confined to the first 0.25 s?

Of the 19 listener-like groups in the cue window, 13 start in the first 0.25 s after an annotated end. On the tag recordings that window behaves differently: T-465 reported an excess of wearer starts there. The (0.25, 2] window (reported in the scored run: HR 0.459, 0.207–1.014) leaves that window out.

- **Re-run.** The `--insert` variants (all 25 groups; and without the 2 possible tails) with the cue window (0.25, 2] instead of (0, 2]. Print the same primary block: events, O, E_own, HR with the encounter jackknife, p_lower with 499 rotations, held-out gain.
- **Reading (reported only).** If HR with all 25 groups stays below 0.70 with an upper bound below 1, the insertion sensitivity comes from the first 0.25 s, and the page says so. Otherwise the page says it extends into (0.25, 2].

## Addendum G output (verbatim)

Run at 23:00:08 UTC on 21 December 2026, after the addendum was committed ([3281df78](https://github.com/lemonleks/whales2human/commit/3281df78)). Runtime 29 s. The self-tests ran first, and `--insert` was rerun first to confirm its output is unchanged after `primary()` gained the `lo_cue` argument. The mode asserts that, without insertions, it reproduces the scored run's (0.25, 2] row. In the reading line, "not below 0.70 with an upper bound below 1" means the two conditions do not both hold: HR is below 0.70, but the upper bound is above 1.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --insert-late
inputs: t465/own_cycle.py and the 66 Remote files match their SHA-256; codas 1184; recordings with a listener 16
== Addendum G: the --insert variants with the cue window (0.25, 2] (the scorer's lo_cue = CUE // 8). Without insertions this reproduces the scored run's (0.25, 2] row: O 18, E_own 29.069345, HR 0.458684
  CETI23-109 at 87.499 s: picks 6, IPI 2.6587 ms (listener 2.693), 0.200 s after the latest annotated end, tail no
  CETI23-157 at 72.487 s: picks 5, IPI 3.0891 ms (listener 3.117), 0.791 s after the latest annotated end, tail no
  CETI23-203b at 39.096 s: picks 4, IPI 3.1557 ms (listener 3.162), 0.144 s after the latest annotated end, tail no
  CETI23-213 at 27.846 s: picks 4, IPI 2.9411 ms (listener 2.901), 0.656 s after the latest annotated end, tail no
  CETI23-222 at 18.073 s: picks 5, IPI 1.8053 ms (listener 1.825), 0.087 s after the latest annotated end, tail no
  CETI23-222 at 29.426 s: picks 5, IPI 1.8584 ms (listener 1.825), 0.059 s after the latest annotated end, tail no
  CETI23-222 at 147.337 s: picks 4, IPI 3.4827 ms (listener 3.491), 0.078 s after the latest annotated end, tail no
  CETI23-222 at 152.551 s: picks 7, IPI 1.8323 ms (listener 1.825), 0.100 s after the latest annotated end, tail no
  CETI23-222 at 163.825 s: picks 8, IPI 1.8579 ms (listener 1.825), 0.102 s after the latest annotated end, tail no
  CETI23-222 at 182.108 s: picks 12, IPI 1.7980 ms (listener 1.825), 0.764 s after the latest annotated end, tail no
  CETI23-222 at 215.402 s: picks 5, IPI 2.1966 ms (listener 2.176), 1.272 s after the latest annotated end, tail no
  CETI23-222 at 277.818 s: picks 5, IPI 2.1337 ms (listener 2.176), 0.312 s after the latest annotated end, tail no
  CETI23-223 at 9.184 s: picks 4, IPI 2.8698 ms (listener 2.867), 0.148 s after the latest annotated end, tail no
  CETI23-223 at 12.943 s: picks 5, IPI 2.8799 ms (listener 2.867), 0.170 s after the latest annotated end, tail no
  CETI23-223 at 17.514 s: picks 5, IPI 2.8728 ms (listener 2.867), 0.123 s after the latest annotated end, tail yes
  CETI23-223 at 21.342 s: picks 5, IPI 2.8889 ms (listener 2.867), 0.066 s after the latest annotated end, tail yes
  CETI23-223 at 148.611 s: picks 5, IPI 2.9169 ms (listener 2.867), 4.419 s after the latest annotated end, tail no
  CETI23-223 at 313.137 s: picks 7, IPI 4.5389 ms (listener 4.520), 3.674 s after the latest annotated end, tail no
  CETI23-223 at 327.140 s: picks 10, IPI 4.9996 ms (listener 4.962), 2.627 s after the latest annotated end, tail no
  CETI23-223 at 347.799 s: picks 4, IPI 4.9328 ms (listener 4.962), 2.046 s after the latest annotated end, tail no
  CETI23-223 at 388.584 s: picks 6, IPI 3.5346 ms (listener 3.495), 4.032 s after the latest annotated end, tail no
  CETI23-224 at 76.026 s: picks 5, IPI 2.7258 ms (listener 2.712), 0.061 s after the latest annotated end, tail no
  CETI23-224 at 89.290 s: picks 4, IPI 3.4162 ms (listener 3.417), 0.342 s after the latest annotated end, tail no
  CETI23-225 at 32.886 s: picks 4, IPI 3.4921 ms (listener 3.481), 0.132 s after the latest annotated end, tail no
  CETI23-225 at 96.566 s: picks 7, IPI 3.5193 ms (listener 3.481), 3.624 s after the latest annotated end, tail no
== all listener-like groups added (25 groups), cue window (0.25, 2]: listeners 27; own 425, cue 1443, unknown 696
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 346; sum 425
silences 346, events 212, censored 134 (cluster end 4, unknown coda 129, other 1)
O 28; E_own 37.949250 (O/E_own 0.737827); E_rot 56.336673 (O/E_rot 0.497012)
full fit beta (cue, other activity, own activity) = -0.502940, -0.217909, 0.124606; HR cue 0.604750; encounter jackknife SE 0.344959, HR 0.307568 to 1.189080
without the encounter with the most events (CETI23-223, 34 events): beta cue -0.643472
held-out gain 0.001711 nats/event; CETI22-027: events 31, gain 0.021795, CETI23-109: events 4, gain 0.044107 (not scored), CETI23-157: events 9, gain -0.002853 (not scored), CETI23-164: events 4, gain -0.001796 (not scored), CETI23-184: events 5, gain -0.007128 (not scored), CETI23-203: events 32, gain 0.020719, CETI23-205: events 6, gain 0.000792 (not scored), CETI23-213: events 5, gain 0.001574 (not scored), CETI23-222: events 29, gain -0.070771, CETI23-223: events 34, gain -0.028790, CETI23-224: events 17, gain 0.064911, CETI23-225: events 20, gain 0.039204, CETI23-232: events 8, gain 0.002938 (not scored), CETI23-239: events 8, gain 0.002951 (not scored)
rotations 499: median rotated beta 0.018573, p_lower 0.0060, p_upper 0.9960
frozen decision rule applied to this variant (reported only): supported
== tails left out (23 groups), cue window (0.25, 2]: listeners 27; own 423, cue 1437, unknown 696
own codas: focal unknown 0, unknown end 0, duplicate flag 0, own overlap 69, origin blocked 0, no follow-up 10, retained 344; sum 423
silences 344, events 210, censored 134 (cluster end 4, unknown coda 129, other 1)
O 28; E_own 37.178564 (O/E_own 0.753122); E_rot 55.551102 (O/E_rot 0.504040)
full fit beta (cue, other activity, own activity) = -0.472228, -0.193345, 0.114471; HR cue 0.623611; encounter jackknife SE 0.354397, HR 0.311347 to 1.249060
without the encounter with the most events (CETI23-203, 32 events): beta cue -0.407847
held-out gain -0.000138 nats/event; CETI22-027: events 31, gain 0.020576, CETI23-109: events 4, gain 0.042665 (not scored), CETI23-157: events 9, gain -0.002915 (not scored), CETI23-164: events 4, gain -0.001755 (not scored), CETI23-184: events 5, gain -0.007134 (not scored), CETI23-203: events 32, gain 0.019057, CETI23-205: events 6, gain 0.000732 (not scored), CETI23-213: events 5, gain 0.001502 (not scored), CETI23-222: events 29, gain -0.063434, CETI23-223: events 32, gain -0.041927, CETI23-224: events 17, gain 0.059443, CETI23-225: events 20, gain 0.036733, CETI23-232: events 8, gain 0.002861 (not scored), CETI23-239: events 8, gain 0.002873 (not scored)
rotations 499: median rotated beta 0.010392, p_lower 0.0120, p_upper 0.9900
frozen decision rule applied to this variant (reported only): inconclusive
READING G (reported only; the frozen verdict stays supported): with all 25 groups and the (0.25, 2] window HR 0.604750 (0.307568 to 1.189080); not below 0.70 with an upper bound below 1, so the insertion sensitivity extends into (0.25, 2]
```

## Addendum H, written before running it: does the remote pipeline reproduce the tag result when run blind on tag audio?

On remote recordings the identity rule has no ground truth. On the 2018 tags it mixes wearer and non-wearer codas ([@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/1056#issuecomment-7926445405)). H runs the whole remote pipeline on T-738's 19 S04 sample clips and ignores the worksheets' `Focal` labels until the last step.

- **Codas.** Each worksheet row with at least 2 clicks. IPI and reliability come from the FLAC with the scorer's estimator. Each clip is one recording and one encounter; T-738 also uses a clip jackknife.
- **Pipeline, unchanged from the scored run.** Listeners and roles under the primary rule, censoring at unknown codas, T-465's full model and the jackknife (here by clip). Print the listeners per clip with their own, cue and unknown counts, then the primary block: silences, events, O, E_own, and HR with the clip jackknife.
- **Labels, used only now.**
  - For each listener, print the share of its own codas labelled `Focal` 1. A listener is wearer-like if more than half are.
  - Print the primary block separately for wearer-like listeners and for the others.
- **Reference.** T-738's labelled result on the same clips: HR 0.676 (clip jackknife 0.430–1.064).
- **Reading (reported only).**
  - If the wearer-like listeners' HR lies inside 0.430–1.064 and below 1, the pipeline recovers the labelled tag result despite the mixing.
  - Otherwise, estimates from this pipeline are not comparable to the tag estimates.
  - The other listeners are other whales heard on a tag, a remote-like condition inside tag recordings. They are reported without a criterion.

## Addendum H output (verbatim)

Run at 23:10:30 UTC on 21 December 2026, after the addendum was committed ([0f84cbba](https://github.com/lemonleks/whales2human/commit/0f84cbba)). Runtime 4 s. The self-tests ran first. Before the run, the coda building alone was checked outcome-free: 19 clips, 515 codas (the mode asserts T-738's sample row count), `Focal` values 0 and 1 only.

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --test
self-tests passed
```

```text
python3 -I experiments/remote_shortage_posthoc.py "$DATA_DIR" --tags
inputs: t465/own_cycle.py and the 19 S04 clips and worksheets match their SHA-256; codas 515, reliable 426
== Addendum H: the remote pipeline run blind on T-738's S04 tag clips. Each clip is one recording and one encounter, so 'encounter jackknife' below is the clip jackknife. Focal is not read until the labels step
  sw140a_Coda_2: codas 32, reliable 32; listener 3.203 (width 0.0287): own 30, cue 0, unknown 2
  sw140a_Coda_3: codas 16, reliable 14; listener 3.205 (width 0.0296): own 14, cue 0, unknown 2
  sw140a_Coda_15: codas 17, reliable 12; no listener
  sw140a_Coda_16: codas 23, reliable 21; listener 3.312 (width 0.0315): own 11, cue 2, unknown 10
  sw140b_Coda_11: codas 34, reliable 30; listener 3.350 (width 0.0189): own 28, cue 0, unknown 6
  sw140b_Coda_12: codas 28, reliable 28; listener 3.337 (width 0.0114): own 25, cue 0, unknown 3
  sw140b_Coda_13: codas 20, reliable 19; listener 3.364 (width 0.0215): own 18, cue 0, unknown 2
  sw140b_Coda_14: codas 10, reliable 10; listener 3.355 (width 0.0099): own 10, cue 0, unknown 0
  sw140b_Coda_25: codas 79, reliable 51; listener 3.379 (width 0.0165): own 32, cue 11, unknown 36
  sw140b_Coda_27: codas 84, reliable 62; no listener
  sw143a_Coda_1: codas 8, reliable 7; no listener
  sw143a_Coda_2: codas 18, reliable 18; listener 3.131 (width 0.0130): own 15, cue 0, unknown 3
  sw143a_Coda_3: codas 25, reliable 23; listener 3.123 (width 0.0165): own 21, cue 0, unknown 4
  sw143a_Coda_4: codas 6, reliable 4; no listener
  sw143a_Coda_5: codas 15, reliable 15; listener 3.112 (width 0.0249): own 14, cue 1, unknown 0
  sw143a_Coda_6: codas 9, reliable 9; listener 3.138 (width 0.0023): own 9, cue 0, unknown 0
  sw143a_Coda_7: codas 54, reliable 40; no listener
  sw143a_Coda_8: codas 32, reliable 26; no listener
  sw143a_Coda_9: codas 5, reliable 5; no listener
  listeners 12 in 12 clips; own 227, cue 14, unknown 68
-- blind, all listeners: listeners 12; censored: cluster end 0, unknown coda 26, other 0
  blind, all listeners: silences 184, events 158, O 3, E_own 4.732705, beta -0.452415, HR 0.636090 (encounter jackknife 0.208807 to 1.937724)
== Labels, used only now: share of each listener's own codas labelled Focal 1 (wearer-like if > 0.5)
  sw140a_Coda_16 3.312: own 11, Focal 1 4, Focal 0 7, unlabelled 0; share 0.364 -> other
  sw140a_Coda_2 3.203: own 30, Focal 1 11, Focal 0 19, unlabelled 0; share 0.367 -> other
  sw140a_Coda_3 3.205: own 14, Focal 1 5, Focal 0 9, unlabelled 0; share 0.357 -> other
  sw140b_Coda_11 3.350: own 28, Focal 1 17, Focal 0 11, unlabelled 0; share 0.607 -> wearer-like
  sw140b_Coda_12 3.337: own 25, Focal 1 18, Focal 0 7, unlabelled 0; share 0.720 -> wearer-like
  sw140b_Coda_13 3.364: own 18, Focal 1 10, Focal 0 8, unlabelled 0; share 0.556 -> wearer-like
  sw140b_Coda_14 3.355: own 10, Focal 1 10, Focal 0 0, unlabelled 0; share 1.000 -> wearer-like
  sw140b_Coda_25 3.379: own 32, Focal 1 22, Focal 0 10, unlabelled 0; share 0.688 -> wearer-like
  sw143a_Coda_2 3.131: own 15, Focal 1 14, Focal 0 1, unlabelled 0; share 0.933 -> wearer-like
  sw143a_Coda_3 3.123: own 21, Focal 1 16, Focal 0 5, unlabelled 0; share 0.762 -> wearer-like
  sw143a_Coda_5 3.112: own 14, Focal 1 10, Focal 0 4, unlabelled 0; share 0.714 -> wearer-like
  sw143a_Coda_6 3.138: own 9, Focal 1 9, Focal 0 0, unlabelled 0; share 1.000 -> wearer-like
-- wearer-like listeners: listeners 9; censored: cluster end 0, unknown coda 20, other 0
  wearer-like listeners: silences 143, events 123, O 3, E_own 4.732705, beta -0.477960, HR 0.620047 (encounter jackknife 0.262837 to 1.462724)
-- other listeners: listeners 3; censored: cluster end 0, unknown coda 6, other 0
  other listeners: silences 41, events 35, O 0, E_own 0.000000, beta 0.000000, HR 1.000000 (encounter jackknife 1.000000 to 1.000000)
READING H (reported only; the frozen verdict stays supported): wearer-like HR 0.620047 against T-738's labelled 0.676 (0.43-1.064); inside that interval and below 1, so the pipeline recovers the labelled tag result despite the mixing; the other listeners are reported without a criterion
```
