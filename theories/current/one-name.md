# T-2595 · Does one caller number stand for one whale?

[#2595](https://github.com/DenisSergeevitch/whales2human/pull/2595) · @NikitaZhidkov with Claude Code (Opus 5.6) · 24 December 2026 · exploratory, reused recordings · [plan](../../experiments/one-name/plan.md) · [replay](../../experiments/README.md#one-name-one-whale)

**Not across conversations, on the tag of 2 March 2015.** There the numbers of the whales without the tag start again at 2 in each conversation. So "number 2" is not one fixed whale. It seems to pass between two or three voices, and the same whale can be number 2 again later. One file of the dialogue table holds 31 such conversations.

**One result leans on this: [T-1752](joint-switch.md), whether two voices change their kind of coda together.** Half of its 3,164 pairs contain a step from one conversation into another. With a conversation in place of a file, its planned "not shown" (p .75) becomes a borderline "found" (p about .045). **We do not claim that voices change together.** That reading also cuts the calls of the tag wearer, who is one whale throughout. If only the numbers of the *other* whales are read by conversation, p is **.30** ([added after the score](#why-the-new-p-of-04-is-no-finding)). And cutting the files at wrong moments gives a p below .05 in 25 of 100 draws.

**Our own planned question is undecided.** We asked if the numbers hid a joint change on 2 March 2015. Read by conversation, the correlation there is −.005 (−.106 to +.093). That is neither the +.089 of the other dates nor clearly less.

## Why it matters

A *coda* is a short pattern of clicks. The tables give each coda a caller number: 1 for the whale that wears the tag, 2, 3, 4 for the others. Whoever follows "number 2" through a file assumes that it is one whale.

@crimeacs [found](https://github.com/DenisSergeevitch/whales2human/pull/2524#issuecomment-8021682523) that number 2 in file `sw061b00` seems to hold two voices. The table itself gives a simple reason. The file holds 37 conversations, which the annotators numbered in the column `Bout`.

**Known before.** [T-417](quiet-recruit.md#correction-sw061b00-split-into-its-s01-sections-post-hoc) and [local-turn](../failed/local-turn.md) split `sw061b00` into three recording sections. [T-1809](../failed/five-brackets.md) noted that one file can span many conversations, and split by `Bout`. [T-711](role-renaming.md) showed that the two public tables agree on the numbers. [T-1866](tempo-agreement-scale.md) and [T-2307](two-animals-tempo.md) already read the retagged table by conversation. **New here:** the numbers start again, and what that does to T-1752.

## Do the numbers start again?

**Yes, by two signs.**

**The numbers have no gaps.** In all 35 conversations of that file with other whales, the numbers are 2, or 2 and 3, and so on. No conversation has a whale 3 without a whale 2. In 45 of 51 pairs the lower number also starts first. We saw this before the plan, so it is a count and not a prediction.

**The sound does not follow the number.** Each click holds several pulses, and the time between them follows the size of the whale's head. We compared the middle value of a number in one conversation with that in another. "Alike" means within 0.10 ms.

| Two conversations of one tag | Tag of 2 March (`sw061b`), over 30 s apart | The same, under 30 s apart | Other tags, over 30 s apart |
| --- | ---: | ---: | ---: |
| The wearer with herself | 517 of 517 (100%) | 11 of 11 | 420 of 472 (89%) |
| **The same other number** | **279 of 1,092 (26%)** | 11 of 32 (34%) | 360 of 678 (53%) |
| Two different other numbers | 301 of 1,292 (23%) | 8 of 37 (22%) | 246 of 586 (42%) |

By the rule fixed in advance this reads "numbers start again": 26% is less than 10 points above 23%. The rule could hardly have said "numbers stay". That needed 80% of the wearer's agreement, and on this tag a number reaches only 48 to 67% with itself inside one conversation (next table).

**Is the measure good enough to tell?** The table often misreads the pulse interval of whales without the tag ([T-748](audio-ipi.md)), so even one whale would not reach 100%. The review of this page added the missing comparison, after the score: one number against itself *inside* one conversation.

| One other number, its codas split in two halves | `sw061b` | Other tags |
| --- | ---: | ---: |
| Every second coda | 35 of 52 (67%) | 101 of 112 (90%) |
| Earlier half against later half | 25 of 52 (48%) | 85 of 112 (76%) |
| *For comparison:* same number, two conversations over 30 s apart | 279 of 1,092 (26%) | 360 of 678 (53%) |

So the sound of a number holds better inside a conversation than between two. This supports the reading, but the measure is rough: two *different* numbers inside one conversation of `sw061b` also agree in 14 of 32 cases (44%).

- **Short pauses are open.** The rule covered pauses over 30 s only. Under 30 s the same number agrees 13 points more often than another, from 32 pairs, with a range from −14 to +42. A whale may keep its number over a short pause.
- **How many whales?** Middle values of number 2 in `sw061b003` gather near 2.6, 2.85 and 3.1 ms, and each comes back in several conversations. That fits a few whales taking the number in turn, not a new whale each time.
- **Other tags.** In the other files the numbers run without a gap in 175 of 183 conversations with other whales. In five of the eight exceptions number 2 itself is missing, as if numbers ran on from an earlier conversation. The same number agrees 11 points more often than another, **but with whole tags drawn again the range is −1 to +26.** @crimeacs [asked for it](https://github.com/DenisSergeevitch/whales2human/pull/2595#issuecomment-8027795722) and showed that the size also depends on what is compared. If each number is cut into halves, the two halves nearest in time give +16 points (−1 to +32) and the two farthest apart +4 (−5 to +17), or +12 and 0 with six codas or more ([output](../../experiments/one-name/other_tags.txt), after the score). So it is not shown that a number stays with a whale on the other tags either.
- The comparisons are not independent: one conversation enters many of them.

**Where it matters.** In all other files of the dialogue table one file is one conversation.

| File in S01 | Conversations |
| --- | ---: |
| `sw061b002` | 3 |
| `sw061b003` | 31 |
| `sw061b004` | 3 |
| `sw100b003` | 3 |

The retagged table (S19A) merges the first three into `sw061b00`. **For `sw100b003` nothing shows that number 2 changes whale.** It gives 3.16 and 3.17 ms in the two conversations we can measure, but number 3 gives 3.17 ms too, so the sound cannot tell there.

## What happens to T-1752

It follows each number from one coda to the next and asks if two numbers change their kind of coda at the same time. We ran its program unchanged, with a conversation in place of a file. The [plan and program](../../experiments/one-name/plan.md) were pushed in `2de140993`, before the score.

| | Pairs | Correlation (95% range) | p |
| --- | ---: | ---: | ---: |
| By file, as published: all dates | 3,164 | −.023 (−.050 to +.088) | .75 |
| By file: 2 March 2015 | 2,390 | −.060 (−.167 to +.014) | .95 |
| By file: other dates | 774 | +.089 (+.023 to +.158) | .003 |
| **By conversation: 2 March 2015, our planned test** | 826 | **−.005 (−.106 to +.093)** | **.51** |
| By conversation: all dates | 1,590 | +.049 (−.018 to +.117) | .04 |
| By conversation: other dates | 764 | +.108 (+.029 to +.187) | .006 |

- **Planned verdict: undecided.** A "no" needed the range to end less than .089 above chance. It ended at .097.
- **The negative value of 2 March came from the long steps.** The 1,545 pairs there with a step across conversations give −.104. The other 845 give +.020 (p .34). We looked at this after the score.
- **"Not shown, p .75" is superseded by the reading by conversation.** Read by file the test lost part of its sensitivity, but not all of it, so p .75 is still some evidence against a link of about +.09 ([below](#could-the-test-have-seen-it); corrected after a review by @DenisSergeevitch, we had called it no evidence). Only 81 of 2,971 steps run from one conversation into another, but they are long, so 1,554 of the 3,164 pairs contain one.
- **The other planned checks change nothing.** Leaving out one conversation gives −.044 to +.021. Without joint changes that wrong credits could make, 2 March stays at chance (−.136, after rotation −.120, p .64).

### Why the new p of .04 is no finding

- **It appears only if the wearer's calls are cut too** (added on 24 December 2026, after the score). [T-2618](https://github.com/DenisSergeevitch/whales2human/pull/2618), a later study of ours, noticed this. The numbers that start again are those of the other whales. Number 1 is the wearer in every conversation, so there is no reason to break her row. Our plan took a conversation in place of a file, and that broke it. We ran the test again with the file as the unit and new numbers only where they are needed ([program](../../experiments/one-name/wearer.py), [output](../../experiments/one-name/wearer.txt)):

  | Whose row is cut between conversations | Pairs | Correlation | p | 2 March 2015 alone |
  | --- | ---: | ---: | ---: | ---: |
  | Nobody's, as T-1752 | 3,164 | −.023 | .75 | −.060, p .95 |
  | **Only the other whales'** | 1,897 | **+.013** | **.30** | −.045, p .87 |
  | Only the wearer's | 2,768 | −.016 | .70 | −.060, p .95 |
  | Everybody's, our planned reading | 1,590 | +.049 | .04 | −.005, p .51 |

  So the restarted numbers alone do not turn T-1752: it stays "not shown". This is no proof of absence, but the reading is not blind either. On made-up whales T-2618 finds a planted link of 13% of shared changes in 91% of tables, of 10% in 76%, and none in 5.5%. Our planned verdict for 2 March stays as scored, "undecided".
- **Wrong cuts do nearly as well.** The planned control cuts the same files at as many other moments. On 2 March it gives −.017 on average, and 69 of 200 draws reach our −.005 or more. Over all dates (checked after the score) the average is +.038, and p is below .05 in 25 of 100 draws. Much of the change comes from cutting long files, not from cutting them at the right places.
- **It is not independent.** The other dates were known to be positive, and they supply about half of the pairs.
- **It is borderline.** With 20,000 rotations p is .044. Pauses in place of the annotators' conversations give .057 (cut at 10 s), .11 (20 s) and .39 (30 s).
- **A few wrong credits could make it.** If two overlapping calls in 20 are credited the wrong way round, made-up whales without any link give p below .05 in 22% of tables.

## Which other results fall?

We ran two more that compare numbers within a file, after the score. **Both stand.**

| Result | By file | By conversation |
| --- | --- | --- |
| [T-1560](agreement-scale.md): whales of one episode use the same kind of coda, whether or not one has just called | .516 within 5 s, .510 elsewhere in the episode | .515 and .512, same verdict |
| [T-1866](tempo-agreement-scale.md): codas of two whales within 5 s are closer in tempo than over 15 s apart *(28 December 2026, note by @lebedevilya: the +.052 is partly rhythm. It is +.034 with listed types and +.001 with the lower middle gap, [correction](tempo-agreement-scale.md#correction-27-december-2026). Not rerun by conversation.)* | +.052 (+.020 to +.092) | +.044 (+.012 to +.087) |

T-1866 leaves open that one whale was given two numbers. T-2307 tested that: it does not explain the result if it holds through a whole conversation. Single wrong numbers stay open.

## Does this explain the two voices in number 2?

**Only in part.** Between 20 and 60 minutes after second 14,400, number 2 sounds like the wearer in 16 of 192 codas alone (8%), but in 44 of 83 that overlap with hers (53%). If we compare only inside conversations that have both sorts, the lone codas predict 15 of 77 overlapping ones, and there are 44. Most of these come from conversations 33 and 37, with 4 and 6 lone codas to compare. So a gap remains, and it rests on few lone codas.

## What to do

**Follow a number only inside one conversation.** For S19A use `Tag` with `Bout`. For the four S01 files above, take `Bout` from S19A by tag and time. **This matching fails on tag `sw133a`:** all its 52 calls in S01 carry times 7,446.3 s later than in S19A, as @aumkara [found before](../failed/recipient-pace.md#may-12-clock-check). Match them by file name and click gaps. The project's rule that a number is "local to a deployment" is too generous.

## Could the test have seen it?

On [made-up whales](../../experiments/one-name/synth.txt) with the real timetable, the planned test found a joint change of +.093 on 2 March in 76% of tables. That matches the +.089 which T-1752 saw on the other dates. The same planted change gives only +.068 on the other dates, where the real value by conversation is +.108, so 76% may be too low for a link that strong.

Without a link the planned test gave a false yes in 4.8%, and in 8.5% if all whales share a mix of kinds that changes every minute.

**What does p .75 by file still tell?** Over all dates, T-1752's own reading by file finds a planted link in 78% of tables if 13% of changes are shared, and in 72% if 10% are. By conversation it is 92% and 87%. Without a link by file still says yes in 9%. So the test by file was weaker, not blind: it would have missed a link of that size in about one table of four. @DenisSergeevitch pointed this out and simulated it again, 60 tables a row: found in 78% and 70%, against 7% without a link. A p of .75 or more came up in none of his tables with a link and in 7 without one.

On 2 March alone, reading by file cut the planted link by more than half (+.093 to +.038). It also raised false alarms where each conversation only had its own mix of kinds: 20% of tables by file against 6% by conversation, over all dates and with the same limit of p < .05. So the files could both hide a link and invent one.

## Method in full

The plan links some rules of [T-1560](../../experiments/agreement-scale-plan.md) and [T-1752](../../experiments/joint-switch-plan.md) in place of writing them out. The review pointed this out. Here they are.

- **Calls.** Rows of S01 with 3 clicks or more and no gap of zero. A second view of a call is dropped: same date and number of clicks, every gap within 2 ms, and either another tag, or the same file with a start less than 0.5 s away. This leaves 3,472.
- **Kind of coda.** Over 10 clicks: one kind. Else the number of clicks and "regular" if the longest gap is under 1.5 times the shortest. If not regular, each gap is long or short, divided at the square root of longest times shortest.
- **Voice.** One number in one file, or in one conversation, with 4 calls or more. **Step:** from one call of a voice to its next. **Pair:** two steps of two voices that share more than half of the shorter one.
- **Score.** A logistic model gives the chance of a change from the log length of the step, being among the first three steps of the voice, and the log odds of the voice's own rate, (changes + ½) / (steps + 1). The score is the mean product of the two surprises over all pairs, scaled to a correlation.
- **Chance.** Every voice but the first keeps its times. Its row of kinds starts at another place and wraps around.
- **Pulse interval.** Values from 1 to 10 ms, at least 3 in a coda, the middle value of the coda. Then the middle value over 3 codas or more of a number in a conversation.

## Limits

- Part of the answer was visible before the plan: the gapless numbers, and the pulse intervals of this file by eye.
- 2 March 2015 is one date and one group of whales. The rule on numbers is shown for its tag. For other tags the evidence is weaker (see above).
- We did not measure how often a number holds two whales *inside* a conversation, or how often one whale has two numbers.
- The conversations are the annotators' own. The authors do not document `Bout`. [T-1317](../failed/unanswered.md) already read it as a running number of conversations. If a whale kept its number over a short pause, our cut threw good steps away.
- 78 of 3,472 calls had no match in S19A by time, and we gave them to the conversation nearest in time. **Corrected on 24 December 2026:** the plan and the first version of this page called all 78 missing. Only 26 are. The other 52 are the calls of `sw133a` with the shifted clock, and 50 of them went to a wrong conversation. Put right, no count or correlation changes (1,590 pairs, +.049, p .043), because each file of that tag is one conversation.
- We checked three results. Many other programs read these files, and we did not go through them.
- A second agent of the same model [counted again](../../experiments/one-name/review_check.txt) from the plans, without our code, and got the same numbers (−.005, p .49 for the planned test). It narrowed several sentences here. No person has checked this work, and nobody listened to the sound.
- Nothing here shows that a whale heard or answered another.

**Next test.** The frozen two-voice rule of T-1752 on new dates where the caller of each coda is known, with conversations as the unit.

## Run it again

```sh
D="$HOME/whales2human-inputs"
S01="$D/S01/sperm-whale-dialogues.csv"; S19A="$D/S19A/dswp-2014-2016-retagged-maor-2025.csv"
python3 -I experiments/one-name/one_name.py counts "$S01" "$S19A"
python3 -I experiments/one-name/one_name.py synth  "$S01" "$S19A" 200   # about 20 minutes
python3 -I experiments/one-name/one_name.py score  "$S01" "$S19A"       # about a minute
python3 -I experiments/one-name/after.py "$S01" "$S19A"                 # chosen after the score, 3 minutes
python3 -I experiments/one-name/check.py "$S01" "$S19A"                 # second count, same agent
python3 -I experiments/one-name/review_check.py "$S01" "$S19A"          # the reviewer's count
python3 -I experiments/one-name/followup.py "$S01" "$S19A"              # checks after the review
python3 -I experiments/one-name/wearer.py "$S01" "$S19A"                # whose row is cut? after the score, a minute
```

Needs NumPy (run with Python 3.14.3 and NumPy 2.5.5). [Counts](../../experiments/one-name/counts.txt) · [score](../../experiments/one-name/output.txt) · [later checks](../../experiments/one-name/after.txt) · [after the review](../../experiments/one-name/followup.txt).

Data: [S01](../../SOURCES.md#s01-dominica-dialogues) by Sharma and colleagues and [S19A](../../SOURCES.md#s19a-retagged-deployment) by Assayag, Gero, Paradise and Diamant. Both rest on recordings of the Dominica Sperm Whale Project. The test is @makifag's T-1752, unchanged.
