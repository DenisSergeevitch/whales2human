# Faint groups: score and post hoc seed check

Scored once after the [gate](faint-groups-gate.md) and the [readings](faint-groups-readings.md) were pushed (bdbd632). The first block is `faint_groups.py --score` from "== Score" on. The second is the score section of the independent `faint_groups_check.py --score`, which matches every number it prints. The second implementation does not compute the unused pulse-structure secondary or the annotated-only baselines; its author computed the baselines separately and they matched. The last block is a post hoc check added after scoring, `faint_groups.py --seeds`.

First implementation:

```text
== Score
  delayed copy: 0-2 s 0, 2-4 s 0, no position 0
  buzz-like: 0-2 s 1, 2-4 s 1, no position 2
  slow train: 0-2 s 0, 2-4 s 0, no position 1
  possible coda: 0-2 s 7, 2-4 s 1, no position 28
  all: 0-2 s 8, 2-4 s 2, no position 31
cases at 0-2 s and 2-4 s: clip, first click s, clicks, median ICI s, class, position, pulse structure
  sw140a_Coda_3 44.4740 3 0.3859 possible coda 0-2 no
  sw140a_Coda_15 36.1077 6 0.4011 possible coda 0-2 no
  sw140a_Coda_15 40.5997 7 0.3970 possible coda 0-2 no
  sw140a_Coda_15 122.2326 6 0.4206 possible coda 0-2 no
  sw140b_Coda_27 439.2064 4 0.0465 buzz-like 2-4 no
  sw140b_Coda_27 451.0972 6 0.2802 possible coda 0-2 no
  sw140b_Coda_27 470.1663 8 0.1549 possible coda 0-2 no
  sw143a_Coda_2 148.7781 8 0.1462 possible coda 2-4 yes
  sw143a_Coda_7 79.7246 5 0.0521 possible coda 0-2 no
  sw143a_Coda_7 86.7422 3 0.0446 buzz-like 0-2 no
T-124 statistic, annotated codas only: O 28, E 44.501000, O/E 0.629199; recording bootstrap 20000 draws 0.362304 to 0.878054 (2,000 draws 0.350004 to 0.889438)
PRIMARY: possible codas added: O 34, E 47.162000, O/E 0.720919; recording bootstrap 20000 draws 0.452651 to 0.994722 (2,000 draws 0.434579 to 0.998573)
secondary: every candidate added: O 35, E 47.899000, O/E 0.730704; recording bootstrap 20000 draws 0.458316 to 0.998901 (2,000 draws 0.436855 to 1.000125)
secondary: possible codas with pulse structure added (pulse result not used): O 28, E 43.822000, O/E 0.638948; recording bootstrap 20000 draws 0.365898 to 0.893481 (2,000 draws 0.351105 to 0.899692)
  T-738 frozen model, annotated codas only: O 31, E_own 39.769790, HR 0.676369 (clip jackknife 0.430143 to 1.063541)
  secondary: T-738 frozen model, possible codas added: O 35, E_own 42.985496, HR 0.736462 (clip jackknife 0.477393 to 1.136120)
baseline upper end 0.878054; primary upper end 0.994722; recovery 0.865217
DECISION: faint groups do not explain the 2018 shortage
```

Second implementation (score section):

```text
delayed copy: 0–2 s=0, 2–4 s=0, no position=0
buzz-like: 0–2 s=1, 2–4 s=1, no position=2
slow train: 0–2 s=0, 2–4 s=0, no position=1
possible coda: 0–2 s=7, 2–4 s=1, no position=28
primary possible codas: O=34 E=47.162000 O/E=0.720919; 2000 draws [0.434579, 0.998573]; 20000 draws [0.452651, 0.994722]
all candidates: O=35 E=47.899000 O/E=0.730704; 2000 draws [0.436855, 1.000125]; 20000 draws [0.458316, 0.998901]
possible codas with pulse structure: not used (faint recall below 0.700000)
  T-738 plus possible codas: O 35, E_own 42.985496, HR 0.736462 (clip jackknife 0.477393 to 1.136120)
Decision: faint groups do not explain the 2018 shortage
```

Post hoc, after scoring (`--seeds`):

```text
POST HOC annotated only, shuffle seed varied: O/E 0.629199, 0.626552, 0.625754, 0.628536, 0.626048, 0.623830, 0.631698, 0.633843, 0.630247, 0.630134
   upper ends 0.878054, 0.875509, 0.874572, 0.877754, 0.872768, 0.869439, 0.877963, 0.883321, 0.878609, 0.878151; below 1 in 10 of 10
POST HOC annotated only, bootstrap seed varied: O/E 0.629199, 0.629199, 0.629199, 0.629199, 0.629199, 0.629199, 0.629199, 0.629199, 0.629199, 0.629199
   upper ends 0.878054, 0.879701, 0.874381, 0.879221, 0.872667, 0.881583, 0.882695, 0.881187, 0.878735, 0.877379; below 1 in 10 of 10
POST HOC possible codas added, shuffle seed varied: O/E 0.720919, 0.718391, 0.723066, 0.718679, 0.723512, 0.721761, 0.721838, 0.721179, 0.721409, 0.719211
   upper ends 0.994722, 0.996489, 0.998328, 0.993508, 0.993860, 0.996048, 0.992763, 0.993334, 0.993388, 0.991795; below 1 in 10 of 10
POST HOC possible codas added, bootstrap seed varied: O/E 0.720919, 0.720919, 0.720919, 0.720919, 0.720919, 0.720919, 0.720919, 0.720919, 0.720919, 0.720919
   upper ends 0.994722, 0.994616, 0.992565, 1.001678, 0.989413, 0.998569, 0.996292, 0.994777, 0.995749, 0.993494; below 1 in 9 of 10
```

Addendum, after scoring (`--paired`, rule in [faint-groups-paired-plan.md](faint-groups-paired-plan.md), fixed before `sw140b_Coda_19.flac` was read; output lines labelled ADDENDUM after a review, numbers unchanged):

```text
ADDENDUM sw140a_Coda_15 / sw140b_Coda_19: 9 shared codas, shift 1.190450 s, overlap 2.224 to 153.871 s; sw140b threshold 0.069716 (alignment offset 0 assumed), picks 185
ADDENDUM units: first click s, clicks, position, best count, heard on both tags
  12.1428 3 None 0 no
  14.9554 4 None 0 no
  23.5002 3 None 0 no
  36.1077 6 0-2 0 no
  40.5997 7 0-2 0 no
  51.9874 3 None 0 no
  102.2631 5 None 0 no
  107.4860 5 None 0 no
  122.2326 6 0-2 0 no
  148.8877 5 None 0 no
ADDENDUM units heard 0/10; positive control 4/8 (0.500000); negative control 0/30 (0.000000)
ADDENDUM 0-2 s group at 36.1077: not informative
ADDENDUM 0-2 s group at 40.5997: not informative
ADDENDUM 0-2 s group at 122.2326: not informative
ADDENDUM, EXPLORATORY: possible codas minus one-tag-only groups: O 34, E 47.162000, O/E 0.720919; recording bootstrap 20000 draws 0.452651 to 0.994722 (2,000 draws 0.434579 to 0.998573)
```
