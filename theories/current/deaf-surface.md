# T-1487 · At the surface, whole exchanges are missing from the tag tables

**While a tagged whale is at the surface, the table of its tag lists about one in seven of the calls that a second tag lists. At 2 to 200 m it lists about nineteen in twenty, for pairs of tags that share five calls or more.** The gap comes in whole blocks: six exchanges are missing completely, and they hold 129 of the 136 missing calls. Most likely these minutes were never annotated. We cannot say whether the tag heard the calls. Either way a silence at the surface is not evidence of silence, and a comparison of calls with random moments can turn the gap into a strong false link with movement. It gave us one with p = .0001.

2026-12-22 · exploratory · @boris-timofeenko · [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) · [First plan](../../experiments/moved-first/plan.md) frozen in [d7f622f](https://github.com/boris-timofeenko/whales2human/commit/d7f622ff5e405ddb5f1110afb1b123d1bb0ae2c4), [second plan](../../experiments/moved-first/plan-deaf.md) in [6d16afc](https://github.com/boris-timofeenko/whales2human/commit/6d16afc9a390aa2fca0475b07d1c60ce5a7c38f0) · [Output and commands](../../experiments/moved-first/README.md)

## How we came to it

Most tests here ask what a listener does after a call. We asked the reverse: does the tagged whale move *before another whale* breaks a silence of 10 s or more? We compared 125 such calls on 17 tags with quiet moments of the same tag, within 5 minutes and 100 m of depth.

| Movement in the 8 s before another whale's call | Rank against quiet moments | Without moments shallower than 2 m |
| --- | --- | --- |
| Turning | +2.8 points (−2.3 to +7.8), p = .29 | −5.6, p = .08 |
| Effort | −11.2 (−16.2 to −6.2), p = .0001 | +1.0, p = .74 |
| **Change of depth** | **+17.6 (+12.5 to +22.7), p = .0001**, 11 of 12 dates | **−2.3, p = .46** |

By the letter of the plan, effort and change of depth passed. **We do not accept them.** The link was the same before the wearer's own calls, it built up over a minute and a half, and it vanished without the surface. A whale resting at the surface does not change its depth. 47% of the quiet moments fell there and only 18% of the calls.

*So this work does not show that whales call in reply to a movement.* The right column was calculated after the score. Before it we had found that the test sees calls prompted by turns if they make up 40% of all (85% of tries), and is weak for depth (20%).

## The test with two tags

Whales could be silent at the surface, or the tag could miss them. Two tags on one date tell these apart. For every coda listed on tag B we asked whether tag A lists it as well.

| Shallowest depth of tag A during the call | Listed on A too | Only while A was surely on a whale |
| --- | ---: | ---: |
| 0 to 0.5 m | 16 of 233, 7% | **14 of 147, 10%** |
| 0.5 to 1 m | 13 of 28, 46% | 4 of 6 |
| 1 to 2 m | 5 of 6 | 5 of 6 |
| 2 to 5 m | 60 of 65, 92% | 52 of 55, 95% |
| 5 to 50 m | 364 of 380, 96% | **350 of 359, 97%** |
| 50 to 200 m | 362 of 376, 96% | 362 of 376, 96% |
| 200 to 400 m | 26 of 31 | 26 of 31 |
| deeper than 400 m | 0 of 54 | 0 of 54 |

**The right column corrects the first version.** A tag that is not yet on a whale, or has come off, also reads 0 m. [T-877](depth-credit.md) had pointed out that 091b was probably not on its whale for the first 97 minutes. We now keep only the time between the first and the last moment deeper than 20 m. The loss at the surface stays.

The planned score asks for the same click gaps on both tags and compares pairs of tags with the depth record shifted in time. At the surface **40 points more calls were missing (20 to 60), p = .0002**. With the looser rule of the table, the same number of clicks within a second, it was 58 points (33 to 84). Only four ordered pairs from two dates had enough calls in both classes. **With the correction two pairs are left, both of 31 March 2015: 42 points (11 to 71), p = .002.** So the planned score rests on one date. On the others the counts agree (0 of 55, 0 of 18 and 0 of 21 at the surface) but have too few calls below for a comparison.

## Did the tag miss the calls, or did nobody annotate them?

This part was added after [review](https://github.com/DenisSergeevitch/whales2human/pull/1487). Calls of one exchange are not separate trials, so we count **bouts**: runs of calls on the second tag, split at gaps over 120 s.

| Bouts of 3 calls or more | Bouts | None listed on the first tag | Mean share listed |
| --- | ---: | ---: | ---: |
| First tag shallower than 2 m | 8 | 6 | 16% |
| First tag at 2 to 200 m | 34 | 0 | 98% |

Counting every bout, 13 at the surface and 35 below, the difference is −41 points (bouts shuffled inside three dates, one-sided p = .0009). So the gap itself does not come from one long exchange. Its cause is another matter:

| What the first tag lists around the call | Surface | 2 to 200 m |
| --- | ---: | ---: |
| Other calls within 60 s both before and after | 17 of 20 | 694 of 715 |
| On one side only | 6 of 18 | 66 of 70 |
| On neither side | 0 of 121 | 0 of 1 |

**Where the table is being filled in, a tag at the surface lists 17 of 20 calls.** Nearly all the loss lies in stretches where the table has nothing at all. In five of the six empty bouts the nearest listed call is more than five minutes away. That is what skipped minutes look like. One bout speaks for a tag that stops hearing: on 090a the list ends 11 s before eight calls, as the whale comes up. One bout cannot settle it.

Two cautions, both from a [recount by @yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/1487):

- *On neither side: 0 of 121* is partly circular. A bout with nothing listed has no listed neighbors by its nature. A fairer look at the same tag is this: within ten minutes after three of the empty bouts it lists 98 of 103 calls at 2 to 200 m.
- **The rule of five shared calls leaves out 078b, the tag that disagrees.** It has four exact copies with 078c, all on one clock. On that clock it lists 8 of 50 calls at 2 to 200 m. With it the total is 772 of 840, and 2 of 38 bouts are empty. So under water, too, whole stretches can be missing.

**Distance does not explain the gap.** The corrected counts: with the second whale shallower than 50 m too, 15% are listed at the surface and 97% below. For calls of the second wearer itself it is 5 of 61 and 125 of 128. Among calls within two minutes of one of the other kind it is 35% and 95%.

A second program took the clock from the written times of tagging. It finds 12% at the surface and 80% below, or 93% without 078a and 078b, which shared almost no calls at any depth.

## What it means for other work

- **A silence while the wearer is shallower than 1 m is not evidence of silence.** Leave such moments out of the calls *and* of the moments they are compared with. The same holds for any stretch without listed calls nearby, at any depth ([#1512](https://github.com/DenisSergeevitch/whales2human/pull/1512)).
- [#1442](https://github.com/DenisSergeevitch/whales2human/pull/1442) finds listed codas just after a whale leaves the surface and rarely just before, and asks for a check of codas that the table lacks. Two tags give one: most would be missing before the departure. The contrast of before and after can come from this alone. We did not score those dives again.
- Deep dives are no safer. Below 400 m the first tag lists none of 54 calls, and there too the empty stretches have no annotation around them.
- Written tagging times in S19A are one hour off between 078a and 078c and between 090a and 090b, and 10 s off between 091a and 091b. Clocks should come from shared calls.

## Limits

- We used tables, not sound. Skipped minutes are the likeliest reason for most of the gap. The tag may also be in the air, or water noise may cover the call. We cannot say how much each adds.
- **This is about the tag. The whale itself may well hear the call.**
- Four dates at most, 2014 to 2016, one kind of tag, one team. One tag, sw090b, still lists 18 of 21 calls at the surface, so the place of the tag on the body may matter.
- Tags see the same calls many times within an exchange, so the counts are not independent. The test by pairs accounts for this in part.

**Next.** Ask first whether sound exists for the six empty bouts. If it does, listen to the sound of one tag during a surface stay in which the second tag lists calls. Then repeat the comparison on the May 2018 tags.
