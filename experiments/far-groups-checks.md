# T-1090 recorded outputs

[Plan](far-groups-plan.md) · [analysis](far_groups.py) · [instrument](array_codas.py). `$D` is the data folder.

## Self-tests

`python3 -I experiments/array_codas.py "$D" --test` and `python3 -I experiments/far_groups.py "$D" --test`

```text
self-tests passed
self-tests passed
```

## Gate, before scoring

`python3 -I experiments/far_groups.py "$D" --gate`

```text
== The day: 895 codas of three or more clicks, 628 of them on straight legs
  current -0.36 m/s east, +0.04 m/s north
  group, leg: calls, median bearing, median level over the noise
  A  leg 1: 106, 250 deg, 15 dB; leg 2: 60, 239 deg, 15 dB; leg 3: 15, 241 deg, 11 dB; leg 4: 45, 231 deg, 15 dB; leg 5a: 43, 226 deg, 18 dB; leg 5b: 44, 222 deg, 19 dB; leg 5c: 37, 209 deg, 15 dB
  C  leg 1: 9, 208 deg, 11 dB; leg 2: 10, 206 deg, 10 dB; leg 3: 4, 202 deg, 12 dB; leg 4: 14, 201 deg, 12 dB; leg 5a: 36, 201 deg, 11 dB; leg 5b: 11, 199 deg, 11 dB
  D  leg 1: 19, 267 deg, 11 dB; leg 2: 16, 261 deg, 11 dB; leg 4: 21, 257 deg, 11 dB; leg 5a: 13, 243 deg, 11 dB; leg 5c: 4, 234 deg, 11 dB
== Where they were, for heading errors of 3 deg and swimming at 0.7 m/s per axis: median (95%)
  minute 48, km from the array: A 20.5 (12.8 to 32.9), C 49.3 (24.8 to 78.5), D 28.7 (19.9 to 39.4); between groups: A-C 34.7 (15.1 to 63.6), A-D 12.0 (6.9 to 22.4), C-D 40.9 (24.6 to 66.7)
  minute 63, km from the array: A 18.9 (11.8 to 30.8), C 48.6 (24.1 to 77.7), D 27.1 (19.0 to 37.2); between groups: A-C 34.2 (13.7 to 63.2), A-D 11.7 (7.0 to 21.6), C-D 39.4 (23.1 to 65.4)
  minute 100, km from the array: A 17.3 (10.7 to 28.9), C 49.3 (24.2 to 78.1), D 24.7 (17.3 to 34.5); between groups: A-C 33.4 (10.2 to 63.0), A-D 11.4 (7.3 to 20.7), C-D 35.8 (18.5 to 63.0)
  whales as at minute 50, earliest lag of an answer at the fixed point, s: C after A 41.2 (10.9 to 80.1), D after A 12.6 (2.6 to 27.8), A after C 3.7 (1.8 to 10.9), D after C 12.6 (7.3 to 23.2), A after D 2.3 (0.9 to 12.2), C after D 40.4 (13.7 to 76.7)
  whales as at minute 100, earliest lag of an answer at the fixed point, s: C after A 40.8 (8.0 to 79.6), D after A 12.7 (4.2 to 26.6), A after C 2.6 (1.9 to 5.5), D after C 9.8 (6.8 to 17.6), A after D 1.5 (0.2 to 10.3), C after D 36.6 (9.3 to 74.2)
== Where they were, for heading errors of 5 deg and swimming at 1.2 m/s per axis: median (95%)
  minute 48, km from the array: A 23.5 (13.4 to 40.3), C 48.0 (19.5 to 79.4), D 34.6 (22.2 to 53.5); between groups: A-C 32.3 (13.3 to 62.5), A-D 15.7 (8.2 to 34.1), C-D 42.4 (23.7 to 66.6)
  minute 63, km from the array: A 21.7 (12.5 to 38.0), C 47.2 (19.1 to 77.8), D 33.0 (21.5 to 50.9); between groups: A-C 31.4 (11.7 to 61.5), A-D 15.3 (8.2 to 33.3), C-D 39.8 (22.2 to 63.8)
  minute 100, km from the array: A 19.5 (10.9 to 36.2), C 47.8 (19.1 to 77.2), D 30.5 (19.6 to 47.3); between groups: A-C 30.1 (7.9 to 60.5), A-D 15.0 (8.4 to 32.5), C-D 33.7 (17.7 to 59.1)
  whales as at minute 50, earliest lag of an answer at the fixed point, s: C after A 36.9 (6.5 to 77.8), D after A 16.9 (2.2 to 42.7), A after C 4.9 (2.0 to 17.2), D after C 17.2 (9.2 to 40.2), A after D 2.5 (0.9 to 19.5), C after D 35.2 (8.6 to 72.6)
  whales as at minute 100, earliest lag of an answer at the fixed point, s: C after A 36.4 (2.8 to 76.3), D after A 17.2 (4.0 to 41.8), A after C 2.7 (1.9 to 9.7), D after C 12.5 (7.5 to 31.5), A after D 1.4 (0.1 to 15.3), C after D 30.2 (4.2 to 67.5)
== Pairs 20 to 60 s apart, and how many to expect 0.15 to 1 s apart if nothing links them
  1.5 to 4.0 deg between the callers: 685, 15
  4.0 to 8.0 deg between the callers: 465, 10
  8.0 to 15.0 deg between the callers: 311, 7
  15.0 to 180.0 deg between the callers: 2548, 54
  the ship's way changes arrivals from A by +0.1, +0.9, +1.1, +2.3 s at minutes 40, 63, 92, 110
  the ship's way changes arrivals from C by +1.1, +0.5, +0.1, +0.3 s at minutes 40, 63, 92, 110
  the ship's way changes arrivals from D by -0.5, +0.9, +1.4, +3.8 s at minutes 40, 63, 92, 110
== Question 1, answers at any lag up to 40 s: 240 counts, by chance 8.3 each; the largest of a day without answers exceeds z 3.88 once in 20
  if 10% of all codas answered another group, the scan would notice in 0.60
  if 20% of all codas answered another group, the scan would notice in 0.99
  if 30% of all codas answered another group, the scan would notice in 1.00
== Question 2, the control: groups shifted against each other 400 times give a ratio of 0.986, spread of its logarithm 0.136
  a true ratio of 1.45 would lie above 1 in 0.78 of such days
  a true ratio of 1.9 would lie above 1 in 1.00 of such days
```

**Passed.** The lower limit of every range is above 5 km (smallest 10.7 km, group A at minute 100). Shifted groups give a ratio near 1, and a true ratio of 1.9 would be seen.

## Spectra and pulse intervals

`python3 -I experiments/far_groups.py "$D" --audio`

```text
== Pulse interval of the clicks (ms; how far it stands out), by group and leg
  A  leg 1: 4.04 (4.0); leg 2: 3.92 (3.9); leg 3: 2.44 (1.4); leg 4: 4.06 (2.8); leg 5a: 4.04 (5.7); leg 5b: 4.12 (4.9); leg 5c: 4.12 (3.4)
  C  leg 1: 4.30 (6.4); leg 2: 4.10 (2.6); leg 3: 2.08 (3.4); leg 4: 3.92 (2.3); leg 5a: 4.80 (2.4); leg 5b: 5.08 (2.4)
  D  leg 1: 3.64 (5.7); leg 2: 3.92 (2.0); leg 4: 3.74 (1.8); leg 5a: 3.72 (1.9); leg 5c: 3.54 (14.9)
== Mean click spectrum, dB relative to 3-4.5 kHz, in kHz bands 2-3, 3-4.5, 4.5-6.5, 6.5-9, 9-12, 12-16
  19 July, group A: 271 clicks, -2.7, 0.0, -4.4, -10.8, -18.9, -30.7
  19 July, group C: 291 clicks, -2.2, 0.0, -6.2, -17.6, nan, nan
  19 July, group D: 415 clicks, 0.9, 0.0, -3.4, -14.2, nan, nan
  1706-53: 166 clicks, -5.3, 0.0, -3.0, -6.1, -11.3, -19.6
  1706-121: 102 clicks, -6.3, 0.0, 1.7, 1.2, -7.5, -15.7
  1706-291: 144 clicks, 0.9, 0.0, 0.5, -4.6, -10.4, -14.6
  absorption in dB per km: 2.4 kHz 0.17, 3.7 kHz 0.24, 5.4 kHz 0.34, 7.6 kHz 0.48, 10.4 kHz 0.72, 13.9 kHz 1.10
  group A: km more water than the other recordings, from 6.5-9, 9-12 and 12-16 kHz: 32, 19, 17
  group C: km more water than the other recordings, from 6.5-9, 9-12 and 12-16 kHz: 60, nan, nan
  group D: km more water than the other recordings, from 6.5-9, 9-12 and 12-16 kHz: 46, nan, nan
```

- **Species.** Repeated pulses 3.5–5 ms apart are what sperm whale heads produce. Where the pulse stands out clearly (4 or more), group A keeps 4.04–4.12 ms on legs 1, 5a and 5b.
- **Distance.** The highs that seawater absorbs are missing, more so for D and C than for A. That is the order the bearings give. The kilometres assume that all recordings share one source spectrum and that the sea surface takes no highs, so read them as a rough size only.

## NOAA's own log

Rows of the sheet `1706_OdontocetesDetections` in [NOAA's workbook](https://storage.googleapis.com/noaa-pifsc-bioacoustic/metadata/DCLDE2020%20DetectionData.xlsx) (SHA-256 `ab8d868a0ba0c9f9485bf46f5d6c12d98cfba4ef405680c3b5ecbb4c6e43895c`) that start between 22:00 and 05:00 UTC. Species 46 is the sperm whale. Distances are in m, found on board by crossing bearings, angles in degrees from straight ahead.

```text
AcousticDetectionNumber, DetectionTimeStart_UTC, DetectionTimeEnd_UTC, FirstAngle, FirstDistance, BeamDistance, DetectionDistance, Species1ID
58, 2017-07-18 22:16:03, 2017-07-18 23:07:20, 55, NA, NA, NA, 46
59, 2017-07-18 23:58:16, 2017-07-19 00:47:00, 53, 728, 574, 728, 15
60, 2017-07-19 00:19:34, 2017-07-19 01:03:00, 35, 10689, NA, 10722, 46
61, 2017-07-19 01:06:37, 2017-07-19 01:26:24, 27, NA, NA, NA, 32
62, 2017-07-19 01:22:03, 2017-07-19 01:55:00, 59, 18831, 16163, 18831, 46
63, 2017-07-19 04:21:45, 2017-07-19 04:32:32, 22, 5812, 3083, 5812, 46
```

The log does not say which group a distance belongs to.

## Hidden codas

`python3 -I experiments/far_groups.py "$D" --plant 14 --procs 10`

```text
== Codas hidden in 43 minutes: of the pairs with a real call at least 15 degrees away, the table keeps
  0.886 of 273 within (0.15, 1.0) s and 0.945 of 1229 within (3.0, 10.0) s; near over local 0.938 (error 0.024)
```

## Wiring

`python3 -I experiments/array_codas.py "$D" --calibrate` measures how the delay across a neighbouring pair of hydrophones relates to the delay to a distant one. For 19 July the twelve combinations agreed with the positions in NOAA's workbook within 1.2%, for example 37.96 measured and 38.08 expected for hydrophones 4 and 5 with 3.

## Scored run

`python3 -I experiments/far_groups.py "$D"`, once, from 04:24:23 to 04:24:42 UTC. It first prints the gate again, with the same output as above.

```text
== Question 1: does a group start codas at some fixed lag after another group's?
  legs 1-4, C after D, 8-10 s: 12 against 3.9 by chance, z +3.67
  legs 1-4, D after A, 16-18 s: 43 against 22.0 by chance, z +3.62
  legs 1-4, C after A, 36-38 s: 27 against 12.7 by chance, z +3.20
  legs 1-4, A after D, 6-8 s: 38 against 21.7 by chance, z +2.88
  legs 1-4, C after A, 30-32 s: 25 against 12.8 by chance, z +2.69
  p of the largest among all 240 counts: 0.0810; earliest possible lag there 8.6 s
READING 1: no answers found
== Question 2, the control: calls at least 15 degrees apart, as heard at the array
  pairs 0.15 to 1 s apart 61, 3 to 10 s apart 529
  ratio as counted 0.9496 (0.7541 to 1.1959); J, allowing for lost close pairs 1.0124 (0.7996 to 1.2818)
  the same on the tags of 2014-2016, wearer and another whale: 537, 3104: ratio 1.4247 (1.2610 to 1.6098)
  tags over far groups 1.4073 (1.0789 to 1.8356)
READING 2: joining needs whales near enough to react
== Reported, never in a reading
  1.5 to 4.0 deg between the callers: J 0.7910 (0.5535 to 1.1303)
  4.0 to 8.0 deg between the callers: J 1.1081 (0.5627 to 2.1821)
  8.0 to 15.0 deg between the callers: J 1.5051 (1.0319 to 2.1953)
  at least 30 deg: J 0.9617 (0.8074 to 1.1456)
  before minute 80: J 0.9276 (0.7408 to 1.1615)
  after minute 80: J 1.2954 (0.7085 to 2.3684)
  bouts, 3-10 s over 20-60 s: far groups 1.1864 (0.9843 to 1.4300); tags 1.4929 (1.2927 to 1.7241)
  far groups, pairs by lag over the 3-10 s level: 0-0.15 s 0.71, 0.15-1 s 0.95, 1-2 s 0.81, 2-3 s 1.07, 3-5 s 1.03, 5-10 s 0.99, 10-20 s 0.97, 20-40 s 0.91
  tags, pairs by lag over the 3-10 s level: 0-0.15 s 2.80, 0.15-1 s 1.42, 1-2 s 0.42, 2-3 s 0.38, 3-5 s 1.35, 5-10 s 0.86, 10-20 s 0.81, 20-40 s 0.72
```

S19A's `Date` column spells three dates in two ways, so this run left out 17 "dates" instead of 14. The recount below uses real dates. Its slightly wider intervals for the tags are the ones to quote.

## Independent recount

`python3 -I experiments/far_groups_check.py "$D"`, by a separate agent (OpenAI GPT-6.2) that read only the plan, the two tables and S19A. J "as counted" is before the correction for lost close pairs, and so are its side rows.

```text
Current (east,north)=-0.366916,+0.052968 m/s; fit minutes=52
Array at minute 50: east=-29191.899 m north=7930.956 m relative to first GPS knot; heading=307.106°
Kept 895 codas; straight 626
Leg 1: A=106@250.230° C=9@207.956° D=19@267.435°
Leg 2: A=60@238.899° C=10@206.054° D=16@261.136°
Leg 3: A=15@240.625° C=4@201.697°
Leg 4: A=45@231.399° C=14@201.243° D=21@257.367°
Leg 5a: A=43@226.246° C=36@200.885° D=13@242.764°
Leg 5b: A=44@221.413° C=11@198.393°
Leg 5c: A=37@209.088° D=4@233.473°
Test 1 fixed-point correction=-0.531362…+4.229187s shifts=10000 seed=1090
  lag lower edges: 0.15 2 4 6 8 10 12 14 16 18 20 22 24 26 28 30 32 34 36 38
  1–4 A→C: 15 10 18 14 15 19 15 17 16 15 22 18 15 24 18 25 14 14 27 11
  1–4 A→D: 22 26 27 31 27 30 29 30 43 26 37 26 36 25 28 30 21 23 26 22
  1–4 C→A: 16 21 24 21 15 12 14 16 16 17 9 13 15 15 16 5 8 16 14 13
  1–4 C→D: 3 2 3 3 3 2 1 2 2 1 2 2 1 4 0 1 4 1 1 0
  1–4 D→A: 25 29 23 38 21 25 34 34 26 27 27 23 29 23 21 30 26 29 23 25
  1–4 D→C: 5 4 6 5 12 5 7 4 8 5 9 5 6 5 6 4 5 7 3 8
  5a–5c A→C: 8 9 5 6 8 9 9 9 5 6 7 11 5 9 10 6 10 7 12 4
  5a–5c A→D: 4 3 4 3 4 4 3 5 2 2 5 4 3 3 4 2 2 3 3 1
  5a–5c C→A: 6 8 6 5 4 9 7 6 5 5 5 7 2 8 3 7 4 6 7 8
  5a–5c C→D: 3 1 1 4 1 2 1 3 2 3 2 2 1 3 1 3 2 3 2 3
  5a–5c D→A: 2 5 3 4 4 1 6 3 4 3 4 3 4 3 5 5 2 4 3 5
  5a–5c D→C: 2 2 1 5 2 4 3 3 3 4 3 4 4 4 2 3 1 2 1 2
  five largest standardised counts:
    1–4 D→C 8–10s count=12 null_mean=3.9229 z=+3.720643
    1–4 A→D 16–18s count=43 null_mean=22.0076 z=+3.591277
    1–4 A→C 36–38s count=27 null_mean=12.7450 z=+3.143884
    1–4 D→A 6–8s count=38 null_mean=21.6557 z=+2.859723
    1–4 C→A 4–6s count=24 null_mean=12.7309 z=+2.641366
  five largest raw counts:
    1–4 A→D 16–18s count=43 null_mean=22.0076 z=+3.591277
    1–4 D→A 6–8s count=38 null_mean=21.6557 z=+2.859723
    1–4 A→D 20–22s count=37 null_mean=21.8712 z=+2.600832
    1–4 A→D 24–26s count=36 null_mean=21.5839 z=+2.508193
    1–4 D→A 12–14s count=34 null_mean=21.5537 z=+2.230265
Test 1 p=0.0699; winning bin: 1–4 D→C 8–10s count=12 null_mean=3.9229 z=+3.720643
Reading 1: No answers found
  Comparison with the distance is left to the main script.
Array ≥15°: near=61 local=529 blocks=29 J=0.949627 log_SE=0.117646 CI=[0.754069, 1.195902]
Array ≥15° corrected /0.938 (SE 0.024): J=1.012396 log_SE=0.120396 CI=[0.799590, 1.281840]
Tags: near=537 local=3104 blocks=14 J=1.424727 log_SE=0.072317 CI=[1.236443, 1.641683]
Tags / corrected array=1.407282 log_SE=0.140446 CI=[1.068640, 1.853238]
Reading 2: Joining needs whales near enough to react
Array 1.5–4°: near=10 local=111 blocks=25 J=0.741918 log_SE=0.180315 CI=[0.521037, 1.056437]
Array 4–8°: near=13 local=103 blocks=16 J=1.039406 log_SE=0.344782 CI=[0.528812, 2.043005]
Array 8–15°: near=12 local=70 blocks=15 J=1.411765 log_SE=0.190878 CI=[0.971143, 2.052302]
Array ≥30°: near=31 local=283 blocks=21 J=0.902099 log_SE=0.085525 CI=[0.762877, 1.066730]
Array before minute 80: near=43 local=407 blocks=19 J=0.870068 log_SE=0.111839 CI=[0.698801, 1.083310]
Array after minute 80: near=18 local=122 blocks=10 J=1.215043 log_SE=0.306798 CI=[0.665947, 2.216888]
Array ≥15° level 3–10 / 20–60: 1.188230 (529/2544 pairs)
  0–0.15s pairs=8 relative_to_3–10=0.705734
  0.15–1s pairs=61 relative_to_3–10=0.949627
  1–2s pairs=61 relative_to_3–10=0.807183
  2–3s pairs=80 relative_to_3–10=1.058601
  3–5s pairs=155 relative_to_3–10=1.025520
  5–10s pairs=374 relative_to_3–10=0.989792
  10–20s pairs=729 relative_to_3–10=0.964650
  20–40s pairs=1373 relative_to_3–10=0.908412
Tags level 3–10 / 20–60: 1.492900 (3104/11881 pairs)
  0–0.15s pairs=186 relative_to_3–10=2.796392
  0.15–1s pairs=537 relative_to_3–10=1.424727
  1–2s pairs=185 relative_to_3–10=0.417204
  2–3s pairs=168 relative_to_3–10=0.378866
  3–5s pairs=1193 relative_to_3–10=1.345200
  5–10s pairs=1911 relative_to_3–10=0.861920
  10–20s pairs=3613 relative_to_3–10=0.814787
  20–40s pairs=6404 relative_to_3–10=0.722101
```

It reported these choices where the plan left room. None changes a reading.
- Its own robust fit gives a current of 0.37 m/s west and 0.05 north. With ours, p is 0.0712.
- Wrapping shifted calls around a leg gives p 0.0637 instead of 0.0699.
- The jackknife over all 29 blocks with a far pair, or only the 21 with a near or local pair, gives the same J with limits 0.7996 to 1.2818 or 0.8008 to 1.2799.

## Post hoc

`python3 -I experiments/far_groups_posthoc.py`, written after scoring. The lines from "earliest answer" on were added after the reviews. The plan says that no reaction between these groups can arrive within a second. That is wrong for two orders: A after D on every leg, and A after C on legs 5a and 5b. The gate above shows only the first (0.9 s at minute 50, 0.2 s at minute 100). It gives the lags at a fixed point, where the array was at minute 50, but the control counts pairs at the moving array. Only the 34 and 294 pairs of the last line rule out a reaction within a second.

```text
groups that call at random: pairs over shifted pairs 1.089, p <= 0.05 in 0.067 of 300 days
each pair of groups against its own average: largest D after A, 16-18 s, 43 codas, z +2.59, p 0.6179
legs 1-4, codas at all lags up to 40 s over the shifted ones: C after A 1.34, D after A 1.31, A after C 1.24, D after C 0.67, A after D 1.25, C after D 1.50
legs 5a-5c, codas at all lags up to 40 s over the shifted ones: C after A 0.99, D after A 1.08, A after C 0.85, D after C 0.91, A after D 1.34, C after D 1.14
earliest answer of C to A at the array, lower 2.5% limit over a leg, s: leg 1 6.07, leg 2 6.29, leg 3 6.60, leg 4 5.30, leg 5a 4.07, leg 5b 3.64
earliest answer of D to A at the array, lower 2.5% limit over a leg, s: leg 1 2.39, leg 2 2.19, leg 4 2.29, leg 5a 3.10, leg 5c 2.35
earliest answer of A to C at the array, lower 2.5% limit over a leg, s: leg 1 2.39, leg 2 1.71, leg 3 1.30, leg 4 1.30, leg 5a 0.78, leg 5b 0.20
earliest answer of D to C at the array, lower 2.5% limit over a leg, s: leg 1 8.34, leg 2 7.17, leg 4 6.45, leg 5a 4.97
earliest answer of A to D at the array, lower 2.5% limit over a leg, s: leg 1 0.34, leg 2 0.70, leg 4 0.48, leg 5a 0.40, leg 5c 0.87
earliest answer of C to D at the array, lower 2.5% limit over a leg, s: leg 1 7.87, leg 2 8.31, leg 4 7.00, leg 5a 5.93
orders with an answer possible within a second, among pairs up to 10 s apart: A after C on leg 5a, A after C on leg 5b, A after D on leg 1, A after D on leg 2, A after D on leg 4, A after D on leg 5a
control between A, C and D: 48 pairs within a second, 405 at 3-10 s, J 1.0405 (0.7842 to 1.3808); tags over it 1.3692 (0.9978 to 1.8788)
control between A, C and D without A after D: 37 pairs within a second, 315 at 3-10 s, J 1.0313 (0.8140 to 1.3066); tags over it 1.3815 (1.0485 to 1.8204)
control between A, C and D without any order that allows an answer within a second: 34 pairs within a second, 294 at 3-10 s, J 1.0153 (0.7998 to 1.2889); tags over it 1.4032 (1.0632 to 1.8520)
```

## The single clicks of the scored legs

`python3 -I experiments/far_groups_clicks.py`, added at the maintainer's request after review, so that the coda table can be checked without downloading 10 GB. [far-groups-clicks.csv](far-groups-clicks.csv) lists every click the instrument found from 00:36:46 to 01:08:46 and from 01:24:46 to 01:57:46 UTC, other species included, with the name of NOAA's file. The SHA-256 of each file is in [far-groups.sha256](far-groups.sha256). The script puts the codas together again from these clicks and compares them with the committed coda table.

```text
12641 clicks in 65 files, all in the manifest: True
995 runs of the coda table begin on the legs, 995 rebuilt from the clicks
identical: start, end 995, clicks, kind, stray 995, delay 995, gaps 995
```

SHA-256: `far-groups-clicks.csv` `daa20e10f06c6e0fc18a4d2767b7992ccfe92fd93da5bd8c390f18fc8f444f39`, `far-groups-codas.csv` `826b24fde0244b9e4bc4c07f80227a5f502defa029cb77f2ea3e5c84cc825d60`.

## Push times (fork activity log)

```text
2026-12-22T04:15:47Z branch_creation d80f4702
2026-12-22T04:24:15Z push 2b39d52d
```

The first push held the instrument and the two tables. The second held the plan, the analysis and everything above "Scored run".
