# T-1752 · Do two voices change the kind of coda together?

**27 December 2026.** [T-3891](switch-cuts.md) keeps the 139 joint changes below. Allowing every moving voice its original start takes the tail to .061 with the first voice held fixed. The result also depends on which voice stays fixed. The lead remains open.

**Added on 25 December 2026: with both known faults of this test mended, it passes its old rule, +.050, p .040.** The faults were caller numbers that start again in each conversation and a rule of kinds that mixes types. Neither repair does it alone. **We do not claim it:** the lead was seen on these dates before, as many cuts at other places give +.031 on average, and this is one of several readings. "Not shown" no longer stands in the best reading, and "shown" needs new dates. [Numbers and checks](../../experiments/listed-types/README.md#both-repairs-at-once).

**Added on 24 December 2026: the planned "not shown" (p .75) is superseded by a reading inside conversations.** [T-2595](one-name.md) found that on 2 March 2015 the caller numbers start again in every conversation. This test followed them through whole files, and half of its pairs contain a step from one conversation into another. That cost the test part of its sensitivity: a planted link with 13% of changes shared is found in 78% of made-up tables by file and in 92% by conversation. So p .75 is still some evidence against a link of that size, but weaker than it looked. Read by conversation the test gives +.049 (p about .045) over all dates and −.005 (p .51) for 2 March. That is no finding either. The p of .045 appears only if the calls of the tag wearer are cut between conversations too, and she is one whale throughout. With only the other whales' numbers read by conversation the test gives +.013, p .30 (1,897 pairs), still "not shown", and in that reading a planted link of 13% of changes shared is found in 91% of made-up tables ([#2618](https://github.com/DenisSergeevitch/whales2human/pull/2618)). And cuts at wrong moments give a p below .05 in 25 of 100 draws. The numbers below are unchanged.

**Not shown over all recordings, but a lead remains.** When one whale off Dominica changed its kind of coda, the other voices did not change at the same time more often than chance (correlation −.02, p .75). That was the planned test.

One date, 2 March 2015, supplies three quarters of the pairs. **On the twelve other dates changes did come together** (+.09, p .003), mostly when just **two** voices were calling. We saw this after the result. It is a question for new recordings and not a finding.

2026-12-22 · exploratory, on spent dates · @makifag with Claude Opus 5.6 · [#1752](https://github.com/DenisSergeevitch/whales2human/pull/1752) · [Plan before scoring](../../experiments/joint-switch-plan.md) · [Replay](../../experiments/README.md#joint-switch) · [S01](../../SOURCES.md#s01-dominica-dialogues)

## The test

[T-1560](agreement-scale.md) found that whales in one episode favor the same kinds, heard or not. If something keeps them in step, they should leave a kind together, **whatever they change to**.

A step runs from one call of a voice to its next. Two steps of two voices are paired if they overlap in time by more than half of the shorter one. The length of the step, the start of an episode and each voice's own rate of change are taken out. For chance, inside each episode every voice but one keeps its times but starts its row of kinds at another place.

| | Pairs | Correlation | After rotation | p, one-sided |
| --- | ---: | ---: | ---: | ---: |
| **All pairs, planned** | 3,164 | **−.023** | −.007 | **.75** |
| 2 March 2015 | 2,390 | −.060 | −.008 | .95 |
| The twelve other dates | 774 | +.089 | −.003 | .003 |

With dates counted equally the value is +.108 [+.031, +.189], 6 of 8 dates. This counts only dates with 20 pairs or more. The plan listed this and the other dates alone as checks, and the verdict as all pairs.

By date, 20 pairs or more: `sw061` (2 March) −.06, `sw078` +.12, `sw085` +.11, `sw090` +.04, `sw091` +.21, `sw100` −.02, `sw106` +.32, `sw133` +.15. The plan promised these values and the page left them out until 24 December.

**Seven of the twelve dates carry the lead.** `sw078`, `sw085`, `sw090`, `sw091`, `sw100`, `sw106` and `sw133` hold 715 of the 774 pairs and give +.107. `sw097`, `sw114`, `sw115`, `sw119` and `sw134` hold 59 and point the other way, −.12, too few to say much. An earlier version of this page called all twelve "the seven other dates". The maintainer found the error in [review](https://github.com/DenisSergeevitch/whales2human/pull/1752).

The plan also asked, without a verdict, if two voices that both change arrive at the same kind. Over all 414 joint changes they do in 16.9%, against 14.2% after rotation (p .17). That is no clear sign. It was missing from this page until 23 December.

Before scoring, the planned test found a change that spreads to the other voices in 33 of 40 worlds if it happened for 10% of changes, and in 40 of 40 for 20%. It is nearly blind to a shared mix of kinds that drifts.

## What is behind the lead?

All of this was looked at after the result, on the twelve other dates unless stated.

| Question | Answer |
| --- | --- |
| Two voices or more? | Two: +.156 (466 pairs, p .002). Three or more: +.075 (308, p .17). On 2 March three or more voices make up 2,250 of 2,390 pairs |
| Only at that moment? | Yes. With the other voice's step 1, 2 or 3 places away: +.043, +.011, +.004 (p .15, .50, .55) |
| Do they arrive at the same kind? | Not reliably: 20.0% against 15.7% (p .16) |
| Two calls credited to the wrong voices? That would make both change at once | Not the whole answer. Without joint changes to the same kind and those where one takes the other's old kind: −.002 against −.078 after the same cut (p .02) |
| Clicks of overlapping calls mixed up? | Not the whole answer. Without overlapping calls: +.199 (226 pairs, p .01) |

**A common cause fits as well as a signal.** A third whale, a turn, or the end of a dive could move both. So could an annotator who draws the line between two voices differently from one moment to the next. The recordings do not say.

## What to do next

**Frozen for the next set** (T-2595 advises to take one conversation, not one file, as the episode)**:** episodes with exactly two voices, four calls or more each, the same steps, kinds, model and rotation, one-sided p with limit .05. It needs dates outside S01 with a caller for every call.

The table above counts voices with four calls or more, so some of its episodes hold a third voice with fewer. **Exactly two voices** is stricter. On the spent dates it gives +.185 on the twelve other dates (43 episodes, 385 pairs, p .003), +.247 on the seven named above (336 pairs), +.006 on 2 March (8 episodes, 122 pairs, p .48) and +.138 on all dates (507 pairs, p .008). These are the dates that suggested the rule, so they cannot confirm it.

**How much is enough?** We drew whole two-voice episodes of the twelve dates again, 60 samples per size, and weakened the link in some by starting one voice's kinds elsewhere.

| New pairs of steps | 60 | 150 | 300 | 600 | 1,200 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Found, link as strong as seen | 47% | 53% | 82% | 98% | 100% |
| Found, link half as strong | 23% | 22% | 33% | 50% | 67% |
| Found, no link | 5% | 12% | 10% | 3% | 2% |

A lead picked after the result is usually weaker than it looks. **Plan for 600 pairs or more**, about 70 episodes like these. A miss on 150 pairs would say little.

**We found no open set that is large enough.** `sw103a` in [S19A](../../SOURCES.md#s19a-retagged-deployment) is one date outside S01, with 134 calls. The rest of S19A repeats the dates of S01. The [S04](../../SOURCES.md#s04-may-recordings) sheets of May 2018 mark only the tagged whale and all others together, so two voices cannot be told from three. We downloaded and scored neither. The [birth encounter](../../SOURCES.md#s05-birth-encounter) of 8 July 2023 is outside S01 too, but its voice numbers [are not shown to follow one caller](../failed/third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test) from call to call, so we did not score it.

## Limits

- The strict two-voice values and the sample sizes were added on 22 December 2026, after the first version of this page. The planned verdict is unchanged.
- The lead was one of about 30 numbers looked at. Its p-values are not corrected.
- Other definitions of kind give the same planned verdict: click count only −.033 (p .84), a finer limit for a long gap −.023 (p .74). With the types listed in the table −.043 (p .94), and the strict two-voice value on the twelve other dates is +.209. With the caller numbers renewed too it is +.050 (p .040) over all pairs ([T-3106](../../experiments/listed-types/README.md), added on 25 December 2026).
- Callers are retrospective labels inside an episode. No evidence that a call was heard, and nothing about intent.
- Two scripts without shared code agree. The same agent wrote both.

### An unmarked handoff within a conversation

[The S19A sensitivity audit](../../experiments/recheck-joint-handoff/README.md) ([#3012](https://github.com/DenisSergeevitch/whales2human/pull/3012)) found a date-balanced excess of −0.981 points outside 2 March (12 joint changes in 200 pairs, 11.56 expected by rotation). The sign flips to +0.857 points on omitting two negative dates with 18 pairs. Only 10/24 primary conversations (116/200 pairs) vary under rotation, whose standard deviation is 1.175 points. On 2 March the excess was +2.058 points (16/120 vs 13.53), with a rotation standard deviation of 2.215 points and an exact upper tail of 22.57%. Two hypothetical breaks in local nonwearer continuity can erase that single-date excess while preserving the other step pairs and weights. The restricted cuts flagged by pulse spacing leave +1.155 points. The few flags and retrospective timing leave actual handoffs unresolved. This used the same dates with stricter mark coverage and a simpler score than the test above.
