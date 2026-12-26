# See when sperm whales click in Fundian Channel

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) · [S-PACM](../../SOURCES.md#s-pacm-noaas-daily-sperm-whale-detections) |
| For | People planning the Fundian Channel–Browns Bank protected area and its whale monitoring. |
| They say | The deep-slope stations “do not include the shallower portion of the Fundian Channel or areas further west” ([2026 report, p. 20](https://publications.gc.ca/collections/collection_2026/mpo-dfo/fs97-6/Fs97-6-3802-eng.pdf#page=26)). |
| You can now | You can now compare monthly sperm-whale click detections at a shallow channel recorder to decide when to monitor. |
| Look here first | |
| Check it yourself | |
| One question | |
| Found by | @yesetsissenov ([field note](../../experiments/aeon-season/README.md)) |
| Made by | |
| Way | Program: [area consultation](https://www.dfo-mpo.gc.ca/oceans/consultations/fundian-fundy-browns/index-eng.html); Program: [Canada Gazette Part I comments](https://www.dfo-mpo.gc.ca/oceans/aoi-si/index-eng.html) once draft regulations are published. |
| Date | 2026-12-15 — [DFO lists regulatory development](https://www.dfo-mpo.gc.ca/oceans/conservation/areas-zones/index-eng.html#proposed); no fixed publication date. |
| Offered | |
| Came of it | |

## What has to be made

One table and one map. The [existing counts](../../experiments/aeon-season/table.csv) cover 298 sampled days, January 2022–April 2025, about 20 recorded minutes per day. Days with candidate trains / days sampled: Jan 2/46, Feb 1/42, Mar 0/29, Apr 1/13, May 12/23, Jun 20/21, Jul 20/26, Aug 21/21, Sep 14/14, Oct 19/25, Nov 14/34, Dec 3/4.

Carry over the 95% limits and years sampled. Plot [AEON1](https://passiveacoustics.fisheries.noaa.gov/pacm/data/sperm/deployments.json) at 42.3037°N, 65.9878°W on [DFO’s published boundary](https://publications.gc.ca/collections/collection_2026/mpo-dfo/fs97-6/Fs97-6-3802-eng.pdf#page=10); label it as the area of interest, not a final boundary. Check the monthly sums against the file and the pin against the map’s grid.

## Small steps for others

- [ ] 25 min: Turn `table.csv` into 12 rows showing sampled days, train days, 95% limits and years.
- [ ] 35 min: Mark AEON1 on DFO’s Figure 1; retain grid, legend and boundary source.

## What is not sure

September and December each draw on one year. Winter clicks can be missed. These are detections near one recorder, not counts of whales inside the area.
