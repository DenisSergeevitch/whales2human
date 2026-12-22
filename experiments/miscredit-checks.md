# T-1232 · Recorded outputs

[Plan](miscredit-plan.md) · [Scorer](miscredit.py)

## Gate, before the plan was frozen

`python3 -I experiments/miscredit.py "$D" --gate --procs 4`, on [GitHub's Linux machine](https://github.com/lemonleks/whales2human/actions/runs/51040660599), 11:01 to 11:17 UTC, 22 December 2026. It computes nothing new about the real recordings. In every line the four numbers are hazard ratios: after any coda (T-465's model), after near codas, after far codas, joining.

```text
== Published hazard ratios within 2 s, by this code
  S19A: 1002 silences, 959 starts, hazard ratio 0.7757, published 0.776; 843 near and 1498 far codas; 136 of the wearer's 1423 look far
  S04: 244 silences, 234 starts, hazard ratio 0.6764, published 0.676; 99 near and 142 far codas; 34 of the wearer's 274 look far
== Nobody responds: median (5-95%) of 400 worlds. Hazard ratio after any coda; near; far; joining
  S19A,  0.0% wrong labels,  0% joins: 1.09 (0.90-1.29); 1.09 (0.84-1.37); 1.09 (0.93-1.29); 1.20 (0.99-1.48)
  S19A,  0.0% wrong labels, 15% joins: 1.12 (0.95-1.33); 1.17 (0.89-1.47); 1.12 (0.96-1.31); 2.07 (1.78-2.38)
  S19A,  0.0% wrong labels, 30% joins: 1.15 (0.97-1.33); 1.16 (0.92-1.48); 1.11 (0.92-1.31); 2.97 (2.63-3.39)
  S19A,  0.0% wrong labels, 45% joins: 1.18 (1.01-1.36); 1.16 (0.92-1.43); 1.09 (0.93-1.28); 3.97 (3.51-4.40)
  S19A,  1.9% wrong labels,  0% joins: 1.04 (0.87-1.19); 0.94 (0.74-1.16); 1.08 (0.91-1.25); 1.06 (0.87-1.30)
  S19A,  3.9% wrong labels,  0% joins: 0.97 (0.80-1.13); 0.83 (0.63-1.04); 1.04 (0.87-1.22); 0.98 (0.79-1.17)
  S19A,  5.9% wrong labels,  0% joins: 0.91 (0.77-1.09); 0.73 (0.56-0.93); 1.02 (0.87-1.21); 0.89 (0.73-1.10)
  S19A,  7.9% wrong labels,  0% joins: 0.87 (0.72-1.03); 0.66 (0.48-0.85); 1.00 (0.85-1.18); 0.82 (0.66-1.04)
  S19A,  9.5% wrong labels,  0% joins: 0.84 (0.70-1.00); 0.60 (0.45-0.77); 0.99 (0.84-1.18); 0.78 (0.62-0.97)
  S19A, 11.6% wrong labels,  0% joins: 0.79 (0.66-0.92); 0.52 (0.39-0.67); 0.98 (0.81-1.14); 0.71 (0.57-0.88)
  S19A, 11.6% wrong labels, 15% joins: 0.78 (0.64-0.91); 0.50 (0.37-0.66); 0.96 (0.80-1.13); 1.30 (1.09-1.50)
  S19A, 11.6% wrong labels, 30% joins: 0.75 (0.62-0.88); 0.47 (0.35-0.61); 0.91 (0.75-1.08); 1.87 (1.63-2.14)
  S19A, 11.6% wrong labels, 45% joins: 0.71 (0.60-0.84); 0.44 (0.33-0.56); 0.87 (0.73-1.02); 2.52 (2.21-2.85)
  S19A, 13.7% wrong labels,  0% joins: 0.76 (0.64-0.88); 0.47 (0.35-0.59); 0.98 (0.82-1.14); 0.67 (0.53-0.83)
  S19A, 17.8% wrong labels,  0% joins: 0.68 (0.56-0.82); 0.35 (0.24-0.48); 0.95 (0.78-1.16); 0.62 (0.47-0.77)
  S19A, 21.1% wrong labels,  0% joins: 0.64 (0.52-0.77); 0.28 (0.19-0.40); 0.95 (0.77-1.16); 0.56 (0.44-0.70)
  S19A, 22.3% wrong labels,  0% joins: 0.62 (0.50-0.75); 0.25 (0.16-0.36); 0.95 (0.78-1.17); 0.54 (0.42-0.67)
  S04,  0.0% wrong labels,  0% joins: 1.10 (0.78-1.44); 0.89 (0.57-1.29); 1.27 (0.91-1.68); 1.10 (0.70-1.63)
  S04,  0.0% wrong labels, 15% joins: 1.12 (0.81-1.50); 0.90 (0.56-1.29); 1.26 (0.90-1.68); 2.07 (1.51-2.76)
  S04,  0.0% wrong labels, 30% joins: 1.18 (0.89-1.57); 0.91 (0.61-1.33); 1.21 (0.89-1.66); 3.03 (2.25-3.86)
  S04,  0.0% wrong labels, 45% joins: 1.24 (0.90-1.69); 0.91 (0.64-1.30); 1.17 (0.82-1.64); 4.08 (3.26-5.19)
  S04,  2.1% wrong labels,  0% joins: 1.03 (0.78-1.38); 0.80 (0.52-1.22); 1.23 (0.91-1.72); 1.06 (0.69-1.54)
  S04,  3.7% wrong labels,  0% joins: 1.01 (0.75-1.37); 0.76 (0.48-1.16); 1.25 (0.91-1.66); 1.03 (0.63-1.51)
  S04,  5.8% wrong labels,  0% joins: 0.98 (0.68-1.30); 0.72 (0.48-1.08); 1.20 (0.81-1.60); 0.97 (0.59-1.47)
  S04,  7.9% wrong labels,  0% joins: 0.95 (0.69-1.23); 0.69 (0.42-1.01); 1.20 (0.84-1.61); 0.95 (0.58-1.40)
  S04, 10.4% wrong labels,  0% joins: 0.92 (0.68-1.22); 0.64 (0.41-1.00); 1.18 (0.87-1.59); 0.88 (0.54-1.35)
  S04, 12.4% wrong labels,  0% joins: 0.88 (0.66-1.20); 0.61 (0.38-0.93); 1.17 (0.85-1.62); 0.86 (0.52-1.29)
  S04, 12.4% wrong labels, 15% joins: 0.91 (0.64-1.19); 0.62 (0.38-0.93); 1.11 (0.80-1.55); 1.52 (1.10-2.10)
  S04, 12.4% wrong labels, 30% joins: 0.90 (0.66-1.21); 0.58 (0.38-0.87); 1.07 (0.75-1.51); 2.18 (1.65-2.84)
  S04, 12.4% wrong labels, 45% joins: 0.91 (0.64-1.24); 0.57 (0.37-0.84); 1.01 (0.68-1.46); 2.93 (2.28-3.63)
  S04, 14.9% wrong labels,  0% joins: 0.86 (0.60-1.15); 0.58 (0.33-0.88); 1.13 (0.79-1.60); 0.80 (0.47-1.17)
  S04, 19.9% wrong labels,  0% joins: 0.79 (0.55-1.11); 0.50 (0.29-0.78); 1.12 (0.75-1.61); 0.74 (0.45-1.15)
  S04, 24.9% wrong labels,  0% joins: 0.77 (0.52-1.05); 0.44 (0.25-0.73); 1.14 (0.74-1.61); 0.69 (0.41-1.05)
  S04, 29.9% wrong labels,  0% joins: 0.71 (0.49-1.04); 0.39 (0.20-0.62); 1.11 (0.74-1.70); 0.62 (0.38-0.98)
== The wearer holds back after every coda alike, 15% joins, the same four numbers
  S19A, makes 1.0 of them, the rest lost: 1.13 (0.95-1.30); 1.15 (0.90-1.45); 1.11 (0.95-1.31); 2.07 (1.78-2.38)
  S19A, makes 0.9 of them, the rest lost: 0.96 (0.82-1.16); 1.05 (0.80-1.32); 0.96 (0.81-1.15); 2.05 (1.77-2.33)
  S19A, makes 0.8 of them, the rest lost: 0.83 (0.70-0.99); 0.90 (0.71-1.19); 0.84 (0.72-0.99); 2.09 (1.82-2.41)
  S19A, makes 0.7 of them, the rest lost: 0.71 (0.58-0.86); 0.77 (0.60-0.98); 0.74 (0.59-0.89); 2.08 (1.79-2.46)
  S19A, makes 0.6 of them, the rest lost: 0.60 (0.49-0.74); 0.68 (0.47-0.87); 0.61 (0.49-0.77); 2.07 (1.81-2.41)
  S19A, makes 0.5 of them, the rest lost: 0.50 (0.42-0.58); 0.56 (0.42-0.71); 0.51 (0.42-0.62); 2.10 (1.79-2.44)
  S19A, makes 0.4 of them, the rest lost: 0.39 (0.31-0.48); 0.44 (0.33-0.60); 0.40 (0.31-0.51); 2.10 (1.78-2.47)
  S19A, makes 1.0 of them, the rest returns: 1.11 (0.95-1.29); 1.16 (0.90-1.41); 1.12 (0.95-1.30); 2.04 (1.79-2.38)
  S19A, makes 0.9 of them, the rest returns: 0.95 (0.81-1.12); 1.02 (0.81-1.26); 0.96 (0.82-1.13); 2.05 (1.81-2.39)
  S19A, makes 0.8 of them, the rest returns: 0.82 (0.67-0.96); 0.87 (0.65-1.09); 0.82 (0.69-0.97); 2.06 (1.80-2.39)
  S19A, makes 0.7 of them, the rest returns: 0.68 (0.57-0.82); 0.73 (0.58-0.93); 0.70 (0.59-0.83); 2.07 (1.81-2.37)
  S19A, makes 0.6 of them, the rest returns: 0.57 (0.49-0.67); 0.62 (0.49-0.77); 0.60 (0.50-0.69); 2.06 (1.80-2.41)
  S19A, makes 0.5 of them, the rest returns: 0.48 (0.39-0.55); 0.52 (0.41-0.67); 0.49 (0.39-0.59); 2.06 (1.75-2.42)
  S19A, makes 0.4 of them, the rest returns: 0.38 (0.32-0.46); 0.43 (0.33-0.57); 0.41 (0.33-0.50); 2.04 (1.79-2.35)
  S04, makes 1.0 of them, the rest lost: 1.14 (0.86-1.57); 0.92 (0.60-1.47); 1.27 (0.92-1.64); 2.05 (1.51-2.67)
  S04, makes 0.9 of them, the rest lost: 0.99 (0.71-1.33); 0.81 (0.48-1.20); 1.07 (0.79-1.51); 2.04 (1.58-2.86)
  S04, makes 0.8 of them, the rest lost: 0.87 (0.65-1.19); 0.72 (0.47-1.09); 0.93 (0.64-1.33); 2.10 (1.58-2.80)
  S04, makes 0.7 of them, the rest lost: 0.77 (0.57-1.03); 0.66 (0.43-1.03); 0.84 (0.56-1.14); 2.07 (1.53-3.02)
  S04, makes 0.6 of them, the rest lost: 0.63 (0.44-0.86); 0.55 (0.35-0.94); 0.69 (0.45-0.98); 2.18 (1.53-2.93)
  S04, makes 0.5 of them, the rest lost: 0.51 (0.35-0.71); 0.48 (0.28-0.73); 0.55 (0.37-0.79); 2.17 (1.45-2.96)
  S04, makes 0.4 of them, the rest lost: 0.41 (0.27-0.56); 0.39 (0.23-0.60); 0.45 (0.28-0.65); 2.12 (1.53-2.82)
  S04, makes 1.0 of them, the rest returns: 1.14 (0.80-1.53); 0.89 (0.55-1.32); 1.24 (0.87-1.69); 2.06 (1.49-2.79)
  S04, makes 0.9 of them, the rest returns: 0.97 (0.72-1.28); 0.80 (0.49-1.12); 1.06 (0.75-1.44); 2.01 (1.48-2.70)
  S04, makes 0.8 of them, the rest returns: 0.84 (0.61-1.12); 0.71 (0.45-1.07); 0.91 (0.63-1.24); 2.05 (1.46-2.71)
  S04, makes 0.7 of them, the rest returns: 0.71 (0.51-0.91); 0.61 (0.42-0.89); 0.79 (0.54-1.09); 2.01 (1.51-2.69)
  S04, makes 0.6 of them, the rest returns: 0.59 (0.44-0.80); 0.52 (0.33-0.77); 0.65 (0.47-0.92); 2.08 (1.50-2.70)
  S04, makes 0.5 of them, the rest returns: 0.47 (0.34-0.66); 0.43 (0.26-0.67); 0.53 (0.38-0.82); 2.06 (1.53-2.66)
  S04, makes 0.4 of them, the rest returns: 0.40 (0.27-0.53); 0.35 (0.22-0.56); 0.45 (0.30-0.65); 2.09 (1.51-2.74)
== How often each reading comes out, by what is true in the worlds: not separable; only wrong labels fit; only holding back fits; neither fits
  mistakes 0.1, 15% joins, S19A: 0.09; 0.85; 0.03; 0.04
  mistakes 0.1, 15% joins, S04: 0.80; 0.17; 0.04; 0.00
  mistakes 0.1, 15% joins, together: 0.19; 0.77; 0.03; 0.01
  mistakes 0.1, 30% joins, S19A: 0.01; 0.96; 0.01; 0.03
  mistakes 0.1, 30% joins, S04: 0.74; 0.21; 0.04; 0.00
  mistakes 0.1, 30% joins, together: 0.03; 0.95; 0.01; 0.01
  mistakes 0.2, 15% joins, S19A: 0.00; 0.94; 0.00; 0.07
  mistakes 0.2, 15% joins, S04: 0.56; 0.39; 0.05; 0.00
  mistakes 0.2, 15% joins, together: 0.00; 0.97; 0.00; 0.03
  mistakes 0.2, 30% joins, S19A: 0.00; 0.98; 0.00; 0.02
  mistakes 0.2, 30% joins, S04: 0.47; 0.48; 0.04; 0.01
  mistakes 0.2, 30% joins, together: 0.00; 0.97; 0.00; 0.03
  lost 0.7, 15% joins, S19A: 0.10; 0.03; 0.85; 0.02
  lost 0.7, 15% joins, S04: 0.62; 0.04; 0.34; 0.00
  lost 0.7, 15% joins, together: 0.09; 0.03; 0.88; 0.01
  lost 0.7, 30% joins, S19A: 0.10; 0.03; 0.87; 0.01
  lost 0.7, 30% joins, S04: 0.58; 0.04; 0.38; 0.00
  lost 0.7, 30% joins, together: 0.07; 0.03; 0.90; 0.01
  lost 0.6, 15% joins, S19A: 0.01; 0.01; 0.94; 0.06
  lost 0.6, 15% joins, S04: 0.42; 0.04; 0.54; 0.01
  lost 0.6, 15% joins, together: 0.00; 0.00; 0.98; 0.02
  lost 0.6, 30% joins, S19A: 0.00; 0.01; 0.95; 0.04
  lost 0.6, 30% joins, S04: 0.24; 0.06; 0.69; 0.01
  lost 0.6, 30% joins, together: 0.00; 0.00; 0.95; 0.05
  returns 0.7, 15% joins, S19A: 0.07; 0.03; 0.90; 0.01
  returns 0.7, 15% joins, S04: 0.53; 0.03; 0.45; 0.00
  returns 0.7, 15% joins, together: 0.06; 0.00; 0.91; 0.04
  returns 0.7, 30% joins, S19A: 0.05; 0.02; 0.92; 0.01
  returns 0.7, 30% joins, S04: 0.63; 0.04; 0.34; 0.00
  returns 0.7, 30% joins, together: 0.04; 0.01; 0.93; 0.01
  returns 0.6, 15% joins, S19A: 0.00; 0.00; 0.95; 0.04
  returns 0.6, 15% joins, S04: 0.34; 0.04; 0.62; 0.00
  returns 0.6, 15% joins, together: 0.00; 0.00; 0.97; 0.03
  returns 0.6, 30% joins, S19A: 0.00; 0.00; 0.96; 0.04
  returns 0.6, 30% joins, S04: 0.33; 0.04; 0.62; 0.01
  returns 0.6, 30% joins, together: 0.00; 0.00; 0.98; 0.01
== Share of wrong labels at which half, and a twentieth, of the worlds reach the published hazard ratio
  S19A, single codas, 0% joins: 12% and 5%
  S19A, single codas, 15% joins: 12% and 5%
  S19A, single codas, 30% joins: 11% and 5%
  S19A, single codas, 45% joins: 9% and 5%
  S19A, runs of three, 0% joins: 19% and 9%
  S04, single codas, 0% joins: over 30% and 10%
  S04, single codas, 15% joins: over 30% and 10%
  S04, single codas, 30% joins: over 30% and 10%
  S04, single codas, 45% joins: 27% and 10%
  S04, runs of three, 0% joins: over 30% and 15%
```

## Scored run

`python3 -I experiments/miscredit.py "$D" --near 0.10 --procs 4`, once, on [GitHub's Linux machine](https://github.com/lemonleks/whales2human/actions/runs/51043986419), started at 11:18:27 UTC from the frozen commit `822eb857f`. It first printed the gate above, line for line the same. Then:

```text
== S19A, real: all 0.78; near 0.58; far 0.93; joining 2.51
  worlds with wrong labels that look the same after near codas: as deep a silence after far codas in 0.5601
  worlds with holding back that look the same after far codas: as deep a silence after near codas in 0.0036
  READING, primary: only wrong labels fit
  if 25% of the wrong labels look far: 0.8108 instead of 0.5601
  if 50% of the wrong labels look far: 0.9730 instead of 0.5601
  if 75% of the wrong labels look far: 1.0000 instead of 0.5601
  262 of 843 near codas overlap a coda of the wearer (31%)
  408 of 1498 far codas overlap a coda of the wearer (27%)
  wrong labels by overlaps: -6.0%, at most 9.7% (9% of the wearer's own codas look far); so many reach the published silence in 54.1% of the worlds
  READING, enough wrong labels for the whole silence: enough
== S04, real: all 0.68; near 0.79; far 0.64; joining 2.04
  worlds with wrong labels that look the same after near codas: as deep a silence after far codas in 0.0091
  worlds with holding back that look the same after far codas: as deep a silence after near codas in 0.9075
  READING, primary: only holding back fits
  if 25% of the wrong labels look far: 0.0180 instead of 0.0091
  if 50% of the wrong labels look far: 0.0811 instead of 0.0091
  if 75% of the wrong labels look far: 0.2523 instead of 0.0091
  39 of 99 near codas overlap a coda of the wearer (39%)
  54 of 142 far codas overlap a coda of the wearer (38%)
  wrong labels by overlaps: -2.0%, at most 24.5% (15% of the wearer's own codas look far); so many reach the published silence in 36.8% of the worlds
  READING, enough wrong labels for the whole silence: enough
== Both sets together (Fisher)
  wrong labels 0.0319, holding back after every coda alike 0.0218
  READING, together: neither fits
```

## With 0.30 ms instead of 0.10

`python3 -I experiments/miscredit.py "$D" --near 0.30 --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51060781733), without its gate. **Corrected after review.** The first run compared exact pulse intervals with 0.30 as a floating-point number, which is slightly smaller. So codas exactly 0.30 ms away counted as far (three of S04, nine of S19A), and S04 read "not separable" (p 0.0567). @DenisSergeevitch found this. The runs with 0.10 ms are not affected: the counts and ratios are the same.

```text
== S19A, real: all 0.78; near 0.66; far 1.05; joining 2.52
  worlds with wrong labels that look the same after near codas: as deep a silence after far codas in 0.8594
  worlds with holding back that look the same after far codas: as deep a silence after near codas in 0.0107
  READING, primary: only wrong labels fit
  if 25% of the wrong labels look far: 0.9910 instead of 0.8594
  if 50% of the wrong labels look far: 1.0000 instead of 0.8594
  if 75% of the wrong labels look far: 1.0000 instead of 0.8594
  482 of 1570 near codas overlap a coda of the wearer (31%)
  188 of 771 far codas overlap a coda of the wearer (24%)
  wrong labels by overlaps: -20.1%, at most 10.4% (4% of the wearer's own codas look far); so many reach the published silence in 61.0% of the worlds
  READING, enough wrong labels for the whole silence: enough
== S04, real: all 0.68; near 0.72; far 0.69; joining 2.05
  worlds with wrong labels that look the same after near codas: as deep a silence after far codas in 0.0408
  worlds with holding back that look the same after far codas: as deep a silence after near codas in 0.6655
  READING, primary: only holding back fits
  if 25% of the wrong labels look far: 0.1261 instead of 0.0408
  if 50% of the wrong labels look far: 0.3784 instead of 0.0408
  if 75% of the wrong labels look far: 0.5405 instead of 0.0408
  57 of 149 near codas overlap a coda of the wearer (38%)
  36 of 92 far codas overlap a coda of the wearer (39%)
  wrong labels by overlaps: 1.7%, at most 36.5% (7% of the wearer's own codas look far); so many reach the published silence in 60.5% of the worlds
  READING, enough wrong labels for the whole silence: enough
== Both sets together (Fisher)
  wrong labels 0.1526, holding back after every coda alike 0.0423
  READING, together: only wrong labels fit
```

## Later additions

Written after the plan was frozen. They change no reading.

**Where the readings mislead, the reference without a response, predictions, tags.** @DenisSergeevitch asked for the first part in [review](https://github.com/DenisSergeevitch/whales2human/pull/1232#pullrequestreview-6458760135). `python3 -I experiments/miscredit_posthoc.py "$D" --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51048571184). The first two parts were pushed before the scored output was read.

```text
== How often each frozen reading comes out: not separable; only wrong labels fit; only holding back fits; neither fits
  S19A, 10% wrong labels, as many look far as of the wearer's own, 15% joins: 0.09; 0.85; 0.03; 0.04
  S19A, 10% wrong labels, as many look far as of the wearer's own, 30% joins: 0.01; 0.96; 0.01; 0.03
  S19A, 20% wrong labels, as many look far as of the wearer's own, 15% joins: 0.00; 0.94; 0.00; 0.07
  S19A, 20% wrong labels, as many look far as of the wearer's own, 30% joins: 0.00; 0.98; 0.00; 0.02
  S19A, 10% wrong labels, 25% look far, 15% joins: 0.20; 0.57; 0.18; 0.05
  S19A, 10% wrong labels, 25% look far, 30% joins: 0.10; 0.66; 0.18; 0.06
  S19A, 20% wrong labels, 25% look far, 15% joins: 0.00; 0.66; 0.01; 0.33
  S19A, 20% wrong labels, 25% look far, 30% joins: 0.00; 0.61; 0.05; 0.34
  S19A, 10% wrong labels, 50% look far, 15% joins: 0.32; 0.10; 0.55; 0.03
  S19A, 10% wrong labels, 50% look far, 30% joins: 0.19; 0.14; 0.67; 0.00
  S19A, 20% wrong labels, 50% look far, 15% joins: 0.00; 0.10; 0.62; 0.28
  S19A, 20% wrong labels, 50% look far, 30% joins: 0.01; 0.06; 0.75; 0.18
  S19A, 10% wrong labels, 75% look far, 15% joins: 0.10; 0.02; 0.88; 0.00
  S19A, 10% wrong labels, 75% look far, 30% joins: 0.04; 0.03; 0.93; 0.00
  S19A, 20% wrong labels, 75% look far, 15% joins: 0.00; 0.00; 1.00; 0.00
  S19A, 20% wrong labels, 75% look far, 30% joins: 0.00; 0.00; 0.99; 0.01
  S19A, 10% wrong labels and 70% of the starts made, 15% joins: 0.01; 0.14; 0.25; 0.60
  S19A, 10% wrong labels and 70% of the starts made, 30% joins: 0.00; 0.20; 0.26; 0.54
  S19A, 10% wrong labels and 80% of the starts made, 15% joins: 0.01; 0.50; 0.18; 0.30
  S19A, 10% wrong labels and 80% of the starts made, 30% joins: 0.01; 0.56; 0.13; 0.31
  S19A, 5% wrong labels and 70% of the starts made, 15% joins: 0.01; 0.12; 0.66; 0.21
  S19A, 5% wrong labels and 70% of the starts made, 30% joins: 0.01; 0.13; 0.60; 0.26
  S04, 10% wrong labels, as many look far as of the wearer's own, 15% joins: 0.80; 0.17; 0.04; 0.00
  S04, 10% wrong labels, as many look far as of the wearer's own, 30% joins: 0.74; 0.21; 0.04; 0.00
  S04, 20% wrong labels, as many look far as of the wearer's own, 15% joins: 0.56; 0.39; 0.05; 0.00
  S04, 20% wrong labels, as many look far as of the wearer's own, 30% joins: 0.47; 0.48; 0.04; 0.01
  S04, 10% wrong labels, 25% look far, 15% joins: 0.77; 0.13; 0.10; 0.00
  S04, 10% wrong labels, 25% look far, 30% joins: 0.87; 0.11; 0.02; 0.00
  S04, 20% wrong labels, 25% look far, 15% joins: 0.57; 0.32; 0.11; 0.00
  S04, 20% wrong labels, 25% look far, 30% joins: 0.52; 0.40; 0.08; 0.00
  S04, 10% wrong labels, 50% look far, 15% joins: 0.77; 0.05; 0.18; 0.00
  S04, 10% wrong labels, 50% look far, 30% joins: 0.83; 0.06; 0.11; 0.00
  S04, 20% wrong labels, 50% look far, 15% joins: 0.54; 0.05; 0.41; 0.00
  S04, 20% wrong labels, 50% look far, 30% joins: 0.58; 0.09; 0.33; 0.00
  S04, 10% wrong labels, 75% look far, 15% joins: 0.64; 0.00; 0.36; 0.00
  S04, 10% wrong labels, 75% look far, 30% joins: 0.56; 0.03; 0.41; 0.00
  S04, 20% wrong labels, 75% look far, 15% joins: 0.26; 0.01; 0.73; 0.00
  S04, 20% wrong labels, 75% look far, 30% joins: 0.32; 0.01; 0.67; 0.00
  S04, 10% wrong labels and 70% of the starts made, 15% joins: 0.53; 0.10; 0.36; 0.01
  S04, 10% wrong labels and 70% of the starts made, 30% joins: 0.47; 0.14; 0.38; 0.02
  S04, 10% wrong labels and 80% of the starts made, 15% joins: 0.64; 0.15; 0.20; 0.01
  S04, 10% wrong labels and 80% of the starts made, 30% joins: 0.67; 0.14; 0.19; 0.01
  S04, 5% wrong labels and 70% of the starts made, 15% joins: 0.56; 0.08; 0.36; 0.00
  S04, 5% wrong labels and 70% of the starts made, 30% joins: 0.51; 0.07; 0.41; 0.01
== If nobody responds and all labels are right: median (5-95%), and how often the ratio is as low as the real one
  S19A after any coda: 1.14 (0.96-1.34); real 0.78, reached in 0.0050
  S19A after near codas: 1.17 (0.90-1.49); real 0.58, reached in 0.0025
  S19A after far codas: 1.11 (0.95-1.30); real 0.93, reached in 0.0349
  S04 after any coda: 1.13 (0.84-1.52); real 0.68, reached in 0.0100
  S04 after near codas: 0.90 (0.58-1.28); real 0.79, reached in 0.3142
  S04 after far codas: 1.26 (0.91-1.68); real 0.64, reached in 0.0025
== What each explanation predicts: median (5-95%) of the simulated recordings that the primary test compares
  S19A after far codas, wrong labels: 0.91 (0.76-1.10); real 0.93
  S19A after near codas, holding back: 0.99 (0.74-1.29); real 0.58
  S04 after far codas, wrong labels: 1.14 (0.82-1.61); real 0.64
  S04 after near codas, holding back: 0.53 (0.30-0.87); real 0.79
== S19A by tag: starts, and the hazard ratio after near codas, after far codas and for joining
  the tag with most codas: 378 starts; 0.63, 0.96, 2.45
  the other tags: 581 starts; 0.52, 0.87, 2.51
```

**S04 with pulse intervals measured from the audio.** `python3 -I experiments/miscredit_posthoc.py "$D" --audio --procs 4`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51060781733). 71 of the 241 codas have no reliable interval. By the plan's rule they count as near. The second part counts them as far, as @DenisSergeevitch asked. The [intervals](miscredit-audio-ipi.tsv) come from the unchanged code of [T-1059](../theories/failed/audio-caller-check.md) (`--measure`).

```text
== S04 with pulse intervals measured from the audio (#1059). Codas without one count as near, as in the plan
  196 near and 45 far codas; 12 of the wearer's 274 look far
  real: all 0.68; near 0.66; far 0.79; joining 2.06
  p of wrong labels 0.3900, p of holding back after every coda alike 0.4413: not separable
  after far codas, wrong labels: 0.88 (0.46-1.57); real 0.79
  after near codas, holding back: 0.70 (0.36-1.15); real 0.66
  how often each reading comes out: not separable; only wrong labels fit; only holding back fits; neither fits
    mistakes 0.1, 15% joins: 0.94; 0.01; 0.06; 0.00
    mistakes 0.2, 15% joins: 0.91; 0.03; 0.06; 0.00
    lost 0.7, 15% joins: 0.88; 0.01; 0.12; 0.00
    lost 0.6, 15% joins: 0.81; 0.02; 0.17; 0.00
== S04 with pulse intervals measured from the audio (#1059). Codas without one count as far
  125 near and 116 far codas; 30 of the wearer's 274 look far
  real: all 0.68; near 0.45; far 0.92; joining 2.06
  p of wrong labels 0.4785, p of holding back after every coda alike 0.0605: not separable
  after far codas, wrong labels: 0.93 (0.59-1.40); real 0.92
  after near codas, holding back: 0.83 (0.44-1.22); real 0.45
  how often each reading comes out: not separable; only wrong labels fit; only holding back fits; neither fits
    mistakes 0.1, 15% joins: 0.86; 0.10; 0.04; 0.00
    mistakes 0.2, 15% joins: 0.58; 0.36; 0.06; 0.00
    lost 0.7, 15% joins: 0.74; 0.03; 0.23; 0.00
    lost 0.6, 15% joins: 0.46; 0.03; 0.52; 0.01
```

**Direction of the near codas.** `python3 -I experiments/miscredit_direction.py "$D"`, on a Mac. The rule was pushed at 11:38:51 UTC, the script ran at 11:38:52. What stands below "Looked at afterwards" was added later.

```text
wearer: 108 codas, 107 measured and 1 s or more from a wearer coda; 106 from its direction (94 within 2 us, 104 within 3 us, 106 within 6 us)
far: 67 codas, 31 measured and 1 s or more from a wearer coda; 4 from its direction (2 within 2 us, 4 within 3 us, 4 within 6 us)
near: 43 codas, 11 measured and 1 s or more from a wearer coda; 6 from its direction (5 within 2 us, 6 within 3 us, 6 within 6 us)
  near coda in line 24: 2.6 s from a wearer coda, 20.6 us off
  near coda in line 41: 5.2 s from a wearer coda, 10.3 us off
  near coda in line 62: 4.0 s from a wearer coda, 16.4 us off
  near coda in line 65: 1.3 s from a wearer coda, 12.0 us off
  near coda in line 105: 2.5 s from a wearer coda, 0.7 us off
  near coda in line 106: 3.4 s from a wearer coda, 1.3 us off
  near coda in line 134: 1.1 s from a wearer coda, 19.3 us off
  near coda in line 152: 24.8 s from a wearer coda, 2.6 us off
  near coda in line 153: 29.5 s from a wearer coda, 1.3 us off
  near coda in line 154: 39.7 s from a wearer coda, 0.4 us off
  near coda in line 155: 64.2 s from a wearer coda, 0.3 us off
wrong labels among the 43 near codas: about 5.3, 95% limits 2 to 7
needed for the published silence: 11.9 (half of the simulated recordings), 5.4 (one in twenty of the simulated recordings)
READING: undecided
== Looked at afterwards
  wearer codas: 5%, median, 95% of the level -11, -4, 1 dB re full scale
  near coda in line 24: -13 dB against the five closest wearer codas
  near coda in line 41: -9 dB against the five closest wearer codas
  near coda in line 62: -29 dB against the five closest wearer codas
  near coda in line 65: -24 dB against the five closest wearer codas
  near coda in line 105: -19 dB against the five closest wearer codas, same direction
  near coda in line 106: -29 dB against the five closest wearer codas, same direction
  near coda in line 134: -29 dB against the five closest wearer codas
  near coda in line 152: -13 dB against the five closest wearer codas, same direction
  near coda in line 153: -21 dB against the five closest wearer codas, same direction
  near coda in line 154: -19 dB against the five closest wearer codas, same direction
  near coda in line 155: -4 dB against the five closest wearer codas, same direction
  near codas form 6 runs with less than 30 s between starts; 2 mostly from the wearer's direction: [[105, 106], [152, 153, 154, 155]]
  far codas form 6 runs with less than 30 s between starts; 1 mostly from the wearer's direction: [[15]]
```

- **The limits are too narrow.** They treat the eleven codas as independent, but the six matches form two runs. Four of them are compared with the same coda of the wearer, 25 to 64 s earlier. We had checked how steady the wearer's direction is only up to 10 s for most pairs.

## Independent recount

`python3 -I experiments/miscredit_check.py "$D" --worlds 256 --procs 2`, on [GitHub's machine](https://github.com/lemonleks/whales2human/actions/runs/51048187541). Written from the plan by a separate agent (OpenAI GPT-6.2) that did not read the scorer or its outputs. It uses T-929's loader. Its simulated recordings, matching and overlap estimate are its own.

```text
S19A gate: 1002 silences, 959 starts; HR 0.775679
S04 gate: 244 silences, 234 starts; HR 0.676369
Cox ridge=1; 1 ns times. Signed 3–10 s shifts; unique within-bout joins, uniform 0–1 s lead. Fixed bout, duplicate and unknown-end boundaries; flagged rows are not changed. Hold worlds alternate loss and 2–4 s return if room. Standardized log-HR Euclidean matching, floor pool size, plus-one p-values. Overlap bootstrap: 10,000 within-tag bout resamples.

== S19A ==
0.10 ms: real HR near/far/joining 0.576386/0.929872/2.513774
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.1421 0.2821 0.4183]
Primary: p(labels)=0.41489 (116/281), p(holding)=0.01111 (0/89); only wrong labels fit
Individual labels: nominal grid × (mean achieved, reach) 0%:(0.00%,0.00%), 3%:(3.08%,0.98%), 6%:(5.81%,4.88%), 9%:(8.54%,23.63%), 12%:(10.98%,51.86%), 15%:(13.50%,76.07%), 18%:(15.76%,90.33%), 21%:(18.24%,95.80%), 24%:(20.38%,97.85%), 27%:(21.03%,98.63%), 30%:(21.56%,98.93%)
  thresholds (nominal): half 11.80%, one in twenty 6.02%
  thresholds (mean achieved): half 10.82%, one in twenty 5.83%
Runs of three (128/cell): nominal grid × (mean achieved, reach) 0%:(0.00%,0.00%), 3%:(2.18%,0.00%), 6%:(4.53%,0.20%), 9%:(7.10%,3.12%), 12%:(9.53%,7.81%), 15%:(11.84%,23.63%), 18%:(14.27%,42.97%), 21%:(16.45%,58.01%), 24%:(18.75%,76.17%), 27%:(19.31%,81.45%), 30%:(19.57%,83.98%)
  thresholds (nominal): half 19.40%, one in twenty 10.20%
  thresholds (mean achieved): half 15.29%, one in twenty 8.07%
overlap: near 262/843, far 408/1498; far-looking wearer 136/1423; estimated wrong labels 0.00%, upper 97.5% limit 7.71%
at cap: achieved 7.52%; reach 14.26% (146/1024); enough
0.30 ms: real HR near/far/joining 0.662195/1.051977/2.520412
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.1421 0.2821 0.4183]
0.30 ms primary: p(labels)=0.72340 (203/281), p(holding)=0.02222 (1/89); only wrong labels fit
Variant 1/20 match: p(labels)=0.44681 (251/563), p(holding)=0.00556 (0/179); only wrong labels fit
Variant 1/80 match: p(labels)=0.37589 (52/140), p(holding)=0.02222 (0/44); only wrong labels fit
Variant missing IPI is far: real HR near/far/joining 0.576386/0.929872/2.513774
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.1421 0.2821 0.4183]
Variant missing IPI is far: p(labels)=0.39716 (111/281), p(holding)=0.01111 (0/89); only wrong labels fit
Variant random join: real HR near/far/joining 0.576386/0.929872/2.513774
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.142  0.282  0.4184]
Variant random join: p(labels)=0.19858 (55/281), p(holding)=0.01111 (0/89); only wrong labels fit
Variant 25% wrong labels look far (128/cell): p(labels)=0.76596 (107/140)
Variant 50% wrong labels look far (128/cell): p(labels)=0.97872 (137/140)
Variant 75% wrong labels look far (128/cell): p(labels)=1.00000 (140/140)

== S04 ==
0.10 ms: real HR near/far/joining 0.785102/0.640152/2.039415
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.1309 0.249  0.3624]
Primary: p(labels)=0.01418 (3/281), p(holding)=0.86667 (77/89); only holding back fits
Individual labels: nominal grid × (mean achieved, reach) 0%:(0.00%,0.10%), 3%:(2.90%,0.49%), 6%:(5.81%,1.17%), 9%:(8.71%,2.44%), 12%:(12.03%,5.27%), 15%:(14.94%,7.52%), 18%:(18.26%,15.72%), 21%:(21.16%,21.09%), 24%:(24.07%,28.32%), 27%:(26.97%,36.82%), 30%:(29.88%,43.75%)
  thresholds (nominal): half >30.00%, one in twenty 11.71%
  thresholds (mean achieved): half >29.88%, one in twenty 11.71%
Runs of three (128/cell): nominal grid × (mean achieved, reach) 0%:(0.00%,0.00%), 3%:(1.24%,0.78%), 6%:(4.98%,0.20%), 9%:(7.47%,1.56%), 12%:(11.20%,2.15%), 15%:(13.69%,2.54%), 18%:(17.43%,6.64%), 21%:(19.92%,6.64%), 24%:(23.65%,11.13%), 27%:(26.14%,17.77%), 30%:(28.63%,20.70%)
  thresholds (nominal): half >30.00%, one in twenty 16.80%
  thresholds (mean achieved): half >28.63%, one in twenty 15.93%
overlap: near 39/99, far 54/142; far-looking wearer 34/274; estimated wrong labels 0.00%, upper 97.5% limit 20.54%
at cap: achieved 20.33%; reach 20.51% (210/1024); enough
0.30 ms: real HR near/far/joining 0.719791/0.694712/2.049903
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.131  0.2493 0.3626]
0.30 ms primary: p(labels)=0.06738 (18/281), p(holding)=0.66667 (59/89); not separable
Variant 1/20 match: p(labels)=0.00887 (4/563), p(holding)=0.90000 (161/179); only holding back fits
Variant 1/80 match: p(labels)=0.01418 (1/140), p(holding)=0.88889 (39/44); only holding back fits
Variant missing IPI is far (no missing intervals): p(labels)=0.01418 (3/281), p(holding)=0.86667 (77/89); only holding back fits
Variant random join: real HR near/far/joining 0.785102/0.640152/2.039415
  worlds: labels 256/cell (11264), holding 128/cell (3584); mean planted/eligible by join target: [0.     0.131  0.2489 0.3624]
Variant random join: p(labels)=0.00709 (1/281), p(holding)=0.88889 (79/89); only holding back fits
Variant 25% wrong labels look far (128/cell): p(labels)=0.03546 (4/140)
Variant 50% wrong labels look far (128/cell): p(labels)=0.12057 (16/140)
Variant 75% wrong labels look far (128/cell): p(labels)=0.33333 (46/140)
Fisher at 0.10 ms: p(labels)=0.03611, p(holding)=0.05434; opposite set readings; no joint conclusion (Fisher alone: only holding back fits)
Fisher at 0.30 ms: p(labels)=0.19600, p(holding)=0.07722; not separable
```

`python3 -I experiments/miscredit_check.py "$D" --direction`, on a Mac, with its own estimate of the delays:

```text
Stereo: 218 joined clips (1390 skipped); 1272 accepted clicks
wearer: 108 codas, 107 measured, 0 overlap another wearer coda; gap ≥1 s: 108, 107 measured, 106 with measured anchor, 105 match
near: 43 codas, 42 measured, 28 overlap another wearer coda; gap ≥1 s: 12, 11 measured, 11 with measured anchor, 6 match
  near line 24: gap 2.622 s to wearer 23, |Δ| 20.749 µs (different)
  near line 41: gap 5.198 s to wearer 42, |Δ| 10.549 µs (different)
  near line 62: gap 3.967 s to wearer 61, |Δ| 17.047 µs (different)
  near line 65: gap 1.288 s to wearer 64, |Δ| 11.867 µs (different)
  near line 105: gap 2.464 s to wearer 104, |Δ| 0.107 µs (match)
  near line 106: gap 3.432 s to wearer 108, |Δ| 1.250 µs (match)
  near line 134: gap 1.058 s to wearer 135, |Δ| 18.957 µs (different)
  near line 152: gap 24.779 s to wearer 151, |Δ| 2.751 µs (match)
  near line 153: gap 29.533 s to wearer 151, |Δ| 1.298 µs (match)
  near line 154: gap 39.713 s to wearer 151, |Δ| 0.395 µs (match)
  near line 155: gap 64.160 s to wearer 151, |Δ| 0.203 µs (match)
far: 67 codas, 65 measured, 28 overlap another wearer coda; gap ≥1 s: 32, 31 measured, 31 with measured anchor, 4 match
Wrong labels among 43 near codas: 5.80 (95% limits 1.53–9.39, independent Jeffreys rate draws); undecided. Unpaired eligible near codas assumed to have the same match rate as paired ones.
Additional: consecutive eligible paired codas within each kind and REC; gap <30 s; ties do not match.
  near: 3/7 episodes match; sizes 1,1,2,1,3,1,2
  far: 1/6 episodes match; sizes 1,3,1,1,14,11
```

- **Where the plan was open,** the agent chose: joins never move the same coda twice, withheld starts alternate between lost and returning, and runs of three stay within a bout. Neither choice changes a reading.
- **Fisher's value for holding back differs:** 0.054 here, 0.022 in the scored run. The plan draws no joint conclusion when the two sets give opposite readings, so nothing depends on it.

## Push times (fork activity log)

```text
2026-12-22T10:12:24Z branch_creation 22f196905  first version of the plan
2026-12-22T11:18:15Z push 822eb857f  plan and scorer, frozen
2026-12-22T11:31:28Z push cdcafa7ed  additions asked for in review
2026-12-22T11:38:51Z push c2aef49bd  rule for the direction of the near codas
```
