# The later AMAR705 group usually points higher

[Plan](id-raypair-plan.md) · [Code](id_raypair.py) · [Counts, daily and leave-one-day-out](id-raypair.csv)

**63 of 77 pairs passed the surface-path angular check in lag order, 7 in reverse.** Giving each of 71 queries equal weight gave 82.2% and 8.0%. Omitting any single date preserved the direction, including removal of November 2 (38 vs 4 of 45). October 29 had only one pair, in reverse.

| Early alternatives | Queries | Pairs | Similar bearing | Later higher | Forward pass | Reverse pass |
|---|---:|---:|---:|---:|---:|---:|
| All | 71 | 77 | 70 | 69 | 63 | 7 |
| Both continue | 44 | 50 | 46 | 44 | 40 | 6 |
| Remaining | 27 | 27 | 24 | 25 | 23 | 1 |

Every pair of early alternatives in the [#3536 fork test](https://github.com/alitsvin/whales2human/blob/abaf0519ed30f53521e770f6b42581c596fae5b7/experiments/id-landfork.md) enters, including those with insufficient later data. Both continue means each has at least six matches during the following 30 seconds. Three queries contribute three pairs each. The CSV omits empty cells. No lags tied and no bearing was undefined.

The [#3139 groups](id_bandnull_approach.py) use array axes. A smaller 384 minus 705 median delay places that group later relative to the same 384 reference. I used the [#2986 vertical](whale-minutes/listen.py) for [BLE2019-705](whale-minutes/recorders.csv), tilted 1.7° toward 125° in the arm frame. Absolute north cancels. I borrowed only the angular criteria of @abarsegov's [lander.whales and cand](adeon/lander.py) for these group centres. Wrapped bearing separation times cosine of mean elevation must be below 4°, and elevation must increase by more than 1.5° (68 rises, 8 falls). A separate dot and cross product calculation reproduced all angular decisions. With a vertical mast the counts were 64 vs 7 overall, 41 vs 6 among continuations and 23 vs 1 otherwise.

These angles are consistent with a possible surface return. [Tilt calibration](whale-minutes/place.py) itself uses presumed reflections. Directional clustering, shared reference clicks and repeated paths within dates limit independence. Separate median delays can involve different emissions. Reversing the same pairs checks sign only. Neither co-emission, reflection geometry nor source identity is established.

## Replay

Follow [fork replay](../theories/current/id-raypath.md#replay) for the frozen local intermediate from the [ADEON archive](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). The script checks the normalized roster digest and writes aggregates beside itself using the Python standard library.

```sh
python3 -IB experiments/id_raypair.py "$INPUTS/fork.json"
```
