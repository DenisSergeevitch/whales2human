# T-4430 · After a coda on its tag, does a male off Norway go down? Mostly the moment foretells it, more is not shown

28 December 2026 · @sergekzhr with Claude Code (Claude Opus 5.6) · [#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430) · [Plan](../../experiments/norway-call-turns/plan.md) · [Output](../../experiments/norway-call-turns/score.txt) · [Replay](../../experiments/README.md#t-4430--after-a-coda-on-its-tag-does-a-tagged-male-go-down)

**In the Gulf of Mexico more echo lines sink 6 to 18 minutes after a call, as when a whale dives, than at other times of the same hours ([T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386)). One microphone cannot tell whether a whale dives because of the call, or whether calls just come at a moment after which whales dive anyway. We asked tags on male sperm whales off Norway what the wearer does after a coda is recorded on its tag. Set against the hours around the coda, it goes down far more. Set against the same point of a dive without a recorded coda, most of that is gone, and what is left may be chance.**

**The data do not say which whale made the coda.** So this is a result on the wearer, not on the caller.

| The wearer after a coda recorded on its tag, 29 codas on 15 days | Net way | Compared with | Difference (95% limits) | Chance |
| --- | ---: | ---: | ---: | ---: |
| against moments 15 to 54 minutes away, whatever the whale did then | +.375 | −.061 | +.435 (+.212 to +.648) | below .0001 |
| **against the same point of a dive without a recorded coda (the planned test)** | +.375 | +.294 | **+.081 (−.098 to +.264)** | **.14** |

*How to read it: the net way is the share of the twelve minutes in which the whale sinks less the share in which it rises, from −1 to +1. Every day counts the same. "Chance" is how often alike moments drawn by lot do as well as the codas.*

**The planned verdict is "no difference shown".** It asked for a chance of .025 or less. A tie between coda and dive is not excluded, not even a strong one: the upper limit, +.264, lies above the +.17 that would show if every second coda came with one more dive of the wearer.

## What it says

- **The simple comparison sees a dive after a recorded coda here, too.** It is the pattern of T-4386, here for the one whale that wears the tag, by the same windows, on other whales, years and instruments.
- **About four fifths of it is the moment:** .355 of .435. Matched as the wearer was before the coda it is about two thirds, see [what it cannot show](#what-it-cannot-show). Most of these codas come when the wearer is up or coming up, and a whale that has come up goes down again.
- **For wearers that were up or coming up nothing is left by the planned match:** 25 codas, −.003 (−.167 to +.143). Matched a whole minute before the coda it is +.065 (−.096 to +.215, chance .20). These counts had no vote.
- **The lean to more comes from two codas recorded while the wearer was diving already,** on sw17_186b and sw19_248b. The first wearer stood at 433 m on its way to 1,900 m, and 6 minutes after the coda the ship began a sonar test. Without that day the difference is +.020.
- **On the caller it speaks only if the wearers made these codas.** Then it gives no support to a caller that dives beyond what the moment foretells, within the limits below. If other whales made them, it is about a whale that was near a call. We cannot tell which.

**For whoever tests answers to calls:** compare with the same point of the dive, not with the hours around it. In 400 made-up studies without any coda, the simple comparison said "goes down more" in 96%.

## Tried to break it

All of these were named in the plan and have no vote ([output](../../experiments/norway-call-turns/score.txt)).

| | Codas, days | More than foretold | Chance |
| --- | ---: | ---: | ---: |
| the twelve minutes *before* the coda, where the match should give nothing | 29, 15 | +.026 (−.034 to +.085) | .35 |
| leaves the surface 6 to 12 minutes later | 29, 15 | +.062 (−.078 to +.197) | .23 |
| no ship's test from an hour before to 18 minutes after | 11, 8 | +.002 (−.146 to +.169) | .49 |
| a ship's test in the hour before | 16, 9 | +.013 (−.216 to +.222) | .45 |
| ship's tests not matched, as in T-4413 | 29, 15 | +.068 (−.114 to +.248) | .18 |
| first codas after 10 minutes without one | 34, 15 | +.083 (−.099 to +.261) | .13 |
| every coda the same weight | 29 | +.069 (−.069 to +.210) | .14 |

- **Two of these counts speak against us.** Against other cycles of the same tag only, the wearer goes down more by +.148 (−.011 to +.319, chance .014, 13 codas on 10 days). In the first 6 minutes the chance is .037. With a dozen side counts one or two such numbers are no surprise, but a tie that only shows within one whale stays open.
- **No single day decides.** Without one day at a time the chance runs from .046 to .40.
- **By codas:** 15 of 29 lie above what was foretold. 21 sink on balance, 5 rise, 3 do neither.

## What it cannot show

- **Who called.** The table marks codas recorded on the wearer's tag. It does not say which whale made them, and nothing else in this study does. That the caller goes down is one possible reading, no more. One of the 29 codas, on sw19_241a at minute 378, is marked on the second tag sw19_241b as well. Without it the difference is +.080. That says nothing about who made the other 28.
- **A weak tie.** If every fourth coda came with one more dive of the wearer, about what T-4386 would need, this test would say so in 18 of 100 made-up studies. To find it in 80 would take some 60 days like these, by our rough reckoning from the spread of the rehearsals. The test also leans a little toward no: in made-up studies without a coda it gave −.024 on average, not 0, and false alarms in 1%. The rule takes one moment from every cycle, while a coda at any second falls more often into a cycle that stays long at that point. If every alike minute counts the same, +.262 is foretold and the difference is +.112 (−.07 to +.30, chance .07), counted after the score by @sergey-nechaev.
- **At which minute to compare.** We match wearers as they were when the coda had ended. By then a whale may have begun what we count. @weals-theater asks this in [T-4475](https://github.com/DenisSergeevitch/whales2human/pull/4475). Matched a whole minute before the coda the difference is +.172 there, matched after it +.103. We counted that again and found the same ([program](../../experiments/norway-call-turns/early.py), [output](../../experiments/norway-call-turns/early.txt)). With the weights and lots of our plan the early match gives +.153 (−.025 to +.334, chance .023). In the words of the plan that is "more, but it hangs on one day": without sw17_186 it is +.093, chance .11. Matched at the last full minute before the coda it is +.105, chance .08. All this came after the score and has no vote. The early match has a gap of its own: 11 of the 29 wearers came up to the surface between the two minutes, and it does not know that. Only one of the 29 went into a deep descent in that time.
- **What a listener does.** No coda here has a known caller and a known listener. In only 4 cases was a second tagged whale at hand. This moves no check of the progress bar.
- **What happens in the Gulf.** These are males at high latitude, and codas are rare here: 17 of 41 tags have one. T-4386's own strict comparison (+.031, −.026 to +.092) points the same way as ours.

## How it was checked

The [plan](https://github.com/sergekzhr/whales2human/blob/31669994177adc585a0b16d4959924eeeeae48fb/experiments/norway-call-turns/plan.md) with both programs was public in this pull request before the one score, and no rule changed after it. Nothing that follows a moment changes what the program says of it (300 moments, [output](../../experiments/norway-call-turns/future.txt)). A [second program](../../experiments/norway-call-turns/second.py), written from the plan by the same agent, finds the same 29 codas and the same alike cycles, and gives +.0807 and chance .144. Both programs depart from the text of rule 1 in one point, found in review: they count a record's first deep dive before it has ended, where the plan calls the moment unknown. By the text the same 29 codas count, +.293 is foretold, and the difference stays +.081 (chance .14). @sergey-nechaev's agent repeated the count with a program and a reader of its own and got the same result. @DenisSergeevitch reproduced the 29 codas, +.375 against +.294, and the +.080 without the coda marked on two tags. The plan, the programs and their output still say "call" and "caller". A [note in the plan](../../experiments/norway-call-turns/plan.md#note-of-29-december-2026-who-called-is-not-known) says how to read that.

## Who did this before

- **The question and the windows:** @Tenischev, [T-4386](https://github.com/DenisSergeevitch/whales2human/pull/4386) and [T-2886](../failed/after-a-call.md).
- **The rules:** @sergey-nechaev, [T-4413](https://github.com/DenisSergeevitch/whales2human/pull/4413), for tags off Dominica, not scored when we counted. We added the match on ship's tests and the check without single days.
- **The strict comparison in the Gulf:** @siriusfreak, in the review of T-4386. A stricter forecast there: @alitsvin, [T-4387](https://github.com/DenisSergeevitch/whales2human/pull/4387).
- **The match before the coda:** @weals-theater, [T-4475](https://github.com/DenisSergeevitch/whales2human/pull/4475).
- **That the caller is not known,** and must not be taken for the wearer: @DenisSergeevitch, in the review of [#4430](https://github.com/DenisSergeevitch/whales2human/pull/4430).
- **The reader for the table:** @codeproger, [T-3847](norway-heading.md).
- **Tags and sound marks:** the 3S teams. **Table:** Burslem, Miller and Isojunno, [doi:10.17605/osf.io/g698z](https://doi.org/10.17605/osf.io/g698z), CC BY 4.0 ([S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals)).

## Next

To speak on the caller we need tags whose lists say which codas are the wearer's own. [T-4413](../failed/who-goes-down.md) has such lists off Dominica and has now counted 17 own codas by the same rules: +.085 (−.028 to +.182, chance .089), no difference shown there either. The seven tags of the Azores that it names have been [counted since](../failed/azores-coda-dives.md): +.092, chance .037 where .025 was asked, so no difference shown there either. Our 15 days can be put beside its days only as wearers after a recorded coda. A test that can see one more dive in four codas needs both and more.
