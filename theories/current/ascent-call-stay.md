# Does a call on the way up say how long the caller stays up?

**It could not be tested: on the later dates only 2 of 29 returns from a deep dive had a listed coda of the whale's own on the way up.** The plan needed at least 5. The other 27 are not known to be silent: on 24 of the 29 ways up the table lists no coda of any whale, and five returns are from a tag (133b) on which no coda is credited to its wearer. The development dates do not tell the direction either (coefficient −0.04 on the log stay, 95% −0.77 to +0.69). **Verdict by the frozen rule: inconclusive. Stage 3 `held` is not passed and the progress bar does not move.**

*Corrected 26 December 2026 after an independent review. Replaced: "The rule had already failed on the development dates. There, a coda on the ascent went with a slightly shorter stay". That sign rested on two stays that two tagged whales shared, each counted twice. All replaced claims are listed [below](#corrections-26-december-2026).*

@aklto with Claude Code (Opus 5.5, corrections Opus 5.6) · branch `caller-ascent-coda-stay`, [#3268](https://github.com/DenisSergeevitch/whales2human/pull/3268) · 25 December 2026 · [Plan](../../experiments/caller-ascent-stay/plan.md) · [Scorer](../../experiments/caller-ascent-stay/score.py) · [Output](../../experiments/caller-ascent-stay/output-later.txt) · [Recount](../../experiments/caller-ascent-stay/check.py) and [its output](../../experiments/caller-ascent-stay/output-check.txt) · [Post hoc checks](../../experiments/caller-ascent-stay/posthoc.py) and [their output](../../experiments/caller-ascent-stay/output-posthoc.txt) · [Replay](../../experiments/README.md#t-ascent-call-stay)

## The question, and who asked nearly the same

When a tagged sperm whale comes back from a deep dive, it stays near the surface before it dives again. Codas are heard mostly when groups gather and socialize (Whitehead and Weilgart 1991, as cited by Weilgart and Whitehead 1993; we did not read the 1991 paper in full). So a whale that calls on its way up might be heading for a social time, which would last longer than a plain rest. **Expected: a coda on the final ascent goes with a longer stay.** The rival is recovery and movement: [T-1862](../failed/breath-ahead.md) found rests about 19% longer per km of depth of the last hunt, and no growth with its length at a given depth.

**Merged pages had already asked a near neighbour of this question on the same dates.**

- [T-1577](next-move.md) (13 tags, six dates): after a listed coda, the whale's own included, a whale seldom started a deep dive within the minute. Its cue falls anywhere in the rest, and its outcome is the next departure. It says that whales in a calling bout "may simply not be about to dive".
- [T-1593](../failed/next-move-again.md) (nine other tags, seven dates): not repeated, for lack of codas. It advises counting the moments with the cue before planning. We did not do that, and our test failed for the same reason.
- [T-2139](../failed/coda-then-stays.md) (seven Azores tags of 2010, with the rule set on 22 Dominica tags) is the only one limited to the caller's **own** codas. After an own coda at the surface 1 departure came within four minutes, 3.95 expected, p .08, not held.
- [T-1502](../failed/leaving-or-hearing.md) (38 dives, five dates): codas credited to the wearer lean 8 to 2 to the way down against the way up (p = .11, not shown). So few codas on the way up were a known risk.

Every return scored here is from a date that T-1577 or T-1593 used. New here are the cue, a coda *before* the stay begins, and the outcome, the length of the whole stay. This is another look at the same recordings, not a new sample.

## What was measured

- **Data.** Coda times and caller labels from [S19A](../../SOURCES.md#s19a-retagged-deployment) (Assayag and others, from Dominica Sperm Whale Project recordings and annotations). Depth and pitch from [S06](../../SOURCES.md#s06-depth-and-posture) (Jacobs and others), read through [tools/s06.py](../../tools/s06.md) with depth faults bridged and each record cut where the tag came off.
- **Unit: one return from a deep dive** (below 10 m for at least 5 minutes and reaching 100 m). The **stay** runs from the first moment back at 10 m to the next passing of 30 m.
- **Cue.** At least one coda credited to the tag wearer (`Whale = 1`, 3 or more clicks) that started after the last moment at 100 m and ended before the return to 10 m.
- **Rival.** Log maximum depth and log length of the dive, vertical speed and a horizontal-speed proxy in the last minute, time since the tag went on, and time of day. Linear fit of the log stay on the seven development dates, scored once on the later dates.
- **Only returns between the first and the last listed coda of the tag.** This does not show that the way up was annotated ([coverage](#what-this-cannot-say)).

| Set | Deep dives | Outside the first-to-last-coda stretch | Stay not finished | Used | With the cue | Dates |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Development | 84 | 47 | 0 | 37 | 6 | 6 |
| Later | 50 | 21 | 0 | 29 | 2 | 4 |

The table counts dives with a return to 10 m. Another 17 were still under way when the record or the tag ended. Of the 68 left out none had an own coda on the way up, and 5 have no finished stay (counted post hoc, by tag in the [output](../../experiments/caller-ascent-stay/output-posthoc.txt)). Tags with no return used: 078a, 106b, 114a, 119a, 119b (development), 097a, 115b, 134a (later).

## Result

| Set | Returns | With the cue | Gain of the cue model in mean squared error |
| --- | ---: | ---: | --- |
| Development (fit) | 37 | 6 | coefficient of the cue −0.0415; leave-one-date-out gain −8.3%, 1 of 6 dates positive |
| Later (scored once) | 29 | 2 | −0.07% of the rival's error (whole-date resampling −0.60% to +0.45%) |

- **Support rule failed:** 2 returns with the cue where the plan required 5. The verdict is inconclusive whatever the scores.
- **Criteria.** P1 (positive development coefficient), P2 (gain at least 3%) and P3 (lower limit above zero) were not met. P4 (gain on half of the dates with both kinds of return) was met on 1 of 2 dates, which carries no weight. **P1 is not a finding of the opposite direction,** see the next section.
- **The two later returns with a coda.** 091b at 27,455 s (5 own codas on the way up, stayed 10.0 min, rival forecast 17.1, with the cue 16.5) and 103a at 3,616 s (3 codas, stayed 12.0 min, forecast 11.5, with the cue 11.1). Their geometric mean is 11.0 min, that of the 27 others 14.2 min. Two cases show no direction.
- **Secondary checks, fixed in advance,** as shares of the rival's error:

| Check | Development coefficient | Later gain | Whole-date resampling |
| --- | ---: | ---: | --- |
| Rival without the pitch-based speed | +0.01 | −0.04% | −0.13% to +0.05% |
| One tag per date (15 later returns) | +0.31 | +2.3% | −30% to +66% |
| Number of codas instead of yes or no | −0.03 | −0.8% | −1.2% to +0.3% |
| Placebo: an own coda earlier in the dive | −0.36 | −27% | −54% to −4% |

- **An independent recount** with separately written code gives the same 37 and 29 returns, 6 and 2 with the cue, the same coefficient, gain, criteria and verdict. It reads S06 through the same repair tool and does not recount the secondary checks.

## The development sign is not determined (post hoc)

| Development fit | Returns | With the cue | Coefficient | 95% |
| --- | ---: | ---: | ---: | --- |
| As planned | 37 | 6 | −0.04 | −0.77 to +0.69 |
| Two shared stays counted once, 090a kept | 35 | 6 | **+0.24** | −0.50 to +0.98 |
| Two shared stays counted once, 090b kept | 35 | 5 | **+0.13** | −0.61 to +0.87 |

Tags 090a and 090b list the same codas 1,449.7 s apart. On that clock their wearers twice came up together, 0.8 and 1.2 s apart, and went down again together: stays of 146.72 and 146.70 min, and of 8.88 and 8.83 min. On the second stay one whale has the cue and the other has not. The plan counts each stay twice. The sign also turns positive without the pitch-based speed, with one tag per date, or when 061b, 090a, 090b or 114b is left out. The intervals take the remaining returns as independent, which successive dives of one whale are not.

## What this cannot say

- **Five later returns could not have the cue.** None of the 157 codas listed on 133b is credited to its wearer: `Focal` is empty and `Whale` is 2 or 3 in every row, as [SOURCES.md](../../SOURCES.md#s19a-retagged-deployment) already records. The plan did not exclude this tag. Without it 2 of 24 later returns have the cue, the rival's error is 0.566 against 0.333 for a constant forecast, and the gain is −0.35% (post hoc). The support rule still fails, so the verdict is the same.
- **Silence is not shown.** On 24 of the 29 later ways up the table lists no coda of any whale, and on 17 none within ten minutes either side (development 26 and 20 of 37). No later way up lies whole inside one annotated piece of S19A, from its start (read from the `REC` name) to its last coda, against 4 of 37 on development. [T-1512](covered-calls.md) found that away from listed calls an empty table says nothing, at any depth, and [T-1487](deaf-surface.md) that whole exchanges are missing while a tagged whale is at the surface. So "no cue" means "none listed".
- **The gain cannot be read, because the rival is worse than no model.** Its later mean squared error is 0.642. Forecasting the development mean for every return gives 0.348. On 091a, 100b and 133b it forecasts 32 to 50 minutes for 11 returns. Eight of them stayed 10 to 19 minutes, the others 28.2, 49.5 and 160.9. We did not test why it fails.
- **The time of day is wrong by an hour on 18 of the 66 returns, and missing on 6.** [T-2023](dive-order.md) says to add an hour to `TagOnTime` on 091a, 091b, 097a, 100a and 100b, and [#345](https://github.com/DenisSergeevitch/whales2human/pull/345) and [#979](https://github.com/DenisSergeevitch/whales2human/pull/979) had shown the same for 078a and 090b. T-2023 also gives the missing start of 133a. The scorer used the times as listed. With the corrected hours the coefficient is −0.07, the rival's error 0.585 and the gain −0.7% (post hoc). With the shared stays counted once as well, 090a kept, they are +0.23, 0.508 and +0.5%. None of these versions reaches the 3% of P2 (highest +1.0%), and all have the same 2 later returns with the cue.
- **Seven later dates, not eight.** The [plan](../../experiments/caller-ascent-stay/plan.md) lists seven later dates on ten tags (1, 7 and 10 April 2015; 12 and 24 April, 12 and 13 May 2016) but calls them "8 dates". Seven is right. The plan stays as committed, and the count enters no calculation.
- **The dates are not unseen.** The later dates are [already scored](../../experiments/README.md#which-recordings-count), and 103a was used before for other outcomes. They were not used to choose this rule, but even a pass would not have counted as `held` without the maintainer's say. Outside these 14 dates the only public record we know with the caller's depth and its own codas is a drawing of seven Azores whales ([S300Z](../../SOURCES.md#s300z-azores-overlap-and-short-depth-bins)), read to about one minute and 15 m and already used by T-2139 and [T-2152](../failed/coda-then-hunt.md).
- **What the author knew.** The cue comes from the literature and was fixed before any ascent or stay was computed for this question. But the same owner had already worked with the depth and the wearers' codas of these tags in [W02 / #876](../../discoveries/dive.md), [T-877](depth-credit.md), [T-1590](surface-opening.md) and [W02 at every coda](../failed/w02-every-coda.md). The cutoffs (10, 30 and 100 m, 300 s, 5-sample median) also come from earlier work on these records. Plan, scorer and result were committed at 22:47, 22:49 and 22:52 on one evening and not pushed in between, so the order rests on local commit times.
- **Dependence.** Later returns of two tags can be close in time but are not the same stay. 133a at 3,069 s and 133b at 2,962 s came up within 2 s of each other and stayed 10.2 and 28.2 minutes. Two pairs of returns of 091a and 091b lie 4 and 8 minutes apart. Whole dates were resampled, but there are only four. Of the 6 development returns with the cue 4 come from 061b.
- **The placebo** made later forecasts worse. Its own link with the later stays is not determined (−0.22, 95% −0.85 to +0.40, fitted on those dates).
- **Caller.** `Whale = 1` is an annotation role. A coda credited to two wearers of one day can appear on both tags.
- **One stay lasted 161 min** (100b at 9,372 s). It is kept as planned and makes up 12% of the rival's error.

## Where the wearer's codas fall

In the dives used, 128 own codas start before the whale first reaches 100 m, 330 between the first and the last moment at 100 m, and 58 on the way up. The way up from 100 m to 10 m takes 49 to 197 s (median 73). The count depends on this window: in the last 200 m there would be 5 of 27 later returns with an own coda, in the last 50 m again 2 of 29 (post hoc).

## Next test

Tags with caller-attributed codas, the caller's depth and documented annotation of whole ascents, on dates nobody has scored. The Azores drawing is the one candidate we know. A way up from 100 m takes 49 to 197 s here, one to three of its columns, and we did not check whether it can answer this question. How many are needed depends on the effect. With the spread of the development stays (0.72 log units), 80% power at two-sided 5%, independent returns and many more without the cue, it takes **103 returns with the cue to see a stay 22% longer, 46 for 35% and 17 for 65%**. The plan's minimum of 5 had no such calculation behind it: five would show only a stay about two and a half times as long. All 14 dates together gave 8. Count the returns with the cue from the coda table before writing a plan.

## Other close work

[T-1590](surface-opening.md) (same owner: codas in the top 10 m against time to the next dive, inconclusive), [T-428](dive-depth.md) (*other* whales' codas at the surface against the next dive's depth, inconclusive), [W02](../../discoveries/dive.md) (opening at depth against time away). Merged on 25 December 2026: [#2817](https://github.com/DenisSergeevitch/whales2human/pull/2817) (what tells a whale's own next move, how long it rests included, the natural source of a better rival), [#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907) (own click record against the end of a rest, no codas), [#2911](https://github.com/DenisSergeevitch/whales2human/pull/2911) (a companion's departure against the end of a long stay), [#2966](../failed/leaving-along.md) (a call while coming up against *another* whale leaving with the caller; not shown).

## Corrections, 26 December 2026

After reviews by two separate agents with their own programs. Verdict, plan, scorer and its output are unchanged.

| Replaced | Why |
| --- | --- |
| "The rule had already failed on the development dates", "slightly *shorter* stay", "wrong direction" | One shared pair of whales counted twice. The interval covers both directions |
| "Even with enough support the rule would have failed" | Nobody can say this from 2 cases |
| "At most one later return looks shared: sw100a at 9,652 s and sw100b at 9,372 s" | Compared on unaligned clocks. Aligned, these two are 41 minutes apart |
| "Came with the whale's own coda", "outside [the stretch] a missing coda means nothing" | Absence was stated where only the listing is known, inside the stretch as well |
| The rival "is poorly calibrated. The time since tag-on and time-of-day terms carry poorly. This affects both models in the same way" | It is worse than no model. The cause was not tested |
| "The placebo went with shorter stays on the later dates (−27%)" | −27% is a loss in forecast error, not a link on those dates |
| "About 30 returns with an ascent coda would be needed" | No calculation was behind it. 30 would show only a stay 44% longer or more |
| "The cue was chosen from the literature before any data were opened" | Not for these tags, see "What the author knew" |
| The stay "grows with how deep and long the dive was" (also in the plan), credited to T-1862 | T-1862 found no growth with length at a given depth |
| Watwood and others 2006 as support for the cue (also in the plan) | The word "coda" does not occur in the paper (text search of the full PDF, 26 December 2026) |
| "No public coda table with the caller's depth exists outside these 14 dates" (also in the plan) | It left out the Azores drawing that T-2139 and T-2152 read |
| 8 of 37 development ways up inside one annotated piece (first version of 26 December) | `sw061b00` pools 37 bouts under one name. By bout it is 4 |
| Annotated stretches under 15 minutes "cannot hold a whole ascent" | Four of the five (187 to 776 s) could. No way up of these tags lies whole inside them |
| Gains in percent beside limits in squared error | Both now as shares of the rival's error |

Also not said before: the plan runs the scorer through `tools/s06.py run`, but the scorer opens the reader itself. Both ways print the same output. The depth record of 091a skips 11.23 s at 6,432 s, before its three returns. Its nearest own coda is 111 s from a way up, so the cue does not change. The first review (25 December) had led `check.py` to recount P1 to P4 and the bootstrap. It now also tests the plan's minimum of 4 dates, which it had left out.
