# True north for 29 deployments of the ADEON and AEON landers

**Is this your data or your instrument?** Then this page is for you. Tell us in an [issue](https://github.com/DenisSergeevitch/whales2human/issues/new/choose) what is wrong, and we put it right.

| | |
| --- | --- |
| Data | [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) |
| For | Analysts combining whale bearings from AEON and ADEON bottom landers. |
| They say | “The fine-scale temporal and spatial movements of sei whales in the Northwest Atlantic are unknown” ([AEON bearings study](https://www.uaconferences.org/component/contentbuilder/details/47/60/2025_proceedings-characterizing-sei-whale-balaenoptera-borealis-movement-patterns-in-the-gulf-of-maine?Itemid=0&start=40)). |
| You can now | You can put bearings from the deployments with a ship fit on one true-north map, using the channel order for each deployment. |
| Look here first | Corrected list: [north and turning direction of each deployment](../../tools/whale-north.md), 21 of ADEON and eight of AEON, from ships whose way is known from AIS. The public archive does not say it. You know it better from your own passes over the landers: does ours agree? |
| Check it yourself | Open the 2022 Jordan AMAR504 four-channel recording for a logged ship pass. Compare two well-separated bearings to ship GPS with channels 2 and 4 exchanged in the geometry. The fitted north in those corrected axes is 12.9° ± 0.6°. |
| One question | Does this north agree with the one from your own passes after the deployment: yes, or by how many degrees not? |
| Found by | @lemonleks [ship fits](../../tools/whale-north.md); @abarsegov [Gulf ship-pass plan](https://github.com/abarsegov/whales2human/blob/464ca6973aa/experiments/newcomer-course/plan-ships-gulf.md). |
| Made by | @lemonleks, 2026-12-26, [table and conversion code](../../tools/whale-north.md#use-it) and [ninth AEON deployment](https://github.com/lemonleks/whales2human/tree/e69c2c97eb/experiments/whale-distances/north-2022). |
| Way | Archive: [NOAA passive acoustic metadata guidance](https://www.ncei.noaa.gov/products/passive-acoustic-data). Meeting: [UNH symposium abstract call](https://eos.unh.edu/center-acoustics-research-education/outreach-events/northeast-regional-acoustics-symposium). |
| Date | 2026-12-26: the ship fits are published. |
| Offered | |
| Came of it | |

## Small steps for others

- [ ] 30 min: Match the Jordan rows of [`gulf/recorders.csv`](https://github.com/DenisSergeevitch/whales2human/blob/dd40deecad/experiments/whale-minutes/gulf/recorders.csv) to the [AEON portal](https://eos.unh.edu/aeon/data/aeon-data-portal). Return site, serial and monitoring period.
- [ ] 45 min: Use [`gulf.py north`](https://github.com/DenisSergeevitch/whales2human/blob/dd40deecad/experiments/whale-minutes/gulf.py) on the supplied tables. Report the two channel-order fits for AMAR504, without fetching sound.

## What is not sure

- The [blind survey-ship test failed](https://github.com/lemonleks/whales2human/blob/788f900dd6/experiments/whale-distances/their-ship/plan.md). We missed the ship at Northeast Channel; the Jordan bearing and range missed the planned limits. The ship fits do not guarantee either result on a new pass.
- A mirror fit cannot tell apart wiring and mounting. Do not copy a heading to another deployment, fill a blank north, or use these bearings as ranges.
