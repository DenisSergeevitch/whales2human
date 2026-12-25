# Plan · Does one caller number stand for one whale, and which result falls if it does not?

Frozen on 24 December 2026, before any kind of coda was compared by conversation. Owner @NikitaZhidkov with Claude Code (Opus 5.6). Exploratory: every recording was used before.

## Question

A *coda* is a short pattern of clicks. The tables of the Dominica tags give each coda a caller number: 1 for the whale that wears the tag, 2, 3, 4 for the others. Many results here take "number 2 in one file" for one whale.

@crimeacs [found](https://github.com/DenisSergeevitch/whales2human/pull/2524#issuecomment-8021682523) that number 2 in file `sw061b00` (2 March 2015) seems to hold two voices. While counting, we saw a simple reason. That file holds **37 separate conversations**, and the numbers seem to start again at 2 in each one.

So we ask two things:

1. Do the numbers start again in each conversation?
2. If each conversation gets its own numbers, does [T-1752](../../theories/current/joint-switch.md) still say that two voices are "not shown" to change their kind of coda together?

**Why T-1752.** It needs to know who called more than any other result we screened. It follows each number from one coda to the next, asks if the kind of coda changed, and compares two numbers. A number that passes from one whale to another makes a change that no whale made. One date, 2 March 2015, supplies 2,390 of its 3,164 pairs, 1,983 of them from one file with 31 conversations. That date gave −.060. The twelve other dates gave +.089.

**Closest results.** T-1752 (all its encounters are shared), and [T-2524](https://github.com/DenisSergeevitch/whales2human/pull/2524), where the mixed number was found. [T-417](../../theories/current/quiet-recruit.md) already saw that S19A's `sw061b00` pools three files of S01, and [T-711](../../theories/current/role-renaming.md) that the two tables agree on the numbers. Several pages warn that numbers are "local". None says at what point they start again, and T-1752 did not use the conversations.

## Two explanations of the odd date

- **Names.** The numbers were read across conversations. This planted false changes and hid the real ones. Read by conversation, 2 March should look like the other dates, near +.089.
- **The date.** The whales of 2 March did not change together. Read by conversation, the correlation should stay near 0.

## Data

- S01 `sperm-whale-dialogues.csv`, SHA-256 `1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2`. Calls, kinds and removal of double views: `load` of [agreement_scale.py](../agreement_scale.py), as in T-1752.
- S19A `dswp-2014-2016-retagged-maor-2025.csv`, SHA-256 `17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`. Its column `Bout` numbers the conversations of a tag.

**Conversation of a call:** the `Bout` of the S19A row of the same tag within 2 ms in time (same number of clicks first, if there are two). 78 of 3,472 calls have no such row. They go to the conversation of that tag that is nearest in time. The caller number agrees in all other calls.

## What we saw before this plan

- The published numbers of T-1752, also by date.
- The pulse intervals (see below) of every conversation of `sw061b00`, by eye. They suggested the question.
- All of [counts.txt](counts.txt). In all 37 conversations of `sw061b00` the numbers of the other whales are 2, 3, ... without a gap. If numbers were whales, whale 2 would have to be in every conversation of three hours, and whale 4 never without whale 3. The lower number starts first in 45 of 51 pairs. So question 1 is nearly answered by the count, and we do not present it as a prediction.
- **No** kind of coda compared between voices with conversations as units.

| | Voices | Steps | Pairs | Pairs on 2 March |
| --- | ---: | ---: | ---: | ---: |
| By file name, as T-1752 | 245 | 2,971 | 3,164 | 2,390 in 13 files |
| By conversation | 302 | 2,866 | 1,590 | 826 in 31 conversations |

81 steps run from one conversation into another. They are long, so each one overlaps many short steps. **1,554 of the 3,164 pairs contain such a step.** Only four files are concerned: `sw061b002`, `sw061b003`, `sw061b004` and `sw100b003`.

## Part 1 · Numbers against pulse intervals

Each click holds several pulses. The time between them, the pulse interval, follows the size of the whale's head. Take the median of each number in each conversation with 3 codas or more. Compare two conversations of one tag: the same number, and two different numbers of whales without the tag. Report the share within 0.10 ms, for pauses under and over 30 s, and the wearer with herself.

Reading, for `sw061b` and pauses over 30 s: "numbers start again" if the same number agrees less than 10 points more often than different numbers. "Numbers stay" if it agrees at least 80% as often as the wearer does with herself. Else undecided.

## Part 2 · The test

The program of T-1752, unchanged: steps, pairs, model, rotation. The only change is that an episode is a conversation and not a file. The model is fitted to all dates. Chance: each voice but the first of a conversation starts its row of kinds at another place, 2,000 times, seed 1. Range: conversations drawn again, 4,000 times.

**Verdict, for 2 March 2015 alone**, where *x* is the correlation, *c* its mean after rotation, *hi* the upper end of the 95% range:

- **Names hid it:** one-sided p < .04 and x − c at least .0445, half of the +.089 on the other dates.
- **Names are not the reason:** p at least .04 and hi − c below .089.
- **Undecided:** anything else.

We also report the planned test of T-1752 over all dates by conversation (p < .05). It is not an independent answer, because about half of its pairs are from the other dates, whose +.089 was known.

## Controls

- **As many cuts elsewhere.** The same number of cuts in the same files, but turned to other moments, 200 times. If any cutting raises the correlation, this does too.
- **Wrong credits.** Two calls credited the wrong way round make both voices change at once. We repeat the test without joint changes where both arrive at one kind or one takes up what the other has just left. A yes that fails here (p at least .05) is reported as open to wrong credits.
- Each conversation left out in turn, and every conversation listed.

## Can the test see it?

[Made-up tables](synth.txt) on the real timetable of all conversations, 200 of each sort, 400 of the first. "Real habits": each voice gets a stretch of kinds from a voice of another conversation. "Shared": when a voice changes, the others change at their next call.

| Made-up whales | Correlation, 2 March | Names hid it | Not the reason | Undecided | Correlation if read by file name |
| --- | ---: | ---: | ---: | ---: | ---: |
| No link, real habits | −.001 | **4.8%** | 61% | 34% | +.005 |
| No link, one mix of kinds in a conversation | +.001 | 3.5% | 63% | 34% | +.021 |
| No link, a mix that changes every 60 s | +.013 | 8.5% | 54% | 38% | +.024 |
| 10% of changes shared | +.084 | 66% | 7% | 27% | +.034 |
| **13% shared, about as strong as on the other dates** | +.093 | **76%** | 7% | 17% | +.038 |
| Real habits, 30% shared | +.183 | 100% | 0% | 0% | +.078 |
| *Artefact:* 5% of overlapping pairs credited crosswise | +.021 | 7% | 42% | 51% | +.007 |
| *Artefact:* 20% credited crosswise | +.053 | 30% | 18% | 52% | +.022 |

Three things follow. Reading by file name cuts a real link by more than half. It also gives false alarms where there is none: 20% with one mix of kinds in a conversation, against 4%. And a "yes" cannot exclude many wrong credits.

An earlier version asked p < .05 and gave 7.5% false yeses in 200 tables. We lowered it to .04 before this plan. We also changed the "not the reason" limit from .0445 to .089, because the first was reached in only 24% of tables without a link. Both changes were made on made-up tables.

**Changing together later than at once:** T-1752 already gave the values for the other voice's step 1, 2 or 3 places away. We repeat them for 2 March if the verdict is yes.

## What this cannot show

- One date and one group of whales. A yes would remove an objection to the lead of T-1752. It would not confirm it.
- The conversations are those of the annotators. If one whale keeps its number over a short pause, our cut throws good steps away.
- A number can still hold two whales inside a conversation. We do not test that here.
- Nothing about hearing or intent.

## Note added before the score

Two of the 37 conversations of `sw061b00` (57 and 58) list only the wearer. So the numbers of the other whales run without a gap in all **35** conversations that have any, and number 2 is in all 35. The count above says 37 because an empty list has no gap. The program is unchanged.

## Note added after the review (24 December 2026)

"78 of 3,472 calls have no such row" holds for the match by time, but only 26 calls are missing from S19A. The other 52 are all the calls of tag `sw133a`. S01 gives their times 7,446.3 s later. 50 of them went to a wrong conversation of that tag. No count or score changes, see [followup.txt](followup.txt) and part F of [review_check.txt](review_check.txt). The text above and the program stay as they were scored.
