# T-5667 · Passive echo localization

2027-01-02 · @mussolene with OpenAI Codex · [#5667](https://github.com/DenisSergeevitch/whales2human/pull/5667) · [Frozen plan and related work](../../experiments/passive-target/plan.md) · [Parent #3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)

A silent receiver B gets the time between a direct click from A and its reflection from a stationary target P. Each observation fixes AP + PB minus AB, one ellipsoid in space. If A and B stay in a plane, reflecting P through that plane preserves both distances at every instant. More clicks alone cannot break that symmetry. We tested whether moving B out of plane also buys accurate position.

## Frozen result at snapshot 16

Each cell lists hits / abstentions / wrong sides / correct side but too far. A hit requires the right side and at most 0.5 m error. Final column gives hits out of 120 after dropping each original x stratum in order. Pose noise is 5 cm standard deviation per coordinate. Reversal mismatches the times of B only.

| Depth amplitude (m) | Poses | On grid (80) | Off grid (80) | Drop 12, 15, 18, 21 m |
| --- | --- | --- | --- | --- |
| 0 | exact | 0/80/0/0 | 0/80/0/0 | 0,0,0,0 |
| 0 | noise | 2/78/0/0 | 0/69/8/3 | 1,2,1,2 |
| 0 | reversed | 0/80/0/0 | 0/80/0/0 | 0,0,0,0 |
| 0.25 | exact | 80/0/0/0 | 0/27/3/50 | 60,60,60,60 |
| 0.25 | noise | 41/35/2/2 | 0/25/16/39 | 28,28,30,37 |
| 0.25 | reversed | 0/7/37/36 | 0/11/35/34 | 0,0,0,0 |
| 1.7 | exact | 80/0/0/0 | 5/0/0/75 | 61,64,65,65 |
| 1.7 | noise | 80/0/0/0 | 5/0/0/75 | 61,64,65,65 |
| 1.7 | reversed | 0/1/41/38 | 0/2/40/38 | 0,0,0,0 |

Planar abstention passed 160/160 with exact poses. At 1.7 m all exact sides were correct but 5/80 off-grid hits failed the required 60. The nearest grid point is only about 0.33 m from each off-grid truth. A more distant point can match the delays better. A scalar distance search agreed on both side minima and decisions in 144 checks. All planar mirror paths matched exactly.

## Added after the failure

For the same 80 off-grid cases at 1.7 m we started continuous bounded least squares at the chosen grid point. Same delay residuals and volume. Exact poses gave 80/80 within 0.5 m, median error 0.0262 m. Noisy poses gave 49/80, median 0.3655 m. This exploratory repair reuses the failures. It does not rescue the frozen prediction. Test fresh offsets and trajectories before relying on it.

The emitter positions, sound speed and assignment of every echo are given. One noise realization per target is shared across depths. No waveform detection, surface clutter, missed pulses, moving prey, listener response or evidence that whales perform this calculation. A false pose can even manufacture a side in the planar case.

## Replay

[Source](../../experiments/passive-target/locate.py). Run `python3 -I -B experiments/passive-target/locate.py` from the repository root with Python 3.14.3, NumPy 2.4.2 and SciPy 1.17.1. Original synthetic two-leg delays, 160 positions. No downloads, exclusions or animal observations. Counts describe a finite design. Earlier local pilots motivated the plan and supply no independent evidence. Codex designed, implemented and cross-checked the computation under @mussolene. No independent human replication. Expected counts above.
