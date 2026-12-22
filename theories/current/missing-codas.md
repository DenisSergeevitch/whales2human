# How many codas do the May 2018 sheets leave out?

T-1647 · owner @yesetsissenov with Claude · [#1647](https://github.com/DenisSergeevitch/whales2human/pull/1647) · exploratory, no plan was public before the count

**In 71 minutes of open tag sound from two days in May 2018, the published sheets, made by a detector and checked by hand, lack about 10% of the codas of 4 to 10 clicks that we can find: 11% by two blind AI judges, 10% by counts against reversed time. By the judges it is 13% on one day and 2% on the other, and no error range can be given from two days. Most are quiet codas of whales other than the wearer. Among codas more than 55 dB above the background about 1% are missing.** Three AI judges checked the finds, all of one kind of model. No person has.

## Limits first

- **Two days that disagree**, three days apart, so one encounter by our 3-day rule. 13% on 20 May, 2% on 23 May. The share describes these recordings. It is not a rate for other years or other tables. Drawing the files again, with overlapping views kept together, gives 4.8 to 16.3%. That shows how uneven the files are. It is not an error range, because files of one day are not independent. We first gave such a range as 95% uncertainty, and that was wrong.
- **The judges are three AI agents of the same kind of model.** They can share a blind spot. Their agreement is not an expert's.
- **Three recordings hold 67% of the misses** (sw140b 27, 28 and 36). Without them the share is 5%.
- **The sheets used by most listener tests are better.** They mark the wearer. Those 19 sheets lack 6%, and 2.3% without sheet 27. The eight sheets with no wearer mark lack 20%.
- **The share leans on the judges.** They accept nearly every find with the 1+1+3 rhythm and about 4 in 10 of the others. A floor that needs no judge is 7%, from that rhythm alone. If only the answer "yes" counts, and not "probable", the share is 9%. The search is nearly deaf below 20 dB, so more may be missing than it finds. We first wrote "at least 11%". That was too strong.
- **The second judge mistyped four answers** and corrected them after opening the key, from notes written before. One concerns a find: "yes" became "probable". The count of accepted finds is 101 either way. [Both versions](../../experiments/missed-codas/answers.csv) are kept.
- **The second judge knew the first estimate** (18%) and that faint codas were said to be missed more often.
- **The clips were chosen because they hold codas.** Long quiet stretches are untested.

This is not a complaint about the sheets. [Gubnitsky and colleagues](../../SOURCES.md#s04-may-recordings) found the 2018 codas with their automatic detector and then verified them by hand. They report 843, and the 30 sheets hold 847 rows. The paper does not say the sheets are complete. We first wrote here that the sheets were made to teach and test a detector. That was wrong.

## What was counted

| | Listed | Missing | Share missing | 20 May | 23 May |
| --- | --- | --- | --- | --- | --- |
| All 30 recordings | 818 | 101 | 11.0% | 12.9% | 2.4% |
| One of each two overlapping views | 786 | 100 | 11.3% | 13.4% | 2.4% |
| Under 25 dB | 0 | 5 | no rate, nothing is listed | | |
| 25 to 40 dB | 18 | 43 | 70% | 73% | 0% (0 of 2) |
| 40 to 55 dB | 175 | 45 | 20% | 22% | 4% |
| Over 55 dB | 625 | 8 | 1.3% | 1.0% | 2.1% |

Loudness is the coda's median click over the local background. "Missing" means found by the search, accepted by the second judge and not in the sheet. Dividing by what the search can recover gives 16%. That step leans on planted codas, so we do not claim it.

The accepted finds have 4 clicks (13), 5 (83), 6 (3) or 7 (2). The [count for each recording](../../experiments/missed-codas/recordings.csv) is public. The time of each find is not, because the S04 folders state no terms for reuse. [One command](../../experiments/README.md#missing-codas) rebuilds the list from the sound.

## How

1. **Search.** Click peaks between 2 and 24 kHz are joined into chains that fit one of 270 rhythms seen on other Dominica recordings. A score weighs fit, evenness of level and spectrum, and stray clicks. Each day is scored with weights learned without that day. The zero cut was chosen after the first cuts did not carry over between days.
2. **Screens.** Echoes of a listed or found coda, doubles of listed clicks and steady click trains are dropped: 14 of 167 finds. 153 remain.
3. **Judge one**, the agent that wrote the search, rated 118 pictures blind. 45 of the 153 finds were among them.
4. **Judge two**, a separate agent, wrote a [rule](../../experiments/missed-codas/judge-rule.txt) first. It then rated 460 pictures with kind and score hidden: all finds, listed codas, near misses, finds in reversed time, empty places and 30 repeats.

**The rule for a coda:** at least four clicks that stand clear of the background. The first and last lie at the marked edges. Neighbours are alike in level and colour. The pattern has an end and is not part of a train. It is not picked from a crowd of similar clicks. It is not an echo.

| Shown to judge two | 20 May | 23 May |
| --- | --- | --- |
| Listed codas accepted | 50 of 50 | 30 of 30 |
| Empty places accepted | 0 of 25 | 0 of 20 |
| Near misses of the search accepted | 12 of 40 | 3 of 40 |
| Finds in reversed time accepted, by the same rules as true finds | 16 of 44 | 0 of 1 |
| **New finds accepted** | **98 of 148** | **4 of 5** |

One accepted find lies on the edges of a listed coda and is not counted, so 101 remain. The judges agree on 40 of the 45 finds both rated (kappa .71). Both accept 31, only the first 1, only the second 4.

## Reversed time

The sound of the clicks played backwards in order should hold no codas, so it shows how often chance makes one. The same search finds 105 there on 20 May and 1 on 23 May. In true order it finds 159 and 8.

That looks bad for 20 May, but the control is not clean. **39 of the 105 are accepted finds read backwards**: they share at least half their clicks. An evenly spaced coda survives reversal. Judge two, blind, accepted 15 of 16 items of that sort and 1 of 29 others. Taking off an error of 1 in 29 lowers the share from 11.0% to 10.8%. Counting alone, without a judge, gives [9.8%](#third-judge-and-counts-without-a-judge-22-december-2026).

The judge also saw 13 reversed groups that the rules for true finds would have thrown out: 11 with a score under zero (none accepted) and 2 dropped by the screens (both accepted). They are left out here. We first counted them, which gave 3 of 42 and 10.6%.

The judges agree poorly on reversed finds (12 of 17, kappa .21), which is one more reason to ask a person.

## Other explanations

- **Echoes.** None of the 101 accepted finds trails a louder copy of itself at one delay of 15 to 600 ms. The check recovered 40 of 40 planted copies.
- **Whales too far away to matter.** Likely for many: where the wearer is marked, 36 of 43 finds are at least 6 dB below its quietest coda. The sheets do list codas of other whales, and we found no rule in the paper that leaves out distant ones. The claim is about the sheet, not about what the tagged whale heard or answered.
- **Two tags, no search and no judge.** On 20 May two pairs of clips overlap. Of 64 codas listed on one tag and heard on the other, 4 have no row there (6%).
- **The other tag as a witness.** Nine faint finds could be looked up on it. All their clicks are there, but judge two had rejected every one. One accepted find is listed in the other tag's sheet.

Marks missing from these sheets were seen before: four loud codas in [#404](https://github.com/DenisSergeevitch/whales2human/pull/404), 39 and 36 faint groups in [#888](https://github.com/DenisSergeevitch/whales2human/pull/888) and [#997](https://github.com/DenisSergeevitch/whales2human/pull/997). New here are the rate by loudness, all 30 recordings, the decoys and the blind judging. Open [#1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) finds whole exchanges missing at the surface in another table, S19A.

## Third judge and counts without a judge (22 December 2026)

A separate agent checked this page with its own click detector, pictures and [rule](../../experiments/missed-codas/judge-3-rule.txt), [fixed](../../experiments/missed-codas/judge-3.sha256) before any picture was drawn. A fresh judge saw only the pictures and these [instructions](../../experiments/missed-codas/judge-3-instructions.txt). The set was the 153 finds, 153 listed codas of like loudness, 153 empty places with a click at both edges, 66 reversed finds that are not accepted codas read backwards (the screens would drop two of them), and 24 repeats.

| | Judge 1 | Judge 2 | Judge 3 |
| --- | --- | --- | --- |
| Finds accepted | 32 of 45 | 102 of 153, 101 counted | 105 of 153, 104 counted |
| Share missing | | 11.0% | 11.3% |
| Only plain "yes" | | 84 finds, 9.3% | 82 finds, 9.1% |
| Listed codas accepted | | 80 of 80 | 150 of 153 |
| Empty places accepted | | 0 of 45 | 2 of 153 |
| Other reversed finds accepted | | 1 of 29 | 5 of 66 |
| Kappa with judge 3 on the finds | .64 (45) | .93 (153) | |

Judges 2 and 3 both accept 100 of the counted finds. All 24 repeats got the same reading. Judge 3 took about four minutes for 549 items, so this is a quick look by the same kind of model, not an expert's opinion. A fixed numerical rule was tried too. It could not tell finds from reversed finds (it took 50 of the 66), so it says nothing.

**Counts without a judge.** After the screens the search has 153 finds in true order and 104 in reversed time. Of those 104, 40 are codas that judge 2 accepted, read backwards. That includes the find on a listed coda, which is a real coda too. The other 64 are the chance level. That leaves 89 finds, or **9.8%**. About 42% of the finds would then be chance, while judge 2 turned down 33%. A judge is still used here to say which reversed finds are real. If all 104 were chance, the share would be 5.7%.

**A floor from one rhythm.** We thought of this after seeing the results. Two slow gaps and then two fast ones (1+1+3) do not survive reversal, so reversed time is a clean chance level for that rhythm and no judge is needed. The search finds it 75 times in true order and 12 times reversed. The surplus of 63 alone is **7.2%** of all codas.

**The judges favour that rhythm.**

| Accepted | 1+1+3 | Other rhythms |
| --- | --- | --- |
| Finds, judge 2 | 74 of 75 | 28 of 78 |
| Finds, judge 3 | 74 of 75 | 31 of 78 |
| Listed codas, judge 3 | 75 of 75 | 75 of 78 |
| Other reversed finds, judge 3 | 0 of 10 | 5 of 56 |

Judge 3 said that it leaned on this rhythm where codas overlap. The listed codas and the reversed finds do not show such a lean. The finds with other rhythms may be mostly chance, or the judges may be too strict with them. A person has to say.

**Also checked, outside the replay.** No find trails a louder copy at any delay from 10 ms to 6 s (one could not be measured, and this check was not tested with planted copies). No find is counted on both tags. The first step of the authors' published detector keeps only the 20 strongest clicks of a window. At its default window of 3 s, 95% of the finds keep at least three quarters of their clicks, so that step does not explain most of the gap. The rest of the detector was not run.

## What it means for pages that use S04

Nothing is recounted here. A page is touched when it reads "no row" as "no coda". Missing calls would mostly blur a real contrast, but they can also bias it if they fall more often into one side.

| Page | Where "no row" matters |
| --- | --- |
| [#124](reply-gap.md) reply gap | The pause before a reply can hold an unlisted coda. |
| [#516](may-own-cycle.md), [#738](own-cycle-2018.md), [#1132](own-cycle-recount.md) own cycle | Time "without another coda" can hold one. |
| [#888](own-cycle-2018-robust.md) faint codas | Added 8 and then 39 faint groups: hazard ratio .68 and .76. |
| [#997](../failed/faint-groups.md) faint groups | Added 36: the shortage weakened from .63 to .72. |
| [#404](../failed/reply-gap-marks.md) wearer's quick replies | Tested loud codas only. Our 1% among loud codas agrees. |
| [#929](catch-up.md), [#949](catch-up-forecast.md) catch-up | The "latest" other coda may not be the latest. |
| [#901](../failed/who-adjusts.md) who adjusts | Same cue, same gap. |
| [#959](../failed/matched-wearer.md) matched replies | An unlisted coda can come between cue and answer. |
| [#1232](wrong-labels.md), [#1059](../failed/audio-caller-check.md) wrong labels | Test labels of listed codas, not missing ones. |
| [#493](may-join.md), [#737](may-wearer-join.md) joining | Joined starts can be unlisted, and so can starts in the comparison time. |
| [#865](lead-placebo.md), [#889](content-match.md), [#1239](ten-second-total.md) joining checks | Same starts, same gap. |
| [#1085](../failed/coda-end.md), [#1099](../failed/last-round.md) last round | The round before may be incomplete. |
| [#19](return-clock.md), [#466](end-warning.md), [#543](../failed/onset.md) wearer returns | Time since "the other voice" may be too long. |

Pages that use only the clicks inside listed codas, such as pulse shape or the last gap, are not touched.

For new tests: use the sheets that mark the wearer, leave out sheet 27, and take only codas over 55 dB as cues.

## What would settle it

**A person who marks codas, rating the 53 accepted finds at 40 dB or louder.** The program writes that sheet: the 53 finds mixed with 53 listed codas of like loudness, in random order, with the key in a separate file. It takes the recording and the start and end of each item, and asks for yes or no.

| Finds the person accepts | Missing among codas of 40 dB or louder | Reading |
| --- | --- | --- |
| 53 | 6.2% | The judges were right. |
| 40 or more | 4.8% or more | The claim stands. |
| 27 to 39 | 3.3 to 4.7% | Smaller gap, rewrite the claim. |
| Under 27 | under 3.3% | The judges cannot be trusted. Withdraw the claim. |

**Give the results separately for 1+1+3 and for the rest.** Of the 53 finds, 38 have that rhythm and 15 do not. The key marks it.

If the person rejects more than 5 of the 53 listed codas, the task was too hard to read from the sound, and nothing is settled.

[Replay](../../experiments/README.md#missing-codas) · [Expected output](../../experiments/missed-codas/output.txt) · [Third judge](../../experiments/missed-codas/output-judge3.txt)
