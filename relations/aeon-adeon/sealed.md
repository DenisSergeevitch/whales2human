# Check lander bearings against logged sounds

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | Teams using AEON to locate sound sources in the Gulf of Maine. |
| They say | “source detection/classification/localization methods” are a goal of the measurements ([AR103 report](https://eos.unh.edu/sites/default/files/media/2026-12/2026_AR103.Cruise.Report.web_.pdf#page=2)). |
| You can now | You can now identify a logged AR103 reference event for a blind bearing check without scheduling another cruise. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | @lemonleks [earlier known-source test](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/their-ship/plan.md). |
| Made by | |
| Way | Meeting: [UNH symposium abstract call](https://eos.unh.edu/center-acoustics-research-education/outreach-events/northeast-regional-acoustics-symposium). Archive: [NOAA passive acoustic metadata guidance](https://www.ncei.noaa.gov/products/passive-acoustic-data). |
| Date | 2026-09-21: first [PULSS trial at Wilkinson Basin](https://eos.unh.edu/sites/default/files/media/2026-12/2026_AR103.Cruise.Report.web_.pdf#page=38). |
| Offered | |
| Came of it | |

## What has to be made

Use short, four-channel lander clips of logged test sounds, if captured. Keep event positions from the analyst. Use the deployment’s own array geometry and a separate calibration pass to set north. Before opening the event log, timestamp a checksum of the prediction table and scoring rules. Each row gives the clip ID, predicted true bearing and error limits, or a reason for no estimate. Reveal every row. The owner can compare the first qualifying row with the logged source position in minutes, without sending audio. Score all rows, including misses.

## Small steps for others

- [ ] 30 min: From AR103 pages 6–7 and 38–40, make a table of candidate deployments, trial dates and which instruments are confirmed to have recorded.
- [ ] 45 min: From the [survey-ship test](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/their-ship/plan.md), draft comma-separated prediction and answer columns and a rule for missing clips. Use public examples only.

## What is not sure

- The report confirms Penn State recordings, not capture by AEON. Without clear matching events there is no test.
- Public shot maps cannot be held-out answers. The earlier blind survey-ship check failed. A new success would check bearing, not whale range.
