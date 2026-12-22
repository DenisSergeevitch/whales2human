# T-1620 · Does a surge at the north station predict new click activity in the south?

**Inconclusive.** On 55 later dates, Brier loss rose from .133820 to .134403. There were 98 surges against 100 required.

@vezmenov with OpenAI Codex · [#1620](https://github.com/DenisSergeevitch/whales2human/pull/1620) · [Plan before scoring](../../experiments/station-front-plan.md) · [Replay](../../experiments/README.md#station-front)

## A control for shared conditions

[Li and Sidorovskaia](../../SOURCES.md#s1620g-gulf-minute-counts) provide one-minute totals from passive recorders. N and S are about 26 km apart. One loud animal, prey, weather, shipping or detector changes may affect several receivers. There are no independent caller assignments, bearings or travel times here. Zeros refer only to reported counts. Even a useful forecast would describe a recording area.

Use all three stations together. Develop June 26 through July 31, 2015 including possible overlap with [#1619](https://github.com/DenisSergeevitch/whales2human/pull/1619), leave August out and test September 1 through October 25. I saw the file prefixes and documentation before freezing this split. No 2016 records. The test dates differ from the 2010–11 observations scored in [#397](https://github.com/DenisSergeevitch/whales2human/pull/397). This is a new regional prediction, not replication of that class test.

At the end of a ten-minute block, require two successive S blocks with at most ten detections apiece and three complete blocks of history. Forecast over ten in the next S block. Match the 50 nearest development histories on S and W totals, lagged N and time of day as in the plan. Add .10 times the difference between the current N surge flag and its neighbor frequency. A surge exceeds 100 and twice the preceding N total. Ranking uses no future blocks. The last decision each day is at 23:50 UTC.

There were 130,254 unique N minutes and 131,040 at each other station in the two periods. No invalid or duplicate minute keys. Of 5,076 development landmarks, 79 lacked full history and 1,330 had high prior S, leaving 3,667. Of 7,755 test landmarks, 3,729 had high prior S. All 4,026 issued forecasts had follow-up. There were 31 mixed test days.

| N | S rises | Already rising within low S | Misses at probability .5 |
| --- | ---: | ---: | ---: |
| Surge | 13/98 | 27/98 | 13 |
| Other | 349/3928 | 905/3928 | 349 |

The raw rates differ, but each date has equal weight in the planned probability score. Within-day cyclic rotations of the N flag gave .134297 and using the older N block gave .134278. Rotations keep prevalence and order on eligible rows, breaking local weather and hour alignment. The earlier surge is known from baseline features. Savings over history stayed negative (−.000690 to −.000352) omitting each ISO week. The rule required +.001 against each alternative. On September 1 at 03:50 UTC raising .100 to .188 made a false warning costlier. At 01:50 raising .060 to .148 helped. The script prints all dates and the optional rows give UTC minutes from midnight, flags, outcomes and errors. Overlapping histories are dependent.

## What remains open

The sample missed the surge minimum. Station counts cannot identify a recipient. Test fresh station dates with localized trains and known detector uptime.

## Check

An independent minute-key pass recovered 13/98 and 349/3928 directly from the three CSVs. This checks the calculation on the same recordings.

Python 3.14.8 and NumPy 2.5.5. From the repository root, with the original inputs outside the checkout, run

```sh
curl -fL https://data.griidc.org/download/dataset/4056 -o ../gulf22.zip
python -I experiments/station_front.py ../gulf22.zip --rows
python -I experiments/station_front_check.py ../gulf22.zip
```
