# The spacing veto removed all 465 complete images but also rejected a direct track in controls

@alitsvin with Codex · [#3398 review](https://github.com/DenisSergeevitch/whales2human/pull/3398#issuecomment-8094318401) · [Plan](id-bandnull-rejoinecho-plan.md) · [Code](id-bandnull-rejoinecho.py) · [Run counts and transitions](id-bandnull-rejoinecho.csv)

**The planned safety check failed.** The veto reduced wrong joins from 164 to 152 on the full bottom-image panel. It also lost one correct join in intact scenes and three in the independent-entry variants. All four control losses came from the same scene. A diagnostic replay traced the veto to direct source 2 following direct source 4 in run 8, index 13, including variants where source 0, 1 or 3 departed.

We compared every ordered pair of late fragments on receiver zero before mutual midpoint matching. Four consecutive arrivals in each had to differ by strictly positive lags below 400 ms with a spread at most 5 ms. We excluded all qualifying later fragments simultaneously. The same frozen cutoff of about 1.09925 ms applied before and after the veto. Each comparison kept the same early queries.

## Before → after the veto

There were 93 intact scenes with 465 direct queries. Each other arm has 465 replacements with 1,860 surviving and 465 departed queries. Wrong joins include assignments to departed queries. Inserted-fragment links overlap these errors.

| Arm | Images removed | Direct fragments removed | Correct | Survivor wrong | Survivor held | Departures linked | Total wrong | Total held |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Intact | — | 1/465 | 377 → 376 | 32 → 33 | 56 → 56 | — | 32 → 33 | 56 → 56 |
| Independent entrant | — | 3/2325 | 1502 → 1499 | 129 → 131 | 229 → 230 | 89 → 89 | 218 → 220 | 605 → 606 |
| Bottom image | 465/465 | 5/1860 | 1523 → 1525 | 105 → 100 | 232 → 235 | 59 → 52 | 164 → 152 | 638 → 648 |
| Image missing one event | 277/465 | 4/1860 | 1523 → 1521 | 105 → 105 | 232 → 234 | 59 → 53 | 164 → 158 | 638 → 646 |

The full-image screen eliminated all seven departed and seven survivor links to images. Seven previously wrong decisions became correct and seven became holds. Five correct decisions became holds and two holds became wrong. Across scenes, 11 improved, 81 tied and one worsened in total errors. In the independent-entry control the entrant remained linked to 39 departures and 34 survivors. No entrant fragment was vetoed.

Removing the middle image event before screening and matching left all 465 images long enough to test. No image was omitted. The screen missed 188, leaving one departed and five survivor links to images. This sensitivity changed the input to both arms of its own paired comparison.

| Run | Intact errors | Entrant errors | Full image errors | Shortened image errors | Shortened images vetoed |
|---|---:|---:|---:|---:|---:|
| 7 | 8 → 8 | 61 → 61 | 40 → 39 | 40 → 39 | 90/155 |
| 8 | 10 → 11 | 77 → 79 | 59 → 50 | 59 → 56 | 92/155 |
| 9 | 14 → 14 | 80 → 80 | 65 → 63 | 65 → 63 | 95/155 |

## Limits and replay

The [moving-image generator](id-centre-rejoinecho.md) adapts @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) geometry. The direct path and image share an emission schedule and known grouping. Independent jitter is bounded by ±0.5 ms. A four-event match is unusually favorable under these assumptions. Repeated variants share trajectories and do not estimate field performance. This test cannot classify the measured arrival in [#3409](https://github.com/DenisSergeevitch/whales2human/pull/3409). Validation needs real pulse detection and independent path labels.

Codex implemented the veto and checked the two unfiltered turnover totals against the shared replay. Use Python and NumPy with sliding_window_view. Optional arguments give the directory of the shared #3398 helpers followed by the path to the [image script](id-centre-rejoinecho.py). Defaults use adjacent files.

```sh
python3 -IB experiments/id-bandnull-rejoinecho.py
```
