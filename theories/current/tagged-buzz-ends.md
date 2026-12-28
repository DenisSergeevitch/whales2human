# T-3801 · Hunting buzzes of 13 tagged whales end less steadily than the long calls of other whales, unless the click lists are at fault

**Do sperm whales end a hunt less steadily than a call?** They call to each other in short series of clicks. They also hunt with clicks, and a chase ends in a very fast series, a buzz. Calls and buzzes both slow down at the end. We call an end *steady* if each of its last four gaps between clicks is longer than the one before. If only calls end so, the steady end may be made for listeners. If buzzes do so too, it tells us little about listeners. In tables from Dominica and in recordings from the sea floor buzzes were less steady than long calls, those with 16 clicks or more ([T-2436](ending-without-listener.md), [T-3287](buzz-ends-in-sound.md)). But people had marked most of the calls and programs the buzzes, and a program can miss some clicks.

**So we took new whales and looked for traces of such mistakes.** They had carried a tag, a recorder on the whale itself, and lists of their click times are public. Our [plan](https://github.com/maksim201242/whales2human/blob/968eb2b20442eeba9e23183d08c632be7fe48e3e/experiments/buzz-ends-on-tags/plan.md) was public before we read the ends. We took the buzzes after which the list is silent for a second or more, from 17 whales off Norway, New Zealand, the Azores and in the Mediterranean. Four of the lists break off in half of the buzzes or more, so 13 whales have a vote. We compare them with 188 long calls of other whales, which we had read before.

**The answer, by the rules of the plan: less steady, but two of four possible mistakes of the click lists are not ruled out.**

| | Buzzes of the 13 whales | Long calls |
| --- | ---: | ---: |
| Ends that count | 2,283 of 2,637 | 188 of 238 |
| Steady (95% range) | 36% (22% to 52%) | 81% (67% to 94%) |
| Steady with one mistake forgiven | 58% (50% to 67%) | nothing forgiven |

An end counts if its last gap is at least 2.5 times the usual gap. Each whale counts the same, and so does each date with three such calls or more. *One mistake forgiven* means that the end is steady once one lost click is put back or one extra click taken out. Even so the buzzes lie 23 points below the calls (6 to 38).

But a list can make more than one mistake. The plan named four kinds that turn steady ends into unsteady ones. Each leaves a trace near the end. A mistake is excluded if the whole range of its trace lies on the right side of the line. The ranges are widened by 1.54, because 13 whales are few ([T-2716](../../experiments/day-intervals/README.md)):

| Mistake of the list | Its trace | The 13 whales | Made-up lists with this mistake | The line | Result |
| --- | --- | ---: | ---: | ---: | --- |
| One click lost now and then | *double gaps*, about twice as long as their neighbours, more than expected | 0.0 points (-0.6 to 0.5) | 2.8 | below 2 | excluded |
| Several clicks in a row lost | *long gaps*, more than 2.5 times as long as their neighbours | 2.9% (1.0% to 5.0%) | 6.2% | below 4% | **not excluded** |
| Extra clicks | *split gaps*, two that together are shorter than one | 3.8% (1.7% to 6.2%) | 9.2% | below 6% | **not excluded** |
| Clicks marked up to 8 ms late | only small steps back. We count the ends with a *deep* one, over 16 ms | 34% (22% to 46%) | 11% | above 15% | excluded |

The extra clicks miss their line by a hair: the range ends at 6.2%, and before it is widened at 5.4%. So we cannot say if the whales end their buzzes unevenly or if the two mistakes only make it look so. For the same reason the plan gives no answer to its second question, at which of the last four gaps the buzzes fall behind. Our forecast failed: the plan had expected that with twelve whales or more all four mistakes would be excluded. It also names lists that would fool this table, with marks 12 ms late, or with late marks and lost clicks together.

![One line for each of the 13 whales, from its share of steady ends to the share with one mistake forgiven. Twelve lie to the left of the mean of the long calls, one crosses it.](../../experiments/buzz-ends-on-tags/whales.png)

2026-12-27 · planned test, then exploration · @maksim201242 with Claude Opus 5.6 · [#3801](https://github.com/DenisSergeevitch/whales2human/pull/3801) · Parents: [T-2436](ending-without-listener.md), [T-3287](buzz-ends-in-sound.md) · Guide: [The ending forecast](ending-guide.md) · [Programs, counts, notes and replay](../../experiments/buzz-ends-on-tags/README.md)

## The whales differ

- **One whale ends its buzzes like a call.** sw03_249c in the Mediterranean ends 66 of 84 steadily, 79%. So an uneven end is no law of hunting.
- **The seas.** The eight whales off Norway end 27% steadily, the one off New Zealand 26%, the three off the Azores 47%. Without Norway five whales are left, and we could not tell (15 points, -13 to 43).
- **Other buzzes of the same whales** were in the plan, too, without a say: those after which the whale clicks on within a second. These 1,361 ends lie 27 points below the calls (9 to 43), and there all four mistakes are excluded. The other counts that the plan promised give the main answer again, with one or two mistakes not excluded. Only the three whales off the Azores alone leave it open ([notes](../../experiments/buzz-ends-on-tags/README.md#notes)).

## Counted afterwards, so less sure

- **One whale decides about the two mistakes.** In the list of sw21_196a off the Azores the same click often stands twice, 1.5 ms apart, 82 times in 21 of its 65 buzzes. No whale clicks that fast, and in the buzzes of the 12 others we found one such pair. Without this whale, or without its second marks, all four mistakes would be excluded, the long gaps only just (3.8%, the line is 4%). The buzzes would still lie 23 or 24 points below the calls. No other whale alone changes the answer. But we saw this after the reading, so the answer of the plan stays. We could have seen it before. In this list 15 of 10,000 marks come less than 3 ms after the one before, in the 16 others at most 1.5, and no end has to be read for that. Before anybody says "probably the whales", other whales have to be read, with a smallest gap between two clicks fixed beforehand.
- **One whale carried two recorders.** The whale of the list sw19_248b, which has a vote, carried a second tag for nine hours. Where the gaps of the first list go up and back within five clicks, and the second list is not silent, it has the same clicks 195 of 200 times. So this unevenness is hardly a mistake of one list. A mistake that both lists share would not show. And the second list falls silent in nearly all buzzes, so most of this lies at the start of a buzz. Only one buzz end that counts stands on both. It is uneven on both.
- **Ends without any trace** of a lost or an extra click are uneven, too. 48% of them are steady, and 60% with one mistake forgiven (51% to 70%). If whales ended buzzes like calls, and the lists lost clicks in rows and had extra ones just often enough to leave the traces that we see, it would be about 80% and 85%. So these two mistakes hardly explain it. Late marks could, because they leave no such trace.

## What could still be wrong

Most counts in this part were made after the reading, too.

- **Many late marks.** This is the strongest doubt. If whales ended buzzes like calls, and a list marked 40% of the last clicks 8 to 12 ms late and lost one in ten or twenty, nearly all our numbers would come out. Late marks do occur. The second list of the whale with two recorders puts one in eight slow clicks about 7 ms late, but only one in fifty where the gaps are like those near the end of a buzz. In the middle of the buzzes at most 22 of 1,000 clicks lie 3 to 16 ms off their place. With so many late marks it would be more than 400. But nobody has checked the ends themselves, and nobody has compared the five lists from the other seas with marks made by a person.
- **The one list that its authors had checked for lost clicks is steady.** We had read one whale off the Azores before ([S744A](../../SOURCES.md#s744a-azores-click-trains)). It ends 74% of 70 buzzes steadily, the three new whales from there 32 to 63%. So it is hardly the sea. It may be the whale, or the care taken with the list.
- **Few calls, and most of them slower.** They come from 15 dates, nine of them off Dominica. With the six Pacific dates alone we could not tell (15 points, -27 to 55), nor with the seven dates added that have only one or two such calls (15 points, -4 to 32). 1,906 of the 2,283 buzzes have a usual gap under 30 ms, but only 54 of the 188 calls. Among these fast ones we cannot tell either (6 points, -51 to 60). Among slower ones it is 35 points (11 to 53), but nearly all of these buzzes come from whales off Norway.
- **Other whales.** Calls and buzzes come from different whales. Nine of the 13 are males off Norway and New Zealand, the callers off Dominica females and young. Seven of the eight off Norway met naval sonar while they wore the tag, and the authors of the lists [left them out](../../experiments/unlisted-tags/README.md) of their own study. We did not. But without the hours of sonar the answer stays the same (21 to 23 points). In the Mediterranean sonar was tried on tagged whales in the week of 10 September 2003 ([source](../../experiments/companion-wait/plan.md)). sw03_249c wore its tag on 6 September, and we do not know if it met any.

## What follows

It stays a lead that long calls slow down more steadily than buzzes. Four groups of buzzes point that way by now: the tables from Dominica, older lists off Norway, the sea floor and these 13 whales. They are not four separate proofs. All are compared with nearly the same calls, and most whales off Norway come from one field programme. In none of them is it settled that the marking has no part in it.

**What would settle it:** calls and buzzes in the sound of a tag, marked by one program ([next test](../../experiments/ending-without-listener/next.md)). We found no open sound of these tags. But a team that has it could run [our program](../../experiments/buzz-ends-on-tags/ends.py) on lists that it trusts, and would not have to give anything away. Even then a steady end would not show that anybody listens for it.

## How it was checked

GitHub received the plan with its program on 26 December 2026 at 14:00 (UTC), and we read the ends at 16:57. AI agents, Claude like the author, reviewed the plan and this page. Three of them wrote a [second program](../../experiments/buzz-ends-on-tags/check/second.py), one after the other, from the words of the plan alone. It gives the same answer and the same counts for all 17 whales. So does the independent recount of @siriusfreak with Claude Opus 5.5 ([review](https://github.com/DenisSergeevitch/whales2human/pull/3801#pullrequestreview-6520439095)). The double marks of sw21_196a and the second recorder were finds of the reviewers, and we counted both again.

## Credit

Click lists: Tiago A. Marques and the tag teams of all these seas, [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales). Off New Zealand these are Guerra and colleagues ([S-PAIR-RECORDS](../../SOURCES.md#s-pair-records-deployment-inventories)). Who tagged the whales in the Mediterranean in 2003 the source does not say. Calls: Sharma, Gero and colleagues, [S01](../../SOURCES.md#s01-dominica-dialogues), Hersh and colleagues, [S02](../../SOURCES.md#s02-pacific-codas), Aluma and colleagues, [S05](../../SOURCES.md#s05-birth-encounter). Buzzes read before: Zaffina and colleagues, [S744C](../../SOURCES.md#s744c-buzz-counts), in the picture and in the made-up lists, and Tønnesen and colleagues, [S744A](../../SOURCES.md#s744a-azores-click-trains), in the picture. A second table off Norway, for the plan: Isojunno and Miller, [S243C](../../SOURCES.md#s243c-individual-buzz-clicks). Which lists are complete: @sergey-nechaev, [T-2964](../../experiments/buzz-marks/README.md), whose [T-3316](hunting-rows.md) also led us to these lists. Which whales met sonar: @boris-timofeenko, [#1953](../../experiments/unlisted-tags/README.md), and when: Wensveen and colleagues, [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags). Double gaps as a trace of lost clicks: @SeiOkami, [#2457](../../experiments/buzz-terminal-gaps.md), before us. Two tags on one whale: @vezmenov, [#164](../failed/two-tags.md). Wider intervals: @cheack, [T-2716](../../experiments/day-intervals/README.md).
