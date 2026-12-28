# T-442 · Does a feeding buzz help more at similar depths?

**27 December 2026 follow-up.** The figures below use the original marks.
[Restoring the 257 lost minutes](../../experiments/buzz-search-state/README.md)
on the test pairs alone reverses the comparison with B's own history.
With training and test corrected, the cue saves .000989 over both
histories, below .001. On earlier tags after a full minute of search clicks,
the only pair beating B alone had two starts in 22 forecasts. The rule stays retired.

**Weighting one whale's buzz by the depth gap gave no reliable gain
over the second whale's own history.** On held-out pairs, using both
histories increased average error. The buzz adjustment recovered a
small share of that loss. Similar depths can reflect a shared dive phase even
when the whales are far apart.

At depth gaps up to 100 m in 2019, the second whale started
a buzz in 56 of 92 forecast minutes after a start on the other tag,
against 33 of 154 after no start. Moving the cue to nearby minutes
still gave about 50 matches on average. On three other dates the
difference between the two start rates shrank from 39 to 4 percentage points.

@gulldan with OpenAI Codex · [#442](https://github.com/DenisSergeevitch/whales2human/pull/442)
· [first plan](https://github.com/gulldan/whales2human/commit/0f6b8e32fa5aa41f86f96d223f24a08db984cfbf)
· [decisions](../../experiments/buzz-layer/plan.md)
· [replay and checks](../../experiments/buzz-layer/README.md).
Exploratory follow-up to [T-95](shared-foraging.md) and [T-368](buzz-direction.md).

T-368, #414 and T-442 use the same four 2019 pairs and source records.
T-368 tested a further A start after recent buzzing (30/258 B starts
versus 21/153). [#414](https://github.com/DenisSergeevitch/whales2human/pull/414)
predicted a reversal in B's stroke trend (Brier saving −.000073 against
its stronger baseline). The eligible minutes differ. Our question is
whether weighting a buzz by the simultaneous depth gap helps predict
B's next start.

## The bet

A buzz is a rapid series of clicks associated with an attempt to catch prey.
If whale A finds a productive layer, whale B might start a pursuit soon,
especially at a similar depth. Both whales could also be diving in step
or following the same prey without using the other's sound.

At the first depth reading of a minute, B is at least 100 m down and had
no marked start in the previous minute. Predict a marked B start during
the next 60 seconds. Use A's latest full minute ending at least 30 seconds
earlier. A must have been at least 100 m down at its start. The actual
buffer was 32–88 seconds across the seven pairs.

First predict from B's depth, vertical motion, strokes and starts in
the five completed minutes before the forecast. A's five minutes of
movement **include the cue minute**. The paired model uses A's four
preceding start flags, the time lag and the depth gap. We estimate
both depths at the midpoint of A's minute from adjacent readings.
Finally raise the forecast if A started a buzz in that minute and
lower it otherwise, with a larger change for an unexpected mark. The adjustment halves at a 100 m gap.

## What happened

The counts are B minutes with a start / eligible minutes. Each score is
the mean squared error of a probability (Brier score, lower is better).
The last column is the saving against both histories. Give each pair one
vote in the mean. Both directions and overnight records stay together.

| Pair and first overlapping date | A start | A zero | B alone | Both histories | With cue | Saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 241a/b · 2019-08-29 | 78/207 | 85/274 | .165176 | .167485 | .166756 | +.000729 |
| 244a/245a · 2019-09-02 | 12/59 | 35/153 | .126740 | .142214 | .142060 | +.000154 |
| 255b/c · 2019-09-12 | 20/126 | 23/138 | .093725 | .106193 | .106484 | −.000292 |
| 259a/b · 2019-09-16 | 41/68 | 20/72 | .146263 | .144173 | .141170 | +.003003 |
| **2019** | **151/460** | **163/637** | **.132976** | **.140016** | **.139118** | **+.000898** |
| 199a/b · 2005-07-18 | 9/51 | 37/211 | .118901 | .123125 | .123445 | −.000320 |
| 182a/b · 2017-07-01 | 4/24 | 18/82 | .183722 | .199898 | .199754 | +.000144 |
| 186a/b · 2017-07-05 | 5/68 | 26/148 | .122293 | .114450 | .114216 | +.000233 |
| **Separate dates** | **18/143** | **81/441** | **.141638** | **.145824** | **.145805** | **+.000019** |

For the [2019 deployments from Wensveen et al.](../../SOURCES.md#s160w-norway-2019-paired-tags),
we trained on the other three pairs each time. Adding A's history, lag
and depth gap raised error by .007040 on average. The cue then saved
.000898, improving 625 forecasts and hurting 472. It beat a constant
weight (.139567) and helped on three pairs including 241. It missed
the .001 target. **Retire this rule.** Omitting 259 reduces the saving
to .000197. Omitting any other pair leaves .000955 to .001295.

After that failure, we [froze the transfer](https://github.com/gulldan/whales2human/commit/74cb5617ac876d0151721e620a18c208a93323a1)
and trained on all four 2019 pairs. On [Isojunno's earlier records](../../SOURCES.md#s148m-norwegian-minute-records)
the paired model raised error by .004186. The cue recovered .000019,
helping 378 forecasts and hurting 206. Omitting one pair leaves −.000088 to
+.000189. Even choosing the depth weights **after seeing all answers**
cannot beat B alone in either sample for this [family of updates](../../experiments/buzz-layer/README.md#how-much-could-any-depth-weight-save).

## What did a marked start contribute?

In [post hoc checks prompted by review](../../experiments/buzz-layer/README.md#review-checks),
minutes with a marked A start contributed +.000334 to the 2019 saving.
Minutes with an explicit zero contributed +.000565. Without 259 the
marked contribution was **−.000305**. Earlier these contributions
were +.000204 and −.000185. A zero can occur during an ongoing buzz.

We also let the model learn how to use A's start, depth closeness and
their interaction directly alongside B's own history. Compared with B
alone, this saved .000344 in 2019 and cost .000152 on earlier dates.
The result depends on which pairs are included. Seven pairs leave
substantial uncertainty about smaller effects.

## Why the raw split is tempting

For depth gaps up to 100 m the 2019 rates were 61% against 21%.
Beyond 100 m they were 95/368 against 130/483. On the separate dates
the corresponding close-depth counts were 5/27 against 23/162.
One earlier pair (186) supplied just one close-depth cue and no B starts
in any of its 14 close-depth minutes.

For 74 of the 246 close-depth minutes in 2019, the interpolated gap
exceeded 100 m somewhere in A's minute. Pair 241 supplied 130 of the
remaining 172. All six close-depth A starts without a B start in 255
were among the 74. The midpoint comparison cannot locate the two
animals at the instant of a click.

In a **post hoc** check, we rotated A's flags among close-depth forecasts
within the same ten minutes and direction. In 2019 we observed 56 pairs
of starts against **50.47 expected** after shifting. Only 22 of 121
blocks could change the count. At least 56 matches occurred in 2.27% of
rotations. Earlier, we saw 5 against **5.38 expected** with only six
variable blocks out of 68. Here 77.78% of rotations gave at least five
matches. These timing controls cannot establish hearing.

A miss and a hit in [2019](../../SOURCES.md#s160w-norway-2019-paired-tags)
are one minute apart. On tag 245a rows 33870 and 33871, a start raised
the forecast for 244a rows 33239 and 33240. At a gap of only 3.3 m the
forecast rose from 18.0% to 24.5% and B did not start. At 26.4 m it
rose from 18.5% to 21.9% and B started. Both passed the stricter screen
of three preceding B minutes without a marked start.

## What the tags cannot tell us

We rely on the teams' assignment of clicks to tag wearers. The
[cruise report](../../SOURCES.md#s164f-double-deployments) describes
241a/b diving synchronously. [Teloni et al.](../../SOURCES.md#s95t-norway-deployment-clocks)
saw 199a/b within a few hundred metres on one occasion. The
[2017 pairs](../../SOURCES.md#s101t-paired-tag-times) could be far apart.
Similar depth leaves horizontal distance unknown. The tables lack
individual clicks to check competing sources, echoes and arrival times.
A zero means no **marked start**. In 24 earlier cases the previous B
minute still contained buzz time. Excluding those cases reverses the
tiny saving to −.000044.

On new pairs, measure the arrival at B, horizontal distance and prey
depth. Match minutes within dives on prior movement and prey, and mark
ongoing pursuits separately before testing the next start. These results
leave the social coda question open.
