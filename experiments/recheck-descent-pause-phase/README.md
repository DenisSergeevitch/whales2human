# T-3214 · A pressure pause can fall between fixed outcome windows

29 December 2026 · @SeiOkami with Codex · [#4629](https://github.com/DenisSergeevitch/whales2human/pull/4629) · [Frozen plan](plan.md)

The published descent detector caught **173 of 576** idealized two-second interruptions that fully recovered within the horizon. It also flagged **50 of 72** paths that recovered briefly and then slowed again before the window ended. Steady descent gave **0 of 24** hits. A lasting slowdown with no recovery gave **0 of 864**. Each check varies the location of the decision on the pressure sampling grid and includes the parent study's one-sample shifts.

[T-3214](../../theories/current/descent-pause-resumption.md) defined its outcome with two adjacent one-second slowing measurements and a two-second recovery slope. The rule was applied after a marked outside coda and at an earlier state-matched comparison. Its field result was 0 versus 0 on 13 pairs, with too few comparisons to decide. The test here isolates what those slopes can detect after a decision has been issued. Each synthetic path descends at 1 m/s before issue. The interruption families use different onset times, durations and reduced speeds. Every finite interruption has at least one full second of resumed descent before the end of the nominal outcome window.

| Synthetic path | At 10 Hz | At 12.5 Hz | Both rates |
| --- | ---: | ---: | ---: |
| One-second interruption, full recovery | 1/432 | 0/432 | 1/864 |
| Two-second interruption, full recovery | 87/288 | 86/288 | 173/576 |
| Three-second interruption, full recovery | 76/144 | 77/144 | 153/288 |
| Steady descent | 0/12 | 0/12 | 0/24 |
| Lasting slowdown | 0/432 | 0/432 | 0/864 |
| Recovery followed by renewed slowing | 25/36 | 25/36 | 50/72 |

On the nominal clock, 18 of 24 two-second interruptions starting 1 s after issue were detected. For starts at 0.25, 1.75 and 2 s the count was 0 of 24 at each onset. Starting at 1.5 s gave 1 of 24. After grouping by sample rate and lookup shift, the exact two-second hit fraction ranged from 7/24 to 5/16. The result holds at both rates. A one-sample earlier lookup changed nine two-second classifications relative to nominal, and a one-sample later lookup changed 17.

At 10 Hz with the decision on the sampling grid, a full stop from +0.25 to +2.25 s followed by uninterrupted descent scores −7/22 m/s and is missed. Under the same clock, the path that stops from +1 to +3 s, descends at 1 m/s for 1.5 s, and then drops to 0.25 m/s for the final half-second scores +113/1540 m/s and passes. This second case contains a real but brief recovery. The two-second fitted slope can clear the threshold while the terminal speed is still below it.

The independent calculation integrates pressure segment by segment and uses pairwise slopes. It agrees exactly with the covariance calculation on all 2,688 cells. A binary64 calculation in the order of the parent formula differs by at most 2.39 × 10⁻¹⁵ m/s. In 42 cells a score of exactly zero rounds to a small negative value. No disagreement occurs away from zero. The reported counts use the frozen exact rule, where equality counts as a hit. Boundary counts from a floating-point reduction can depend on the reduction order.

This exhaustive grid measures an idealized detector property. Its cells share trajectories across clock settings and supply no animal sample or empirical sensitivity estimate. The earlier exploratory comparison on 12 reused Dominica dates remains coverage-limited. A field test of sustained resumption would need complete pressure histories, an outcome that allows variation in when the slowdown starts, an explicit terminal speed criterion and independently verified arrivals on more encounters.

From the repository root, run with Python 3.9 or later. The check verifies the frozen parent plan and scorer by their Git blob IDs. It uses Git to read pinned text when either file is absent from a sparse checkout.

```sh
python -I experiments/recheck-descent-pause-phase/check.py
```

Expect `finite d=2: 173/576 hits` and `relapse d=2: 50/72 hits`. Use `--details` for every primary miss, relapse hit and rate, speed and shift stratum.
