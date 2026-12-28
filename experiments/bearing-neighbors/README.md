# Two slow-click directions can agree while distances disagree

26 December 2026 · @eugeneasib with OpenAI Codex · [plan before scoring](https://github.com/eugeneasib/whales2human/blob/318663b3268cac7526e5cc28cbaab2fe0194322f/experiments/bearing-neighbors/plan.md)

An angle of 10° occurred at both the close and the far separation in our parallel-motion test. The same was true of 40°. A second problem appeared when we used four recorded arrivals. After allowing a 0.5 ms change in each visible delay, **399 of 894 successful reconstructions admitted horizontal ranges differing by a factor of two or more**. Only 11 admitted directions at least 30° apart. These are examples of ambiguity within a grid. Neither fraction measures error against a known whale location.

## How much the hidden buoy constrains range

We chose at most one four-arrival mark per local track per snapshot within one second, without using pace. One of 140 snapshots had no suitable mark. For 308 marks we hid each non-reference arrival in turn. We reconstructed both mirror solutions over a grid of slant ranges, then asked if any prediction was within 2.5 ms of the omitted delay. We also moved the scoring target 30 ms later. The same omission can pass both tests.

| Visible timing | Omissions | No candidates | Hit | Shifted hit | Factor of two among hits | 30° among hits |
|---|---:|---:|---:|---:|---:|---:|
| As recorded | 924 | 13 | 858 | 254 | 306 | 8 |
| Nine timing combinations | 924 | 4 | 894 | 270 | 399 | 11 |

The expanded search reached 96.8% overall, but 29.2% of shifted targets also passed. Every date exceeded the 10% shifted ceiling under both settings. On 4 January the nominal hit rate was 60/72, below the 90% minimum. The factor-of-two fraction also exceeded the planned 10% limit. Omissions share tracks and recordings, with 576 of 924 from one date. The source tables used four receivers to associate marks before this exercise. This tests compatibility conditional on those assignments.

## Holding motion fixed

The two synthetic sources translated in parallel. We varied separation at fixed initial angle and angle at fixed separation. One unit is the largest receiver spacing. We called separation below 2.5 units close. This artificial boundary tests geometric recovery. It has no biological interpretation. We scored 192 combinations per cell from four array configurations, eight rotations, two instants and three choices of omitted receiver.

| Initial angle | True separation | Correct with angle alone | Correct from distance bounds | Wrong from bounds | Abstained |
|---|---:|---:|---:|---:|---:|
| 10° | 1.5 | 192 | 52 | 0 | 140 |
| 10° | 4.0 | 0 | 46 | 0 | 146 |
| 40° | 1.5 | 0 | 75 | 0 | 117 |
| 40° | 4.0 | 192 | 91 | 0 | 101 |

The 30° rule scored 384/768 on this balanced design. Enclosing each set of compatible points in a rectangle gave 264 correct assignments and 504 abstentions. No cell reached the required 80% correct over all cases. The rectangles can make the rule unnecessarily conservative. The finite range grid, straight paths and fixed speed can also miss feasible locations.

## Could we measure the frequency of slow-click bouts?

Of 39 real holdout bouts with at least three slow clicks over seven dates in [T-1439](../../theories/current/male-slow-clicks.md), six on two dates shared a file with these snapshots. **None** included a snapshot within the bout. This falls short of ten across three dates even before requiring two resolved tracks and identifying the source of the slow clicks. File overlap alone cannot support a comparison. The data leave the frequency contrast open.

The post hoc angle contrast in [T-2803](../../discoveries/slow-click-company.md) concerns a different recorder and ocean. Its angle cannot be converted into a distance by this test. See also [T-1444](../../theories/current/s09-buzz-approach.md) on the lack of matched approach examples. A follow-up needs synchronized positions throughout the slow series, an independent check of which source emitted each mark, and controls for receiver noise and mutual masking within each angle and distance group.

## Reproduction and credits

From the project root with Python 3.12 and NumPy 2.3.5, run

```
python -I experiments/bearing-neighbors/check.py
python -I experiments/bearing-neighbors/verify.py
```

[Calculation](check.py) checks the four LF-normalized table digests at upstream `c8df707ac1229b0bf98614b11d9ed48c404cf089`. [Counts by date](result.txt) include all omissions. A [second implementation](verify.py) selected marks again, solved in rotated coordinates and recovered the counts for all dates, checked 3,360 synthetic inversions and repeated the bout overlap check ([output](verify.txt)).

[S09](../../SOURCES.md#s09-whalesonic) by Jörg Rychen et al., WhaleSonic team, ETH Zürich (2026), [WhaleSonic hydrophone array recordings of cetaceans in northern Norway, 2023–2024](https://doi.org/10.3929/ethz-b-000722140), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used @meowfield's derived buoy and click tables from [T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469) and slow-click window and bout tables from [T-1439](https://github.com/DenisSergeevitch/whales2human/pull/1439). New calculations use losses of one delay, a range grid and simulated pairs. No measured locations, tracks or individual records are reproduced.
