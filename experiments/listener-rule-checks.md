# T-1056's listener rule on tags with known wearers: recorded outputs

Commands and inputs: [README](README.md#listener-rule-on-known-wearers). [Plan](listener-rule-plan.md) and [addendum plan](listener-rule-addendum.md). Outputs are verbatim.

## Self-tests

`python3 -I experiments/listener_rule.py "$D" --test`

```text
synthetic listener that ignores others: HR 1.080; with a quarter of its codas misread 0.432
self-tests passed
```

The synthetic listener never restarts within 2 s of its own coda, so it shows the direction of the error, not its size on real whales.

## Gate, printed before scoring

`python3 -I experiments/listener_rule.py "$D" --gate`

```text
inputs: S19A, S01 and the three modules match their SHA-256; codas 3933, tags with wearer labels 22
== Anchors: published against recomputed
  A, T-465: O 135, E_own 157.54, HR 0.781 | O 135, E_own 157.541304, HR 0.780942: pass
  A', T-465, near removed: O 110, E_own 110.97, HR 0.946 | O 110, E_own 110.973195, HR 0.946153: pass
  A, T-737: O 262, E_own 135.90, HR 2.54 | O 262, E_own 135.903082, HR 2.538089: pass
  A', T-737, unlike or unknown: O 160, E_own 90.5714, HR 2.1350 | O 160, E_own 90.571404, HR 2.134990: pass
== Rows (counts only)
  B: listeners 19 on 19 tags; own 1406 wearer + 0 other; cue 0 wearer + 1182 other; unknown 0 wearer + 1128 other
    own codas: focal unknown 0, unknown end 2, duplicate flag 369, own overlap 0, origin blocked 0, no follow-up 58, retained 977
    silences and events: T-465 977, 696; T-737 985, 696
  C: listeners 19 on 19 tags; own 1191 wearer + 447 other; cue 92 wearer + 1182 other; unknown 123 wearer + 681 other
    own codas: focal unknown 0, unknown end 3, duplicate flag 375, own overlap 120, origin blocked 0, no follow-up 58, retained 1082
    silences and events: T-465 1082, 842; T-737 1096, 842
  D-wearer: listeners 52 on 19 tags; own 892 wearer + 205 other; cue 34 wearer + 551 other; unknown 44 wearer + 322 other
    own codas: focal unknown 0, unknown end 4, duplicate flag 169, own overlap 96, origin blocked 0, no follow-up 28, retained 800
    silences and events: T-465 800, 645; T-737 804, 645
  D-pure: listeners 30 on 16 tags; own 438 wearer + 11 other; cue 26 wearer + 257 other; unknown 29 wearer + 100 other
    own codas: focal unknown 0, unknown end 1, duplicate flag 132, own overlap 2, origin blocked 0, no follow-up 13, retained 301
    silences and events: T-465 301, 238; T-737 303, 238
  D-all: listeners 94 on 20 tags; own 925 wearer + 772 other; cue 524 wearer + 1120 other; unknown 71 wearer + 590 other
    own codas: focal unknown 0, unknown end 7, duplicate flag 310, own overlap 105, origin blocked 0, no follow-up 40, retained 1235
    silences and events: T-465 1235, 975; T-737 1245, 975
  B on D's clusters: listeners 52 on 19 tags; own 970 wearer + 0 other; cue 0 wearer + 551 other; unknown 0 wearer + 527 other
    own codas: focal unknown 0, unknown end 2, duplicate flag 180, own overlap 0, origin blocked 0, no follow-up 30, retained 758
    silences and events: T-465 758, 541; T-737 762, 541
GATE: pass
```

The plan's change log puts the difference from its quick look (94 listeners instead of 92) down to codas on the edge of a centre's limits. The recount traced it to two voices exactly 0.10 ms apart, which T-1056's rule keeps as two listeners and floating point rejected.

## Scored run, run once after the gate push

`python3 -I experiments/listener_rule.py "$D"`. The part before the scores repeats the gate above line for line.

```text
== Scores: T-465's end cue (shortage)
  B: events 696, O 65, E_own 67.710252 (O/E_own 0.959973); beta -0.082399, HR 0.920905 (date jackknife 0.721406 to 1.175574)
  C: events 842, O 80, E_own 88.358940 (O/E_own 0.905398); beta -0.149683, HR 0.860981 (date jackknife 0.672093 to 1.102956)
  D-wearer: events 645, O 61, E_own 75.401751 (O/E_own 0.809000); beta -0.310573, HR 0.733026 (date jackknife 0.593975 to 0.904631)
  D-pure: events 238, O 34, E_own 35.503531 (O/E_own 0.957651); beta -0.081853, HR 0.921407 (date jackknife 0.599586 to 1.415962)
  D-all: events 975, O 97, E_own 126.384111 (O/E_own 0.767502); beta -0.418067, HR 0.658318 (date jackknife 0.487930 to 0.888207)
  B on D's clusters: events 541, O 54, E_own 62.410630 (O/E_own 0.865237); beta -0.254936, HR 0.774966 (date jackknife 0.564685 to 1.063553)
== Scores: T-737's onset cue (joining)
  B: events 696, O 96, E_own 57.887154 (O/E_own 1.658399); beta 0.667724, HR 1.949795 (date jackknife 1.502147 to 2.530843); end cue in the same fit 0.852330
  C: events 842, O 116, E_own 72.566869 (O/E_own 1.598526); beta 0.591005, HR 1.805803 (date jackknife 1.534314 to 2.125331); end cue in the same fit 0.829864
  D-wearer: events 645, O 76, E_own 62.389089 (O/E_own 1.218162); beta 0.359666, HR 1.432851 (date jackknife 0.883368 to 2.324128); end cue in the same fit 0.709600
  D-pure: events 238, O 35, E_own 26.288240 (O/E_own 1.331394); beta 0.532241, HR 1.702743 (date jackknife 0.922491 to 3.142940); end cue in the same fit 1.019329
  D-all: events 975, O 147, E_own 116.154079 (O/E_own 1.265560); beta 0.407995, HR 1.503799 (date jackknife 1.238039 to 1.826608); end cue in the same fit 0.636633
  B on D's clusters: events 541, O 73, E_own 47.847435 (O/E_own 1.525683); beta 0.704324, HR 2.022480 (date jackknife 1.193336 to 3.427724); end cue in the same fit 0.771775
READING, shortage: undetermined (shortage)
READING, joining: undetermined (joining)
```

## Independent recount

`python3 -I experiments/listener_rule_check.py "$D"`. A separate agent (OpenAI GPT-6.2) wrote it from this plan, the plans of T-465, T-737 and T-1056 and the result pages of the first two. It did not read the scorer or the parents' code. It matches the scorer on every count, coefficient and interval printed by both.

```text
A T-465 silences=996 events=959 O=135 E_own=157.541304 beta=-0.247254 HR=0.780942 CI=0.633202–0.963154
A T-737 silences=1002 events=959 O=262 E_own=135.903082 beta=0.931412 HR=2.538089 CI=2.244610–2.869941 end_HR=0.767577
A' T-465 silences=996 events=959 O=110 E_own=110.973195 beta=-0.055351 HR=0.946153 CI=0.777334–1.151635
A' T-737 silences=1002 events=959 O=160 E_own=90.571404 beta=0.758462 HR=2.134990 CI=1.526258–2.986508 end_HR=0.762869
B listeners=19 own(wearer=1406,other=0) cue(wearer=0,other=1182) unknown(wearer=0,other=1128)
B T-465 silences=977 events=696 O=65 E_own=67.710252 beta=-0.082399 HR=0.920905 CI=0.721406–1.175574
B T-737 silences=985 events=696 O=96 E_own=57.887154 beta=0.667724 HR=1.949795 CI=1.502147–2.530843 end_HR=0.852330
C listeners=19 own(wearer=1191,other=447) cue(wearer=92,other=1182) unknown(wearer=123,other=681)
C T-465 silences=1082 events=842 O=80 E_own=88.358940 beta=-0.149683 HR=0.860981 CI=0.672093–1.102956
C T-737 silences=1096 events=842 O=116 E_own=72.566869 beta=0.591005 HR=1.805803 CI=1.534314–2.125331 end_HR=0.829864
D-wearer listeners=52 own(wearer=892,other=205) cue(wearer=34,other=551) unknown(wearer=44,other=322)
D-wearer T-465 silences=800 events=645 O=61 E_own=75.401751 beta=-0.310573 HR=0.733026 CI=0.593975–0.904631
D-wearer T-737 silences=804 events=645 O=76 E_own=62.389089 beta=0.359666 HR=1.432851 CI=0.883368–2.324128 end_HR=0.709600
D-pure listeners=30 own(wearer=438,other=11) cue(wearer=26,other=257) unknown(wearer=29,other=100)
D-pure T-465 silences=301 events=238 O=34 E_own=35.503531 beta=-0.081853 HR=0.921407 CI=0.599586–1.415962
D-pure T-737 silences=303 events=238 O=35 E_own=26.288240 beta=0.532241 HR=1.702743 CI=0.922491–3.142940 end_HR=1.019329
D-all listeners=94 own(wearer=925,other=772) cue(wearer=524,other=1120) unknown(wearer=71,other=590)
D-all T-465 silences=1235 events=975 O=97 E_own=126.384111 beta=-0.418067 HR=0.658318 CI=0.487930–0.888207
D-all T-737 silences=1245 events=975 O=147 E_own=116.154079 beta=0.407995 HR=1.503799 CI=1.238039–1.826608 end_HR=0.636633
B on D's clusters listeners=52 own(wearer=970,other=0) cue(wearer=0,other=551) unknown(wearer=0,other=527)
B on D's clusters T-465 silences=758 events=541 O=54 E_own=62.410630 beta=-0.254936 HR=0.774966 CI=0.564685–1.063553
B on D's clusters T-737 silences=762 events=541 O=73 E_own=47.847435 beta=0.704324 HR=2.022480 CI=1.193336–3.427724 end_HR=0.771775
```

It also reported where the plans can be read two ways, and the values under the other reading (its message, not a committed output):
- **A second voice exactly 0.10 ms away.** The plan keeps both voices as listeners. Requiring more than 0.10 ms gives 92 listeners instead of 94. Shortage HR: D-wearer 0.732, D-pure 0.924, D-all 0.660. Joining HR: 1.462, 1.798 and 1.530.
- **Unknown codas cut silences before T-465's duplicate test instead of after it.** Row C has 1,084 silences instead of 1,082 and HR 0.858 instead of 0.861.
- **A flagged coda and an unflagged own coda start together.** Counting the start as an event changes only the joining HR of D-all, 1.511 instead of 1.504.

## Post hoc checks, written after the scores were seen

`python3 -I experiments/listener_rule_posthoc.py "$D"`. The anchors it prints first repeat the gate. An internal review asked for the paired jackknife and the stricter duplicate rule; its own scripts give the same values. An earlier version of this script (at `92604bba`) compared tag rows as if they were independent, which gave p 0.09 where the paired value is 0.03.

```text
activity clusters: 155, median 16 codas, maximum 295
recording dates with events: B 13, B within bouts 13, B on D's clusters 12, C 12, D-wearer 12, D-other 12, T1 12, D-all 14
== Post hoc rows (counts)
  B within bouts: listeners 116 on 19 tags; own 1406 wearer + 0 other; cue 0 wearer + 959 other; unknown 0 wearer + 879 other
    own codas: focal unknown 0, unknown end 2, duplicate flag 365, own overlap 0, origin blocked 0, no follow-up 61, retained 978
    silences and events: T-465 978, 696; T-737 985, 696
  D-other: listeners 42 on 17 tags; own 33 wearer + 567 other; cue 490 wearer + 569 other; unknown 27 wearer + 268 other
    own codas: focal unknown 0, unknown end 3, duplicate flag 141, own overlap 9, origin blocked 0, no follow-up 12, retained 435
    silences and events: T-465 435, 330; T-737 441, 330
== shortage: remote recordings HR 0.437 (0.23 to 0.832)
  B: O 65, E_own 67.710252, HR 0.920905 (date jackknife 0.721406 to 1.175574); remote against it z -2.125, two-sided p 0.034
  B within bouts: O 65, E_own 73.121441, HR 0.819182 (date jackknife 0.524228 to 1.280090); remote against it z -1.574, two-sided p 0.116
  B on D's clusters: O 54, E_own 62.410630, HR 0.774966 (date jackknife 0.564685 to 1.063553); remote against it z -1.567, two-sided p 0.117
  C: O 80, E_own 88.358940, HR 0.860981 (date jackknife 0.672093 to 1.102956); remote against it z -1.929, two-sided p 0.054
  D-wearer: O 61, E_own 75.401751, HR 0.733026 (date jackknife 0.593975 to 0.904631); remote against it z -1.499, two-sided p 0.134
  D-other: O 36, E_own 50.982360, HR 0.569745 (date jackknife 0.348997 to 0.930120); remote against it z -0.643, two-sided p 0.520
  T1: O 81, E_own 110.701450, HR 0.620290 (date jackknife 0.298964 to 1.286973); remote against it z -0.706, two-sided p 0.480
  D-all: O 97, E_own 126.384111, HR 0.658318 (date jackknife 0.487930 to 0.888207); remote against it z -1.132, two-sided p 0.257
== joining: remote recordings HR 1.114 (0.686 to 1.764)
  B: O 96, E_own 57.887154, HR 1.949795 (date jackknife 1.502147 to 2.530843); remote against it z -2.034, two-sided p 0.042
  B within bouts: O 96, E_own 65.421982, HR 1.962580 (date jackknife 1.258798 to 3.059841); remote against it z -1.712, two-sided p 0.087
  B on D's clusters: O 73, E_own 47.847435, HR 2.022480 (date jackknife 1.193336 to 3.427724); remote against it z -1.651, two-sided p 0.099
  C: O 116, E_own 72.566869, HR 1.805803 (date jackknife 1.534314 to 2.125331); remote against it z -1.895, two-sided p 0.058
  D-wearer: O 76, E_own 62.389089, HR 1.432851 (date jackknife 0.883368 to 2.324128); remote against it z -0.730, two-sided p 0.465
  D-other: O 71, E_own 53.764990, HR 1.706093 (date jackknife 1.145375 to 2.541310); remote against it z -1.352, two-sided p 0.176
  T1: O 118, E_own 82.725599, HR 1.689938 (date jackknife 1.381464 to 2.067293); remote against it z -1.591, two-sided p 0.112
  D-all: O 147, E_own 116.154079, HR 1.503799 (date jackknife 1.238039 to 1.826608); remote against it z -1.151, two-sided p 0.250
== Ratios between tag rows (paired date jackknife)
  shortage, B within bouts / B: 0.890 (0.536 to 1.476), p 0.651
  shortage, B on D's clusters / B within bouts: 0.946 (0.772 to 1.160), p 0.594
  shortage, D-wearer / B on D's clusters: 0.946 (0.765 to 1.170), p 0.608
  shortage, D-wearer / B: 0.796 (0.666 to 0.951), p 0.012
  shortage, D-other / B: 0.619 (0.405 to 0.945), p 0.026
  shortage, D-other / D-wearer: 0.777 (0.511 to 1.182), p 0.238
  shortage, T1 / D-other: 1.089 (0.722 to 1.642), p 0.685
  shortage, T1 / B: 0.674 (0.320 to 1.419), p 0.298
  shortage, T1 / B on D's clusters: 0.800 (0.457 to 1.402), p 0.436
  joining, B within bouts / B: 1.007 (0.799 to 1.268), p 0.956
  joining, B on D's clusters / B within bouts: 1.031 (0.916 to 1.159), p 0.616
  joining, D-wearer / B on D's clusters: 0.708 (0.616 to 0.815), p 0.000
  joining, D-wearer / B: 0.735 (0.547 to 0.988), p 0.041
  joining, D-other / B: 0.875 (0.488 to 1.569), p 0.654
  joining, D-other / D-wearer: 1.191 (0.554 to 2.558), p 0.655
  joining, T1 / D-other: 0.991 (0.769 to 1.276), p 0.941
  joining, T1 / B: 0.867 (0.600 to 1.253), p 0.447
  joining, T1 / B on D's clusters: 0.836 (0.457 to 1.528), p 0.560
== Leave one date out, shortage
  D-other: HR 0.498 to 0.679; 70 of 330 starts on 2015-03-31
  T1: HR 0.449 to 0.761; 255 of 612 starts on 2015-03-02
== Stricter duplicate rule: any two codas of one date on two tags with the same gaps
codas flagged 682, by the parents' rule 457
  D-wearer: own codas 1097, newly flagged 4
  D-other: own codas 600, newly flagged 101
  D-all: own codas 1697, newly flagged 105
  T1: own codas 894, newly flagged 103
  shortage, B: events 687, O 65, E_own 67.413213, HR 0.924966 (0.718683 to 1.190459)
  shortage, B within bouts: events 687, O 65, E_own 73.121441, HR 0.817934 (0.527508 to 1.268257)
  shortage, B on D's clusters: events 532, O 54, E_own 62.410630, HR 0.774063 (0.566237 to 1.058167)
  shortage, C: events 797, O 79, E_own 84.033050, HR 0.900387 (0.701935 to 1.154947)
  shortage, D-wearer: events 634, O 61, E_own 74.257631, HR 0.751869 (0.603633 to 0.936508)
  shortage, D-other: events 277, O 34, E_own 47.939503, HR 0.574540 (0.334095 to 0.988031)
  shortage, T1: events 552, O 77, E_own 107.924980, HR 0.597220 (0.250369 to 1.424580)
  shortage, D-all: events 911, O 95, E_own 122.197134, HR 0.671139 (0.498518 to 0.903534)
  joining, B: events 687, O 93, E_own 55.788014, HR 1.956562 (1.486210 to 2.575770)
  joining, B within bouts: events 687, O 93, E_own 63.186267, HR 1.953736 (1.244604 to 3.066905)
  joining, B on D's clusters: events 532, O 70, E_own 45.611721, HR 2.011417 (1.172873 to 3.449477)
  joining, C: events 797, O 107, E_own 68.253980, HR 1.764824 (1.514306 to 2.056787)
  joining, D-wearer: events 634, O 72, E_own 59.417278, HR 1.422066 (0.845768 to 2.391047)
  joining, D-other: events 277, O 59, E_own 44.780293, HR 1.714778 (1.078308 to 2.726925)
  joining, T1: events 552, O 110, E_own 77.610157, HR 1.687190 (1.354020 to 2.102340)
  joining, D-all: events 911, O 131, E_own 104.197570, HR 1.496047 (1.190180 to 1.880520)
  the plan's reading with these flags, shortage: the rule does not make it
  the plan's reading with these flags, joining: undetermined (joining)
```

## Addendum gate, printed before scoring

[Addendum plan](listener-rule-addendum.md), pushed first (`c6d24380`). `python3 -I experiments/listener_rule_addendum.py "$D" --gate`

```text
tags, listeners mostly not the wearer: 42; cues that are the wearer's: 490
  cues in another voice: 699, of which 74 carry the listener's own label (0.106)
  cues scattered: 360, of which 177 carry the listener's own label (0.492)
remote recordings, listeners 27: cues in another voice 544, scattered 848; recordings with two or more listeners 6
== Anchors: recorded against recomputed
  R0, end cue: O 20, E_own 33.03, HR 0.437: pass
  R0, onset cue: O 26, E_own 25.425056, HR 1.114375: pass
  T0, end cue: O 36, E_own 50.982360, HR 0.569745: pass
  T0, onset cue: O 71, E_own 53.764990, HR 1.706093: pass
GATE: pass
```

The plan says 243 of the 569 non-wearer cues and 178 of the 360 scattered ones carry the listener's own label, and 37 of 309 for the mostly-wearer listeners. The quick look behind it broke label ties by file order. The plan's rule (the lower number) gives 242, 177 and 30.

## Addendum scored run, run once after its gate push

`python3 -I experiments/listener_rule_addendum.py "$D"`. The part before the scores repeats its gate line for line.

```text
== Tags, listeners that are mostly not the wearer (date jackknife)
-- after a cue ends (shortage)
  T0, the rule: events 330
    cue: O 36, E_own 50.982360 (O/E_own 0.706127); beta -0.562567, HR 0.569745 (0.348997 to 0.930120)
  T1, callers from the labels: events 612
    cue: O 81, E_own 110.701450 (O/E_own 0.731698); beta -0.477569, HR 0.620290 (0.298964 to 1.286973)
  T2, cues in another voice only: events 328
    cue: O 24, E_own 28.861115 (O/E_own 0.831569); beta -0.303822, HR 0.737992 (0.493344 to 1.103961)
  T0 split by label: events 330
    another label: O 33, E_own 41.698905 (O/E_own 0.791388); beta -0.391955, HR 0.675734 (0.397033 to 1.150071)
    the listener's own label: O 3, E_own 10.237476 (O/E_own 0.293041); beta -1.126764, HR 0.324080 (0.171242 to 0.613331)
    HR ratio, another label against the listener's own label: 2.085084 (1.071307 to 4.058194); z 2.163, two-sided p 0.0306
  T0 split by the stand-in: events 330
    in another voice: O 27, E_own 30.507957 (O/E_own 0.885015); beta -0.240134, HR 0.786522 (0.379940 to 1.628199)
    scattered: O 10, E_own 22.517312 (O/E_own 0.444103); beta -0.989582, HR 0.371732 (0.204310 to 0.676347)
    HR ratio, in another voice against scattered: 2.115832 (0.840732 to 5.324817); z 1.592, two-sided p 0.1115
-- after a cue begins (joining)
  T0, the rule: events 330
    cue: O 71, E_own 53.764990 (O/E_own 1.320562); beta 0.534206, HR 1.706093 (1.145375 to 2.541310)
  T1, callers from the labels: events 612
    cue: O 118, E_own 82.725599 (O/E_own 1.426402); beta 0.524692, HR 1.689938 (1.381464 to 2.067293)
  T2, cues in another voice only: events 328
    cue: O 61, E_own 41.243125 (O/E_own 1.479034); beta 0.812031, HR 2.252478 (1.211098 to 4.189303)
  T0 split by label: events 330
    another label: O 67, E_own 45.558268 (O/E_own 1.470644); beta 0.729589, HR 2.074228 (1.218265 to 3.531598)
    the listener's own label: O 4, E_own 8.644853 (O/E_own 0.462703); beta -0.585145, HR 0.557025 (0.222506 to 1.394467)
    HR ratio, another label against the listener's own label: 3.723761 (1.027476 to 13.495588); z 2.001, two-sided p 0.0454
  T0 split by the stand-in: events 330
    in another voice: O 63, E_own 39.793287 (O/E_own 1.583182); beta 0.836368, HR 2.307969 (1.429020 to 3.727534)
    scattered: O 8, E_own 14.576501 (O/E_own 0.548829); beta -0.501095, HR 0.605867 (0.362038 to 1.013911)
    HR ratio, in another voice against scattered: 3.809366 (2.153566 to 6.738254); z 4.596, two-sided p 0.0000
== Remote recordings (encounter jackknife)
-- after a cue ends (shortage)
  R0, the rule: events 192
    cue: O 20, E_own 33.029998 (O/E_own 0.605510); beta -0.826986, HR 0.437366 (0.229812 to 0.832369)
  R2, cues in another voice only: events 156
    cue: O 6, E_own 11.267676 (O/E_own 0.532497); beta -0.851006, HR 0.426985 (0.111319 to 1.637784)
  R0 split by the stand-in: events 192
    in another voice: O 10, E_own 13.319674 (O/E_own 0.750769); beta -0.356506, HR 0.700118 (0.298915 to 1.639818)
    scattered: O 13, E_own 23.271520 (O/E_own 0.558623); beta -0.894602, HR 0.408770 (0.312685 to 0.534381)
    HR ratio, in another voice against scattered: 1.712743 (0.760408 to 3.857784); z 1.299, two-sided p 0.1940
-- after a cue begins (joining)
  R0, the rule: events 192
    cue: O 26, E_own 25.425056 (O/E_own 1.022613); beta 0.108294, HR 1.114375 (0.550445 to 2.256053)
  R2, cues in another voice only: events 156
    cue: O 7, E_own 7.994514 (O/E_own 0.875600); beta -0.027835, HR 0.972548 (0.672537 to 1.406393)
  R0 split by the stand-in: events 192
    in another voice: O 9, E_own 8.430156 (O/E_own 1.067596); beta 0.225538, HR 1.252996 (0.697334 to 2.251431)
    scattered: O 17, E_own 17.137758 (O/E_own 0.991962); beta 0.031436, HR 1.031936 (0.270469 to 3.937198)
    HR ratio, in another voice against scattered: 1.214219 (0.253555 to 5.814635); z 0.243, two-sided p 0.8081
READING 1, tags, shortage: misread callers do not make it
READING 2, remote, shortage: undetermined
READING 3, remote, joining: undetermined
```

## Addendum recount

`python3 -I experiments/listener_rule_check.py "$D" --addendum "$D/remote-codas.tsv"`. The same separate agent wrote it from the addendum plan. It reads the remote pulse intervals from a table, since #1056's own recount had already verified that measurement. It matches on every shared value. With the empty encounter counted in the jackknife, the remote HR interval would be 0.229–0.834.

```text
T0 listeners=42 own_label_non_wearer_cues=242/569
T0 cue=another_voice own_label_cues=74/699 other_label_wearer=444 other_label_non_wearer=181 own_label_wearer=0 own_label_non_wearer=74
T0 cue=scattered own_label_cues=177/360 other_label_wearer=37 other_label_non_wearer=146 own_label_wearer=9 own_label_non_wearer=168
D-wearer listeners=52 own_label_non_wearer_cues=0/551
D-wearer cue=another_voice own_label_cues=4/276 other_label_wearer=0 other_label_non_wearer=272 own_label_wearer=4 own_label_non_wearer=0
D-wearer cue=scattered own_label_cues=30/309 other_label_wearer=0 other_label_non_wearer=279 own_label_wearer=30 own_label_non_wearer=0
R0 listeners=27 encounters=15 cues_another_voice=544 cues_scattered=848
T0 T-465 silences=435 events=330 O=36 E_own=50.982360 beta=-0.562567 HR=0.569745 CI=0.348997–0.930120
T0 T-737 silences=441 events=330 O=71 E_own=53.764990 beta=0.534206 HR=1.706093 CI=1.145375–2.541310 end_HR=0.571856
R0 T-465 silences=321 events=192 O=20 E_own=33.029998 beta=-0.826986 HR=0.437366 CI=0.229812–0.832369
R0 T-737 silences=321 events=192 O=26 E_own=25.425056 beta=0.108294 HR=1.114375 CI=0.550445–2.256053 end_HR=0.446838
T1 T-465 silences=714 events=612 O=81 E_own=110.701450 beta=-0.477569 HR=0.620290 CI=0.298964–1.286973
T1 T-737 silences=719 events=612 O=118 E_own=82.725599 beta=0.524692 HR=1.689938 CI=1.381464–2.067293 end_HR=0.612164
T2 T-465 silences=474 events=328 O=24 E_own=28.861115 beta=-0.303822 HR=0.737992 CI=0.493344–1.103961
T2 T-737 silences=477 events=328 O=61 E_own=41.243125 beta=0.812031 HR=2.252478 CI=1.211098–4.189303 end_HR=0.729305
R2 T-465 silences=304 events=156 O=6 E_own=11.267676 beta=-0.851006 HR=0.426985 CI=0.111319–1.637784
R2 T-737 silences=304 events=156 O=7 E_own=7.994514 beta=-0.027835 HR=0.972548 CI=0.672537–1.406393 end_HR=0.448999
T0-label T-465 cue=another_label silences=435 events=330 O=33 E_own=41.698905 beta=-0.391955 HR=0.675734 CI=0.397033–1.150071
T0-label T-465 cue=own_label silences=435 events=330 O=3 E_own=10.237476 beta=-1.126764 HR=0.324080 CI=0.171242–0.613331
T0-label T-465 beta_difference=0.734809 CI=[0.068880, 1.400738]
T0-stand-in T-465 cue=another_voice silences=435 events=330 O=27 E_own=30.507957 beta=-0.240134 HR=0.786522 CI=0.379940–1.628199
T0-stand-in T-465 cue=scattered silences=435 events=330 O=10 E_own=22.517312 beta=-0.989582 HR=0.371732 CI=0.204310–0.676347
T0-stand-in T-465 beta_difference=0.749448 CI=[-0.173482, 1.672378]
T0-label T-737 cue=another_label silences=441 events=330 O=67 E_own=45.558268 beta=0.729589 HR=2.074228 CI=1.218265–3.531598 end_HR=0.576624
T0-label T-737 cue=own_label silences=441 events=330 O=4 E_own=8.644853 beta=-0.585145 HR=0.557025 CI=0.222506–1.394467 end_HR=0.576624
T0-label T-737 beta_difference=1.314734 CI=[0.027106, 2.602363]
T0-stand-in T-737 cue=another_voice silences=441 events=330 O=63 E_own=39.793287 beta=0.836368 HR=2.307969 CI=1.429020–3.727534 end_HR=0.580492
T0-stand-in T-737 cue=scattered silences=441 events=330 O=8 E_own=14.576501 beta=-0.501095 HR=0.605867 CI=0.362038–1.013911 end_HR=0.580492
T0-stand-in T-737 beta_difference=1.337463 CI=[0.767125, 1.907801]
R0-stand-in T-465 cue=another_voice silences=321 events=192 O=10 E_own=13.319674 beta=-0.356506 HR=0.700118 CI=0.298915–1.639818
R0-stand-in T-465 cue=scattered silences=321 events=192 O=13 E_own=23.271520 beta=-0.894602 HR=0.408770 CI=0.312685–0.534381
R0-stand-in T-465 beta_difference=0.538096 CI=[-0.273900, 1.350093]
R0-stand-in T-737 cue=another_voice silences=321 events=192 O=9 E_own=8.430156 beta=0.225538 HR=1.252996 CI=0.697334–2.251431 end_HR=0.442360
R0-stand-in T-737 cue=scattered silences=321 events=192 O=17 E_own=17.137758 beta=0.031436 HR=1.031936 CI=0.270469–3.937198 end_HR=0.442360
R0-stand-in T-737 beta_difference=0.194101 CI=[-1.372175, 1.760378]
```

## Codas missing on a partner's tag

`python3 -I experiments/listener_rule_addendum.py "$D" --marks`. No recount was written for this check.

```text
sw119a/sw119b: 69 codas with the same gaps; clock offset -1870.145 s, drift -5.8 ppm
  wearer codas of sw119a while sw119b is annotated: 59, found on sw119b 58
  non-wearer codas of sw119a while sw119b is annotated: 36, found on sw119b 35
  wearer codas of sw119b while sw119a is annotated: 54, found on sw119a 53
  non-wearer codas of sw119b while sw119a is annotated: 40, found on sw119a 40
sw090a/sw090b: 169 codas with the same gaps; clock offset -1449.835 s, drift 5.6 ppm
  wearer codas of sw090a while sw090b is annotated: 92, found on sw090b 91
  non-wearer codas of sw090a while sw090b is annotated: 165, found on sw090b 163
  wearer codas of sw090b while sw090a is annotated: 27, found on sw090a 27
  non-wearer codas of sw090b while sw090a is annotated: 237, found on sw090a 226
sw091a/sw091b: 57 codas with the same gaps; clock offset -2000.292 s, drift 6.1 ppm
  wearer codas of sw091a while sw091b is annotated: 36, found on sw091b 35
  non-wearer codas of sw091a while sw091b is annotated: 34, found on sw091b 34
  wearer codas of sw091b while sw091a is annotated: 38, found on sw091a 38
  non-wearer codas of sw091b while sw091a is annotated: 32, found on sw091a 32
sw133a/sw133b: 9 codas with the same gaps; clock offset -109.406 s, drift 10.3 ppm
  wearer codas of sw133a while sw133b is annotated: 10, found on sw133b 10
  unlabelled codas of sw133b while sw133a is annotated: 10, found on sw133a 10
all pairs: found on the partner's tag, by whether another coda was running there or had ended within 2 s
  wearer, close to another coda: 58 of 61 (0.951); 4 of them are the partner's own wearer's
  wearer, not close: 254 of 255 (0.996); 98 of them are the partner's own wearer's
  non-wearer, close to another coda: 151 of 156 (0.968); 53 of them are the partner's own wearer's
  non-wearer, not close: 379 of 388 (0.977); 147 of them are the partner's own wearer's
```

## Push times (fork activity log)

- 2026-12-22T00:53:54Z branch_creation 4ef04714
- 2026-12-22T00:57:32Z push 690a5848
- 2026-12-22T01:01:58Z push b284c865
- 2026-12-22T01:06:29Z push 92604bba
- 2026-12-22T01:10:55Z push c6d24380
- 2026-12-22T01:12:50Z push 6cccc32a

- Main plan `4ef04714`, its gate `690a5848`. Scoring ran from 00:57:51 to 00:58:10 UTC (local clock).
- Addendum plan `c6d24380`, its gate `6cccc32a`. Scoring ran from 01:12:50 to 01:13:10 UTC (local clock).
