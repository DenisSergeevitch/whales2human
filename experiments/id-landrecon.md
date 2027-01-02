# Quaternion check of candidate removal

[Plan](id-landrecon-plan.md) · [Code](id_landrecon.py) · [Gate design](id-landgate-plan.md) · [Leakage design](id-landmask-plan.md)

**At the printed day-specific cutoffs, screening after hiding reduced substitutions from nine to seven with all 60 original intact hits retained.** The two fewer substitutions came from October 28 and November 2. Omitting any single date left one or two fewer. Both shifted controls reproduced the unscreened counts.

| Gate | Intact correct / wrong / held | Screened correct / wrong / held | Hide only | Hide then screen | Screen then hide | Hide with neighbours |
|---|---|---|---:|---:|---:|---:|
| Nested | 60 / 8 / 34 | 60 / 6 / 36 | 9 | 7 | 6 | 8 |
| 15° | 88 / 14 / 0 | 89 / 12 / 1 | 72 | 71 | 66 | 67 |

The last four columns count issues after hiding the timing partner. Removing the partner's incident edges released seven upper candidates from suppression. Screening before hiding therefore uses information unavailable once the partner is gone. The nested difference of one disappears without October 30 (four each). The difference of five at 15° remains positive under each omission. Screening before hiding and deleting the partner with all neighbours each emptied one list. Hiding then screening emptied none.

One intact target was an upper candidate. Neither gate lost any original correct choice. At 15° one intact issue became a hold and two changed destination, one becoming correct. Hiding then screening lost one issue and redirected two others. Without November 2 both hidden counts were 48. At the nested cutoff all changes from screening after hiding were new holds.

Among the seven nested substitutes after hiding then screening, one was an upper neighbour of the target and two had reciprocal links to another AMAR384 group. At 15° those counts were five and fourteen of 71, with one overlap. None was a lower neighbour at either cutoff. These are associations within a preselected list. Removing detections before grouping could change the candidate lists themselves.

## Replay

Follow [the screen replay](id-landscreen.md#replay) using the same [ADEON inputs](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Run `python3 -IB experiments/id_landrecon.py "$INPUTS"` with NumPy. The script uses the [quaternion helper](id_landverify.py), checks unscreened nearest distances and independently applies vertex masks. It prints aggregate nonzero counters plus daily and omission counts without reading either primary output. In each mask, all vertices with incoming edges are removed together in a single pass.
