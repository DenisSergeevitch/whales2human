# Fit a sperm whale detection curve from echoes

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | Researchers using fixed hydrophones to estimate sperm whale density. |
| They say | “it is not always possible to obtain the ranges to detections required for distance sampling” ([Harris et al., 2025](https://research-repository.st-andrews.ac.uk/bitstream/handle/10023/33515/Harris_2025_JASA_Estimating-detection-probability-whale-song_CC.pdf?sequence=1&isAllowed=y#page=1)). |
| You can now | You can now try distance sampling with ranges estimated from recorded sperm whale echoes instead of simulating which clicks reach the recorder. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | [@lemonleks](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/README.md) |
| Made by | |
| Way | Program: [Distance methods forum](https://distancesampling.org/resources/distancelist.html); Meeting: [DCLDE abstract](https://www.dclde.org/submit-abstracts). |
| Date | 2027-02-14: [DCLDE abstract deadline](https://www.dclde.org/event-details). |
| Offered | |
| Came of it | |

## What has to be made

One R script, one figure. Read the [pinned distance table](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/distances.csv). Fit a point-transect curve with [`Distance::ds`](https://distancesampling.org/Distance/reference/ds.html) for one Jordan Basin deployment, AEON4-504. Use horizontal distances in metres up to a stated cutoff. Label this a fit to detections with ranges, not to all whales. Beside it, show counts by recorder: fitted, outside the cutoff or deployment, and no range (split by `why`). Flag ranges without an upper bound. The counts must add up to all 3,547 tracks. No imputed distances and no abundance estimate.

## Small steps for others

- [ ] 30 min: From `distances.csv`, count tracks by recorder, missing range reason, and missing upper bound. Save a CSV with totals.
- [ ] 45 min: Write `measured-distances.R` for AEON4-504 and plot the fitted curve and the counts side by side.
- [ ] 30 min: Refit the same curve using only ranges with both bounds. Show how much the curve and sample size change.

## What is not sure

No whale range was checked against an independent track. Quiet or distant tracks may be harder to range. The recordings were selected for whale activity; tracks can repeat whales and cannot tell us how many were silent or missed.
