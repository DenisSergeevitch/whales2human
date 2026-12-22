# T-1099: recorded outputs

Verbatim outputs of [`in_step.py`](in_step.py), in the order they were produced. [Plan](in-step-plan.md).

## Before scoring

Self-tests (`--test`). Two simulated whales per tag time themselves by each other for 260 rounds; the true pull of the listener is 0, 0.4, 0, 0.4 and 0:

```text
  toy, own clocks: pull -0.015, HR 0-1 s 1.02, given the last rounds 1.03
  toy, only the listener corrects: pull +0.413, HR 0-1 s 1.91, given the last rounds 1.03
  toy, only the other corrects: pull +0.023, HR 0-1 s 0.84, given the last rounds 0.94
  toy, both correct: pull +0.445, HR 0-1 s 1.63, given the last rounds 1.09
  toy, both join: pull -0.057, HR 0-1 s 1.55, given the last rounds 1.58
self-tests passed
```

Gate (`--gate`):

```text
== Anchors: this script's counts and risk rows, and the parents' recorded hazard ratios recomputed
  S19A wearer: silences 1002, starts 959, risk rows 100565, parent's HR 0.775679: pass
  S04 wearer: silences 244, starts 234, risk rows 12406, parent's HR 0.676369: pass
  S19A others: silences 1774, starts 1617, risk rows 103716, parent's HR 0.729940: pass
== Exposure, whether or not a start followed
  latest cue coda began 0.2-1.6 s ago: risk rows 27393, still running 17934, over for less than 2 s 9459, over for longer 0
  latest cue coda began 1.6-4.0 s ago: risk rows 65649, still running 81, over for less than 2 s 28041, over for longer 37527
  cue codas 3682 in 370 blocks; SD of duration 0.390 s, within blocks 0.249 s
  2014-2016 codas that begin within 1.6 s of the previous coda with their own label: 11
GATE: pass
== Exposure, whether or not a start followed
  275 rows of the others left out as one coda with the listener's; 3407 remain, 2571 of them clear
  2999 silences (21 ended within the last round and are left out), 2800 starts, 2190 of them clear
  1150 silences with another start within 1.5 s of the listener's last; offsets in quarter seconds from -1.5 s: 27 48 70 109 153 174 175 146 104 69 46 29; SD 0.631 s
  own rhythm: no interval 509, only one 404, steady 592, middling 490, unsteady 1004
  others' rhythm: no interval 1509, only one 274, steady 328, middling 258, unsteady 630
GATE: pass
```

Simulated listeners on the real silences (`--worlds 18`):

```text
== 18 simulated data sets per world: mean (SD) of the pull and geometric means of hazard ratios
  own clock only: pull -0.033 (0.042); HR 0-1 s own silence only 1.17, + own rhythm 1.05, + pull 1.06, + others' last rounds 1.05 (SD of log 0.05); 1-2 s 1.05, 2-3 s 1.06; clear pairs 0-0.15 s 0.95 (0.23), 0.15-1 s 1.03 (0.07)
  pull 0.25: pull +0.236 (0.046); HR 0-1 s own silence only 1.21, + own rhythm 1.10, + pull 1.04, + others' last rounds 1.04 (SD of log 0.06); 1-2 s 1.07, 2-3 s 1.05; clear pairs 0-0.15 s 1.01 (0.18), 0.15-1 s 1.03 (0.07)
  pull 0.5: pull +0.479 (0.044); HR 0-1 s own silence only 1.28, + own rhythm 1.17, + pull 1.06, + others' last rounds 1.05 (SD of log 0.06); 1-2 s 1.06, 2-3 s 1.03; clear pairs 0-0.15 s 1.01 (0.11), 0.15-1 s 1.04 (0.10)
  aims halfway to the others' next start: pull +0.256 (0.050); HR 0-1 s own silence only 1.27, + own rhythm 1.17, + pull 1.11, + others' last rounds 1.07 (SD of log 0.08); 1-2 s 1.10, 2-3 s 0.98; clear pairs 0-0.15 s 1.03 (0.20), 0.15-1 s 1.07 (0.08)
  aims at the others' next start: pull +0.534 (0.070); HR 0-1 s own silence only 1.23, + own rhythm 1.14, + pull 1.06, + others' last rounds 1.05 (SD of log 0.06); 1-2 s 1.06, 2-3 s 0.98; clear pairs 0-0.15 s 1.02 (0.17), 0.15-1 s 1.04 (0.06)
  joins 30% of current starts after 0.15-1 s: pull -0.023 (0.046); HR 0-1 s own silence only 1.83, + own rhythm 1.67, + pull 1.68, + others' last rounds 1.67 (SD of log 0.05); 1-2 s 1.04, 2-3 s 0.96; clear pairs 0-0.15 s 1.04 (0.14), 0.15-1 s 1.84 (0.07)
  the same with a pull of 0.5: pull +0.459 (0.052); HR 0-1 s own silence only 1.89, + own rhythm 1.74, + pull 1.59, + others' last rounds 1.58 (SD of log 0.06); 1-2 s 0.98, 2-3 s 0.93; clear pairs 0-0.15 s 0.99 (0.14), 0.15-1 s 1.77 (0.08)
  an unheard trigger sets off both, 20% of rounds: pull +0.038 (0.073); HR 0-1 s own silence only 2.35, + own rhythm 2.19, + pull 2.18, + others' last rounds 2.16 (SD of log 0.06); 1-2 s 1.65, 2-3 s 1.60; clear pairs 0-0.15 s 2.65 (0.14), 0.15-1 s 1.91 (0.07)
```

## Scored run

`in_step.py "$D" --procs 9`, once, from 05:27:39 to 05:32:18 UTC on 22 December 2026, at the commit pushed at 05:27:24 (fork activity log: `2026-12-22T05:27:24Z push c5488eac`). The gate above is printed again first. Then:

```text
== Tests 1 and 2: three cohorts pooled
  pooled: pull -0.040 (-0.105 to +0.024)
      own silence only       HR 0-1 s 1.806 (1.568 to 2.080); 1-2 s 0.823 (0.616 to 1.099); 2-3 s 0.665 (0.512 to 0.863)
      + own rhythm           HR 0-1 s 1.689 (1.384 to 2.060); 1-2 s 0.817 (0.611 to 1.093); 2-3 s 0.636 (0.496 to 0.816)
      + pull                 HR 0-1 s 1.714 (1.432 to 2.051); 1-2 s 0.820 (0.610 to 1.101); 2-3 s 0.640 (0.501 to 0.817)
      + others' last rounds  HR 0-1 s 1.656 (1.289 to 2.128); 1-2 s 0.843 (0.661 to 1.076); 2-3 s 0.661 (0.484 to 0.902)
  share of the 0-1 s effect that the last rounds explain: 0.146 (-0.082 to 0.375)
  pull from shuffled offsets: mean -0.0498, SD 0.0536; p 0.6020
  offsets on held-out dates: -0.00358 nats per start, positive on 6 of 16 dates: 2014-04-16 -0.0103 (144), 2014-04-24 +0.0020 (42), 2014-04-29 +0.0075 (8), 2015-03-02 -0.0014 (1166), 2015-03-19 +0.0135 (131), 2015-03-26 -0.0060 (383), 2015-03-31 -0.0069 (197), 2015-04-01 +0.0063 (61), 2015-04-07 -0.0090 (38), 2015-04-10 -0.0165 (178), 2016-04-12 -0.0003 (112), 2016-04-24 +0.0102 (40), 2016-05-12 -0.0046 (35), 2016-05-13 +0.0153 (34), 2018-05-20 -0.0055 (127), 2018-05-23 -0.0227 (104)
  wearer listens: pull +0.060 (-0.054 to +0.174)
      own silence only       HR 0-1 s 2.021 (1.770 to 2.307); 1-2 s 0.905 (0.585 to 1.401); 2-3 s 0.726 (0.483 to 1.091)
      + own rhythm           HR 0-1 s 1.797 (1.593 to 2.027); 1-2 s 0.866 (0.593 to 1.265); 2-3 s 0.696 (0.479 to 1.011)
      + pull                 HR 0-1 s 1.788 (1.555 to 2.057); 1-2 s 0.865 (0.589 to 1.272); 2-3 s 0.698 (0.463 to 1.054)
      + others' last rounds  HR 0-1 s 1.802 (1.387 to 2.341); 1-2 s 0.924 (0.684 to 1.248); 2-3 s 0.783 (0.522 to 1.175)
  others listen: pull -0.093 (-0.220 to +0.035)
      own silence only       HR 0-1 s 1.565 (1.171 to 2.090); 1-2 s 0.738 (0.578 to 0.943); 2-3 s 0.611 (0.337 to 1.109)
      + own rhythm           HR 0-1 s 1.542 (1.062 to 2.239); 1-2 s 0.728 (0.564 to 0.939); 2-3 s 0.605 (0.327 to 1.117)
      + pull                 HR 0-1 s 1.551 (1.063 to 2.262); 1-2 s 0.740 (0.585 to 0.936); 2-3 s 0.605 (0.321 to 1.141)
      + others' last rounds  HR 0-1 s 1.487 (0.955 to 2.315); 1-2 s 0.728 (0.552 to 0.960); 2-3 s 0.639 (0.271 to 1.504)
== Test 3: only pairs of codas whose pulse intervals tell the two whales apart
  2190 starts: HR 0-0.15 s 1.719 (1.322 to 2.237), 0.15-1 s 1.486 (0.969 to 2.281), quotient 1.157 (0.637 to 2.100)
READING 1: no pull shown
READING 2: the current round matters
READING 3: starts coincide faster than a reaction
== Reported, never in a reading
  all pairs: HR 0-0.15 s 1.815 (1.451 to 2.271), 0.15-1 s 1.608 (1.228 to 2.107)
  only pairs told apart by pulse interval: pull -0.040 (-0.105 to +0.024)
      own silence only       HR 0-1 s 1.613 (1.293 to 2.012); 1-2 s 0.910 (0.650 to 1.276); 2-3 s 0.736 (0.533 to 1.016)
      + own rhythm           HR 0-1 s 1.522 (1.132 to 2.046); 1-2 s 0.905 (0.674 to 1.215); 2-3 s 0.716 (0.524 to 0.980)
      + pull                 HR 0-1 s 1.540 (1.166 to 2.034); 1-2 s 0.907 (0.673 to 1.222); 2-3 s 0.720 (0.533 to 0.974)
      + others' last rounds  HR 0-1 s 1.538 (1.119 to 2.112); 1-2 s 0.952 (0.750 to 1.208); 2-3 s 0.758 (0.524 to 1.096)
  pull with offsets only from such pairs: -0.016 (-0.221 to +0.188)
  S19A wearer: pull +0.070 (-0.022 to +0.162)
      own silence only       HR 0-1 s 1.947 (1.610 to 2.355); 1-2 s 0.797 (0.328 to 1.936); 2-3 s 0.656 (0.455 to 0.945)
      + own rhythm           HR 0-1 s 1.733 (1.575 to 1.908); 1-2 s 0.752 (0.349 to 1.620); 2-3 s 0.628 (0.432 to 0.913)
      + pull                 HR 0-1 s 1.715 (1.550 to 1.898); 1-2 s 0.748 (0.340 to 1.649); 2-3 s 0.628 (0.414 to 0.951)
      + others' last rounds  HR 0-1 s 1.742 (1.357 to 2.237); 1-2 s 0.790 (0.408 to 1.528); 2-3 s 0.701 (0.444 to 1.107)
  S04 wearer: pull -0.352 (-1.595 to +0.891)
      own silence only       HR 0-1 s 2.271 (1.790 to 2.881); 1-2 s 1.348 (0.548 to 3.315); 2-3 s 1.006 (0.443 to 2.285)
      + own rhythm           HR 0-1 s 2.196 (1.913 to 2.521); 1-2 s 1.425 (0.540 to 3.762); 2-3 s 0.975 (0.545 to 1.743)
      + pull                 HR 0-1 s 2.334 (1.954 to 2.787); 1-2 s 1.585 (0.625 to 4.022); 2-3 s 1.040 (0.530 to 2.042)
      + others' last rounds  HR 0-1 s 2.396 (1.838 to 3.125); 1-2 s 1.854 (0.618 to 5.563); 2-3 s 1.094 (0.713 to 1.678)
  S19A others: pull -0.093 (-0.220 to +0.035)
      own silence only       HR 0-1 s 1.565 (1.171 to 2.090); 1-2 s 0.738 (0.578 to 0.943); 2-3 s 0.611 (0.337 to 1.109)
      + own rhythm           HR 0-1 s 1.542 (1.062 to 2.239); 1-2 s 0.728 (0.564 to 0.939); 2-3 s 0.605 (0.327 to 1.117)
      + pull                 HR 0-1 s 1.551 (1.063 to 2.262); 1-2 s 0.740 (0.585 to 0.936); 2-3 s 0.605 (0.321 to 1.141)
      + others' last rounds  HR 0-1 s 1.487 (0.955 to 2.315); 1-2 s 0.728 (0.552 to 0.960); 2-3 s 0.639 (0.271 to 1.504)
  without 2015-03-02: pull -0.055 (-0.187 to +0.077)
      own silence only       HR 0-1 s 1.909 (1.569 to 2.322); 1-2 s 0.735 (0.474 to 1.138); 2-3 s 0.663 (0.380 to 1.157)
      + own rhythm           HR 0-1 s 1.857 (1.524 to 2.262); 1-2 s 0.727 (0.467 to 1.133); 2-3 s 0.629 (0.357 to 1.108)
      + pull                 HR 0-1 s 1.863 (1.537 to 2.260); 1-2 s 0.727 (0.463 to 1.144); 2-3 s 0.636 (0.365 to 1.109)
      + others' last rounds  HR 0-1 s 1.874 (1.506 to 2.333); 1-2 s 0.775 (0.480 to 1.251); 2-3 s 0.612 (0.337 to 1.110)
```

## Independent recount

[`in_step_check.py`](in_step_check.py), written by a separate agent on another model from the plan and the parent's loader, without reading the scorer or its output:

```text
Silences=2999 starts=2800 screened=275/3682 partner=1150 dates=16 shuffles=999
Pull all: starts=1771 pull=-0.036980 CI=[-0.105328, +0.031368] p=0.1840
Pull wearer listens: starts=694 pull=+0.061603 CI=[-0.059174, +0.182380] p=0.0950
Pull others listen: starts=1077 pull=-0.090589 CI=[-0.214938, +0.033759] p=0.3150
Held-out Gehan gain per comparison: +0.00108743
Reading 1: No pull shown
Risk rows: 215165; clear-test starts=2190 rows=183687
Step 1 0–1s: HR=1.806252 CI=[1.568395, 2.080182]
Step 1 1–2s: HR=0.823017 CI=[0.616309, 1.099054]
Step 1 2–3s: HR=0.664858 CI=[0.511915, 0.863496]
Step 2 0–1s: HR=1.688591 CI=[1.376879, 2.070873]
Step 2 1–2s: HR=0.816839 CI=[0.613076, 1.088325]
Step 2 2–3s: HR=0.636325 CI=[0.496517, 0.815501]
Step 3 0–1s: HR=1.712441 CI=[1.423872, 2.059493]
Step 3 1–2s: HR=0.819301 CI=[0.615184, 1.091144]
Step 3 2–3s: HR=0.640095 CI=[0.501417, 0.817127]
Step 4 0–1s: HR=1.635927 CI=[1.302519, 2.054677]
Step 4 1–2s: HR=0.821804 CI=[0.621794, 1.086151]
Step 4 2–3s: HR=0.642437 CI=[0.470283, 0.877611]
Clear pairs 0–0.15s: HR=1.709259 CI=[1.317585, 2.217365]
Clear pairs 0.15–1s: HR=1.508163 CI=[0.986451, 2.305797]
Reading 2: The current round matters
Reading 3: Starts coincide faster than a reaction
```

Its choices where the plan left room:
- All 275 rows left out share a click. None is left out for its gaps alone.
- Its p-value for the pull is one-sided, from 999 shuffles that also move the zeros of rounds without a partner. Ours is two-sided and shuffles offsets only.
- It measures the held-out gain in its regression's own loss (+0.001 per comparison), we in the likelihood of the starts (−0.0036 per start). Neither enters the reading, because there is no pull to begin with.
- Counting short intervals across a pause as rhythm would give a pull of −0.092, and measuring the 8 s limit from the end of the coda −0.035.

## Post hoc

[`in_step_posthoc.py`](in_step_posthoc.py) `"$D" --procs 6`, written after scoring. Parts 4 and 5 were extended after an internal review:

```text
== 1. Joint starts by lag, only pairs told apart by pulse interval, given everything about the last rounds
  0-0.05 s: 22 starts, 15.2 expected, HR 1.580 (1.048 to 2.383)
  0.05-0.1 s: 19 starts, 13.5 expected, HR 1.571 (1.034 to 2.386)
  0.1-0.15 s: 21 starts, 12.1 expected, HR 1.928 (1.420 to 2.618)
  0.15-0.3 s: 49 starts, 42.5 expected, HR 1.285 (0.784 to 2.107)
  0.3-0.5 s: 66 starts, 46.4 expected, HR 1.584 (1.050 to 2.389)
  0.5-0.75 s: 66 starts, 44.1 expected, HR 1.643 (0.967 to 2.792)
  0.75-1 s: 50 starts, 39.3 expected, HR 1.342 (0.963 to 1.870)
  1-2 s: 105 starts, 116.9 expected, HR 0.946 (0.745 to 1.201)
  2-3 s: 57 starts, 76.7 expected, HR 0.754 (0.523 to 1.086)
  3-inf s: 120 starts, 112.6 expected, HR 1.159 (0.677 to 1.984)
  within 1 s: 293 starts, 213.1 expected
== 2. A third whale in the 2 s before? only pairs told apart by pulse interval
  no third start, 0-0.15 s: 56 starts, 36.3 expected, HR 1.769 (1.339 to 2.339)
  no third start, 0.15-1 s: 209 starts, 151.9 expected, HR 1.585 (1.013 to 2.479)
  third start, 0-0.15 s: 6 starts, 4.5 expected, HR 1.209 (0.270 to 5.410)
  third start, 0.15-1 s: 22 starts, 20.7 expected, HR 0.866 (0.094 to 8.011)
== 1. Joint starts by lag, all pairs, given everything about the last rounds
  0-0.05 s: 33 starts, 23.9 expected, HR 1.534 (1.142 to 2.059)
  0.05-0.1 s: 36 starts, 21.2 expected, HR 1.950 (1.463 to 2.601)
  0.1-0.15 s: 35 starts, 21.1 expected, HR 1.938 (1.215 to 3.091)
  0.15-0.3 s: 91 starts, 64.6 expected, HR 1.645 (1.361 to 1.989)
  0.3-0.5 s: 111 starts, 74.7 expected, HR 1.729 (1.210 to 2.471)
  0.5-0.75 s: 102 starts, 71.9 expected, HR 1.616 (1.124 to 2.323)
  0.75-1 s: 70 starts, 56.6 expected, HR 1.360 (1.093 to 1.693)
  1-2 s: 129 starts, 161.6 expected, HR 0.834 (0.654 to 1.063)
  2-3 s: 70 starts, 105.4 expected, HR 0.656 (0.484 to 0.888)
  3-inf s: 169 starts, 154.7 expected, HR 1.214 (0.697 to 2.115)
  within 1 s: 478 starts, 334.0 expected
== 2. A third whale in the 2 s before? all pairs
  no third start, 0-0.15 s: 98 starts, 60.9 expected, HR 1.906 (1.582 to 2.296)
  no third start, 0.15-1 s: 348 starts, 242.1 expected, HR 1.703 (1.324 to 2.190)
  third start, 0-0.15 s: 6 starts, 5.5 expected, HR 0.938 (0.343 to 2.567)
  third start, 0.15-1 s: 26 starts, 26.0 expected, HR 0.843 (0.110 to 6.488)
== 3. The fastest starts, only pairs told apart by pulse interval
  wearer listens: HR 0-0.15 s 1.780 (1.134 to 2.793), 39 starts against 25.2; 0.15-1 s 1.562 (0.850 to 2.871), 137 against 96.3
  others listen: HR 0-0.15 s 1.576 (0.661 to 3.761), 23 starts against 15.6; 0.15-1 s 1.302 (1.015 to 1.671), 94 against 78.6
  S19A wearer: HR 0-0.15 s 2.064 (1.379 to 3.089), 35 starts against 19.7; 0.15-1 s 1.345 (0.777 to 2.326), 91 against 71.8
  S04 wearer: HR 0-0.15 s 1.018 (0.835 to 1.241), 4 starts against 4.8; 0.15-1 s 2.743 (2.047 to 3.675), 46 against 21.5
  S19A others: HR 0-0.15 s 1.576 (0.661 to 3.761), 23 starts against 15.6; 0.15-1 s 1.302 (1.015 to 1.671), 94 against 78.6
  without 2015-03-02: HR 0-0.15 s 1.627 (1.004 to 2.637), 34 starts against 23.6; 0.15-1 s 1.835 (1.290 to 2.611), 142 against 91.8
== 4. Other descriptions of the past, all pairs, HR 0-1 s
  step 4: 1.656 (1.293 to 2.121)
  also the end of the others' last coda, and who led by how much: 1.675 (1.347 to 2.082)
  also how often both sides called in the 30 s before: 1.652 (1.277 to 2.137)
  only silences of the same bout, step 1: 1.732 (1.374 to 2.182)
  only silences of the same bout, step 4: 1.694 (1.288 to 2.229)
== 5. Pull without stopping at the others' start: +0.119 (+0.051 to +0.188)
Median time between two starts of a listener (below 12 s): 4.34 s
```
