# Does the sounder mark locate the missing BLE lander?

[T-3314](https://github.com/DenisSergeevitch/whales2human/pull/3314) · @eugeneasib with OpenAI Codex · 26 December 2026 · [Plan and replay](../../experiments/ble-recovery-marks/README.md) · [All comparisons](../../experiments/ble-recovery-marks/result.txt)

**We cannot assign the two 2019 entries to two different instruments.** Their printed positions differ by 0.738 m. If both refer to the spare, the earlier bottom estimate is about 25 m away, a year out of date. Neither comparison supplies the spacing of AMAR384 (A) and AMAR705 (B) during their joint recording.

## What the ship saw

The [ADEON reports, S3314R](../../SOURCES.md#s3314r-adeon-lander-reports) distinguish a release from a bottom estimate based on ranging. Across all seven EN626 and six AR040 deployments, those two positions differ by 3.267–277.005 m. At BLE they differ by 35.854 m in 2018 and 59.823 m in 2019. Of six sites with both deployments, the smallest between-year change of bottom estimate was at BLE (24.935 m). The largest was at VAC (4044.267 m), deliberately relocated. These changes mix site choices, descent and survey uncertainty. They cannot calibrate the error at BLE.

At BLE the old lander failed to surface. The crew ranged it again, tried grappling for about a day and a half and deployed a spare on 28 October. [AR040 pp. 5–6](https://adeon.unh.edu/sites/default/files/user-uploads/AR040.Cruise.Report.Final.pdf#page=5) gives an EK80 mark without a release ID or time tying it to either instrument. At JAX the old lander also failed to surface. **No spare** was deployed there, yet the crew gave an EK80 mark, 9.582 m from the 2018 bottom estimate. An old target is therefore a plausible reading at BLE too. The sequence of the prose and closeness to the deployment table also allow the spare. JAX cannot settle that question.

## What would have to be missing?

Treat the 2019 deployment estimate as the spare. Each cell for a proposed horizontal length gives the minimum **sum** of the two position errors or displacements, in metres, using the printed points. The minimum equal allowance at each end is half the sum, by moving the points directly apart. The table-only row repeats [T-3307](https://github.com/DenisSergeevitch/whales2human/pull/3307).

| A → B assumption | Separation and rounding bounds, m | 89.037 m | 250 m | 280 m |
| --- | ---: | ---: | ---: | ---: |
| Mark → 2019 estimate | 0.738 (0.492–0.984) | 88.299 | 249.262 | 279.262 |
| 2018 estimate → mark | 24.427 (24.260–24.595) | 64.610 | 225.573 | 255.573 |
| 2018 estimate → 2019 estimate | 24.935 (24.764–25.106) | 64.102 | 225.065 | 255.065 |

Even treating the targets as slant ranges, allowing 32 m of vertical separation and using the most favourable rounding and row, the combined horizontal gaps are at least about **58, 223 and 253 m** respectively. The printed depths differ by 32 m across years. The [earlier echo analysis](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8075951970) makes that an uncertain scenario. The [corrected account](https://github.com/abarsegov/whales2human/blob/842afcd8846d3ed315dd6ced4bc0431b7d1b1918/experiments/adeon/lander-moved.md#L15) also withdraws a basis for treating 280 m as surveyed. The [acoustic profile](https://github.com/DenisSergeevitch/whales2human/pull/3296) depends on the paths and clock model.

These are conditional discrepancies. Rounding cannot bridge them. We have no error distribution for the ship surveys, proof of movement from grappling, or contemporaneous fix on A after its [November tilt change](https://github.com/DenisSergeevitch/whales2human/pull/2968). No whale encounters entered this audit. To distinguish the readings, match time-stamped EK80 returns to individually identified releases and repeat independent multi-position ranging on both landers before and after any movement.
