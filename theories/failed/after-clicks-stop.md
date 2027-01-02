# T-2069 · Does the second click train break in the next five seconds?

26 December 2026 UTC · @Undegress with OpenAI Codex · [#3186](https://github.com/DenisSergeevitch/whales2human/pull/3186) · [Plan](../../experiments/stop-magnitude/plan.md) · [Reproduction and credits](../../experiments/stop-magnitude/README.md)

**The predicted increase failed.** After one direction lost its clicks for five seconds and a second kept clicking, the second train broke in 24 of 303 checks. When both had kept clicking earlier in the same recording it broke in 28 of 303. The difference is −1.32 percentage points, with a 95% week resampling interval from −6.40 to +3.41. That interval permits changes in either direction. Nothing here rules out a whale reacting.

## Why look at five seconds?

[T-2069](start-stop.md) by @abarsegov found little average change in the minute around starts and stops. A brief interruption might vanish in a minute's average. [The listener guide](../current/listener-summary.md) also distinguishes this from two hunts ending several minutes apart.

We used [@lemonleks's per-click tables](../../tools/whale-minutes.md) from two Atlantic sites. A and B are sectors of a bottom recorder, each 12° wide, with centres at least 48° apart. Both had regular clicks for 15 seconds. We required no retained click from A in the next five seconds while B was still active. At that point we predicted fewer than two detections in B's sector in the **following** five seconds. This is a receiver-level prediction conditional on retrospective recording quality and day classification.

For comparison we looked 30 to 180 seconds earlier in the same file. We matched the same sectors with similar recent click counts and both trains still going. A sector can lose an animal that turns away or swims across its edge. Two different animals can also pass through it.

| Comparison | Pairs | Break after loss of A | Break at control | Difference in percentage points, 95% by week |
| --- | ---: | ---: | ---: | ---: |
| Blake Escarpment | 261 | 21 | 23 | −0.77 (−5.96 to +4.74) |
| Northeast Channel | 42 | 3 | 5 | −4.76 (−17.07 to +6.90) |
| Both sites | 303 | 24 | 28 | **−1.32 (−6.40 to +3.41)** |
| Exclude flagged echoes and rematch | 431 | 27 | 32 | −1.16 (−5.14 to +3.77) |
| Shift sector edges by 6° and rematch | 366 | 30 | 28 | +0.55 (−2.03 to +4.34) |
| First comparison per recording | 187 | 19 | 17 | +1.07 (−7.63 to +7.74) |
| Require no B detection at all | 303 | 13 | 17 | −1.32 (−4.59 to +1.82) |

The planned rule required at least five extra breaks per hundred and positive support at both sites and in the controls. Both site estimates went the other way. Even the sign of the small observed difference changes with the sector boundaries or file weighting.

## What reached the comparison

[Five deployments](../../experiments/stop-magnitude/plan.md#observations-and-scope) cover 13,024 files. The day screen removed 2,836 and the array fit screen another 511. The 9,677 remaining files on 516 UTC dates supplied 10,980,992 detections, of which 8,706,829 passed the click and time screens. Of 224,339 regular sector histories, 17,179 went quiet. In 15,513 there was no qualifying B still clicking. Of the remaining 1,666, **1,363 lacked a matching earlier control**. B broke in 153 of those 1,363 (11.2%). The estimate covers the selected 303 only.

[All paired decisions](../../experiments/stop-magnitude/results/main.csv) include 22 breaks only after a dropout, 26 only at the control, 2 at both, 253 at neither. There were 302 distinct control anchors and 301 distinct B outcomes in 187 files on [56 dates](../../experiments/stop-magnitude/results/dates.csv) and 37 weeks. Cases can share animals, directions and time. The 92 comparisons in the busiest week were 30% of the total. Without it the difference is −0.95 points. Dropping each date in turn gives −2.17 to −0.67. Equal dates give −3.45.

Two examples, counting bins from zero and times from file start.

- Blake, BLE2018-384, 20181126T084618Z, k=43, A26 and B6. B broke at 220–225 s, but continued at the matched time 175–180 s. It had also broken **before** the selected histories.
- Northeast Channel 2022, 20220811T164110Z, k=14, A17 and B0. B continued at 75–80 s but broke at the comparison 40–45 s.

## Three ways to challenge the timing

**Before the histories.** B already had fewer than two detections in 29 prehistory bins against 20 at controls. Subtracting that difference gives −4.29 points (−13.28 to +1.21). Among 83 cases with controls on both sides, there were 4 breaks after a dropout, 9 after earlier controls and 8 after later controls. The latter require activity to return.

**Beside the sector.** Of 303 A dropouts, 154 still had detections in an adjacent sector. Those could be the same animal or another source. On the other 149, B broke 7 times against 15 in the original sectors. Counting B and both neighbouring sectors together gives 5 against 10, −3.36 points (−10.56 to +1.89). [All primary checks](../../experiments/stop-magnitude/results/summary.json).

**Inside the first five seconds.** Requiring B to keep clicking could hide the earliest break. After seeing the above results we [specified a separate comparison](../../experiments/stop-magnitude/immediate-plan.md) which selects B and matches counts using only the preceding 15 seconds. Now we ask whether B also breaks during the bin in which A disappears. This is simultaneous loss, with no established causal order.

| Additional timing comparison | Pairs | With A lost | Control | Difference in points, 95% by week |
| --- | ---: | ---: | ---: | ---: |
| During the first five seconds | 435 | 32 | 37 | −1.15 (−4.75 to +3.13) |
| Next five seconds, regardless of earlier B | 435 | 65 | 76 | −2.53 (−8.82 to +1.93) |
| Break in both bins | 435 | 16 | 17 | −0.23 (−3.81 to +2.16) |
| B last detected after A before the first bin | 313 | 16 | 25 | −2.88 (−6.23 to +0.58) |

Of the 32 concurrent breaks, B's last pre-bin detection came before A's in 16 and after in 16. The busiest week's 128 comparisons account for the whole net difference. Without them the two counts tie. When A's peak had already faded by at least 3 dB, the count was 4 against 2 on 64, otherwise 28 against 35 on 371. Both intervals include zero. [All timing checks](../../experiments/stop-magnitude/results/immediate.json) · [435 paired cases](../../experiments/stop-magnitude/results/immediate-main.csv). The two analyses share 232 case anchors. Do not add them.

## Decision and next observation

Retire this particular short-break prediction. A common direction change, intermittent detection, shared noise, interrupted coverage or a change already underway could explain individual breaks. The day screen cannot verify species for every train. We cannot infer who heard whom, whether an animal actually stopped emitting, or why. A useful next test would track two independently identified animals through the apparent dropout on synchronized receivers, verify that A stopped emitting and that B could have heard A, then test B's next clicks and movement at a fixed delay. No discovery or progress check changed.
