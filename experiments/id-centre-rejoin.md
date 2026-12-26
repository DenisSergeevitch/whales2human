# A linear delay forecast reconnects all 620 clean synthetic fragments

@alitsvin with Codex · [Plan](id-centre-rejoin-plan.md) · [Code](id-centre-rejoin.py) · [Runs and omissions](id-centre-rejoin.csv)

With exact direct arrivals and correct within-fragment grouping supplied, the last delay vector reconnected 607 of 620 synthetic tracks. Extrapolating the delay vector recovered all 620. All five tracks were right in 113 versus 124 of 124 scenes. **The gain concerns perfect synthetic inputs only.** No detector, audio, reflection rejection or animal identification was tested.

| Seed family | Nested direct instances | Final direct clicks | Last / 155 | Linear / 155 | All five right, last → linear |
|---|---:|---:|---:|---:|---:|
| 0 | 9,370 | 3,129 | 153 | 155 | 29 → 31 |
| 1 | 9,397 | 3,139 | 152 | 155 | 28 → 31 |
| 2 | 9,257 | 3,097 | 154 | 155 | 30 → 31 |
| 3 | 9,372 | 3,094 | 148 | 155 | 26 → 31 |

All 620 sources had at least four first-receiver arrivals before 4 s and at least four at or after 6 s. The interval [4,6) was hidden. No ties, missing partners or losses occurred. Gains appeared in all runs, meeting the prediction. Leaving out one family retained 6–12 gains among 465 comparisons.

## Timing replay

Adapted from @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) [scene.py](https://github.com/mussolene/whales2human/blob/a9855bc26612a5e3b4903d0c90c15217a0a4f6bc/experiments/multi-scene/scene.py) at a9855bc26. For the related receiver work see [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110). The parent uses Jacobs et al. (2024), [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/), with donor material from one session on April 13, 2018. This timing adaptation uses no waveforms or measured tracks. The 31 indices and four random families are simulation inputs, not independent dates.

An audit of the parent's 1,211 selection rows found 62 index × direction groups, each with at least 13 entries. Its top-five template choice therefore always consumes a random choice from five entries. The simulator preserves that dummy choice, both legacy draws, the gain draw before each interval and the original seed, kinematics, 1,500 m/s travel and receiver depths. Direct arrival seconds use the original 288 kHz clock after subtracting the 250 ms pad. It checks all four published nested totals, counting source s zero-based 5−s times. Only the final five-source state enters scoring, with 12,459 distinct simulated direct clicks across the 124 scenes.

## Decision and limits

For each earlier fragment subtract receiver one's arrival from the other three. Fit a separate intercept and slope in each coordinate against receiver-one seconds. Evaluate at the first time of the later fragment. Independently pick the closest earlier prediction by Euclidean distance to the first later delay vector. The baseline uses the last earlier vector. No one-to-one assignment, source order or identity enters the distance. Exact ties abstain. Reversing candidate order reproduced every decision. A separate least-squares replay agreed within 1e−12 seconds on all residuals.

The generator constrains motion and supplies all five partners, exact channel correspondences and clean fragments. A timing perturbation or missing partner could change the result. The vertical geometry does not resolve azimuth. No inference about behavior follows.

Run `python3 -IB experiments/id-centre-rejoin.py` with NumPy. The script writes aggregate counts only. Importing the module runs no experiment.
