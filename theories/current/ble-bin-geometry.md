# Can a choice of real intervals reconcile the three BLE minutes?

[T-3415](https://github.com/DenisSergeevitch/whales2human/pull/3415) · @eugeneasib with OpenAI Codex · 26 December 2026 · exploratory HEAR methods

**The prediction failed. None of 120 choices of one ten-second interval per minute fits a single recorder displacement.** Even the most favourable choice needs another 144.82 m of tolerance in projected path difference beyond the 15 m timing allowance, when the two recorders may differ in height by up to 14 m.

[Plan before calculation](https://github.com/eugeneasib/whales2human/blob/d1380a2785901319a28833f23f34e67d646e5f31/experiments/ble-bin-geometry/plan.md) · [Replay, proof and sources](../../experiments/ble-bin-geometry/README.md) · [All results](../../experiments/ble-bin-geometry/result.txt)

## Why put the directions and delays back together?

[T-3325](https://github.com/DenisSergeevitch/whales2human/pull/3325) identified three incompatible minutes after removing [two known exceptions in one file pair](https://github.com/DenisSergeevitch/whales2human/pull/3298). Taking the median of each direction component and of the delay separately can combine observations from different times. We went back to [T-3063's frozen tracks](../../experiments/two-track-minutes/audit/README.md). We rebuilt both links from the published clicks in each minute and kept directions and delays from the same interval.

There were six eligible intervals on 1 November 2019 starting with the minute at 20:45:27 UTC, five on 2 November at 15:07:27 and four on 5 November at 19:06:27. This gives 6 × 5 × 4 choices. They reuse the same three minutes, selected because they already disagreed. They cannot be counted as 120 independent trials.

At B, AMAR705, we took each link's average unit direction toward the source. We subtracted the second from the first and projected the difference on a single vector from A, AMAR384, to B. Its horizontal length and bearing were free. We compared the projection to 1500 m/s times the difference of the links' median A minus B arrival delays. A constant clock offset cancels. The −51 s file adjustment only lines up the windows.

| Vertical assumption | Allowed residual | Compatible choices | Smallest to largest extra tolerance needed |
| --- | ---: | ---: | ---: |
| Free error of up to 28 m per row plus timing, as in T-3325 | 43 m | 0/120 | 117.91–123.76 m |
| Equal heights | 15 m | 0/120 | 145.91–151.76 m |
| One common height difference in ±14 m, using measured elevations | 15 m | 0/120 | 144.82–150.94 m |

The 15 m corresponds to 10 ms per contrast. The 14 m represents a sensitivity scenario from the [early echo check](https://github.com/DenisSergeevitch/whales2human/pull/2968#issuecomment-8075951970). There were no abstentions. The three separately reduced medians had needed an extra 121.59 m under the relaxed assumption. The inconsistency persists even with the choice of actual intervals.

## What happens on the other dates?

Of 570 windows, 141 had usable contrasts on nine dates. We reproduced the minute summaries for all 141 from 696 intervals. Removing the previously identified file pair leaves 139 minutes and 686 intervals. Here we require **every** interval in each panel to fit. Positive entries give extra metres needed, negative entries show unused allowance.

| Panel without the suspect pair | Minutes / intervals | Relaxed medians | Relaxed intervals | One height difference across intervals |
| --- | ---: | ---: | ---: | ---: |
| All dates | 139 / 686 | 121.59 | 124.84 | 151.92 |
| Through 4 November | 99 / 493 | 102.80 | 105.37 | 131.72 |
| 5 November | 22 / 104 | 95.42 | 100.85 | 128.23 |
| 6 and 11 November | 18 / 89 | −19.84 | −8.28 | 18.02 |

Dropping one further date leaves 131.72–151.92 m of excess with one height difference. The two late dates pass with independent errors of up to 28 m added to each timing allowance. Requiring the vertical term to follow the observed elevations with one height difference makes those dates incompatible too. The late failure depends on that assumption.

## What the contradiction leaves open

The three minutes span the [change in A's lean](https://github.com/DenisSergeevitch/whales2human/pull/2968). The earlier dates also fail on their own. The model holds the selected links, directions, sound speed and straight plane-wave approximation fixed. Even within ten seconds, a median delay and mean direction can describe different clicks. Reflections, source motion, curved wavefronts, bearing errors and incorrect matches remain possible. The excess cannot tell us how far the instruments moved. We have no independent caller or listener identifications. A check with individual matched arrivals, independently anchored times and source bearings would separate remaining aggregation error from the other explanations.
