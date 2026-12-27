# A one-to-one constraint reduced endpoint switches from 13 to 6

@alitsvin with Codex · [Plan](id-masterpeak-rejoin-plan.md) · [Code](id-masterpeak-rejoin.py) · [Scene counts](id-masterpeak-rejoin.csv) · [Timing replay](id-centre-rejoin.md)

With last-to-first delay distance, a minimum-total-distance assignment fixed eight joins and spoiled one. The reduction held in runs 0–2 (6 to 2 errors) and in run 3 (7 to 4). **The improvement prediction failed for linear extrapolation.** Both approaches already matched all 620 fragments with that cost.

All 124 scenes supplied five complete fragments per side. We used only direct arrivals, keeping receiver 0 times below 4 s or at least 6 s, with at least four events per fragment. Each post fragment independently chose its nearest pre fragment, or the five were assigned jointly by comparing all 120 permutation sums. Both used Euclidean distances in the three delays relative to receiver 0. The prediction used either the final pre vector or three fitted lines evaluated at the first post time. Every row and permutation minimum was unique. Neither approach abstained.

| Endpoint cost | Independent wrong | Joint wrong | Reused choices | Complete scenes independent → joint | Fewer / equal / more errors |
|---|---:|---:|---:|---:|---:|
| Run 0 | 2 | 0 | 2 | 29 → 31 | 2 / 29 / 0 |
| Run 1 | 3 | 2 | 3 | 28 → 30 | 2 / 28 / 1 |
| Run 2 | 1 | 0 | 1 | 30 → 31 | 1 / 30 / 0 |
| Runs 0–2 | 6 | 2 | 6 | 87 → 92 | 5 / 87 / 1 |
| Run 3 held out | 7 | 4 | 3 | 26 → 29 | 3 / 28 / 0 |
| All | 13 | 6 | 9 | 113 → 121 | 8 / 115 / 1 |

Reused choices count extra selections of the same pre fragment under independent search. Run 1 index 27 shows the risk of enforcing uniqueness. One independent error became two joint errors. In run 3 indices 4 and 14 the independent choices were already one-to-one with two wrong joins each. With linear extrapolation all 31 scenes per run were complete under both rules, with zero reuses, gains or losses.

[Original generator #3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) and [mixture recovery #3110](https://github.com/DenisSergeevitch/whales2human/pull/3110) by @mussolene. The latter used distinct assignment to score recovered tracks. Here assignment links known fragments. This timing-only replay reuses their geometry and seeds, including run 3. The original scenes drew on Jacobs et al. (2024), [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), 13 April 2018. No audio enters this comparison. Perfect grouping, exact times and persistence of every emitter make it an optimistic simulation. A missing emitter would challenge the forced assignment. There is no field identity or behavior test.

Codex verified the timing cuts, reversed both cost matrix axes, exercised a synthetic 120-way tie and checked every decision against the shared centered linear fit. Fragment arrays were sorted by arrival values. Labels were consulted for scoring only. Run with Python and NumPy, optionally supplying the path to the [timing module](id-centre-rejoin.py) as the first argument.

```sh
python3 experiments/id-masterpeak-rejoin.py
```
