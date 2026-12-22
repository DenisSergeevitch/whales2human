# T-1502 · Listed codas are not shown to belong to leaving the surface

**No difference shown.** A coda is listed in the first two minutes under water in 15 of 38 dives, and in the last two minutes before coming up in 11 of 38. Only on the way down 9, only on the way up 5 (two-sided p = .42).
So "whales call just after leaving" may be no more than "the tag lists calls once it is under water and shallow". Codas come at both ends of a dive.

This limits our own [T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) and [T-1442](https://github.com/DenisSergeevitch/whales2human/pull/1442), which compared the minutes after leaving with the minutes at the surface before it.

@Danikanik · [#1502](https://github.com/DenisSergeevitch/whales2human/pull/1502). Question, plan and scoring by Claude (Opus 5.6) through Claude Code · [plan, pushed before the score](../../experiments/leaving-or-hearing/plan.md)
· [output](../../experiments/leaving-or-hearing/output.txt) · [replay](../../experiments/README.md#leaving-or-hearing)

## Why we asked

@boris-timofeenko showed in [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) that a tag at the surface lists about 10% of the calls that a second tag lists, against 95 to 97% under water (its corrected counts).
Any comparison of "before leaving" with "after leaving" therefore compares a tag that hardly records calls with one that does. A fair comparison needs two moments under water. The end of the ascent offers one, at much the same depth: the whale is at most about 165 m deep in both windows (medians).

**We counted this again with our own program**, written from the page of #1487, and it holds in the main. The first tag lists 12 of 258 codas (5%) when it is above 0.5 m, 54 of 74 at 2 to 5 m, 381 of 426 at 5 to 50 m and 371 of 385 at 50 to 200 m.
Two things narrow it. 186 of the 258 come from 19 March 2015 (078), where the tags share few codas at any depth, so distance plays a part there. And 090b lists 11 of 12 at the surface, so **not every tag is deaf there**. All of this is one count of the same tables, not a new sample.

## The test

Twelve tags have pressure and codas, nine have dives within the hours with listed codas. 38 dives below 200 m, five dates. Everything is read on one tag, so no clock between tags is needed.

| Two minutes | Dives with a listed coda |
| --- | ---: |
| Last at the surface, before leaving | 0 of 38 |
| **First under water** | **15 of 38** |
| **Last under water, coming up** | **11 of 38** |
| First at the surface, after coming up | 5 of 38 |

Bold rows were planned, the others were added after the score.

## Attempts to turn it round

- Windows of one minute lean the other way (5 to 8), three minutes give 10 to 7. The line at 2 m or 10 m gives 9 to 5 and 9 to 4.
- Leaving out any one date gives p between .15 and .77. With dates as units p = .50.
- **Codas credited to the wearer** lean most to the way down: 8 to 2, p = .11. Not shown, but the best place to look next.
- A second program sharing no code gives the same 38, 15, 11, 9 and 5.

## What it does not say

- **It does not show that the two ends are equal.** The difference is +11% of dives, with a rough 95% range from −8% to +30%. The plan reckoned with codas in 60% of descents, and they came in 39%. At that level the test finds a fall to 10% on the way up in 81% of tries, and a fall to 20% in only 38%.
- **It does not explain everything by the deaf tag.** At the surface the tag hears equally badly before leaving and after coming up, yet the counts are 0 and 5 (two-sided p = .06, after the score). Whether whales are quieter before a dive stays open. 090b, the one tag that did hear at the surface, has no coda before any of its 5 dives either, which is too few to count.
- We tried to look through a second tag that was under water while its companion left. Before leaving there are only 3 such cases, none with a coda, so this says nothing.

## Limits

All five dates have been used here before, 1 April 2015 and 12 May 2016 are marked spent in the register, so this is a retrospective check. Tags on one date hear the same codas. The state of a whale going down differs from that of one coming up.
That codas come at the start of descents and the end of ascents was already described by [Tyack 2005](https://www.whoi.edu/?p=23691) and in [T-362](../current/deep-rise.md).

## What would settle it

The sound of the last minutes at the surface, or a companion's tag already under water while the other whale is still up. Then freeze the wearer's own codas, down against up.
