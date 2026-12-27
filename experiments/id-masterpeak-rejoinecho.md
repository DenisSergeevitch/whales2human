# A moving reflection took the missing track in 8 of 465 optional midpoint assignments

@alitsvin with Codex · [#3398 reviewer request](https://github.com/DenisSergeevitch/whales2human/pull/3398#issuecomment-8094318401) · [Plan](id-masterpeak-rejoinecho-plan.md) · [Code](id-masterpeak-rejoinecho.py) · [Counts and paired transitions](id-masterpeak-rejoinecho.csv)

**A moving bottom reflection can inherit a departed track.** Allowing endpoints to remain unmatched reduced these links from 107 to 12 with forward prediction and from 118 to eight with midpoint matching. All three planned criteria passed for both costs. Total wrong links fell and more variants recovered all four surviving direct tracks while leaving the departure and image unlinked.

## Identical queries and surviving direct paths

Each of 93 scenes in runs 7–9 supplied five possible departures. Each row below scores the same 1,860 surviving and 465 departed early queries. The fifth late fragment is either an independent entrant or a moving bottom image of a survivor. The last two columns count links to that fifth fragment by early query type. A departure can also take a survivor's direct path.

| Cost | Fifth fragment | Assignment | Survivor correct / wrong / held | Departure linked / held | Complete / 465 | Taken by departure | Taken by survivor |
|---|---|---|---:|---:|---:|---:|---:|
| Forward | Entrant | Forced | 1208 / 652 / 0 | 465 / 0 | 0 | 162 | 303 |
| Forward | Entrant | Partial | 1550 / 227 / 83 | 143 / 322 | 213 | 59 | 79 |
| Forward | Image | Forced | 996 / 864 / 0 | 465 / 0 | 0 | 107 | 358 |
| Forward | Image | Partial | 1604 / 158 / 98 | 89 / 376 | 291 | 12 | 9 |
| Midpoint | Entrant | Forced | 1263 / 597 / 0 | 465 / 0 | 0 | 189 | 276 |
| Midpoint | Entrant | Partial | 1597 / 177 / 86 | 107 / 358 | 254 | 49 | 50 |
| Midpoint | Image | Forced | 1027 / 833 / 0 | 465 / 0 | 0 | 118 | 347 |
| Midpoint | Image | Partial | 1623 / 137 / 100 | 65 / 400 | 302 | 8 | 7 |

For either cost forced matching assigned 98 images to the survivor that produced them. Partial matching assigned none to that survivor. Its nine forward and seven midpoint survivor links to images all came from other survivors. Unused images numbered 444 and 450 respectively. We score direct paths, so even assigning an image to its parent counts as a path error.

## What replaced the errors?

Across 2,325 image queries, forced to partial reduced forward errors from 1,329 to 247 with 474 refusals. Of the original errors, 687 became correct, 427 became refusals and 215 remained wrong. Of the original correct choices, 32 became wrong and 47 became refusals. Midpoint errors fell from 1,298 to 202 with 500 refusals. Of the original errors, 651 became correct, 459 became refusals and 188 remained wrong. Fourteen correct choices became wrong and 41 became refusals. Error totals fell in all 93 scenes for both costs. No minimum tied.

| Run | Image inherited, forward forced → partial | Image inherited, midpoint forced → partial | Partial complete, forward / midpoint |
|---|---:|---:|---:|
| 7 | 35 → 3 | 36 → 1 | 100 / 111 |
| 8 | 40 → 5 | 46 → 5 | 100 / 93 |
| 9 | 32 → 4 | 36 → 2 | 91 / 98 |

Changing only the entrant to an image under partial matching gained 90 complete forward recoveries and lost 12, with 59 gains and 11 losses at midpoint. Forced assignment cannot leave the two required endpoints free. Its zero complete count follows by construction. The CSV gives transitions from the second condition to the first in each comparison. The decoy_next column identifies the image parent in the image arm and the corresponding survivor in the entrant arm.

## Scope and replay

The [image generator](id-centre-rejoinecho.md) uses @mussolene's [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109) geometry, the same emission times for direct and reflected paths, continuous timing errors within ±0.5 ms and known fragment grouping. [Partial matching](id-masterpeak-rejoinpartial.md) charges half the frozen run 0 cutoff per unmatched endpoint. It receives no exit count. No echo audibility or detection is modeled. These dependent replacements cannot estimate identity errors in [#3409](https://github.com/DenisSergeevitch/whales2human/pull/3409) or reproduce a particular measured delay. Independent path measurements would be needed.

Codex checked that all surviving direct costs remained identical across replacements and that pooled counts matched the three runs. With Python and NumPy, optionally give the directory of the shared #3398 helpers followed by the path to the [image script](id-centre-rejoinecho.py). Defaults use adjacent files.

```sh
python3 -IB experiments/id-masterpeak-rejoinecho.py
```
