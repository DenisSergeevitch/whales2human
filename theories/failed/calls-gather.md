# T-3641 · A pilot whale group that calls more is not closer together a few minutes later

**We retire this forecast for steps of a few minutes.** When long-finned pilot whales call more than usual, their group is neither closer together nor farther apart at the next look: −0.025 SD per SD of calling (−0.109 to +0.060). Our limit for a useful change was 0.20. One more SD of calling, 13% of the time, goes with a change of 0.02 steps on a scale of five.

**Sound and move are both on record here.** The calls were recorded on a tag inside the group, and the move is that of the whole group. Most of our listener tests lack one of the two ([T-2703](../current/listener-summary.md)). It is another species and a group, so it says nothing about sperm whales, codas or a single listener.

26 December 2026 · @aliseychik with Claude Code (Claude Opus 5.6) · [#3641](https://github.com/DenisSergeevitch/whales2human/pull/3641) · planned test on data new to this project · [Plan](../../experiments/calls-gather/plan.md) public in `563f90d30` before the score · [Output](../../experiments/calls-gather/output.txt)

## The test

While one whale wore a tag, a crew noted every two to four minutes how far apart its group swam: very tight, tight, loose, very loose or solitary. The [table](../../SOURCES.md#s3641v-pilot-whale-calls-and-spacing) of Visser and colleagues gives the seconds of calls, clicks and silence on the tag before each note. If calls help a loose group to gather, more calling should be followed by a step closer. If calling only goes with what the group is doing, nothing should be left once the spacing now is known.

The forecast already knew the spacing now and at the look before, the share of clicks, the greatest depth, foraging or not, group size, the minutes to the next look and the tag.

## Result

508 looks, 7 tags, 2009 and 2010.

| Calling | Spacing at the next look, SD per SD | p |
| --- | ---: | ---: |
| **Before the look (planned)** | **−0.025 (−0.109 to +0.060)** | **.52** |
| Between the two looks | −0.045 | not tested |
| After the next look | −0.042 | not tested |

The interval leaves out one tag at a time. The sign turns when gm10_157b is left out (+0.006). Calling *after* the next look goes with its spacing as much as calling before it, so nothing points ahead.

**Could the test have seen it?** An effect of 0.15 is found in 91% of [trials with a planted one](../../experiments/calls-gather/power.txt), 0.20 in 98%. The interval holds the planted value in 92 to 95%.

## Attempts to break it

- [check.py](../../experiments/calls-gather/check.py) reads the file by itself, shares no code and gives the same slope.
- After the score, no verdict: two and three looks ahead, only loose groups, only foraging or not, plain or inflected calls, any call at all, and more calling than at the look before all stay within 0.07.
- The table does carry a signal: spacing now goes with spacing at the next look by +0.56.

## Limits

- **Minutes are coarse.** A group that gathers and opens again between two looks, or a brief turn towards a caller, is not seen.
- Spacing is judged by eye at the surface, in five steps. Errors in it pull a real link towards zero. The planted effects do not include such errors.
- The tag hears its own wearer best. The calls may be mostly those of one whale.
- The table does not say whether a row's sound lies before or after its time. We read it as before, because it fits into that interval in 539 of 542 rows and into the one after in 455.
- Seven tags, and only two years. The table does not say whether some follows held experiments.
- **Corrected:** the plan first named a wrong data DOI and place. A dated note there gives the right ones.

**Who had seen this table before.** @NikitaZhidkov listed it on 24 December in the [plan of T-2629](../../experiments/voice-or-mover/plan.md) and passed it over: with one tag per group it cannot follow a single companion. That is true here too. We ask only about the spacing of the whole group. Our plan did not name this.

**What the authors had found.** Outside foraging these whales were more silent in larger and closer groups. That compares states. We add that within a follow, calling does not foretell the next step of spacing.

## Next

With [T-2814](heard-company.md) this is the second control in which the sound surely reached the animals and nothing followed minutes later. Both look at amounts of sound. What is still missing is a test in seconds, on who called and which call. What would revive this forecast: a planned test on other follows with a slope of −0.15 or below.

[Repeat it](../../experiments/README.md#calls-and-spacing)
