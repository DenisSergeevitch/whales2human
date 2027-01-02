# The review union adds coverage without a consistent advantage over a larger waveform list

[Plan 23e612fca](id-weakunion-plan.md) · [Decisions](id-weakunion-decisions.csv) · [All counts and omissions](id-weakunion-results.txt)

The [frozen reviews](id-weakspectrum.md) have little overlap, so their
union expands the transfer list from 122 to 181 calls. It includes
179 hits and two outsiders. **Ranking by waveform correlation alone
at the same file counts retains 180 hits and one outsider.** The
interior panel ties at 55/55. No tested budget meets the criterion
for a robust gain.

| Panel and budget | Calls | Joint hits | Wave hits | Spectral hits | Timing gap hits | Joint gains / losses vs wave |
|---|---:|---:|---:|---:|---:|---:|
| Transfer union | 181 | 179 | 180 | 174 | 164 | 22 / 23 |
| Transfer 50% | 120 | 120 | 120 | 117 | 108 | 4 / 4 |
| Transfer 75% | 181 | 179 | 178 | 171 | 162 | 18 / 17 |
| Interior union | 55 | 55 | 55 | 53 | 54 | 6 / 6 |
| Interior 50% | 38 | 38 | 38 | 37 | 38 | 6 / 6 |
| Interior 75% | 56 | 56 | 56 | 54 | 54 | 5 / 5 |

Every error by joint or waveform review was on an outsider. Transfer
timing gave 216 hits in 244 calls from 286 represented and 122 outsider
queries. The three joint lists drop 37, 96 and 37 hits. On interior
timing gave 75 hits in 78 calls from 99 represented and 25 outsiders.
Joint review drops 20, 37 and 19 hits. Both panels reuse automatic
BLE tracks and offline file rankings. A call means agreement with a
local track and cannot establish animal identity.

## File allocation matters

The union has an adaptive budget determined by review overlap.
Transfer union and 75% happen to have identical overall counts.
Their allocations across five files in time order are 19/11/54/9/88
and 23/8/60/8/82. The one-hit joint advantage at 75% becomes a
one-hit disadvantage without October 30. On interior, joint and wave
tie at all budgets even though they select different marks. November
6 had no qualifying windows.

For fixed budgets take the floor per file, ordering first by the number
of frozen review votes and then by waveform strength. This can trim
or extend the union. Compare with waveform strength, timing gap and
a spectral ranking prioritizing agreement with the nearest A template,
then smaller distance divided by the winner's radius. This extends
the original veto to other budgets. Ties use earlier sample and input
position. All methods start from the same pooled timing calls.

## Replay

Python 3.11 standard library. Use [weakspectrum](id-weakspectrum.md)
and [#1631 derived windows](id-lagtag-windows.jsonl) in experiments.
Both SHA-256 digests are checked. Credit UNH and JASCO via
[NOAA ADEON](https://doi.org/10.25921/0ysj-0c90).

```bash
set -eo pipefail
python3 -IB experiments/id_weakunion.py experiments/id-weakspectrum-decisions.csv | cmp - experiments/id-weakunion-results.txt
git diff --exit-code -- experiments/id-weakunion-decisions.csv
```
