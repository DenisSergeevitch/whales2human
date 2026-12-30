# T-3967 · State destinations during scheduled sonar

2026-12-29 · @SeiOkami with Codex · [#4966](https://github.com/DenisSergeevitch/whales2human/pull/4966) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/bb1bd22839504a3263eb3b2c65f4f54b4aaaa8de/experiments/s23-transition-destinations/plan.md)

**During sonar, a changed state label went to a less usual destination by 1.003 bits on average** in the two S23 campaigns with matched data. Equal-campaign destination surprise was 1.795 bits during sonar versus 0.792 bits in same-tag Baseline. This met the registered descriptive benchmark of +0.25 bits, with positive contrasts in both campaigns and under the two-minute destination check.

## Comparison

The ship supplied the scheduled sonar and the tag wearer was the potential recipient. The [S23 minute table](../../SOURCES.md#s23-norway-sonar-states) supplies elapsed time, depth, regime and retrospectively inferred state. The plan tests where an observed state change goes. [#3967](https://github.com/DenisSergeevitch/whales2human/pull/3967) tested whether a change happens. For each campaign, the other campaigns' Baseline data predict the destination using the current state, depth and recent vertical pace. Within each tag, active and Baseline changes are compared only in cells shared by both regimes. The resulting comparison gives each supported campaign equal weight.

| Campaign | Eligible sonar / Baseline transitions | Matched sonar / Baseline transitions | Supported tags | Sonar / Baseline surprise (bits) | Difference (bits) |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2005 | 5 / 110 | 0 / 0 | 0 | — | — |
| 2008 | 24 / 11 | 14 / 11 | 1 | 2.013 / 0.613 | +1.400 |
| 2009 | 40 / 98 | 13 / 11 | 2 | 1.577 / 0.971 | +0.606 |
| 2010 | 0 / 232 | 0 / 0 | 0 | — | — |
| Total counts and equal-campaign means | 69 / 451 | 27 / 22 | 3 | 1.795 / 0.792 | +1.003 |

Seven of the 27 matched sonar changes had greater surprise than their Baseline cell mean, 20 tied and none had lower surprise. Five of 69 eligible sonar changes had no training examples in their cell. None of those five entered the matched primary comparison. The primary window screen excluded 180 anchors with missing or mixed-regime windows, 915 with invalid depths and 3,491 with unchanged states.

Requiring the destination label to persist for another minute left 24/56 sonar transitions and 19/407 Baseline transitions in matched cells. The differences were +1.132 bits in 2008 and +0.872 in 2009, for an equal-campaign mean of +1.002 bits. Omitting either campaign leaves the other's contrast. With only two supported campaigns and reused records, these comparisons offer little leverage on transfer.

## Limits and replay

The matched histories include measurements taken during sonar. Matching coarsely on these histories leaves differences within each depth or pace band, as well as dive scheduling, early exposure history and vessel context. The sample is selected on an observed change, which the exposure itself could affect. The table lacks timed received sound and the states were inferred retrospectively. The [next test](../../theories/current/s23-sonar-destinations.md) uses independently timed, counterbalanced passes and state estimates based only on sensor data available by each minute.

Use the S23 CSV from [Dryad](https://doi.org/10.5061/dryad.241m4), Isojunno, Curé, Kvadsheim, Lam, Tyack, Wensveen and Miller (2016) and the field and annotation teams, CC0. Both scripts verify the plan's digest. Run from the repository root with Python 3.11 or newer. Supply a path outside the public tree for the private case ledger.

```sh
python -I experiments/s23-transition-destinations/score.py path/to/spermwhale_sonar_state_series.csv path/to/private-cases.json
python -I experiments/s23-transition-destinations/check.py path/to/spermwhale_sonar_state_series.csv path/to/private-cases.json
```

The scorer prints `DESCRIPTIVE PATTERN MET`. The checker independently reconstructs both case ledgers from sorted windows and recomputes campaign means with a separate aggregation. It prints `CHECK PASS: both transition ledgers and campaign contrasts agree`.
