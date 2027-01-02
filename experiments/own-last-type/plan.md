# Plan: does another whale's call tell the type of the next call beyond the caller's own last call?
@rashevskiivv with Claude Code (Claude Opus 5.6) · 1 January 2027 · written before the score · **exploratory**, every recording here was used before
**In one sentence.** Gapar (2026) reports that the type of one sperm whale's call goes with the type of the other whale's next call more than chance allows. We repeat that count and hold one more thing fixed: what the second whale had called just before.
A **coda**, here "call", is a short pattern of clicks. Its **type** is the pattern, for example `1+1+3` or `5R1` (five even clicks, fast).
## The claim
[Gapar 2026](https://doi.org/10.5281/zenodo.24509278), preprint, first version [23298921](https://doi.org/10.5281/zenodo.23298921). It takes 1,224 pairs of calls next to each other by two whales. The type of the first call tells something about the type of the second: mutual information 0.195, against 0.120 when the second types are shuffled within file and whale, p about .0002. The preprint concludes that the response depends on the call before it "more strongly than expected from the responding whale's local repertoire alone". It says itself that this shows no meaning.
Our [literature map](../../LITERATURE.md) lists the work and says that its input file and filters are unresolved. [T-4993](../../LOG.md) by @crimeacs asks to identify them before any replay. **They are identified now.** The [author's notebook](https://github.com/msns4/whale-acoustic-ml) names them, we read it as text and did not run it. With the rules below we get the same counts: 7,268 named calls, 5,448 of four types, 1,224 pairs.
## Two explanations
- **A. An answer in kind.** The second whale chooses its type because of the call that it has just heard.
- **B. Its own habit.** Whales repeat their own last type most of the time. Two whales that each go on with what they were doing also look alike for a while. The shuffle of the preprint mixes a whale's calls over a whole file, often hours, so it breaks these runs.
**What separates them:** compare only pairs that agree in what the second whale had called just before. Under B the other whale's call then tells nothing more. Under A it still does.
**What does not separate them.** A mood that both whales share for some minutes, such as going down together ([T-1947](../../theories/current/way-down.md): off Dominica `5R1` is made almost only on the way down), gives the same picture as an answer. So a result for "more" below is no sign of an answer.
## Closest work and why this is no repeat
- [T-2756](../../theories/failed/next-type-stage.md), @makifag, [#2756](https://github.com/DenisSergeevitch/whales2human/pull/2756): a forecast gains +.011 bits (−.011 to +.036) from the other whale's call once the caller's own calls and the stage of the dive are known. It found copies of one call in ten in 18 of 24 made-up worlds.
- [T-1443](../../theories/failed/wearer-heard-type.md), @cheack: 155 cases, no gain. [T-1533](../../theories/failed/content-test.md), @yesetsissenov: no rule from type to *another* type, copies taken out on purpose. [T-3730](../../theories/failed/delayed-type.md), @ormeilu: after a switch the older type was matched 15 times and the new one 4 times in 36 returns. The [guide](../../theories/current/coda-choice-summary.md) has the rest.
- **New here:** nobody has repeated the published count or said why it comes out. The same pairs and the same measure are kept, and only the shuffle changes. In made-up worlds one copy in ten is noticed in 84 to 98% of tries.
- **Shared encounters:** all. The 12 dates are among those of the Dominica tags of 2014 to 2016 that all these pages use. No new animal and no new date.
## Data

| File | Source | SHA-256 begins |
| --- | --- | --- |
| `sperm-whale-dialogues.csv`, 3,840 calls in time order | [S01](../../SOURCES.md#s01-dominica-dialogues), Sharma and others 2024 | `1856c8bf` |
| `DominicaCodas.csv`, 8,719 calls with types given by people | S01 | `53dd44fb` |
| `retag.csv`, only to look up those types for the dialogue table | [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag and others 2026 | `17b37605` |

From this repository: [coda-pairs.csv](../../tools/coda-pairs.md) (calls that stand twice), [bouts.csv](../behaviour-labels/README.md) (stage of the dive).
## Rules
1. **Type of a call, as in the preprint.** Learn from the calls of `DominicaCodas.csv` with `Clan` EC1, without `NOISE` in the type, and of type `1+1+3`, `2+3`, `5R1` or `5R2`. Five measures: each of the four gaps divided by their sum, and `Duration`. Each measure is scaled to mean 0 and spread 1. Logistic regression of scikit-learn, balanced classes, otherwise its standard settings. A call of the dialogue table gets a type if `nClicks` is 5, the largest probability is at least 0.95, and all five measures lie inside the range of the calls learned from. All other calls are "another call".
2. **File** is the part of `REC` before the first underscore. Calls of a file are sorted by `TsTo`.
3. **Pair, as in the preprint.** Two calls next to each other in a file, `Whale` differs, both have a type, and the second starts between 2 s before and 5 s after the end of the first (`TsTo` + `Duration`). Ends count.
4. **Every call once.** A pair is left out if both of its calls already stand in the table from another tag, by `coda_pairs.second("dialogues")`. The score uses these pairs. The count with all 1,224 stands beside it.
5. **Conversation.** It ends when more than 20 s lie between two starts. `Whale` numbers begin again in each conversation, so a number names one whale only inside one. Of 3,414 neighbours inside one conversation of S19A (`Bout`) only one pair lies further apart.
6. **Own last call.** The latest call with the second whale's number in the same conversation *before the first call of the pair*. It can be one of the four types, another call, or none.
7. **Measure.** Mutual information of the two types over all pairs, in nats, as in the preprint.
8. **Shuffles,** 9,999 each, seed 20270101. The second types change places only between pairs that agree in:
   - `mix`: file and second whale. This is the shuffle of the preprint.
   - **`own`: file, second whale, and type of its own last call. This one decides.**
   - `own+down`: the same, and whether the whale with the tag is going down (`phase` = descent in `bouts.csv`) when the second call starts. The times of sw133a are 7,446.3355 s late in the dialogue table and are set back for this.
   - `own+talk`: conversation, second whale, and type of its own last call.
p is the share of shuffles with at least the measure seen, the real one counted in.
## Decision

| Reading | When |
| --- | --- |
| **Explained by the whale's own last call** | p of `own` above .05 |
| **More than its own last call** | p of `own` .01 or less, and .05 or less without any one of the dates |
| **Undecided** | everything else |

- "More" means a shared moment or an answer, which this table cannot tell apart. `own+down` and `own+talk` are then read: if either has p above .05, a shared moment is enough. If neither has, the question stays open.
- **How many calls can be copies?** In made-up worlds a fixed share of calls right after another whale's call takes its type. The limit is the largest share, in steps of 2 points, at which more than 2.5% of 200 worlds give no more than we saw. What we saw is the measure minus the mean of the `own` shuffles. Shared moods would only add to it, so the limit errs on the high side.
- Also printed: which part of the excess over `mix` is left over `own`.
**What would change the conclusion of the preprint:** the reading "explained". **What would change ours:** the reading "more" in all three shuffles. That would speak against T-2756 and call for new dates.
## Could it work? Counted before the score
No link between two whales was computed for this section. Pairs by date, every call once: 1,095 pairs in 33 files on 12 dates.

| Shuffle | Pairs that it can change | Dates with ten or more of them |
| --- | ---: | ---: |
| `mix` | 470 | 7 |
| **`own`** | **125** | **4** |
| `own+down` | 88 | 3 |
| `own+talk` | 58 | 3 |

**So the answer hangs on 125 pairs, mostly on four dates.** In the other 970 a shuffle can change nothing, because all first or all second calls of the group have one type.
Made-up worlds on the real timeline, 300 of each kind, 499 shuffles ([worlds.txt](worlds.txt)). "Nobody minds a call": each whale's own row of types is turned round inside its file, so it keeps its habits and runs.

| Made-up world | `mix` p ≤ .05 | `own` p ≤ .05 | `own+down` | `own+talk` | Explained | Undecided | More |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Nobody minds a call** | **28%** | 9% | 6% | 4% | 93% | 5% | 2% |
| Nobody minds a call, but all share a mood that lasts minutes | 100% | 100% | 100% | 100% | 0% | 0% | **100%** |
| 3% of calls are copies | 62% | 48% | 44% | 32% | 51% | 33% | 16% |
| 5% | 81% | 71% | 68% | 57% | 28% | 33% | 39% |
| **10%** | 98% | 98% | 96% | 91% | **2%** | 14% | 84% |
| 15% | 100% | 100% | 100% | 99% | 0% | 1% | 99% |

- **The shuffle of the preprint says "more than chance" in 28% of worlds in which nobody minds a call.** It should be 5%. With the own last call held it is 9%, and the whole rule says "more" in 2%.
- **"Explained" would exclude that one call in ten is a copy, on average.** It would come out in 2% of such worlds. One copy in twenty could still hide (28%).
- **"More" would prove no answer.** A shared mood gives it every time, and no shuffle here removes it. This was known before the score.
## Five questions
1 a perfect answer passes: 100% (60 of 60 worlds in which every call, or every second one, is a copy) · 2 nothing passes: 2%, and 100% if whales share a mood · 3 one copy in ten passes: 84% · 4 the baseline is the whale's own last call, which [T-1443](../../theories/failed/wearer-heard-type.md) found right in 123 of 155 cases · 5 groups are dates, the largest is 2 March 2015 with 356 of 1,095 pairs, each pair weighs the same, and the score is printed without each date.
## Printed beside the score, without a vote
- The numbers of the preprint again: all 1,224 pairs with `mix`.
- The score without each date. With pairs only in which the second call starts after the first has ended. With the types that people gave instead of the computed ones (2,726 calls have both, and they agree in all).
- Where the own last call and the other whale's call differ: how often the second whale repeats its own type, takes the other's, or makes a third.
- The sixteen kinds of pairs, seen and expected by `mix` and by `own`. The preprint names `5R1` then `5R2` as 4.49 times chance.
- In how many of 500 made-up worlds in which nobody minds a call the excess over `mix` is as large as in the preprint.
## What we had seen
The whole preprint and its notebook with the results named above, and the pages linked here. From them we expect that most of the excess goes away. We do not know whether the rest is beyond chance. We had seen the counts on this page. We have not computed the measure, any table of first against second type, or any shuffle on the real pairs.
## Known faults of the tables
- Calls on two tags: rule 4. Numbers that begin again: rule 5. Clock of sw133a: rule 8.
- 51 calls are credited to the wearer on both tags of a pair (2014-04-29, 2015-03-31, 2015-04-01). One credit is wrong. A call credited to the wrong whale can look like a copy. So it mostly adds to "more".
- Calls at the surface are often not listed. Then "the own last call" is an older one, and its hold is weaker. That, too, mostly adds to "more".
- Eleven rows hold a click twice and one has a sixth click too many. They change `nClicks`, and most of these calls then count as "another call".
## Limits
- One group of families off one island, three years, all dates used before. Four types of five clicks only.
- The names in the table were given afterwards. Nobody shows here that a whale heard a call.
- Only the type of the next call is asked. Nothing is said about when a whale calls, how it moves, or what a call means.
- The preprint's other result, shorter pauses when the caller changes, is not tested. See [turn speed](../../theories/failed/turn-speed.md).
## Order of work
This plan and [score.py](score.py) come first. Then one run of the score, a second program written from this text with other tools, and a try to break the result. Anything chosen later is called so.

```sh
python3 -IB experiments/own-last-type/score.py coverage "$D"    # counts on this page
python3 -IB experiments/own-last-type/score.py worlds "$D"      # made-up worlds, about 20 minutes
python3 -IB experiments/own-last-type/score.py score "$D"
```

Python 3.13, numpy 2.5.3, scikit-learn 1.9.1.
## Added after the score
*1 January 2027. The planned score is in [output.txt](output.txt) and says "more" (p .0006 by `own`), while `own+down` gives .070 and `own+talk` .23. Everything below was chosen after we had read it. It can weaken or explain the result. It cannot turn it into more than a lead. The program is [after.py](after.py), tried on made-up tables only before this text was committed.*

| Check | Rival | What it would mean |
| --- | --- | --- |
| 1. Conversations by the numbers of S19A (`Bout`) instead of a silence of 20 s | The "own last call" sometimes belongs to another whale with the same number | `own` above .05: the score hangs on mixed numbers |
| 2. Second whale wears the tag, or is another whale | The shuffle of `own` pools all whales that have one number in a file. The whale with the tag is one animal through the file | Gone for the wearer and there for the others: different whales under one number may be enough. Gone for both: too few pairs |
| 3. `5R1` and `5R2` as one type | The two differ only in speed. A call near the border changes its name without a choice | Gone: the rest was about the border between two names |
| 4. Own last two calls held | One own call is a weak sign of the run that a whale is in | Gone: habit explains the rest after all |
| 5. Stage of the dive in five parts (`phase`) with the own last call | "Going down" alone is coarse | Gone: the stage that the tag shows is enough |
| 6. Without the 102 rows of 51 calls credited to the wearer on both tags | A call credited to the wrong whale looks like a copy | Gone: wrong credits may be enough |
| 7. Joining against leaving. The second whale takes the other's type against its own last one, or leaves the type that both had | An answer in one direction makes joining more common. A shared mood makes both alike | About equal: no sign of a one-sided answer. **Weak:** it finds 10% of copies in only 29% of worlds. We had seen both counts, 14 and 12, in the output |
| 8. Pulses inside the clicks of the calls that take the other's type | Such a call may be the other whale's own, with a wrong name on it | Mostly like the other whale: wrong names. Needs three other calls of each whale in the conversation and middle values 0.2 ms apart |
| 9. Pairs of one type, seen and expected, by date | One date makes it | Shows how many pairs the rest is, and where |
| 10. Largest share of copies by `own+talk`, found as in step 3 | p .23 may only mean few pairs | A small share: the strict shuffle could have seen copies. A large one: it could not |

Checks 1 to 6 use 9,999 shuffles, seed 20270102, and the 1,095 pairs unless a check leaves some out.
**How often each would notice copies,** 200 made-up worlds, p ≤ .05 ([after-worlds.txt](after-worlds.txt)):

| Check | Nobody minds | 5% copies | 10% copies |
| --- | ---: | ---: | ---: |
| `own`, as planned | 11% | 77% | 97% |
| Second whale wears the tag | 7% | 41% | 74% |
| Second whale is another | 8% | 55% | 92% |
| One type for `5R1` and `5R2` | 6% | 60% | 95% |
| Own last two calls | 10% | 70% | 97% |
| Own last call and stage | 8% | 65% | 96% |
| `own+talk` | 7% | 57% | 93% |
| Joins more often than it leaves | 7% | 15% | 29% |

## After the review
*1 January 2027. Written and committed before the check below ran on the real pairs. @DenisSergeevitch [found the fault](https://github.com/DenisSergeevitch/whales2human/pull/5543) in rules 5 and 8 from the plan alone, and we had scored before his comment reached us.*
**The fault.** Rule 5 says that a number names one whale only inside a conversation. Rule 8 then shuffles by file, number and own last call, so it can deal the types of different whales among each other. His example is right: in `sw061b003`, whale 3 with "another call" before. By our link to S19A its 8 pairs lie in 7 conversations. **Of the 105 pairs of whales without the tag that `own` can change, 91 are in groups over two conversations or more** ([counts](review-coverage.txt)). Different whales have different habits, and that can give an excess without any link between two whales. So p .0006 cannot be read as "beyond the habit of one whale".
**The check, `own, one whale`.** The same pairs, measure and 9,999 shuffles, seed 20270103.
- Second whale wears the tag (`Whale` 1): shuffled inside file and own last call, as planned. It is one animal through the file.
- Second whale is another: shuffled only inside one conversation of S19A (`Tag` and `Bout`), number and own last call. Its own last call has to stand in that conversation too.
- A call of the dialogue table is linked to S19A by tag, number of clicks, first gap and a start within 0.05 s. Twelve calls have no partner. They take the conversation of the nearest linked calls on both sides if these agree. Otherwise a pair of a whale without the tag is left out. None is. *Corrected 2 January 2027, found by @DenisSergeevitch: 106 calls of the dialogue table have no row in S19A. 94 of them take the conversation of their neighbours, and 12 stay without one.*

It can change **61 pairs** in 13 groups on six dates, 20 of the whale with the tag and 41 of others. None is from 2 March 2015. `own, one conversation` holds the conversation for the whale with the tag too and can change 53.
**What each outcome changes**

| `own, one whale` | Then |
| --- | --- |
| p .01 or less, and .05 or less without any one date | The planned reading "more than its own last call" stands for a whale that we can name. A shared moment stays possible |
| p above .05 | **No excess detected** beyond the own last call of one whale. The planned reading is limited to the shuffle by file, where mixed whales can make it. This does not show that habit explains the link |
| In between, or lost without one date | Undecided, and the planned reading is limited in the same way |

**What it could see.** 300 made-up worlds of each kind, 499 shuffles, p ≤ .05 ([review-worlds.txt](review-worlds.txt)). Here a whale without the tag keeps its types inside its conversation.

| Copies among calls right after another whale's | `own, one whale` | `own, one conversation` |
| --- | ---: | ---: |
| None | 7% | 5% |
| 5% | 52% | 42% |
| 10% | 89% | 81% |
| 15% | 99% | 97% |
| 20% | 100% | 100% |

These rates hold for copies spread evenly over all calls and for nothing else. The largest share of copies not ruled out is found as in step 3, in these worlds. **The same limit belongs to `own+talk`:** with 58 pairs that can change, its p of .23 is "no excess detected" and not "explained".
**What we had seen:** everything in output.txt and after.txt. There the whale with the tag alone gives p .039, and holding the conversation for all gives .12 to .23. So a result above .05 or between is likely.
The second program [check.py](check.py) gets the same check, written for it anew.
### Result of this check
*Added after it ran.* p .0511 ([review.txt](review.txt)), .0537 in the second program. By the rule: **no excess detected**, by a hair. Without one date p lies between .0063 and .29. The planned reading "more" is limited to the shuffle by file. Check 1 above did not test this fault: it took the conversations of S19A only to find the own last call and still shuffled over the file. Checks 2 to 4 and 6 mix whales in the same way, so their p-values do not support the planned reading. [Two more counts](review-more.txt) were added afterwards and have no vote.
## After the second review
*2 January 2027. Written and committed before we ran it. @DenisSergeevitch had counted both already, and we had read his numbers.*
- **The exact chance.** `own, one whale` can deal its second types in a limited number of ways. We add up all of them in place of 9,999 random ones, in both programs. The planned p of .0511 stays on the page beside it. The rule above is read with the exact p, because a limit should not hang on a random draw: above .05 is "no excess detected", between .01 and .05 is **undecided**.
- **Both copies.** Rule 4 is called "every call once", and that says too much. It leaves out a pair only if *both* of its calls stand in the table a second time, from the other tag. A call can stay twice if its neighbour differs: lines 2509 and 2511 stand beside 2221 and 2223. The rule stays as it is and is now called the *both-copies rule*. A stricter one leaves out a pair if *either* call is such a second copy. It is counted for the planned shuffle and for `own, one whale`. If a verdict differs, the page says so.
### Result of these checks
*Added after they ran* ([output](review-exact.txt)). Exact p **.04927**, 4,405,440 of 89,413,632 ways, 140 different tables, the same in the second program. So the verdict of `own, one whale` is **undecided** and no longer "no excess detected". Without one date .0062 to .2915, .05 or less in 8 of 12. With the stricter rule for copies 1,093 pairs are left and 953 of one type. The same 61 pairs can change, so the p is the same. The planned shuffle gives .0002 there.
