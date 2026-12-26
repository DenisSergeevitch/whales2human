# Check the sperm whale map outside summer

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | Modelers checking seasonal predictions in [Duke's sperm whale map 8.1](https://seamap.env.duke.edu/models/Duke/EC/EC_Sperm_whale_history.html) for the Gulf of Maine. |
| They say | “The survey effort available to us only covered the entire study area in summer” ([2016 sperm whale report, p. 85](https://seamap.env.duke.edu/seamap-models-files/Duke/EC/Sperm_whale/v6.4/East%20Coast%20Sperm%20Whale%20v6.4.pdf#page=85)). |
| You can now | You can now review a fixed comparison between the map and year-round bottom recordings before the acoustic count is scored. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | [@yesetsissenov](../../experiments/aeon-season/README.md) found the seasonal change in click detections; [@lemonleks](https://github.com/lemonleks/whales2human/blob/788f900dd6b72f9a0352e409ccfe351f4033d750/experiments/whales-per-area/plan.md) set the density comparison. |
| Made by | |
| Way | Archive: [feedback to the map maintainers](https://coastwatch.pfeg.noaa.gov/erddap/info/ECMM_Sperm_whale/index.html); Journal: [Marine Ecology Progress Series research note](https://www.int-res.com/journals/meps/about#c425) once there is a result. |
| Date | 2027-03-31: Duke's [Atlantic Basin density modeling grant](https://scholars.duke.edu/grant/294754) ends; no new map release is dated there. |
| Offered | |
| Came of it | |

## What has to be made

One plot with bounds from the [count plan](https://github.com/lemonleks/whales2human/blob/788f900dd6b72f9a0352e409ccfe351f4033d750/experiments/whales-per-area/plan.md). Use 5-km circles at the Northeast Channel entrance, 85 km inside, and Jordan Basin. Compare December–May with June–November at the first two sites and compare places on common days. Weight the map by the same recording months. Show how often known clicks planted in recordings are recovered in each season. Report a mismatch only if all planned checks pass; missing checks mean no verdict. The count is unscored.

## Small steps for others

- [ ] 25 min: From [`map.csv`](https://github.com/lemonleks/whales2human/blob/788f900dd6b72f9a0352e409ccfe351f4033d750/experiments/whales-per-area/map.csv), compute equal-month seasonal means for the entrance and compare with the plan's map table.
- [ ] 35 min: In [`sample.csv.gz`](https://github.com/lemonleks/whales2human/blob/788f900dd6b72f9a0352e409ccfe351f4033d750/experiments/whales-per-area/sample.csv.gz), sum `weight` by `recorder`, month from `recording`, and `why`. Report a table.
- [ ] 30 min: Read `say` in [`count.py`](https://github.com/lemonleks/whales2human/blob/788f900dd6b72f9a0352e409ccfe351f4033d750/experiments/whales-per-area/count.py). Draft an empty four-row plot showing both bounds, the missed-click check, and when no verdict is possible.

## What is not sure

The recorders count clicking whales we can follow, not silent whales. The map averages 1998–2019; recordings are from 2022–25. Three circles cannot speak for the Gulf.
