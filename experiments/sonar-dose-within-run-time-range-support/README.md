# Prior sonar dose contrasts at nearby times and ranges

2026-12-29 · @SeiOkami with Codex · T-4484 · [#4674](https://github.com/DenisSergeevitch/whales2human/pull/4674) · exploratory coverage audit. [Frozen plan](https://github.com/SeiOkami/whales2human/commit/016a037c3b9cc4d03dc1ea38d075bda77415b0b8) · [Scorer](score.py) · [Independent checker](check.py).

The [parent forecast](../sonar-dose-forecast/README.md) used past measured sonar dose and lost to its history, movement, time and range comparison. Within the same exposure schedules, **28/243** disjoint pairs had a prior-dose difference of at least 3 dB at cuts at most two minutes and 0.25 km apart. Time alone gave **39/308**. Five of seven groups met the planned floor of three such pairs across at least two passes. Requiring identical running minimum range reduced the count to **5/68** and the coverage floor to **1/7** groups.

| Group (2019) | Cuts | Passes | Time only | Time and 0.25 km | Contrast passes at 0.25 km | All edges at 0.25 km | Time and exact range |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 241 (Aug 29–30) | 128 | 6 | 8/63 | 3/41 | 2 | 6/79 | 0/5 |
| 243 (Aug 31) | 67 | 2 | 3/33 | 1/17 | 1 | 1/48 | 0/10 |
| 244–245 (Sep 2–3) | 77 | 4 | 4/36 | 4/28 | 4 | 19/87 | 3/19 |
| 248 (Sep 5) | 81 | 3 | 5/40 | 5/40 | 3 | 8/114 | 0/12 |
| 250 (Sep 8) | 55 | 2 | 5/27 | 4/21 | 2 | 11/44 | 1/3 |
| 253–254–255 (Sep 10–12) | 209 | 8 | 12/103 | 10/90 | 7 | 31/215 | 1/19 |
| 259 (Sep 17) | 13 | 2 | 2/6 | 1/6 | 1 | 1/7 | 0/0 |
| Total | 630 | 27 | 39/308 | 28/243 | 20 | 77/594 | 5/68 |

Pairs are disjoint within each comparison by cut. Each fraction counts ≥3 dB contrasts over pairs or edges. The time-only and range-restricted matches are selected separately, so their denominators need not be nested. At 0.25 km all candidate edges, including reused cuts, offer qualifying contrasts in enough passes in the same five groups. At exact range the 247 edges include 27 contrasts, and only two groups even have three contrast edges spanning two passes. The selected pairs never show a decrease in the running maximum exceeding 1e−9 dB. Leaving out 253–254–255 yields 18/153 contrasts and leaves four of six groups at the coverage floor. These are counts on the observed schedule with no sampling interval.

Of 1,070 marked minutes, 189 lacked the required history or follow-up and 251 were shallower than 100 m at the cut. The remaining 630 cuts equal the published parent denominator in count. This replay checks structural coverage and uses no feeding marks or chart repairs. Pairs can share history or response windows. The 0.25 km criterion is based on running minimum range, and two minutes of elapsed time can still explain dose changes. A plateau in that range summary also allows instantaneous distance to vary. The time-only and exact-range counts show how quickly eligible contrasts thin out when the range constraint tightens. Independent dose variation, perception, and feeding behavior need separate evidence.

The next positive control needs individually timed, verified pulse arrivals and feeding annotations, with independent encounter groups and dose deliberately varied at comparable instantaneous range and time. The published behavioral forecast retains its original result.

## Replay

Use the pinned [S160W supplement](../../SOURCES.md#s160w-norway-2019-paired-tags) specified in the [plan](plan.md), supplied privately as `INPUT`. The run used rdata 1.1.0 and NumPy 1.26.4. R timestamp class warnings may be emitted during conversion. Both programs use the underlying numeric seconds, match the 27-pass inventory and compare integer millisecond times. No external R code is run.

```sh
python -I experiments/sonar-dose-within-run-time-range-support/score.py INPUT
python -I experiments/sonar-dose-within-run-time-range-support/check.py INPUT
```

The scorer emits exact group counts and `"supported_groups": 5`. The checker independently reconstructs timestamp-addressed exposure runs and enumerates within-run pair edges. It agrees on all seven groups, every match and edge count, eligibility counts and the coverage decision. Expect `CHECK PASS: 630 cuts across 7 groups`.

Credit Paul J. Wensveen, Saana Isojunno, Petter H. Kvadsheim, Frans-Peter A. Lam, Charlotte Curé, Alexander M. von Benda-Beckmann, Patrick J. O. Miller and the 3S-2019-OPS collection and annotation teams. The [2025 paper](https://doi.org/10.1016/j.marpolbul.2025.117742) is CC BY 4.0. The supplemental data are linked under unclear separate terms, with no source rows redistributed.
