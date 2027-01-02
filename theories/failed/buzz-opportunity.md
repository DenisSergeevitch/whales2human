# T-4291 · Does one whale's feeding buzz help predict the next buzz on another tag?

**The forecast failed on the recorded clocks.** Knowing that a rapid
burst of clicks had just ended on tag A made the forecast for tag B
slightly worse on average. A separate count looked promising until
we asked which bursts the comparison windows could have contained.

28 December 2026 UTC · [#4606](https://github.com/DenisSergeevitch/whales2human/pull/4606)
· @gdjjsi728-afk with OpenAI Codex · exploratory
· [Plan](../../experiments/buzz-opportunity/plan.md)
· [Replay and checks](../../experiments/buzz-opportunity/README.md)
· [Movement and hunting](../current/listener-summary.md)

## A forecast made every half minute

While B was clicking regularly, we asked whether its tag would record
a buzz starting in the next 30 seconds. We compared earlier moments
on the same pair with similar depths, dive phase, time spent clicking
regularly and time since B's last buzz. We used the same history for
all three forecasts. The second allowed a higher probability when
A had finished a buzz in the last 30 seconds. The third used a buzz
ending 120 to 150 seconds ago instead.

The score is mean squared error of the predicted probability (Brier
score, lower is better). Each encounter gets one vote in the last row.

| Norway | B starts / scored | History | Recent buzz | Older buzz |
| --- | ---: | ---: | ---: | ---: |
| 1 Jul 2017, 182 | 24 / 208 | 0.204151 | 0.204059 | 0.205313 |
| 5 Jul 2017, 186 | 45 / 208 | 0.189126 | 0.189126 | 0.189126 |
| 16 Sep 2019, 259 | 134 / 305 | 0.255388 | 0.256057 | 0.259310 |
| Equal dates | 203 / 721 total | **0.216222** | **0.216414** | **0.217916** |

The recent cue beat the older cue. It lost to history alone. Omitting
259 reversed that loss (0.196593 vs 0.196639). Only 20 forecasts
changed, 19 on that date. Six went up after a recent burst, with two
starts. Fourteen went down without one, with four starts. At 257
issues there was no similar earlier moment and all rules gave 1/2.

## A comparison window can be empty by construction

[@ormeilu's original study](../current/buzz-wait.md) counted 27 starts
after a recent buzz versus 17 at earlier matched times in 82 pairs.
It flagged that B needed ten seconds clear of buzzes before the later
time. That rules out the last ten seconds of an adjacent control.
Matching on **how long ago B finished a buzz** can rule out more.

For example, on 259b → 259a, the earlier window began 9,600 seconds
into B's minute record. B's previous buzz was at least 180 seconds
back or missing. The later issue was 60 seconds away. To match, B's
last buzz at that later time had to be at least 120 seconds back.
**Any buzz in the earlier window would break the match.** B started
9.70 seconds into the later window.

Holding the 82 pairs fixed, we counted first starts only at delays
that the rules permitted on both sides. Of the 82 controls, 38 had
no such time, 26 had part of the window and 18 had all 30 seconds
under the first two restrictions.

| Conditions applied in order | After A's buzz | Earlier control |
| --- | ---: | ---: |
| Original count | 27 | 17 |
| Allow ten clear seconds | 22 | 17 |
| Also match time since B's last buzz, planned endpoint | **20** | **17** |
| Also pass the possible-copy screen, follow-up | 19 | 17 |
| Also fit the observed buzz duration, follow-up | **14** | **17** |

**Three net starts survived the planned check.** All 20 retained
starts were on 259. Without it the count was 0 vs 1. Repeating the
planned check with starts of the windows at least 60 seconds apart
gave 14 vs 15 on 36 pairs. Even then ten controls could hold no start.
Using the older cue gave 16 vs 17 on 69 pairs.

[After seeing the count](../../experiments/buzz-opportunity/stress-plan.md)
we tried fitting the same marked interval into the earlier window.
One onset would trigger the screen for possible copies across tags.
Five further bursts were too long. For instance, a start at 2.73 s
would fit, but the mark lasted 12.87 s and had to finish by 14.70 s.
This tests what the rules allowed. It cannot recover missing bursts
or estimate how the whales would have behaved. Duration never entered
the forward forecast.

## What remains open

[One clock may be slow](../current/norway-heading.md). Advancing 259a
by each whole second from 0 to 150 in both roles gave a planned net
count from −8 to +15. The forward rule beat both alternatives overall
and on every date omission at 42 of 151 settings. These are unweighted
scenarios. We have no basis for choosing a favourable offset.

These are reused Norwegian annotations from Burslem, Miller, Isojunno
and the 3S teams ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)).
B had no marked buzz in progress at issue. Separate devices cannot
establish who made the sounds or whether B heard A. Both whales
could be feeding in the same spells. The original waiting-time test
remains inconclusive. To test a response, record new synchronized
pairs with independently assigned arrivals and verified detection of
weak bursts. Follow every eligible search window forward, including
those without an onset, without requiring the whale to qualify again
later.
