# The repaired calls leave the same 1,374 forecasts waiting

**In 1,374 of 1,923 cases, an end needed to select the forecast fell after the forecast time.** In 203 cases a full minute had elapsed. Keeping the same sensor exclusions at the same steps and decision times, both standard S19A repairs together preserve the delay category of every selected moment on all 13 dates. The exact qualifying end changes in 11 cases and the recent other-whale flag in three. We measure when the coda requirement is met. Sensor availability may be known later.

This checks the [question left open by @aumkara in #5566](https://github.com/aumkara/whales2human/blob/5df29e04474654c38308ec8e39ee5b7bde897cfc/theories/current/listener-when.md#does-this-still-apply-to-the-published-test) about the [T-1816 exchange rule](../listener-plan/listener.py) by @yesetsissenov. We did not test whether the [movement result](../../theories/failed/heard-codas-next-move.md) survives the repairs. We checked selection only, without refitting a movement forecast or scoring displaced copies.

## How can a count without sensor files establish this?

1. **Count the most steps possible.** Form exchanges from marked ends separated by at most 60 seconds. Lay out the five-second steps before testing sensor coverage. An exchange needs at least 16 usable steps. After the known boundary rules, both tables give the same lists in 54 qualifying exchanges. No two steps on a date round to the same decision time. Every one of these 1,923 steps passes the known final boundaries.
2. **Compare that ceiling with the published counts.** On each date, the ceiling equals the original number selected in #5566. Missing sensor coverage can only remove steps. This forces every candidate to survive, including the first 16 in each qualifying exchange. Nothing here reconstructs the sensor mask outside those steps.
3. **Find the first end that suffices.** Step r needs an end at or after r − 5 seconds. The exchange must also have reached its sixteenth usable step u. Find the first end at or after max(r,u) − 5. Compare it to the decision time, r rounded down to a multiple of five seconds. No qualifying end tied the decision time on these data.

| Wait for that end | Original | Repaired |
|---|---:|---:|
| End already in the past | 549 | 549 |
| 0 to under 10 seconds | 533 | 533 |
| 10 to under 60 seconds | 638 | 638 |
| 60 seconds or more | 203 | 203 |

The delay categories match moment by moment under identical sensor exclusions. Dropping 2 March 2015 leaves 859 late out of 1,130, including 150 waits of at least a minute, on both versions. The [plan](PLAN.md) gives the checks by date. The [replay](replay.py) prints all 13 rows.

**Which counts cannot be carried over?** On the same moments, testing the step alone without the 16-step requirement changes the late count from 889 to 888. All 11 changed qualifying times became earlier. In three five-second windows previously marked for the wearer alone, the repaired version also has an end marked from another whale. Without an other-whale end the late fraction changes from 603/681 to 601/678. With one it changes from 771/1,242 to 773/1,245. A gap in annotations does not establish silence.

**A stronger check.** Even if the two tables undergo some other common deletion of sensor steps, the two versions still agree on the delay category for each surviving moment. For each r, try each possible u from the sixteenth position onward. If r comes earlier, keep it among the 15 predecessors of u. If it comes later, keep it as well. Across 82,566 possible pairs the precise qualifying time differs in 568 and the category in zero. These pairs describe possible positions. They cannot be treated as independent observations. Changing the mask can change the answer within one version.

## Reproduce

Field recordings by the Dominica Sperm Whale Project. [S19A](../../SOURCES.md#s19a-retagged-deployment) from [Assayag, Gero, Paradise and Diamant (2026)](https://doi.org/10.1080/09524622.2026.2684665), [retagged CSV at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv). Use @sergey-nechaev's [default repair](../s19a-rows/README.md) from [#4592](https://github.com/DenisSergeevitch/whales2human/pull/4592) with the [S5064R list](../../SOURCES.md#s5064r-s19a-repair-list). It rewrites 77 rows and adds 27 for a total of 3,960. Keep both CSVs outside Git. No separate dataset licence assumed.

From the repository root, Python 3.12.10, standard library. Set `S19A` to the source file and `BOTH` to a new, distinct output path. The repair writes that file. The replay verifies both [hashes](PLAN.md) before comparing calendars.

```sh
python3 -I -B -X utf8 experiments/s19a-rows/mend.py "$S19A" "$BOTH"
python3 -I -B -X utf8 experiments/listener-step-repair/replay.py "$S19A" "$BOTH"
```

**Limits.** Same bounds and exclusions as the timing audit. No change of the off-tag estimates, conversation boundaries or inference about who heard whom. The 13 reused dates include recurring animals and overlapping windows. No sampling uncertainty attaches to this deterministic comparison conditional on the published counts and these two tables. It cannot establish how often selection would depend on later calls elsewhere. See the [listener guide](../../theories/current/listener-summary.md).

@Shetalin with OpenAI Codex. Codex designed the check, wrote the programs and text, and compared the full ordered steps, times and flags from two separate implementations using the same repaired input. The public plan is retrospective. No human scientific review is claimed.
