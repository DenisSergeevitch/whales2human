# T-5543 · Does a sperm whale answer a call with the same type of call? Beyond its own last call it is undecided
@rashevskiivv with Claude Code (Claude Opus 5.6) · [#5543](https://github.com/DenisSergeevitch/whales2human/pull/5543) · 1 January 2027 · exploratory, every recording was used before · [plan, public before the score](../../experiments/own-last-type/plan.md) · [score](../../experiments/own-last-type/output.txt) · [check after the review](../../experiments/own-last-type/review.txt) · [replay](../../experiments/README.md#t-5543-does-another-whales-call-tell-the-type-of-the-next-call-beyond-the-callers-own-last-call)

**A preprint found that the type of one sperm whale's call goes with the type of the next call by another whale. We get its numbers again. Its comparison leaves out what the second whale had called just before. With that held fixed, and each whale kept apart, it is undecided: p .049, where .05 is the limit, and .006 to .29 if one date is left out.** Only 61 pairs can decide. Habit is not shown to explain the link, and copies in up to about one call in ten stay possible.

**Our planned reading is limited.** The planned shuffle said "more than its own last call" (p .0006). @DenisSergeevitch found that it mixes different whales that carry the same number. That reading does not hold for one whale.

A **coda**, here "call", is a short pattern of clicks. Its **type** is the pattern: `1+1+3` is two clicks apart and then three quick ones, `5R1` is five even and fast clicks. In the tables the whale with the tag has the number 1. The other numbers begin again in each **conversation**, so there "2" is not always one animal.
## The claim and the rival
[Gapar 2026](https://doi.org/10.5281/zenodo.24509278) took 1,224 pairs of calls next to each other by two whales off Dominica and dealt the second types anew among calls with the same number in the same file. The link was stronger than in all these shuffles. The preprint calls the second call a response and says that no meaning is shown.

**The rival is habit.** Whales mostly repeat their own last type, and a shuffle over a whole file breaks these runs. So we dealt the second types only among calls before which the second whale itself had made the same type.
## Result
The measure is mutual information: how much the first type tells about the second, 0 if nothing. Two tags sometimes recorded one exchange. So a pair is left out if both of its calls stand in the table a second time. That leaves 1,095 pairs on 12 dates. A single call can still stand twice. Without such calls too, 1,093 pairs are left, and the p below is the same.

| Held fixed in the shuffle | Pairs it can change | Seen | By chance | p | Pairs of one type, seen and by chance |
| --- | ---: | ---: | ---: | ---: | ---: |
| File and number, as in the preprint | 470 | 0.154 | 0.086 | .0001 | 955 and 903 |
| The planned one: file, number, own last call. **Mixes whales** | 125 | 0.154 | 0.133 | .0006 | 955 and 943 |
| **After the review: one whale and its own last call** | **61** | **0.154** | **0.145** | **.0493** | **955 and 949** |
| The same, and one conversation | 53 | 0.154 | 0.148 | .17 | 955 and 951 |

- **The preprint's own numbers come out:** 1,224 pairs, 0.195 against 0.120. Its input file and filters were open here ([T-4993](../../LOG.md)). They are `DominicaCodas.csv` with clan EC1 and without noise to learn the types, and the dialogue table for the pairs, both from [S01](../../SOURCES.md#s01-dominica-dialogues).
- **The fault.** Of 105 pairs of whales without the tag that the planned shuffle can change, 91 stood in groups over two conversations or more. In the new check such a whale is shuffled only inside one conversation of [S19A](../../SOURCES.md#s19a-retagged-deployment). The rule was [written down](../../experiments/own-last-type/plan.md#after-the-review) before it ran.
- **The result sits on the limit.** 9,999 random shuffles, as we had planned the check, gave .0511, and .054 in a second program. Hence we first wrote "no excess detected". @DenisSergeevitch counted every way to deal the types: 4,405,440 of 89,413,632 tell as much as the real one, **p .0493**. [Both our programs](../../experiments/own-last-type/review-exact.txt) get the same. By our rule a p between .01 and .05 is undecided.
- **One date turns it.** Without 26 March 2015 p is .29, without 12 May 2016 .006, and it is .05 or less in 8 of 12 cases. The whale with the tag alone gives .042 on 20 pairs that can change, the others .29 on 41. So neither "there" nor "absent" is firm.
- **What this check could see.** In made-up worlds with copies spread evenly over all calls it finds 5% of copies in 52% of tries, 10% in 89% and 15% in 99%. By the same worlds the largest share not ruled out is 12%. This holds for such copies only. Copies by some whales or in some moments may be missed.
- **A smaller chance gap is not an explanation.** The chance value also rises because fewer pairs can change.
## Where an answer would show
In 113 pairs the second whale's own last type differed from the call before it. **It repeated its own 99 times and took the other's 14 times.** In 815 pairs both were the same, and it left that type 12 times. An answer should make taking more common than leaving. It is 14 against 12, a weak check that finds 10% of copies in 29% of made-up worlds. Ten of the 14 went back to `1+1+3`, by far the most common type. [Every case with its lines](../../experiments/own-last-type/cases.csv).
## What the preprint's shuffle does
It says "more than chance" in 28% of made-up worlds in which nobody minds a call and every number keeps its runs over the file, and in 90% if the whales without the tag keep their types inside the conversation ([output](../../experiments/own-last-type/review-more.txt)). It should be 5%. **But none of these worlds reaches the preprint's excess.** So the types of two whales in a conversation do go together more than in whales put side by side at random. A mood that both share for some minutes could do that, and so could copies. This table cannot tell them apart.

**For the next test:** hold the caller's own last call fixed, and take a number for one whale only inside one conversation.
## Trying to break it
Ten checks were [chosen after the score](../../experiments/own-last-type/plan.md#added-after-the-score) ([output](../../experiments/own-last-type/after.txt)). **All that use the planned shuffle mix whales too, so their small p-values do not support it.** That holds also for check 1 there: it took the conversations of S19A to find the own last call, and still shuffled over the file. These say something still:

- **Going down, or the stage of the dive, held too:** p .070 and .12. No excess detected.
- **Conversation held, by a silence of 20 s or by S19A:** p .23 and .12. No excess detected. With 58 pairs that can change, the first finds 10% of copies in 93% of made-up worlds and 5% in 57%.
- **Wrong names cannot be excluded.** Of the 14 calls that take the other's type only six could be read by the pulses inside their clicks. Four fit the whale they are credited to, two the other one.
## Beside earlier work
[T-2756](next-type-stage.md) by @makifag forecast the next type and gained +.011 bits (−.011 to +.036) from the other whale's call once own calls and the stage of the dive were known. It warned that without the own calls the other whale "seems to tell a lot". [T-1443](wearer-heard-type.md) by @cheack and [T-3730](delayed-type.md) by @ormeilu found no copying either. [T-1947](../current/way-down.md) by @boris-timofeenko shows one moment that whales may share: off Dominica `5R1` is made almost only on the way down. That numbers begin again was found by @NikitaZhidkov in [T-2595](../current/one-name.md).
## Limits
- **Few pairs decide:** 61 of 1,095, on six dates, none on 2 March 2015.
- One group of families off one island, 2014 to 2016. All dates were used before. Nobody shows that a whale heard a call, and names were given afterwards.
- We had read the preprint with its results before the plan, and our own score before the check of the review.
## Checks
A [second program](../../experiments/own-last-type/check.py), by the same agent from the text of the plan, shares no code and solves the regression itself ([output](../../experiments/own-last-type/check.txt)). It gets 0.193 against 0.120 for the preprint's count, .0012 for the planned shuffle and .054 for the check after the review. It has one pair less (1,223 and 1,094). Two calls lie at the limit of 0.95 for a sure type (lines 1909 and 2862, 0.9498 to 0.9509), and the usual solver stops a little before the exact answer.
## Losing a comparison

[One type per coda](../../experiments/coherent-dialogues/README.md) found a minimum tail of 1/18 when each answer must keep its type wherever it serves as a predictor. [Omitting one pair at a time](../../experiments/one-row-one-type/README.md) makes .05 attainable in two cases out of 1,095 because another answer can then move. None permits .01. These are limits of the comparison. The verdict above stands.

## Next test
Two whales with tags and known callers, at moments when one of them changes type while the stage of the dive stays the same. Does the other follow more often than it had changed just before? These pairs hold 26 changes in all, and the stage is known for one whale only. An illustration: if 65 in 100 changes go towards the other whale, about 70 independent ones would show it in 80% of tries.

Data: Sharma, Gero, Payne, Gruber, Rus, Torralba and Andreas ([S01](../../SOURCES.md#s01-dominica-dialogues)), Assayag, Gero, Paradise and Diamant ([S19A](../../SOURCES.md#s19a-retagged-deployment)), field recordings by the Dominica Sperm Whale Project. Stage of the dive: @yesetsissenov, [#1632](https://github.com/DenisSergeevitch/whales2human/pull/1632), from Jacobs and others ([S06](../../SOURCES.md#s06-depth-and-posture)). Calls that stand twice: @lemonleks, [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074). The preprint was found for this project by @crimeacs, [#4993](https://github.com/DenisSergeevitch/whales2human/pull/4993).
