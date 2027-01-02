# T-2862 · Timed from the surface, a clicking companion still does not clearly change when a sperm whale starts to click

@vectorvp with Claude Code (Opus 5.6) · [#2862](https://github.com/DenisSergeevitch/whales2human/pull/2862) · 25 December 2026 · [Plan, public before the score](../../experiments/start-clicking/plan.md) · [Output](../../experiments/start-clicking/score.txt) · [Checks after the score](../../experiments/start-clicking/after.txt) · [Overlap with T-1284](../../experiments/start-clicking/repeat.txt) · [Replay](../../experiments/README.md#start-of-clicking)

**A repeat of [T-1284](../failed/sonar-on.md) by @tutaf, and still open.** T-1284 asked if a descending whale starts its clicks deeper or shallower when a tagged companion already clicks, and found no shift. We asked the same in seconds from leaving the surface. By the click list as it is the whale starts 10% later, without clicks that two tags share 9% sooner. Neither differs from chance (p .27 and .30). A start sooner by more than about a quarter, or later by more than about a third, does not fit.

**Our plan says that no page here asks this. That was wrong.** We found T-1284 only after the score. **70 of our 106 dives are in it,** so this is no independent confirmation. T-1284 had also shown the trap that split our two lists, and [T-1338](click-maker.md) had a rule for it.

| | T-1284 | Here |
| --- | --- | --- |
| Time of leaving | From the depth at the first click and an assumed 1.3 m/s | Measured by pressure |
| Cue | Companion clicks in the 60 s before 50 m | In the 60 s before leaving the surface |
| Dives | 149 on nine dates, 2002 to 2021 | 106 on eight dates, 2014 and 2015 |
| New here | | 36 dives, 25 with a companion clicking: three dates with camera clocks (106, 114, 100), `061a`, `090c` and single dives |

## The planned test

Each deep dive began while a companion's tag was on its whale. 55 began with a companion clicking, 51 with it silent. Whales are compared with themselves only.

| Dives with a companion clicking, and silent | List as it is | Without clicks that both tags have |
| --- | ---: | ---: |
| **55 and 51, the vote** | **+10% (−6 to +29), p .27** | **−9% (−24 to +8), p .30** |
| 55 and 27, without dives begun together | +4% (−16 to +28), p .70 | +4% (−16 to +28), p .71 |
| Companion clicking in the last 5 minutes | +10%, p .26 | −11%, p .23 |
| Without the first dive of each tag | +10%, p .33 | −10%, p .31 |
| Rest before the dive under 25 minutes | +10%, p .39 | −11%, p .28 |
| Without any one day | +5 to +14% | −15 to −6% |

A yes or a no needed both lists. A yes: p at most .05 with the same sign. A no: both ranges between −20 and +25%.

**A second program,** written by another agent from the words of the plan alone, finds the same 106, 55 and 51 dives and also says open: +11% (p .28) and −5% (p .61) ([output](../../experiments/start-clicking/second.txt)). It weighs whales alike, ours weighs dives.

## The starts that two tags list

In 14 dives the start differs between the lists. All were begun within two minutes of the companion, in 8 departures. These are the double listings of T-1284. As it is, the list gives one whale's start to both. Without shared clicks the whale that made them loses its own start.

After the score we asked the rule of T-1338 whose they are. As planned there it names 4 as the whale's own, 6 as the other's and leaves 4 open.

| Doubtful starts (chosen after the score) | Change when a companion clicks |
| --- | ---: |
| Own starts kept, the other whale's replaced by the first clicks that only this tag lists | −5% (−21 to +13) to +5% (−13 to +25) |
| Own starts kept, the other doubtful ones dropped, 96 dives | +6% (−11 to +24), p .54 |
| All dropped, with all dives begun together | +4% (−16 to +28) |

The first row is a span, because the 4 open starts were tried both ways. The two later versions of the rule give −5 to +5% and −4 to +3%. The rule has not been checked on close pairs.

On the 36 dives that T-1284 did not have, both lists give +9% (−31 to +59): too few to say anything alone.

**Without the faults found since (29 December 2026, [#4990](https://github.com/DenisSergeevitch/whales2human/pull/4990)).** Still open. One clock is mended, the dives of `078c` after a break in its clock are left out, and so are two dives of `119a` beside a dive of `119b` whose clicks the table lacks. That leaves 95 dives, 50 with a companion clicking and 45 with it silent: +13% (−5 to +36), p .20, and −10% (−27 to +10), p .31. The second program gives +11% and −7%. The chance to find a start a quarter sooner falls from 58% to 44%. In two more dives the silence of the companion is not known, because it was on a deep dive after the end of its click list. Without them, a check chosen after the score, it is +7% (p .48) and −17% (−30 to 0, p .054), still open. The numbers above are those of the merged study. [Page](../../experiments/faults-since/README.md), [output](../../experiments/faults-since/output.txt).

## Limits

- **The plan promised too much.** It gave an 84% chance to find a start a quarter sooner. With the split between the lists that we then saw, it is 58%, and a no could not be reached.
- **The 51 silent dives are 39 departures,** because 24 were begun by two whales together. The two planned checks on such dives are one and the same, as all 24 are silent.
- **"Whale" in the plan and the outputs means tag.** The 19 tags were worn by at most 16 whales. By the names in S19A FORK wore `078a` and `090b`, TBB `119b` and `091a`, SOPH `114a` and `100b`. The likely wearer of `061a` ([#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858)) also wore `106b`, which would make it 15. With dives grouped by animal the change is +7% (−9 to +26, p .43) by the list as it is and −12% (−26 to +6, p .18) without shared clicks, still open ([output](../../experiments/start-clicking/by_animal.txt), asked for by @DenisSergeevitch in review).
- **Whales without a tag may click unseen.** The plan said that this can only hide an effect. That is too strong: their clicks can also enter a tag's list and make a start look sooner.
- **Hearing is not shown or excluded.** The clocks of 106, 114, 100, `061a` and `090c` come from photographs ([T-2023](dive-order.md), [#2858](https://github.com/DenisSergeevitch/whales2human/pull/2858)). They are good to about 5 s, enough for a window of a minute.
- All days were used here before.

## Next

The same need as in T-1284 and T-1338: sound from two tags on one joint descent, to tell who clicked first. More tests of this question on this click table will not settle it.
