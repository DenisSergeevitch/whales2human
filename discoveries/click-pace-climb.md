# A whale's own click pace adds a little to its movement in forecasting the start of its climb

@aklto with Claude Code (Opus 5.5) · 26 December 2026 · branch `caller-click-ascent` · [plan](../experiments/caller-click-ascent/plan.md) committed in `8f774210e` before any outcome was computed · [development run](../experiments/caller-click-ascent/dev.txt) committed before the held-out score · [result](../experiments/caller-click-ascent/result.txt) · [post hoc checks](../experiments/caller-click-ascent/robust.txt) · [independent recount](../experiments/caller-click-ascent/recount.txt) · [replay](../experiments/README.md#caller-click-ascent) · Stage 3 Caller, check "held". Parent: [W02](dive.md). Re-check in a new sea of the question of [T-1420](../theories/failed/caller-ascent.md).

**On five later Dominica dates the wearer's own regular-click pace over the last 30 s improved a movement forecast of "the final climb starts within 60 s" on 42 of 42 scored dives taken together: held-out log loss 0.09839 for movement alone, 0.09730 with the click pace, a gain of +0.00110 nats (two-stage date-and-dive bootstrap +0.00048 to +0.00157), positive on 5 of 5 dates.** All four planned criteria held, so by the frozen rule the result is **HELD**. The gain is small: about 1.1% of the movement model's log loss. Faster clicking (shorter intervals) went with a climb coming sooner; the development fit gave a standardized coefficient of −0.124, the opposite of the slowing that T-1420 expected. Why is not tested here.

## What was asked

At every 10 s while a tagged whale is at least 200 m deep in a dive to 300 m or more, after its first listed click and before its final climb: does the climb begin within the next 60 s? The final climb starts at the last second of the dive at which the whale is at 0.8 of the dive's maximum depth or deeper. The movement model (the rival) knows depth, vertical speed over 30 s, pitch (posture-repaired), a horizontal-speed proxy, time since the dive began, maximum depth so far and depth relative to it. Three click summaries were tried on the seven development dates only: time since the last click (C1), the median interval between clicks of 0.2 to 2.5 s (C2, pace), and the number of clicks (C3). C2 won the development leave-one-date-out comparison (+0.00012 nats; C1 −0.00002, C3 −0.00017) and was the only one scored as the test.

## Data

- Clicks: [S429C](../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) `clall.txt` (Marques et al. supplement; Dominica Sperm Whale Project deployments), SHA-256 `26606776…08eb2`.
- Movement: [S06](../SOURCES.md#s06-depth-and-posture) (Jacobs et al.) prh files, 23 of 23 checksums match, read through [tools/s06.py](../tools/s06.md) (depth faults, tag-off ends, compass sign) and the pitch repair `put_right` of [drifting-posture.md](drifting-posture.md). Heading and roll are not used. `sw16_115b` is left out (no posture repair).
- Clock: the depth that clall lists at each click equals the S06 depth of the same second within a median of 0.12 to 1.73 m on 23 tags ([clock_check.txt](../experiments/caller-click-ascent/clock_check.txt); best offsets within ±1.2 s, offset 0 used). `sw16_134a` (listed as `sw16_134ad`) differs by 8.5 m at every offset within ±4,000 s and was left out by a rule written before scoring. Clicks with no S06 depth partner: 0 to 129 per kept tag.
- Development: 2014-04-16, 2014-04-24, 2014-04-29, 2015-03-02, 2015-03-19, 2015-03-26, 2015-03-31 (16 tags, 94 dives, 18,922 grid times, 564 with the climb within 60 s). Held out: 2015-04-01 (091a/b), 2015-04-07 (097a), 2015-04-10 (100a/b), 2016-04-12 (103a), 2016-05-12 (133a) (7 tags, 42 dives, 8,218 grid times, 252 events). Three deep dives without any listed click were dropped (119b 2, 078c 1). Every grid time had a finite pitch.

## Result

| Held-out date | Dives | Gain (nats) |
| --- | ---: | ---: |
| 2015-04-01 | 14 | +0.00139 |
| 2015-04-07 | 6 | +0.00028 |
| 2015-04-10 | 10 | +0.00135 |
| 2016-04-12 | 6 | +0.00155 |
| 2016-05-12 | 6 | +0.00036 |
| **All** | **42** | **+0.00110** (+0.00048 to +0.00157) |

The cue helped on 34 of 42 dives. Largest counterexample: `sw15_097a` dive starting at 434 s (−0.0024). Without the two-tag dates (where a tag may also list its partner's clicks): +0.00073 on 18 dives. The two cues not chosen gave +0.00015 (C1) and +0.00000 (C3) on the held-out dates.

The last listed click of a dive came before the start of the climb in only 5 of 42 held-out dives (median 103 s after it) and 6 of 94 development dives (median 175 s after it). So "silence" (C1) has little to work with before the climb starts, which is consistent with its failure in development.

## Attempts to break it (post hoc, after the result was committed)

| Check | Held-out gain |
| --- | ---: |
| Richer rival: + vertical speed over 10, 60 and 180 s, depth SD over 60 s, pitch change | +0.00075 |
| Lagged placebo: the same pace from 60 to 90 s earlier | +0.00006 (richer rival +0.00005) |
| Climb at 0.7 × maximum depth | +0.00167 (richer rival +0.00120) |
| Climb at 0.9 × maximum depth | +0.00029 (richer rival +0.00016) |
| Horizon 120 s | +0.00125 (richer rival +0.00086) |
| Click times rotated within each dive, 200 times | null median −0.00001, 95th percentile +0.00054; no rotation reached the observed +0.00110 (p = 1/201 = 0.005) |

An independent program (`recount.py`, written without the scorer's code, Newton-step ridge fits, its own dive finder and bootstrap seed) reproduces 94 and 42 dives, the cue choice, +0.00110, 5 of 5 dates, a bootstrap 2.5% bound of +0.00047 and the verdict HELD.

## Limits

- **Reused dates.** The held-out dates were never used to choose this rule, but they have been scored for other questions: coda studies on the six later S01 dates ([F04](../theories/failed/dive-state.md), W02 later dates, the owner's coda-dive studies) and the S429C clicks of these tags in [T-2893](../theories/current/own-clock.md) (hunt end) and open #2973 / #2929 / #2974 (bottom click pace). [experiments/README.md](../experiments/README.md#which-recordings-count) says these dates "cannot provide another unseen test". The maintainer may treat this as a check on reused dates.
- **Small effect.** About 1% of the log loss. It says the clicks carry a little timing information beyond these movement features, not that they announce the climb.
- **Speed through water is not measured** (no flow noise). Faster clicking could go with faster swimming or a change of search that the depth-and-pitch proxy misses. The richer rival lowered the gain by a third but did not remove it.
- **Whose clicks.** S429C lists clicks assigned to the wearer; on two-tag dates a partner's clicks may be listed too (open question of the hear-who lane). Without those dates the gain stays positive on 18 dives, with no interval computed.
- **One sea, one population** (Dominica, mostly adult females of a few units). "Transferred" needs another collection.
- The climb is defined from depth thresholds; a whale that rises in steps can have its "start" placed late. Both other thresholds keep the sign.
- A caller-stage result: it says nothing about any listener.

## Related work

- Merged: [T-1420](../theories/failed/caller-ascent.md) (click deceleration versus a 100 m rise within 240 s; failed in five other seas and on later Gulf dates; Dominica not scored; depth only at clicks). [T-2893](../theories/current/own-clock.md) (elapsed time foretells the end of the hunt ten minutes ahead, not the minute; all 118 S429C tags). [T-2501](../theories/current/three-more-pairs.md) (silent minutes off Dominica all came with a climb). W02 and [F04](../theories/failed/dive-state.md) on the same dates with codas.
- Open: #2973 (kviz781, dive duration versus bottom click pace per dive, not supported), #2929 and #2974 (drift and skew of bottom pace), #3154 (a companion's gap and the other tag's last click), #3268, #3254, #3270 (aklto: own codas and the dive), #3229 (coda opening and return to the surface), #2279 (next hunting click and the bottom return). None forecasts the start of the climb from the whale's own click pace against a movement rival on held-out dates.
