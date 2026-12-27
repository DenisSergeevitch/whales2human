# T-2733 · Quick and slow kinds of call tend to different recordings

**Sperm whales have quick kinds of call and slow ones. Off Greece the quick and the slow form of the most common call mostly keep to different recordings: 25 of 36 recordings hold only one of them, 11 hold both, on days when the family used both.** That was a planned test. Afterwards we saw a wider rule: in both parts of the Mediterranean two kinds of call share a recording the less, the more they differ in pace. **A second planned test then asked for the same off Dominica, among other whales, and it held** (rank correlation +.49, p .009).

**The Caribbean result does not show that pace is the reason** *(changed on 25 December)*. It passed its test, but it leans on pairs in which the short call looks like a piece of the long one. Without them it is +.20, p .18. In the Pacific the same happened ([#2767](https://github.com/DenisSergeevitch/whales2human/pull/2767)). In both parts of the Mediterranean the link stays without such pairs.

**Off Dominica the dive gives a good part of the reason.** On tags, one whale at a time, quick and slow kinds come in separate bouts of calling. More than half of that goes with the stage of the dive: quick kinds on the way down, slow ones elsewhere. Something else keeps part of it.

2026-12-24 · exploratory, on spent recordings · @makifag with Claude Opus 5.6 · [#2733](https://github.com/DenisSergeevitch/whales2human/pull/2733) · [Plan](../../experiments/two-forms-apart/plan.md), [second](../../experiments/two-forms-apart/plan-2.md) and [third plan](../../experiments/two-forms-apart/plan-3.md), each before its score · [Replay](../../experiments/README.md#quick-and-slow-recordings) · [S782M](../../SOURCES.md#s782m-mediterranean-dialects), [S28V](../../SOURCES.md#s28v-caribbean-repertoires), [S01](../../SOURCES.md#s01-dominica-dialogues), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S06](../../SOURCES.md#s06-depth-and-posture)

## First test: two forms of one call off Greece

The common call there is three clicks, a pause and a fourth. In its *close* form the first three clicks take under 100 ms, in its *slow* form over 200 ms ([#2681](https://github.com/DenisSergeevitch/whales2human/pull/2681)). We took the 14 days on which a family used both, 36 recordings with 382 such calls, 9 families.

K compares unlike pairs of calls inside a recording with those between recordings of the same day. 0 means that recordings do not matter, 1 that each holds one form only.

| | K (95% band) | p |
| --- | ---: | ---: |
| **Close and slow form** | **+.74 (+.42 to +.90)** | **.0002** |

**Kept apart, by the rule of the plan. We had expected +.1 to +.5, so our prediction failed.** Without any one day K is +.71 to +.80, without any one family +.67 to +.80. On one day of the family Zante a recording holds 22 slow calls and no close one, another holds 8 close ones and no slow one. In the 9 recordings with both forms and five calls or more, neighbors in the list are alike more often than after a shuffle (+.18, p .0002), so the forms come in runs there too.

## Not special to these two forms

*Seen after the first score, among several looks.*

| | Pairs of types | Middle K | Link of K with the difference in pace |
| --- | ---: | ---: | ---: |
| Eastern Mediterranean | 19 | +.21 | **+.77, p .003** |
| Western Mediterranean | 22 | +.56 | **+.75, p .001** |

The types are those of the authors. Pace is the mean gap between clicks. For p the paces are dealt anew among the types.

Other calls go along. On the four days off Greece with longer calls in both sorts of recordings, these open more slowly where the slow form is used, 237 to 390 ms against 83 to 241 ms, on all four.

## Second test: the Caribbean

Types come from the [S01](../../SOURCES.md#s01-dominica-dialogues) table and recordings from [S28V](../../SOURCES.md#s28v-caribbean-repertoires), joined call by call. 7,679 calls, 398 recordings, 31 pairs of types.

| | Link | p |
| --- | ---: | ---: |
| **Planned: K with the difference in pace** | **+.49** | **.009** |
| **Planned: the same, difference in number of clicks held fixed** | **+.53** | **.004** |
| Afterwards: without pairs inside the family 6i to 10i | +.26 | .12 |
| Afterwards: without this family at all, 14 pairs | +.31 | .17 |
| Afterwards: all pairs, paces dealt only within this family and only among the other types | +.49 against +.18 by chance | .04 |

**Holds by the rule.** The middle K is +.42, so most kinds keep apart to some degree. Without any one type the link is +.35 to +.61. But the long types 6i to 10i are alike in pace and also alike in kind, and they mix freely. Without those pairs the link is half as large and may be chance. Leaving pairs out also leaves out power. If they stay and only the likeness of the family is allowed for, pace still counts, p .04.

**The size is loose.** p deals the types and does not say how the link would move with other days. With the 69 days drawn anew the link is +.11 to +.58, and without the six pairs −.14 to +.45. No single day carries it: without any one it is +.41 to +.57. @crimeacs [recounted this test from the plan](https://github.com/DenisSergeevitch/whales2human/pull/2733) with a separate program, got the same numbers and proposed these two looks. Our program for them gives [nearly the same figures](../../experiments/two-forms-apart/results/caribbean-days.txt).

## Is it pace, or a short and a long version of one call?

**Added on 25 December, no plan.** In the Pacific the same test passed (+.31) and then fell to +.05 without pairs in which the shorter type is a *piece* of the longer: every gap fits a stretch of the longer within .25 in log ([#2767](https://github.com/DenisSergeevitch/whales2human/pull/2767)). Such pairs have the same pace, and they may stand together because they are one call in two lengths, or because clicks were lost. So we made this check here too:

| | Pairs | Link | Without pieces |
| --- | ---: | ---: | ---: |
| Caribbean, planned test | 31 | +.49, p .009 | 26 pairs, **+.20, p .18** |
| Eastern Mediterranean | 19 | +.77, p .002 | 12 pairs, +.69, p .015 |
| Western Mediterranean | 22 | +.75, p .002 | 16 pairs, +.69, p .008 |

**Off Dominica pace can no longer be told from likeness of rhythm.** The five pairs of pieces, mean K +.10, carry much of the link. That is few pairs, so it is not shown that pace plays no part. **In the Mediterranean the link does not hang on pieces,** but it was found by looking around and rests on 12 and 16 pairs. *(Added on 25 December, after the review: the limit of .25 had no plan. At .35 it is +.59, p .049, in the east on 11 pairs and +.42, p .09, in the west on 12, [output](../../experiments/two-forms-apart/results/pieces-limits.txt). Among evenly spaced types a piece and like pace are the same thing, [T-2767](../failed/pace-company.md).)* The first test, on two forms of one call, does not use such pairs. The third test below compares the pace of all calls of a whale and does not separate the two readings either.

## Diving is the first suspect

**Added on 24 December, after the pull request was opened. The first version did not mention this work, and proposed as a next test what it had already answered.** Off Dominica the quick and the slow kinds go with the dive:

- [T-1947](way-down.md): 98% of the 196 calls 5R1 of tagged whales came on the steep way down, and none near the surface. The slow 1+1+3 is made mostly near the surface.
- [W02](../../discoveries/dive.md): a call with a quick opening mostly comes from a whale that will stay down long.
- [F04](../failed/dive-state.md): kinds of call go with the stage of the dive.

So a recording made while whales leave for the deep would be quick, and one made at the surface slow. That could give our Caribbean result.

**Off Greece the dive would have to work the other way round.** [Frantzis and Alexiadou (2008)](https://doi.org/10.1139/z07-114) followed males there. As [Hersh and colleagues (2026)](https://doi.org/10.1098/rspb.2026.0165), the authors of our Mediterranean table, report it, these males made the slow 3+1 call on the way down and up, and the quick one only at the surface. We have read the abstract of 2008 and this account, not the article. So the pace of a kind has no fixed link with one stage of the dive. In both seas, though, kinds of different pace belong to different stages.

**The question is not ours.** Hersh and colleagues ask for this very comparison in families: is the slow call their diving call, and what is the quick one? Our first test adds that on one day the two mostly do come in different recordings. That fits, and it does not show the reason.

## Third test: one whale at a time

On a tag the caller and its depth are known. We took the wearers' own calls: 1,214 calls in 78 bouts on 17 tags. A bout is a run of calls at one stage of the dive without a silence of more than five minutes. C compares the difference in pace of the kinds inside bouts with that between bouts of the same tag, 0 means that bouts do not matter. These tags have been used by many pages, so this measures a size and confirms nothing new.

| | C | p | Tags |
| --- | ---: | ---: | ---: |
| **All bouts of one whale** | **+.61** | **.0001** | 17 |
| **Only bouts at the same stage of the dive** | **+.24** | **.001** | 11 |

- **Other whales are not needed.** A single whale already keeps its quick and slow kinds apart.
- **The stage of the dive carries more than half of it, but not all.** On the same 11 tags C falls from +.61 to +.24. Both parts came out as we had written down before.
- The kinds have a middle pace of 94 ms between clicks on the way down, 241 near the surface, 256 on the way up. They are quicker on the way down than near the surface on 8 of 10 tags. On 134a and 91a they are not.
- Without any one tag the second C is +.15 to +.29. The lowest is without 91a.

What keeps the rest apart is open. A bout may go on as it began, as [T-2265](../failed/memory-or-dive.md) found for the next kind of call. Following the call just heard is not shown ([T-1560](agreement-scale.md)). A stage told from ten seconds of depth is also rough.

## Is it only that other whales were recorded?

Partly this can be asked where callers are numbered. In the dialogue table of S01, 8 days have at least two files and two callers in one of them, 87 callers with five calls or more. **Two callers of one file choose kinds of more similar pace than two callers of different files of that day** (p .006, on 6 of 8 days). So the callers of one file are alike in pace. This was unplanned, and it does not settle the question: they may be at the same stage of a dive, or be one family while another family fills the next file. Answering in kind is the weaker reason: in [T-1560](agreement-scale.md) whales of one episode shared their kinds just as much with calls long before or after as with the call just heard (51.0 against 51.6%). A call given to the wrong caller would make them look alike too.

## What this says and what not

- **Use.** One call says something about which kinds follow in the same recording. A test that deals calls over a day will find "links" that are only this. Whole recordings should be kept together, as [T-805](file-split.md) asks.
- **On the two forms off Greece:** they are kept apart as two situations would be. But so are kinds of call elsewhere, so this does not show that they mark two situations.
- **Known before.** T-805 found that the mix of types differs between recordings of a day. [T-1882](file-tempo.md) in the Mediterranean and, less surely, [T-1922](caribbean-orders.md) in the Caribbean asked whether the *same* kinds of call are quicker in some recordings than in others. New here is that the *choice* of kinds goes with pace in the Mediterranean. Off Dominica it may go with likeness of rhythm.

## Limits

- These tables do not say what the whales were doing. In the Mediterranean a recording was started when calls were heard and went on until they ended (Hersh and colleagues 2026), so a file is about one run of calling, at any stage of the dive. When a new file began off Dominica we do not know. Besides diving, resting, distance or company could set the pace.
- Off Greece all files of a day have the same coordinates in the table and no caller.
- The recordings have been used by many pages. New ones are needed for a firm answer.
- Types are sorted by their gaps. A type that is hard to tell from another would mix with it. Pairs with different numbers of clicks cannot be mistaken for each other in this way, and in the second test the number of clicks held fixed changes nothing.
- Nothing here shows that a whale hears or uses the pace.

**Next test.** Off Greece, on recordings with notes on diving or with depth, from families and not only males: is the close form made at the surface and the slow one on the way down and up, as the males of 2008 did? **Prediction:** the share of the close form is higher at the surface than on the way down or up, on at least three quarters of the days. It fails if the days are split evenly. *(Corrected on 24 December: here stood the opposite, that the close form comes before a dive as 5R1 does off Dominica. That overlooked the study of 2008, which our own page of #2681 already told.)*

A second program without shared code gives the same numbers in each test ([first](../../experiments/two-forms-apart/results/check.txt), [second](../../experiments/two-forms-apart/results/caribbean-check.txt), [third](../../experiments/two-forms-apart/results/one-whale-check.txt)). The same agent wrote both.
