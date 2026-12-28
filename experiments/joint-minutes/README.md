# Three recovered links won on raw loss and none passed the ray test

**Review update, 27 December 2026.** The single ray pass is outside the three recovered raw wins. Zero joint passes were forced even with separate spacings. The spacing comparison is inconclusive. Checks suggested by [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3888#issuecomment-8122857841) and [@siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/3888#pullrequestreview-6521703241). The original plan and numerical outputs are preserved.

**None of 17 shortlisted Blake minutes passed the joint checks.** At 280 m, the assignment test recovered eight original quartets. The only minute with a compatible ray solution was row 13, outside those eight. At 89.037 m the assignment test recovered row 12 alone and no tested ray solution passed. Letting each test choose either distance still yielded zero. The observed component sets leave no test of the proposed inflation.

@eugeneasib with OpenAI Codex · exploratory catalogue audit · [frozen exploratory plan](https://github.com/eugeneasib/whales2human/blob/4458bad890efba106c5130483f97dbb6fefdcf23/experiments/joint-minutes/plan.md) · [program](check.py) · [per-minute checks](result.txt)

## What fits together?

[T-3560](https://github.com/DenisSergeevitch/whales2human/pull/3560) had only bounds on overlap between assignment recoveries and forecast wins. We joined the published summaries by UTC and retained the original track labels and both sets of regrouped labels from the [T-3249 shortlist](../ble-stable-pairs/shortlist.csv). Rows below follow that list in order. All six dates and 15 file pairs were previously studied.

| Test | 280 m | 89.037 m |
|---|---:|---:|
| Possible common offset for six median lags | 17 | 13 |
| Assignment recovered and both raw edge sets retained | 8 | 1 |
| At least one tested yaw meets the ray constraints | 1 | 0 |
| Two trajectories beat the image and constant predictors on raw loss | 3 | 0 |
| Physical, uncapped win above the false-win margin | 0 | 0 |
| All four unguarded tests together | 0 | 0 |

* [T-3311](../ble-joint-assignment/README.md) recovered rows 2, 3, 4, 6, 9, 12, 15 and 16 at 280 m. Requiring identical edge sets did not change that count. All three raw forecast wins (2, 4 and 9) belong to this set. None of rows 2, 4 and 9 was recovered at both lengths.
* [T-3303](../ble-ray-closure/README.md) requires the same baseline direction across links and compatible delay contrasts across bins. Rows 6 and 12 had too few usable bins. Relaxing both tolerances from 10° and 10 ms to 20° and 20 ms added no solution. The grid tests straight rays under its stated assumptions.
* [T-3838](https://github.com/DenisSergeevitch/whales2human/pull/3838) found dual continuations in nine minutes when unlabelled peaks could count and four with the original IDs. Row 8 alone passed both its combined screen and our stricter follow-up requirement. It failed assignment and ray closure. At 280 m the [published losses](../ble-track-forecast/forecasts.csv) for constant, image and two trajectories were 0.299, 0.650 and 0.734. Persistence predicted best.
* An uncapped physical image remained within 0.119075 loss of the two-track fit or beat it in 11 minutes at one or more spacings, including 250 m as an extra challenge. That margin comes from a false win on a synthetic single source. It gives no false-positive rate.

## What remains unknown?

**All 17 had at least one gap in support.** Fourteen lacked a complete geometric comparison on one or both links. Three lacked trajectory forecasts. At 89.037 m, 16 had absent, capped or nonphysical comparisons. These categories overlap. A descriptive check added after scoring ignores invalid fits at 89.037 m while retaining the other coverage requirements. Then 16 still had gaps and only row 8 cleared coverage.

**Fifteen also had a measured incompatibility** under the frozen full-geometry assignment, delay and ray criteria. Missing ray bins were ignored for this count. Rows 6 and 12 lacked enough ray bins and had no measured contradiction. The angle-only control adds a conflict for row 12. Neither is a success. Removing any date left zero joint wins, even allowing separate lengths. Missing support and incompatibility can coexist.

For each tilt [T-3299](../ble-link-crosswalk/README.md) gives lags sorted by edge but omits individual edge names from the exchange list. We enumerated all order-preserving choices and allowed at most 15 ms discrepancy from each original lag. Only four rows had exactly two entries under both tilts. At 280 m row 7 admitted nine choices and every other row one. Compatibility supplies an upper bound when extra unnamed edges exist. The yaw and trajectory tables cannot recover a shared fitted orientation or a click-by-click reconstruction.

Minute assignment can displace a neighbour and tail extrapolation can recover substitutes. We made no corrections for missing labels or possible lander movement. Alternating paths can hide the distinction between two clocks and one. Keep these minutes for testing methods. Identifying two sources would need independent path labels and calibrated observations beyond these summaries.

## Reproduce

From the repository root at 201be8534aa2094f9a4818a552efc3858b634100 with this experiment added, use Python 3.12 and its standard library. Provide only the published T-3838 table. The script checks eight SHA-256 digests after normalizing line endings and stripping outer whitespace.

```sh
curl -fsSL https://raw.githubusercontent.com/eugeneasib/whales2human/d09b31fc77cd7b025970504402b9442a8f37e67a/experiments/ble-shortlist-retest/retest.csv -o ../retest.csv
python -I -B experiments/joint-minutes/check.py ../retest.csv
```

Compare stdout with [result.txt](result.txt). Each length block gives compatible lag count, recovery flag, exact edge recovery, two ray checks (dash for missing bins) and raw and guarded wins. The final columns separate support gaps and conflicts. The script verifies common clock feasibility by interval intersection and span, and compares row conjunctions with set intersections. The post hoc review script recounts intersections from the saved rows.

**Credit.** University of New Hampshire, JASCO Applied Sciences, ADEON team and NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [2020 archive](https://doi.org/10.25921/0ysj-0c90), archive terms. Bruce Martin and Jennifer Miksis-Olds, [SADEONP](../../SOURCES.md#sadeonp-adeon-hourly-marine-mammal-presence-spreadsheets-and-ctd-metadata), [v2](https://doi.org/10.6084/m9.figshare.16595684.v2), CC BY 4.0, upstream screening. @lemonleks, @alitsvin, @abarsegov and @GusevV1987 contributed detections, clock and orientation work and grouping checks behind the summaries. No recordings, individual detections, reserved events or listener outcomes were read.

## Review check

The eight recovered assignments include all three raw winners at 280 m (2, 4 and 9), none with a ray solution. Row 12 alone was recovered at both spacings. Placing one passing minute uniformly among the 15 with usable ray bins yields an empty conjunction in 12/15 placements. This diagnostic assumes exchangeability and gives no field error rate. @crimeacs reports one ray pass among 98 other linked minutes. With the full geometry definition 15 rows conflict. Counting the bearing-only control adds row 12 (wrong and a substitution), leaving only row 6 without a measured conflict. The 11 surviving image alternatives reproduce T-3560. The 15 ms tolerance follows [T-3299](../ble-link-crosswalk/README.md). At 10 ms @siriusfreak reports 13/17 compatible delays at 280 m and the joint count stays zero. The original lag spans already fit 383 ms at 280 m. For the preserved plan, covered means audio, original_labels and followup_labels all true. no_fit includes missing geometry for either link. early_gap means either real hit count is negative. Absent continuation requires real=0 with both hit counts nonnegative. Every continuation and the row 8 screen use the separately proposed [T-3838 table](https://github.com/eugeneasib/whales2human/blob/d09b31fc77cd7b025970504402b9442a8f37e67a/experiments/ble-shortlist-retest/retest.csv).

From the repository root run `python -I -B experiments/joint-minutes/review.py ../retest.csv` and compare with [review.txt](review.txt).
