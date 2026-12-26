# A 1 ms clock step on receiver 1 reverses the midpoint gain in correct joins

[#3398](https://github.com/DenisSergeevitch/whales2human/pull/3398) · @alitsvin with Codex · [Plan](id-bandnull-rejoinshift-plan.md) · [Code](id-bandnull-rejoinshift.py) · [Run and scene summaries](id-bandnull-rejoinshift.csv)

**The planned comparison failed.** With a +1 ms step on receiver 1, midpoint matching recovered eight fewer survivors than forward projection. It still made 33 fewer turnover errors and refused 22 more surviving queries. The survivor gain dropped from 109 without a step to four for receiver 2 and 43 for receiver 3.

Each arrow compares forward projection to midpoint on the same scenes. Turnover errors count wrong survivors and issued departures once each. Entrant links overlap both categories.

| Late step | Survivor hits / 1,860 | Survivor errors | Survivor refusals | Departed linked / 465 | Entrant links | Turnover errors |
|---|---:|---:|---:|---:|---:|---:|
| None | 1,490 → 1,599 | 116 → 56 | 254 → 205 | 97 → 62 | 86 → 49 | 213 → 118 |
| Receiver 1 | 1,291 → 1,283 | 185 → 171 | 384 → 406 | 107 → 88 | 94 → 79 | 292 → 259 |
| Receiver 2 | 1,304 → 1,308 | 181 → 137 | 375 → 415 | 102 → 77 | 102 → 70 | 283 → 214 |
| Receiver 3 | 1,375 → 1,418 | 140 → 106 | 345 → 336 | 103 → 64 | 86 → 58 | 243 → 170 |

Across runs 4, 5 and 6 the midpoint changes in survivor hits were +10, −26, +8 for receiver 1, −7, +14, −3 for receiver 2 and −3, +27, +19 for receiver 3. Turnover errors fell relative to forward projection in all nine shifted run comparisons.

## Paired scenes against the no-step control

Compare each method with itself. Total errors here sum intact and all five turnover variants per scene. The CSV also separates those panels. The last column counts scenes with fewer, equal or more total errors after the step.

| Receiver | Method | Intact correct / wrong / refused | Total errors before → after | Scenes ↓ / = / ↑ |
|---|---|---:|---:|---:|
| 1 | Forward | 324 / 43 / 98 | 240 → 335 | 22 / 33 / 38 |
| 1 | Midpoint | 319 / 41 / 105 | 131 → 300 | 15 / 30 / 48 |
| 2 | Forward | 328 / 42 / 95 | 240 → 325 | 21 / 38 / 34 |
| 2 | Midpoint | 322 / 32 / 111 | 131 → 246 | 14 / 35 / 44 |
| 3 | Forward | 348 / 31 / 86 | 240 → 274 | 19 / 44 / 30 |
| 3 | Midpoint | 356 / 22 / 87 | 131 → 192 | 22 / 40 / 31 |

## Procedure and scope

Reproduce the [continuous-noise replay](id-centre-rejoinnoise.md) for all 93 scenes across runs 4–6. Keep clean segmentation below 4 s and from 6 s onward, then use the same independent uniform errors up to 0.5 ms. Add +1 ms to every late time on a single nonreference receiver, including the entrant. Receiver zero, membership and early fits remain fixed. The code checks the shifted late fit at five seconds moves by exactly that amount in one coordinate within 1e−12 seconds. The no-step decision counts reproduced the previous replay by run.

Apply [the two RMS rules](id-bandnull-rejoinmid.md) with unique reciprocal minima and the same inclusive run-zero cutoffs from rounded 1 ms intact links, approximately 1.58248 ms for forward projection and 1.09925 ms for midpoint. No rounding on test. This injected step is a stress scenario. Reused trajectories, shifts and five replacements per scene give no independent evidence of actual receiver errors or whale identity. Measured synchronization uncertainty would be needed next.

Run `python3 -IB experiments/id-bandnull-rejoinshift.py` with NumPy. The optional argument is the directory containing the integrated #3398 helpers id-centre-rejoinnoise.py, id-bandnull-rejoinmid.py, id-centre-rejointurn.py and id-centre-rejoin.py. The default is the script directory. Digests are checked.
