# T-1315 · Recorded outputs

[Plan](hidden-beat-plan.md) · [Scorer](hidden_beat.py)

## Gate, before the plan was frozen

`python3 -I experiments/hidden_beat.py "$D" --gate --procs 4`, on [GitHub's Linux machine](https://github.com/lemonleks/whales2human/actions/runs/51054699096), 12:14 to 12:31 UTC, 22 December 2026. It shows nothing about the near codas but their number.

```text
== On the wearer's beat
  S19A: hidden codas of the wearer 672 of 1128 (60%); far codas 15 of 525 (2.9%); near codas to be looked at: 207
  S04: hidden codas of the wearer 92 of 214 (43%); far codas 3 of 41 (7.3%); near codas to be looked at: 38
== Simulated recordings with 30% joins, median (5-95%): near codas on the beat; starts after near codas
  S19A,  0.0% wrong labels: 1% (0-2); 1.20 (0.92-1.47)
  S19A,  1.9% wrong labels: 9% (6-11); 0.96 (0.75-1.17)
  S19A,  3.9% wrong labels: 13% (10-16); 0.80 (0.60-1.01)
  S19A,  5.9% wrong labels: 15% (12-19); 0.69 (0.51-0.87)
  S19A,  7.9% wrong labels: 17% (14-20); 0.59 (0.45-0.78)
  S19A,  9.5% wrong labels: 17% (14-21); 0.53 (0.42-0.70)
  S19A, 11.6% wrong labels: 17% (14-20); 0.47 (0.36-0.61)
  S19A, 13.7% wrong labels: 16% (13-19); 0.40 (0.30-0.54)
  S19A, 17.8% wrong labels: 14% (11-17); 0.31 (0.22-0.42)
  S19A, 21.1% wrong labels: 12% (10-15); 0.25 (0.17-0.34)
  S19A, 22.3% wrong labels: 11% (9-14); 0.22 (0.15-0.31)
  S04,  0.0% wrong labels: 5% (0-11); 0.90 (0.62-1.42)
  S04,  2.1% wrong labels: 9% (2-16); 0.82 (0.55-1.23)
  S04,  3.7% wrong labels: 10% (3-18); 0.80 (0.52-1.14)
  S04,  5.8% wrong labels: 13% (5-22); 0.72 (0.47-1.07)
  S04,  7.9% wrong labels: 15% (7-23); 0.66 (0.43-0.98)
  S04, 10.4% wrong labels: 17% (9-25); 0.61 (0.37-0.94)
  S04, 12.4% wrong labels: 16% (9-24); 0.59 (0.38-0.87)
  S04, 14.9% wrong labels: 17% (9-27); 0.53 (0.33-0.81)
  S04, 19.9% wrong labels: 17% (9-26); 0.48 (0.30-0.73)
  S04, 24.9% wrong labels: 16% (9-25); 0.42 (0.25-0.65)
  S04, 29.9% wrong labels: 15% (7-23); 0.37 (0.21-0.59)
  S19A, makes 1.00 of its starts after near codas, the rest lost: 1% (0-2); 1.17 (0.94-1.45)
  S19A, makes 0.80 of its starts after near codas, the rest lost: 3% (1-4); 0.87 (0.64-1.13)
  S19A, makes 0.65 of its starts after near codas, the rest lost: 3% (2-5); 0.67 (0.53-0.87)
  S19A, makes 0.50 of its starts after near codas, the rest lost: 4% (2-6); 0.52 (0.36-0.68)
  S19A, makes 0.35 of its starts after near codas, the rest lost: 4% (3-6); 0.36 (0.25-0.46)
  S19A, makes 0.20 of its starts after near codas, the rest lost: 5% (3-7); 0.20 (0.13-0.29)
  S19A, makes 1.00 of its starts after near codas, the rest returns: 1% (0-2); 1.15 (0.92-1.45)
  S19A, makes 0.80 of its starts after near codas, the rest returns: 2% (1-4); 0.85 (0.67-1.10)
  S19A, makes 0.65 of its starts after near codas, the rest returns: 3% (2-5); 0.68 (0.53-0.87)
  S19A, makes 0.50 of its starts after near codas, the rest returns: 4% (2-6); 0.51 (0.39-0.67)
  S19A, makes 0.35 of its starts after near codas, the rest returns: 5% (3-7); 0.36 (0.26-0.48)
  S19A, makes 0.20 of its starts after near codas, the rest returns: 5% (3-7); 0.24 (0.17-0.32)
  S04, makes 1.00 of its starts after near codas, the rest lost: 5% (2-11); 0.90 (0.60-1.25)
  S04, makes 0.80 of its starts after near codas, the rest lost: 7% (2-14); 0.70 (0.43-1.05)
  S04, makes 0.65 of its starts after near codas, the rest lost: 8% (2-15); 0.58 (0.36-0.88)
  S04, makes 0.50 of its starts after near codas, the rest lost: 9% (3-16); 0.44 (0.24-0.66)
  S04, makes 0.35 of its starts after near codas, the rest lost: 10% (3-18); 0.34 (0.20-0.54)
  S04, makes 0.20 of its starts after near codas, the rest lost: 11% (4-19); 0.21 (0.12-0.37)
  S04, makes 1.00 of its starts after near codas, the rest returns: 5% (0-11); 0.89 (0.56-1.25)
  S04, makes 0.80 of its starts after near codas, the rest returns: 7% (2-14); 0.68 (0.44-1.05)
  S04, makes 0.65 of its starts after near codas, the rest returns: 8% (2-16); 0.54 (0.34-0.89)
  S04, makes 0.50 of its starts after near codas, the rest returns: 9% (3-16); 0.43 (0.25-0.67)
  S04, makes 0.35 of its starts after near codas, the rest returns: 11% (5-18); 0.32 (0.19-0.50)
  S04, makes 0.20 of its starts after near codas, the rest returns: 11% (5-18); 0.22 (0.12-0.35)
== How often each reading comes out, by what is true in the recordings: not separable; only wrong labels fit; only holding back fits; neither fits
  S19A, 5% wrong labels, 31% joins: 0.00; 1.00; 0.00; 0.00
  S19A, 5% wrong labels, 39% joins: 0.00; 1.00; 0.00; 0.00
  S19A, 10% wrong labels, 31% joins: 0.00; 0.99; 0.00; 0.01
  S19A, 10% wrong labels, 39% joins: 0.00; 1.00; 0.00; 0.00
  S19A, 20% wrong labels, 31% joins: 0.00; 0.93; 0.00; 0.07
  S19A, 20% wrong labels, 39% joins: 0.00; 0.94; 0.00; 0.06
  S19A, makes 0.65 after near codas, the rest lost, 31% joins: 0.04; 0.04; 0.89; 0.04
  S19A, makes 0.65 after near codas, the rest lost, 39% joins: 0.03; 0.03; 0.92; 0.04
  S19A, makes 0.5 after near codas, the rest lost, 31% joins: 0.00; 0.00; 0.96; 0.04
  S19A, makes 0.5 after near codas, the rest lost, 39% joins: 0.00; 0.00; 0.96; 0.04
  S19A, makes 0.35 after near codas, the rest lost, 31% joins: 0.00; 0.00; 0.96; 0.04
  S19A, makes 0.35 after near codas, the rest lost, 39% joins: 0.00; 0.00; 0.99; 0.01
  S19A, makes 0.65 after near codas, the rest returns, 31% joins: 0.04; 0.01; 0.92; 0.03
  S19A, makes 0.65 after near codas, the rest returns, 39% joins: 0.03; 0.02; 0.93; 0.02
  S19A, makes 0.5 after near codas, the rest returns, 31% joins: 0.00; 0.00; 0.92; 0.09
  S19A, makes 0.5 after near codas, the rest returns, 39% joins: 0.00; 0.00; 0.95; 0.05
  S19A, makes 0.35 after near codas, the rest returns, 31% joins: 0.00; 0.00; 0.91; 0.09
  S19A, makes 0.35 after near codas, the rest returns, 39% joins: 0.00; 0.00; 0.94; 0.07
  S19A, makes 0.65 after near codas, the rest lost, and 5% wrong labels, 31% joins: 0.00; 0.97; 0.00; 0.03
  S19A, makes 0.65 after near codas, the rest lost, and 5% wrong labels, 39% joins: 0.00; 0.71; 0.00; 0.28
  S04, 5% wrong labels, 31% joins: 0.61; 0.38; 0.01; 0.00
  S04, 5% wrong labels, 39% joins: 0.56; 0.40; 0.04; 0.00
  S04, 10% wrong labels, 31% joins: 0.34; 0.65; 0.01; 0.00
  S04, 10% wrong labels, 39% joins: 0.35; 0.62; 0.03; 0.01
  S04, 20% wrong labels, 31% joins: 0.32; 0.60; 0.05; 0.03
  S04, 20% wrong labels, 39% joins: 0.29; 0.61; 0.05; 0.05
  S04, makes 0.65 after near codas, the rest lost, 31% joins: 0.68; 0.04; 0.28; 0.01
  S04, makes 0.65 after near codas, the rest lost, 39% joins: 0.64; 0.04; 0.33; 0.00
  S04, makes 0.5 after near codas, the rest lost, 31% joins: 0.46; 0.04; 0.49; 0.01
  S04, makes 0.5 after near codas, the rest lost, 39% joins: 0.36; 0.04; 0.58; 0.03
  S04, makes 0.35 after near codas, the rest lost, 31% joins: 0.14; 0.03; 0.78; 0.05
  S04, makes 0.35 after near codas, the rest lost, 39% joins: 0.09; 0.03; 0.89; 0.01
  S04, makes 0.65 after near codas, the rest returns, 31% joins: 0.64; 0.05; 0.31; 0.00
  S04, makes 0.65 after near codas, the rest returns, 39% joins: 0.65; 0.04; 0.32; 0.00
  S04, makes 0.5 after near codas, the rest returns, 31% joins: 0.39; 0.04; 0.57; 0.00
  S04, makes 0.5 after near codas, the rest returns, 39% joins: 0.29; 0.06; 0.65; 0.01
  S04, makes 0.35 after near codas, the rest returns, 31% joins: 0.17; 0.03; 0.78; 0.03
  S04, makes 0.35 after near codas, the rest returns, 39% joins: 0.12; 0.04; 0.81; 0.03
  S04, makes 0.65 after near codas, the rest lost, and 5% wrong labels, 31% joins: 0.48; 0.32; 0.18; 0.01
  S04, makes 0.65 after near codas, the rest lost, and 5% wrong labels, 39% joins: 0.39; 0.33; 0.27; 0.01
```

## Scored run

`python3 -I experiments/hidden_beat.py "$D" --procs 4`, once, on [GitHub's Linux machine](https://github.com/lemonleks/whales2human/actions/runs/51058296127), started at 12:32:27 UTC from the frozen commit `f0c2d1649`. It first printed the gate above, line for line the same. Then:

```text
== S19A, real: 5 of 207 near codas sit on the beat (2.4%); starts after near codas 0.58
  measured by hidden codas and far codas, about -1% of these near codas are the wearer's
  wrong labels in the simulated recordings that put as many on the beat: 0.0 to 0.0% of all labels
  their starts after near codas: 1.16 (0.90-1.46)
  near codas on the beat if the wearer holds back after near codas, with the same silence: 3.6% (1.9-5.4)
  p of wrong labels 0.0023, p of holding back after near codas 0.8589
  READING: only holding back fits
== S04, real: 1 of 38 near codas sit on the beat (2.6%); starts after near codas 0.79
  measured by hidden codas and far codas, about -13% of these near codas are the wearer's
  wrong labels in the simulated recordings that put as many on the beat: 0.0 to 12.4% of all labels
  their starts after near codas: 0.90 (0.53-1.32)
  near codas on the beat if the wearer holds back after near codas, with the same silence: 5.9% (2.0-11.6)
  p of wrong labels 0.3129, p of holding back after near codas 0.8091
  READING: not separable
```

## Amendment: other whales on the beat

Asked for in [review](https://github.com/DenisSergeevitch/whales2human/pull/1315#pullrequestreview-6460032474). The plan's amendment was pushed at 12:43:16 UTC and the code at 12:45:05, both before the scored output was opened. `python3 -I experiments/hidden_beat_posthoc.py "$D" --companions --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51060796675). In the real recordings 2.9% of the far codas (S19A) and 7.3% (S04) sit on the beat.

```text
== The wearer holds back after near codas, others sit on its beat. Far and near codas on the beat; not separable; only wrong labels fit; only holding back fits; neither fits
  S19A, makes 0.65,  0% of the double gaps filled: far 1.6%, near 3.4%; 0.05; 0.02; 0.89; 0.04
  S19A, makes 0.65, 10% of the double gaps filled: far 2.2%, near 3.9%; 0.04; 0.06; 0.84; 0.07
  S19A, makes 0.65, 20% of the double gaps filled: far 2.9%, near 4.5%; 0.02; 0.08; 0.71; 0.19
  S19A, makes 0.65, 30% of the double gaps filled: far 3.5%, near 5.2%; 0.02; 0.14; 0.50; 0.34
  S19A, makes 0.65, 45% of the double gaps filled: far 4.5%, near 6.2%; 0.01; 0.21; 0.21; 0.56
  S19A, makes 0.5,  0% of the double gaps filled: far 1.6%, near 4.0%; 0.00; 0.00; 0.95; 0.04
  S19A, makes 0.5, 10% of the double gaps filled: far 2.3%, near 4.6%; 0.00; 0.00; 0.88; 0.12
  S19A, makes 0.5, 20% of the double gaps filled: far 2.9%, near 5.2%; 0.00; 0.00; 0.73; 0.27
  S19A, makes 0.5, 30% of the double gaps filled: far 3.6%, near 5.8%; 0.00; 0.01; 0.60; 0.39
  S19A, makes 0.5, 45% of the double gaps filled: far 4.5%, near 6.5%; 0.00; 0.01; 0.40; 0.59
  S19A, makes 0.35,  0% of the double gaps filled: far 1.7%, near 4.7%; 0.00; 0.00; 0.95; 0.04
  S19A, makes 0.35, 10% of the double gaps filled: far 2.3%, near 5.2%; 0.00; 0.00; 0.90; 0.10
  S19A, makes 0.35, 20% of the double gaps filled: far 2.9%, near 5.8%; 0.00; 0.00; 0.82; 0.17
  S19A, makes 0.35, 30% of the double gaps filled: far 3.6%, near 6.4%; 0.00; 0.00; 0.64; 0.36
  S19A, makes 0.35, 45% of the double gaps filled: far 4.5%, near 6.9%; 0.00; 0.01; 0.50; 0.49
  S04, makes 0.65,  0% of the double gaps filled: far 6.1%, near 7.6%; 0.62; 0.03; 0.35; 0.00
  S04, makes 0.65, 10% of the double gaps filled: far 7.9%, near 10.5%; 0.61; 0.14; 0.25; 0.01
  S04, makes 0.65, 20% of the double gaps filled: far 10.0%, near 12.4%; 0.58; 0.23; 0.18; 0.01
  S04, makes 0.65, 30% of the double gaps filled: far 11.7%, near 14.6%; 0.43; 0.42; 0.13; 0.01
  S04, makes 0.65, 45% of the double gaps filled: far 14.2%, near 17.6%; 0.27; 0.62; 0.07; 0.03
  S04, makes 0.5,  0% of the double gaps filled: far 6.2%, near 8.9%; 0.39; 0.04; 0.57; 0.01
  S04, makes 0.5, 10% of the double gaps filled: far 7.9%, near 11.9%; 0.42; 0.11; 0.44; 0.03
  S04, makes 0.5, 20% of the double gaps filled: far 10.3%, near 13.4%; 0.44; 0.18; 0.33; 0.05
  S04, makes 0.5, 30% of the double gaps filled: far 12.0%, near 14.8%; 0.40; 0.26; 0.29; 0.06
  S04, makes 0.5, 45% of the double gaps filled: far 14.1%, near 18.0%; 0.25; 0.46; 0.17; 0.12
  S04, makes 0.35,  0% of the double gaps filled: far 6.2%, near 10.1%; 0.14; 0.02; 0.81; 0.02
  S04, makes 0.35, 10% of the double gaps filled: far 8.2%, near 12.1%; 0.18; 0.04; 0.73; 0.05
  S04, makes 0.35, 20% of the double gaps filled: far 9.6%, near 13.9%; 0.17; 0.08; 0.63; 0.12
  S04, makes 0.35, 30% of the double gaps filled: far 11.1%, near 15.4%; 0.19; 0.13; 0.53; 0.15
  S04, makes 0.35, 45% of the double gaps filled: far 13.8%, near 19.0%; 0.12; 0.25; 0.32; 0.31
```

- **"Neither fits" is no sign of two causes.** With real companions on the beat it comes out in up to 59% of the recordings in which the wearer only holds back.

## Added after scoring

**Mistakes in a row.** The frozen count needs the wearer's last and next coda to be one beat away. If two neighbours are both hidden, neither counts. So here the neighbours of a coda are taken from the wearer's codas and the codas of its own kind together. The code was pushed at 13:12:29 UTC, before it was run. `python3 -I experiments/hidden_beat_posthoc.py "$D" --runs`:

```text
== Codas one usual interval away from both neighbours, among the wearer's and their own kind together
  S19A, real: near 32 of 207 (15.5%), far 79 of 525 (15.0%)
  S19A, 0% wrong labels in runs of 1: near 11% (9-13); by the plan's measure 1% (0-2)
  S19A, 5% wrong labels in runs of 1: near 18% (15-21); by the plan's measure 15% (12-18)
  S19A, 10% wrong labels in runs of 1: near 21% (17-25); by the plan's measure 18% (15-21)
  S19A, 20% wrong labels in runs of 1: near 20% (16-23); by the plan's measure 14% (11-16)
  S19A, 5% wrong labels in runs of 2: near 18% (15-22); by the plan's measure 2% (1-4)
  S19A, 10% wrong labels in runs of 2: near 22% (18-26); by the plan's measure 2% (1-3)
  S19A, 20% wrong labels in runs of 2: near 27% (22-32); by the plan's measure 3% (2-5)
  S19A, 5% wrong labels in runs of 3: near 17% (13-22); by the plan's measure 3% (1-4)
  S19A, 10% wrong labels in runs of 3: near 22% (17-27); by the plan's measure 2% (1-4)
  S19A, 20% wrong labels in runs of 3: near 28% (24-34); by the plan's measure 2% (1-4)
  S04, real: near 6 of 38 (15.8%), far 3 of 41 (7.3%)
  S04, 0% wrong labels in runs of 1: near 16% (8-27); by the plan's measure 5% (0-11)
  S04, 5% wrong labels in runs of 1: near 18% (11-29); by the plan's measure 13% (5-22)
  S04, 10% wrong labels in runs of 1: near 19% (10-29); by the plan's measure 16% (6-25)
  S04, 20% wrong labels in runs of 1: near 21% (13-31); by the plan's measure 17% (10-29)
  S04, 5% wrong labels in runs of 2: near 17% (9-27); by the plan's measure 5% (0-12)
  S04, 10% wrong labels in runs of 2: near 20% (10-28); by the plan's measure 4% (0-11)
  S04, 20% wrong labels in runs of 2: near 22% (9-33); by the plan's measure 4% (0-8)
  S04, 5% wrong labels in runs of 3: near 18% (9-26); by the plan's measure 5% (0-10)
  S04, 10% wrong labels in runs of 3: near 18% (8-27); by the plan's measure 3% (0-8)
  S04, 20% wrong labels in runs of 3: near 20% (11-32); by the plan's measure 3% (0-7)
```

The plan's rule with this count. The code was pushed at 13:13:46 UTC, before it was computed. `python3 -I experiments/hidden_beat_posthoc.py "$D" --runs-test --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51066525238):

```text
== The plan's rule with the count that finds mistakes in a row
  S19A, real: 15.5% of the near codas in line; starts after near codas 0.58
    wrong labels in runs of 1: with as many in line, 1.9 to 9.5% wrong labels and starts of 0.80 (0.48-1.07), p 0.1357; with as deep a silence, 19% (16-23) in line
    wrong labels in runs of 2: with as many in line, 1.9 to 7.7% wrong labels and starts of 0.90 (0.64-1.21), p 0.0226; with as deep a silence, 23% (18-28) in line
    wrong labels in runs of 3: with as many in line, 1.9 to 7.6% wrong labels and starts of 0.90 (0.66-1.22), p 0.0181; with as deep a silence, 24% (18-31) in line
    holding back after near codas, with as deep a silence: 14% (11-17) in line, p 0.1743
  S04, real: 15.8% of the near codas in line; starts after near codas 0.79
    wrong labels in runs of 1: with as many in line, 0.0 to 29.9% wrong labels and starts of 0.65 (0.34-1.11), p 0.6606; with as deep a silence, 18% (10-29) in line
    wrong labels in runs of 2: with as many in line, 0.0 to 24.5% wrong labels and starts of 0.71 (0.36-1.13), p 0.5928; with as deep a silence, 18% (9-28) in line
    wrong labels in runs of 3: with as many in line, 0.0 to 27.8% wrong labels and starts of 0.72 (0.37-1.14), p 0.5747; with as deep a silence, 17% (8-28) in line
    holding back after near codas, with as deep a silence: 19% (10-28) in line, p 0.7178
```

**Yardsticks.** What these checks show in simulated recordings without wrong labels, and with as many as the silence needs. Asked for in an internal review. Plan and code were pushed at 13:33:59 UTC, before they were run. `python3 -I experiments/hidden_beat_posthoc.py "$D" --yardsticks --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51070731316):

```text
== In line, %: near codas; far codas; near minus far. Bouts whose first near coda beyond the wearer's codas is one beat away, %. Starts after the near codas that the frozen count looks at; after all near codas
  S19A, real: 15.5; 15.0; 0.4; 26; 0.70; 0.58
  S19A, no wrong labels, nobody responds: 11 (9 to 14); 12 (11 to 13); -1 (-4 to 2); 23 (14 to 33); 1.36 (1.05 to 1.67); 1.18 (0.92 to 1.44). As low as here: near minus far 319, bouts 283, starts after those near codas 0 of 400
  S19A, 8% wrong labels in runs of 1: 20 (16 to 24); 12 (9 to 15); 8 (4 to 12); 37 (25 to 47); 0.62 (0.47 to 0.81); 0.57 (0.43 to 0.74). As low as here: near minus far 1, bouts 26, starts after those near codas 312 of 400
  S19A, 8% wrong labels in runs of 2: 21 (17 to 25); 13 (10 to 15); 8 (4 to 12); 38 (28 to 49); 0.76 (0.57 to 0.99); 0.68 (0.52 to 0.87). As low as here: near minus far 0, bouts 9, starts after those near codas 135 of 400
  S19A, 8% wrong labels in runs of 3: 20 (16 to 25); 13 (11 to 15); 8 (4 to 13); 37 (27 to 48); 0.85 (0.62 to 1.08); 0.74 (0.56 to 0.96). As low as here: near minus far 2, bouts 19, starts after those near codas 64 of 400
  S19A, makes 0.55 of its starts after near codas: 14 (11 to 17); 12 (10 to 13); 2 (-1 to 5); 25 (16 to 35); 0.64 (0.46 to 0.81); 0.58 (0.40 to 0.71). As low as here: near minus far 86, bouts 238, starts after those near codas 288 of 400
  S04, real: 15.8; 7.3; 8.5; 67; 0.93; 0.79
  S04, no wrong labels, nobody responds: 17 (8 to 27); 7 (2 to 13); 10 (-0 to 22); 27 (9 to 56); 0.97 (0.63 to 1.43); 0.89 (0.60 to 1.34). As low as here: near minus far 153, bouts 398, starts after those near codas 173 of 400
  S04, 4% wrong labels in runs of 1: 18 (8 to 27); 7 (2 to 14); 10 (-0 to 22); 33 (9 to 57); 0.85 (0.53 to 1.31); 0.78 (0.51 to 1.23). As low as here: near minus far 157, bouts 397, starts after those near codas 248 of 400
  S04, 4% wrong labels in runs of 2: 16 (7 to 28); 7 (2 to 14); 10 (-1 to 23); 30 (11 to 60); 0.86 (0.53 to 1.31); 0.80 (0.50 to 1.16). As low as here: near minus far 173, bouts 395, starts after those near codas 236 of 400
  S04, 4% wrong labels in runs of 3: 17 (8 to 27); 7 (2 to 14); 10 (-0 to 20); 30 (10 to 57); 0.88 (0.57 to 1.33); 0.81 (0.53 to 1.19). As low as here: near minus far 165, bouts 398, starts after those near codas 232 of 400
  S04, makes 0.9 of its starts after near codas: 19 (9 to 29); 6 (2 to 13); 12 (0 to 24); 29 (10 to 56); 0.83 (0.55 to 1.32); 0.79 (0.53 to 1.18). As low as here: near minus far 128, bouts 397, starts after those near codas 263 of 400
```

- **S19A.** With wrong labels, near codas are more often in line than far ones, however the mistakes are spread. The real recordings show no such lead.
- **S04.** Neither count can tell. The first near coda beyond the wearer's bouts is one beat away in 6 of 9 cases, more often than in almost all simulations of any kind.

**Windows, coverage, edges of the bouts, tags.** `python3 -I experiments/hidden_beat_posthoc.py "$D"`:

```text
== S19A: on the beat, for other windows: hidden codas of the wearer; far codas; near codas
  0.80 to 1.25: 604 of 1128 (53.5%); 10 of 525 (1.9%); 5 of 207 (2.4%)
  0.75 to 1.33: 672 of 1128 (59.6%); 15 of 525 (2.9%); 5 of 207 (2.4%)
  0.67 to 1.50: 734 of 1128 (65.1%); 28 of 525 (5.3%); 9 of 207 (4.3%)
  the whole silence around the coda, in usual intervals, quartiles: 1.86 2.03 2.63; 1.49 5.55 56.04; 1.43 3.68 23.46
  intervals of the wearer within 10% of its usual one: 49% of 1251
  one beat beyond the wearer's bout: its own outermost codas, hidden; far codas; near codas: 133 of 174 (76%); 23 of 56 (41%); 10 of 38 (26%)
  near codas: 262 overlap the wearer; between two of its codas 207 with a known beat, 0 without; 154 before its first or after its last coda of a bout; 220 in bouts without it
  by tag, near codas on the beat (tags with 5 or more): 4 of 133, 0 of 12, 1 of 15, 0 of 5, 0 of 8, 0 of 5, 0 of 8
  starts after near codas 0.58; without the near codas on the beat 0.62 (this drops codas by what follows them, so it is no test)
== S04: on the beat, for other windows: hidden codas of the wearer; far codas; near codas
  0.80 to 1.25: 81 of 214 (37.9%); 3 of 41 (7.3%); 1 of 38 (2.6%)
  0.75 to 1.33: 92 of 214 (43.0%); 3 of 41 (7.3%); 1 of 38 (2.6%)
  0.67 to 1.50: 111 of 214 (51.9%); 7 of 41 (17.1%); 2 of 38 (5.3%)
  the whole silence around the coda, in usual intervals, quartiles: 1.83 2.09 2.92; 1.03 1.22 1.96; 1.01 1.82 3.90
  intervals of the wearer within 10% of its usual one: 41% of 238
  one beat beyond the wearer's bout: its own outermost codas, hidden; far codas; near codas: 27 of 36 (75%); 3 of 8 (38%); 6 of 9 (67%)
  near codas: 39 overlap the wearer; between two of its codas 38 with a known beat, 0 without; 17 before its first or after its last coda of a bout; 5 in bouts without it
  by tag, near codas on the beat (tags with 5 or more): 0 of 10, 0 of 12, 1 of 16
  starts after near codas 0.79; without the near codas on the beat 0.84 (this drops codas by what follows them, so it is no test)
== sw061b, near codas from the wearer's direction: beats since its last coda and to its next
  line 105: 0.89 and 2.44
  line 106: 2.20 and 1.13
  line 152: not between two of its codas with a known beat
  line 153: not between two of its codas with a known beat
  line 154: not between two of its codas with a known beat
  line 155: not between two of its codas with a known beat
```

## Independent recount

`python3 -I experiments/hidden_beat_check.py "$D" --worlds 400 --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51066525238). Written from the plan by a separate agent (OpenAI GPT-6.2) that did not read the scorer or its outputs. It uses T-929's loader and the simulated recordings of its own recount of T-1232.

```text
Start-to-start local median; exclude the gap under test. Clear requires a known preceding end. Hidden-coda controls use only starts. Holding is after near ends only, with loss and return equally mixed. Match the closest 1/40 on standardized beat share and log hazards, using plus-one tails. Alone means the only complete, clear coda in the gap; it filters the beat statistic only. S19A is primary; S04 is descriptive.

== S19A ==
Development: hidden 672/1128, clear far 15/525, clear near 207; matches plan
Worlds: labels 400/cell (11 × 4 × 400); holding 200/cell (6 × 4 × 200)
primary: on beat 5/207 (2.42%); near HR 0.576386; joining HR 2.513774
  p(labels)=0.00227 (0/440 from 17600), p(holding)=0.71901 (86/120 from 4800); only holding back fits
  simple wearer share 0.00% (raw -0.78%; hidden 59.57%, far 2.86%); matched wrong-label share achieved min/median/max 0.00%/0.00%/0.00% (nominal 0%–0%)
variant 0.80–1.25: on beat 5/207 (2.42%); near HR 0.576386; joining HR 2.513774
  p(labels)=0.01814 (7/440 from 17600), p(holding)=0.23140 (27/120 from 4800); only holding back fits
  simple wearer share 0.99% (raw 0.99%; hidden 53.55%, far 1.90%); matched wrong-label share achieved min/median/max 0.00%/0.00%/21.57% (nominal 0%–30%)
variant 0.67–1.50: on beat 9/207 (4.35%); near HR 0.576386; joining HR 2.513774
  p(labels)=0.00227 (0/440 from 17600), p(holding)=0.85124 (102/120 from 4800); only holding back fits
  simple wearer share 0.00% (raw -1.65%; hidden 64.89%, far 5.33%); matched wrong-label share achieved min/median/max 0.00%/0.00%/0.00% (nominal 0%–0%)
variant alone: on beat 4/66 (6.06%); near HR 0.576386; joining HR 2.513774
  p(labels)=0.02268 (9/440 from 17600), p(holding)=0.38017 (45/120 from 4800); only holding back fits
  simple wearer share 5.65% (raw 5.65%; hidden 59.57%, far 2.86%); matched wrong-label share achieved min/median/max 0.00%/3.08%/21.53% (nominal 0%–30%)
variant without sw061b: on beat 1/74 (1.35%); near HR 0.523871; joining HR 2.513866
  p(labels)=0.00227 (0/440 from 17600), p(holding)=0.88430 (106/120 from 4800); only holding back fits
  simple wearer share 0.00% (raw -5.16%; hidden 61.03%, far 4.28%); matched wrong-label share achieved min/median/max 0.00%/0.00%/0.00% (nominal 0%–0%)

== S04 ==
Development: hidden 92/214, clear far 3/41, clear near 38; matches plan
Worlds: labels 400/cell (11 × 4 × 400); holding 200/cell (6 × 4 × 200)
primary: on beat 1/38 (2.63%); near HR 0.785102; joining HR 2.039415
  p(labels)=0.30839 (135/440 from 17600), p(holding)=0.74380 (89/120 from 4800); not separable
  simple wearer share 0.00% (raw -13.13%; hidden 42.99%, far 7.32%); matched wrong-label share achieved min/median/max 0.00%/0.00%/29.88% (nominal 0%–30%)
variant 0.80–1.25: on beat 1/38 (2.63%); near HR 0.785102; joining HR 2.039415
  p(labels)=0.40590 (178/440 from 17600), p(holding)=0.52066 (62/120 from 4800); not separable
  simple wearer share 0.00% (raw -15.35%; hidden 37.85%, far 7.32%); matched wrong-label share achieved min/median/max 0.00%/2.90%/29.88% (nominal 0%–30%)
variant 0.67–1.50: on beat 2/38 (5.26%); near HR 0.785102; joining HR 2.039415
  p(labels)=0.26304 (115/440 from 17600), p(holding)=0.80165 (96/120 from 4800); not separable
  simple wearer share 0.00% (raw -34.40%; hidden 51.40%, far 17.07%); matched wrong-label share achieved min/median/max 0.00%/0.00%/29.88% (nominal 0%–30%)
variant alone: on beat 1/19 (5.26%); near HR 0.785102; joining HR 2.039415
  p(labels)=0.46485 (204/440 from 17600), p(holding)=0.65289 (78/120 from 4800); not separable
  simple wearer share 0.00% (raw -5.76%; hidden 42.99%, far 7.32%); matched wrong-label share achieved min/median/max 0.00%/2.90%/29.88% (nominal 0%–30%)
```

## Push times (fork activity log)

```text
2026-12-22T12:32:09Z push f0c2d1649  plan and scorer, frozen
2026-12-22T12:43:16Z push 51659abb0  amendment
2026-12-22T12:45:05Z push b23802b23  code of the amendment
2026-12-22T13:12:29Z push 5aa6cf506  count for mistakes in a row
2026-12-22T13:13:46Z push 2ecb8793a  its test
2026-12-22T13:16:01Z push f740b0763  edges of the bouts
2026-12-22T13:33:59Z push 049eb1646  yardsticks
```

The scored output was opened at 13:12:02 UTC. The recount agent had reported its own result (5 of 207) at 12:44, after the amendment was pushed.
