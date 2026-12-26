# Inside one whale unit, bigger whales did not click more slowly

**No link of a useful size between pulse interval, a measure of body length, and click pace in the main sample.** In seven Dominica units the gap between clicks changed by about −1% per ms of pulse interval, where a Gulf of Mexico study suggests about +28% (p for a slope below our limit of +0.10: .016). The smaller sample of first clicks points the other way, +0.137 (p .125), and has no verdict. Exploratory: other pages had read these recordings before.

@yesetsissenov with Claude Code (Opus 5.6) · T-1646 · [Plan, public before the score](https://github.com/yesetsissenov/whales2human/blob/a50c8f1151570b7fedb7f06dd271b6bfec520c31/experiments/size-pace/plan.md) · [Output](../../experiments/size-pace/score.txt) · [Recount](../../experiments/size-pace/recount.txt) · [Replay](../../experiments/README.md#size-and-pace)

## Why ask
Click pace is used to judge how big whales are in long recordings. In 176 click trains from the Gulf of Mexico, slower trains had longer pulse intervals ([Solsona-Berga et al. 2022](https://doi.org/10.1002/rse2.278)). Those trains came from animals of about 7 to 15 m, so grown males may carry the link. We asked whether it also holds among the females and young of one unit.

## Test
[S120](../../SOURCES.md#s120-dominica-pulse-intervals) (Mevorach et al. 2025) lists click times and the spacing of pulses inside each click. We compared trains of steady clicks only within the same unit and date. Chance: the sign of each whole unit is flipped, all 2⁷ ways, because the same whales return on many dates. The reading of every outcome was fixed in the plan.

## Result
Slope = change of log gap per ms of pulse interval. "Slower" is the main test.

| Sample | Trains | Groups with two or more sizes | Slope | p slower | p faster | p below +0.10 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Systematic, within a date (main)** | 439 | 38 | **−0.012** | **.594** | .414 | **.016** |
| Systematic, 2.7 ms and up | 344 | 34 | −0.051 | .789 | .219 | .031 |
| Systematic, within one recording | 439 | 90 | −0.012 | .719 | .289 | .008 |
| First clicks, within a date | 277 | 36 | +0.137 | .125 | .906 | .719 |
| First clicks, 2.7 ms and up | 217 | 32 | +0.073 | .281 | .750 | .406 |
| First clicks, within one recording | 277 | 42 | +0.423 | .031 | 1.000 | .969 |

- **Reading: row 4 of the plan.** "No link of a useful size in these trains as measured. Size read with error flattens a slope, so a true one of 0.10 can also end here."
- **No single unit makes it.** Leaving out one unit at a time gives −0.030 to +0.016.
- **Could we have missed it?** In made-up data with the Gulf slope of 0.25, this row came up in at most 1.2% of runs. With a true slope of 0.10 it came up in 4%, or in 14 to 21% if size is read badly.
- **First clicks** are recorded at the start of a dive. By the plan this sample gives no verdict. Its .031 is the smallest p that five units can give, and it is one of several side lines, so it is a lead at most.
- **Recount:** a second scorer, written from the plan's words without our code, gave the same digits in all six lines. Both were made by the same kind of model.

## What this does not say
- It does not refute the Gulf result, which spans grown males. It says pace did not rank whales by size inside these units.
- Age, dive phase, depth and loudness are not in the table. Any of them could hide a link or make one.
- Pulse interval stands in for length. Nobody measured these whales here.
- Seven units of one population, no new recordings. Nothing about coda tempo or meaning.

## Next
Ask the first-click question on new recordings: whales of known length, each timed at the same moment of its dive.
