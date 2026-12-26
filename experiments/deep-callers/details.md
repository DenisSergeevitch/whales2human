# Details: are deep callers on the move?

What stands behind the [page](../../theories/current/deep-callers.md) and would make it too long, word for word as it stood there until 26 December 2026. @Tenischev with Claude Code (Claude Opus 5.6), [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994). [Plan](plan.md) · [Replay](../README.md#are-deep-callers-on-the-move-in-the-pacific)

**The second arrival** comes most likely off the sea surface. On average these echoes do come from the surface ([T-2891](../../discoveries/echo-and-waves.md)). For a single one it is still open ([T-2800](../../theories/current/echo-direction.md)).

## Where every call went

Seven deployments, 1,770 calls, 57 encounters on 58 dates between October 2019 and July 2024. The five biggest encounters hold 1,031 of the calls.

**How to read the table.** Each line takes away the calls that cannot answer the question, and says why. The last line is what is left.

| What became of the call | Calls | In plain words |
| --- | ---: | --- |
| other clicks hide more than half of the time after it | 100 | An echo could be there, we could not see it |
| other sound right before its clicks is as loud as an echo would be | 685 | An echo would drown, mostly between the clicks of other whales |
| no echo heard | 776 | The whale is near the surface or too far away |
| echo before 100 ms | 150 | At least 16 m deep. It may be deeper than 75 m, but we do not know |
| **echo at 100 ms or later** | **59** | **At least 75 m deep.** All from Pearl and Hermes Reef, 16 encounters |

And the 59:

| What became of the deep caller | Calls | up | level | down |
| --- | ---: | ---: | ---: | ---: |
| its way is not beyond doubt | 30 | | | |
| the eye did not take it for a call | 5 | 0 | 3 | 2 |
| five other calls of its encounter came before it by lot | 2 | 1 | 1 | 0 |
| another call of its encounter has the vote by lot | 13 | 1 | 10 | 2 |
| **it votes** | **9** | **1** | **5** | **3** |

Every one of the 59 is a row with its delay, its way and its reason in [every-deep-caller.csv](every-deep-caller.csv), and every one of the 1,770 in [every-call.csv](every-call.csv).

## 1. Are deep callers on the move?

**By the plan: undecided.** 4 of 9 votes are on the move, 1 up and 3 down, 44% (14 to 79%). If callers did as hunting whales at the same depth it would be 2.4, and chance gives 4 or more in 21 of 100 tries ([output](move.txt)).

**All calls together look like hunting whales,** however we cut them:

| Which calls | Callers on the move | Hunting whales on the move |
| --- | ---: | ---: |
| way beyond doubt | 8 of 24 (33%) | 105 of 306 (34%) |
| the same with the 5 that the eye struck out, so nothing is left out | 10 of 29 (34%) | 105 of 306 (34%) |
| the softer rule for the way (E) | 8 of 27 (30%) | 143 of 400 (36%) |
| without the encounter, or day, with the most of them | 6 of 18 (33%) | 88 of 256 (34%) |
| one encounter after the other left out | 24 to 42% | |

With time turned round, where no echo can be, 5 calls seem to have a late echo, and none of these gets a way.

**So is it a no?** Not by our rule, and not for sure. If 84% of deep callers were on the move here too, as we had it in the Gulf, 4 or fewer of 9 votes would come in fewer than 1 of 100 tries. If two of three were, in 14. And the two seas themselves differ by 9 of 10 encounters against 4 of 9, which chance does in 6 of 100 tries (p = .057). All of this was worked out after the count ([aside.txt](aside.txt)).

### The heap of level callers

16 of the 24 calls lie in the grey band. They come from five encounters, and 10 of them belong to three exchanges, in which call follows call from one depth:

| Exchange | Calls | Echo after | |
| --- | ---: | ---: | --- |
| 3 June 2020, 05:58 | 4 in 72 s | 224 to 227 ms | A fifth call among them, at 217 ms, has no way beyond doubt |
| 15 March 2024, 15:17 | 4 in 111 s | 155 to 165 ms | Two pairs, 2 and 3 s apart |
| 7 June 2020, 21:46 | 2 in 9 s | 143 ms | |

So each exchange is one whale that calls several times, or two or three side by side. It is not 10 whales that swim level each for itself. This is why an encounter has one vote, whatever it holds. The other 6 level calls stand alone.

**Whales do call at depth while they swim level.** Off Dominica none of 604 marked calls on 13 tags was of that kind, and it stayed open whether such calls are rare or were only not marked ([T-362](../../theories/current/deep-rise.md)). Here are 16, if the line behind each call is the caller's own.

### Why might the Gulf be different?

- **In the Gulf we could read few.** The best line behind a caller scores 5.0 there in the middle and 9.4 here. The rule asks for 6. So 80 of the 96 deep callers of the Gulf had no way beyond doubt, here 30 of 59. Its 15 of 16 rest on one caller in six.
- **One of its 15 may swim level.** The maintainer compared the Gulf's table with the sound ([review of T-2871](https://github.com/DenisSergeevitch/whales2human/pull/2871#pullrequestreview-6509610835)). The caller at 1,920 s of `20190117_041506` looks level to them, 0 to .1 ms a second, where we have .3. We looked again ([picture](gulf-again.png), [numbers](gulf_again.txt)): our line joins an echo near 143 ms before the call and one near 163 ms after it. That can be one whale on its way down or two that swim level. If it is level, it is 14 of 16 there.
- **It is not the yardstick.** Hunting whales swim level equally often in both seas, 35% and 34% are on the move.
- **A whale on its way is not heard better.** The echoes of hunting whales are about equally loud on the way up, down and level, here as there ([output](on_the_move.txt)).
- **Calls that we miss would make the difference bigger.** A caller that hunts on hides between its own clicks. If pauses under .6 s were as common as those a little longer, 30% of such calls would be missed. If level whales made all of them, 24% of the callers here would be on the move ([pause.txt](pause.txt)).
- **Or the whales differ,** or the lead was chance. This test cannot tell.

## 2. Does a fast call mark the way down?

A call is fast if its first five clicks take less than half a second. Off Dominica 98% of such calls below 10 m came from a sinking whale, and 17% of the slower ones ([T-1947](../../theories/current/way-down.md)).

- **The first rule says no tie.** Of the callers whose way we know, at most five of each kind from an encounter, 9 of 49 fast ones go down (18%, 8 to 31%) and 7 of 45 slower ones (16%, 7 to 26%), in 18 encounters each. No difference is detected: +3 points, 90% limits −9 to +14. Without the encounter with the most of them it is 9 of 44 and 7 of 40.
- **The second rule stays open.** One vote of each kind from each encounter, with an echo or without. None of 35 fast callers is seen going down, and 3 of 38 slower ones. But this test notices only 23 of 100 dives, for most callers have no echo that we can read. So up to 74% of the fast ones could still go down, where the line was 67%. With the echoes as the eye sees them it is at most 52%, and that would be a no.

Both had to agree, by the program and by the eye. So: undecided. Nothing in it points to yes.

## 3. Do whales leave the surface after a call?

We take the clearest call of each encounter, look for lines of echoes that begin at the surface and sink, and count those that begin in the quarter hour after the call. A forecast says how many there would be anyway, from the echoes before that quarter hour.

- **7 whales leave where 3.2 were forecast,** in 5 of 34 encounters. p is .078 against moments drawn by lot from the same encounters, .014 against moments before the call only, .042 if whales leave one by one. By eye there are 18 lines after the calls and 7 after other moments (p = .049) ([output](depart.txt)).
- **3 of the 7 leave in one encounter,** on 14 October 2019, 3.8, 6.4 and 10.8 minutes after the call. Without it 4 leave where 3.1 were forecast, 1.3 times. The others leave after 1.6, 9.0, 9.4 and 10.3 minutes.
- **6 to 12 minutes after the call** the Gulf had 16 of its 26. Here it is 5 of 7, where 1.6 are expected by lot (p = .015 and .006). By the plan this has no vote, because the first part did not hold.
- **With the finder mended 9 whales leave where 2.9 were forecast.** The answer stays "undecided". [Why it moves, and what the eye says to it](#read-again-with-the-finder-mended).
- **The test was too small.** The plan asked for 40 encounters, 34 have whole sound. For the third p alone 8 whales would have been needed. If calls did here what they seem to do in the Gulf, 8 or more come in only 1 of 3 tries.

## A second round off American Samoa: no call to count

**The finder of calls does not work there.** `amsam_a_01` gave 2,202 "calls" in 259 encounters, more than the seven other recorders together. So the first two questions got a second round there, with [a plan](plan-samoa.md) that was public before anyone looked at an echo, a way or a picture. Then came the blind look: every call that could have counted, and 22 without an echo beside them. **The eye took none of the 112 for a call.** In the first round it had struck out 40 of 207.

| What the picture shows | Pictures | In plain words |
| --- | ---: | --- |
| a piece of a train | 86 | Evenly spaced clicks, about seven a second, go on before and after the marked ones. The program had left some out, because they are weaker or of another shape |
| clicks of several animals | 15 | No order that the eye could find |
| noise of the recorder | 11 | For a while the recorder wrote numbers at full scale |

![Eight pictures of clicks. On the left four calls of round one with silence or other clicks around them, on the right four of American Samoa: two evenly spaced trains, clicks of several animals, noise at full scale](samoa/examples.png)

*Drawn by lot: four that were taken for a call in round one, and of round two, two trains and one each of the other kinds. All 112 are in [samoa/](samoa/) as the agent saw them (`first-*.png` and `second-01.png`), with [the word](samoa/whole-looks.csv) and [the reason](samoa/reasons.csv) for each.*

So there is no vote, and [the count](samoa/samoa.txt) says "undecided, too few votes" and "open". It adds nothing for or against the first round. We do not know which animal makes these trains. A sperm whale that hunts clicks once or twice a second. **For whoever uses our finder:** a call must stand alone among *all* clicks around it, not only among those of its shape and loudness. Without a look at pictures its counts mean nothing at a new place.

## Read again with the finder mended

*Added on 26 December 2026 after a [review by the maintainer](https://github.com/DenisSergeevitch/whales2human/pull/2994#pullrequestreview-6514379799). The numbers above stay as they were counted first. All three answers stay "undecided", but the third count moves a good way.*

**The fault.** Our call finder adds up the energy of the sound in 32 bits. After a very loud moment an error of rounding stays in the sum, and the finder reads the noise too low or too high until the piece of four minutes ends. @GusevV1987 [saw it](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069) in a call of T-2975 that comes from this list.

**What we had claimed.** We had read the 696 pieces with a call once more and looked at the 11 calls that fall out. From this the page said that every count stays the same. That was more than we knew. Nobody had looked at the 13 calls that came in, the 3,737 other pieces had not been read again, and neither had the sound of the third count.

**What we did now.** All 4,433 pieces went through the mended finder ([mended.py](mended.py)), and so did the two hours and twenty minutes around each of the 44 encounters of the third count. Everything after it was made anew: the list of calls, the echoes, the ways, the hunting whales beside them. Rules and programs are the same, and so is every word of the eye that was there. Two calls and one encounter had no word yet and got one (below).

**What falls out and what comes in** ([every one of them](mended-calls.csv), [output](mended/compare.txt)). 1,759 of the 1,770 calls stay. 11 fall out, and 16 come in, 3 of these from pieces that had no call before.

- **Of the 16 that come in none has an echo.** 15 cannot be read, because other sound right before their clicks is as loud as an echo would be. One can be read, and no echo is there (`20240309_211230@158.9090`). 15 of the 16 are less than 1 dB over the edge of 24 dB.
- **Of the 11 that fall out none is a deep caller and none had a vote.**
- **Of those that stay 11 get another word,** because the noise around them is read otherwise: three can be read now, four no longer, and four cannot be read for another reason than before. One of them gets an echo at 32 ms, one loses an echo at 24 ms.
- **The 59 deep callers are the same 59.**

**How to read the table.** Each row is a number of this page, first as it was counted by the plan, then from the new reading. The last column says what the plan makes of the new number.

| What we count | First count | Finder mended | By the rules of the plan |
| --- | ---: | ---: | --- |
| calls, and calls that can be read | 1,770 and 985 | 1,775 and 983 | |
| **1. votes of deep callers on the move** | **4 of 9**, p = .21 | **4 of 9**, p = .19 | undecided, the same nine calls with the same ways |
| all deep callers whose way is beyond doubt | 8 of 24 | 8 of 23 | no vote |
| hunting whales at the same depth | 105 of 306 | 100 of 299 | no vote |
| **2. fast callers that go down** | **9 of 49** | **9 of 48** | no tie, as before |
| slower callers that go down | 7 of 45 | 8 of 45 | |
| difference | +3 (−9 to +14) | +1 (−12 to +14) | |
| votes seen going down, fast and slower | 0 of 35 and 3 of 38 | 0 of 35 and 4 of 38 | open, as before: up to 75% of the fast ones could go down, where it was 74% |
| **3. whales that leave after a call** | **7**, forecast 3.2 | **9**, forecast 2.9 | |
| the three p | .078, .014, .042 | .022, .0034, .0028 | .025 asked: passed now |
| lines by eye, after the calls and after other moments | 18 and 7, p = .049 | 18 and 9, p = .11 | .05 asked: not passed now |
| encounters with whole sound | 34 | 35 | 40 asked: too few |
| **what the plan says to the third question** | **undecided** | **undecided** | |
| whales that leave 6 to 12 minutes after the call, and by lot | 5 and 1.6 | 6 and 1.8 | no vote ([output](mended/depart.txt)) |

**Why 7 become 9.** Two whales come in, and each of them stands on little:

- **One passes by a hair.** `20200607_203115@958.0954` has a second whale now, 5.6 minutes after the call. Its line was there before. In its third minute it scored 4.7, now 5.01, and the rule asks for 5.
- **One was kept out by our own fault.** `20200623_024615@1466.2132` did not count, because of a gap of ten seconds one minute after the call. There is no gap. The old reading has clicks 166 dB above the noise there, which cannot be, and silence right after them. The program finds a whale 7.0 minutes after this call.
- **Take one of them away,** and the first of the three p is above the mark again (.045 or .028).
- **The fault itself was small.** In the 35 encounters it touched one part in 400 of the sound: five of them had moments with clicks of more than 170 dB. That this moves the count from 7 to 9 shows how little a count of 7 can carry, and one of 9 too.

**What the eye says to the new encounter.** Its two pictures had no word. We drew all 70 pictures again from the new sound, took the two sheets of six that hold these two, without knowing which ones they were, and wrote the lines of all 12 down before the key was opened ([picture 41 and five more](mended/look/lines-07.png), [picture 64 and five more](mended/look/lines-11.png), [words and key](mended/look/)). After the call the eye sees no whale that leaves the surface. The line that the program follows there comes up to an echo of 100 ms, turns and goes down again. That is a whale at 75 m or deeper that never came up. At the other moment, 21 minutes before the call, the eye sees two whales leave. So here it goes against the program. Eight of the other ten pictures had a word from the first look. Five got the same number again, three one line more or less. The first words count. The look was not fully blind, for the agent had read by then after how many minutes the program finds its whales.

**The third count among fair moments.** A whale that has just come up breathes for some ten minutes and then dives, with or without a call. So the plan wanted this count once more among moments with the same time since a whale was last heard to come up, without a vote. The page lacked it until now ([since.py](since.py)). Within three minutes of that time 5 whales leave where 1.5 are expected by lot, p = .006 ([first count](since.txt)), and with the finder mended 6 where 2.3 are, p = .008 ([output](mended/since.txt)). But where a whale *was* heard to come up nothing is left of it: 1 where .7 are expected, then 2 where 1.3 are. The surplus comes from the 12 encounters in which no whale was heard to come up, and there we do not know when one did.

**One slower call changes its way,** `20230603_020230@1941.6040`, from up to down. It has two lines that score nearly alike. Before, the best one of a whale that comes up reached the 6 that the rule asks for, now the best one of a whale that goes down does (6.2).

**A new look at two calls.** Two calls were drawn by lot that had no word of the eye yet. We mixed them by lot with 22 that had one and looked again without the key: one is a call, the other is not. Of the 22 old words 18 came out the same. So for about one call in five the eye could say the other word.

**What was not repeated.** The first look into every file, four pieces of 18 seconds each, chose the pieces and ran with the old sum. A call that it passed over is still missing. The second programs of the first two questions hear with an ear of their own, which adds up in 64 bits. On the new list they say what they said before: 4 of 9 votes, p = .19 ([output](mended/recount_move.txt)), and 7 of 49 fast and 4 of 38 slower callers going down ([output](mended/recount_second.txt)). The second program of the third question takes the levels of the first one. It finds the same whales, 9 where 2.9 are forecast ([output](mended/recount_depart.txt)).

## How it was checked

- **Plan first.** Public at 06:05 UTC on 25 December 2026, before any recording of the test was opened. The third question came at 07:23, still before that, and was changed at 13:06 after two notes of @solucas1. The words of the blind look went online at 14:41 and 14:54, the counts came after them. All changes are dated notes in the [plan](plan.md).
- **Second programs,** written from the plan and not from the first ones. They read the sound again. The first count has 4 of 9 votes again (p = .21, [output](recount_move.txt)). The second has 6 of 48 fast and 4 of 38 slower ones going down, undecided ([output](recount_second.txt)). The third has 7 against 3.2 (p = .078, .013 and .042, [output](recount_depart.txt)). Of the 1,770 calls 1,591 are of the same kind for both, 177 are no call for the second.
- **The same programs on the calls of the Gulf** give what stands on that page.
- **Counted by somebody else.** @siriusfreak ran our programs again on the tables here and made two counts of their own, without the sound ([review](https://github.com/DenisSergeevitch/whales2human/pull/2994#pullrequestreview-6508928197)). All numbers came out again, and the three verdicts stand. One output was four lines behind its program, [move.txt](move.txt) has them now. Whose echo it is, a count of tables cannot say.
- **Three recordings weigh most:** `PHR_B_13_200603_054500`, `PHR_B_13_200623_024615` and `PHR_B_16_240315_144230` hold 12 of the 24 deep callers and three of the nine votes. Whoever wants to hold an echo against the sound should begin there. Their SHA-256, like that of all 382 recordings around the calls, is in [recordings.csv](recordings.csv), and `recordings.py NAME` reads a recording and compares it.
- **Read again from the sound by somebody else.** @GusevV1987 took these three recordings, wrote a program of their own from the rules of our plan, and drew a plain picture without any finder of clicks ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2994#issuecomment-8072775846)). All 12 deep callers get the same word as here, with delays within .3 ms after a constant .96 ms (our table names the middle of a window of 1.92 ms, the plan its start). **It does not settle whose echo it is.** With the call itself cut out, our line is the best one for 4 of the 12, for the other 8 another line is as good or better. Nobody has read the other 12 again. Below 100 ms the two programs give the same way for 6 of 9 calls, and none of the other three goes down for either.
- **The look is not sure of itself.** After the counts we looked at five more pictures of deep callers, so that all 59 have a word. One of them had a word already, "call". This time the agent wrote "not", without knowing. It has no vote.

## What speaks against it

- **Whose line is it?** The call's own echo gives the depth. The way comes from all clicks at that delay within 45 seconds, and some may belong to another whale at the same depth. Then callers would look like the others, and a difference would be hidden.
- **One reef.** All deep callers come from three deployments at Pearl and Hermes Reef. The same whales may be in more than one of them. At Kona we have 64 calls and none with a late echo.
- **Nine votes.** The plan had reckoned with 12, and with 9 the word "no" needs 2 or fewer on the move.
- **One recorder rests, and we saw it late.** The plan says that these recorders make no pauses. `hawaii_k_33` does. A file is 30 pieces of 75 seconds put together, and between them this recorder rested 4 to 29 times in every file with a call, mostly for 14 seconds to two minutes. The sound shows no trace of it, only the head of the file knows when each piece began. At first we took a file for one piece. So the times of 40 of the 41 calls there were off, by up to 15 minutes, and one of the 41 is no call but two bits of sound with a rest between them (`20201016_043044@899.4768`, it has no vote). [rests.py](rests.py) read the head of every recording with a call, [the other four with calls do not rest](rests.txt), and the [table of calls](whole.csv) has the right times now. With them every count comes out the same, for this recorder has no late echo, and none of its encounters was in the third count. (Its sound has holes there. In the tables of that count its nine encounters stand with minutes that are not right, and nothing uses them.)
- **A fault of our call finder.** It adds up the energy of the sound in 32 bits, and after a very loud moment it can read the noise too low or too high until the piece of four minutes ends. With the fault mended the first two counts hardly move. The third goes from 7 whales to 9 and stays undecided. [Everything that changed](#read-again-with-the-finder-mended).
- **A gap that was none.** We had written that a gap of ten seconds, one minute after the call, takes one encounter at Pearl and Hermes out of the third count. The gap came from the same fault. In the new reading the encounter counts.

## What was left out, and why

- **American Samoa, and here we departed from the plan.** Rule 4 lets us read until 18:00 UTC. We stopped `amsam_a_01` at 13:47, when its computing time was over, with 10,500 of 11,523 files done, and opened the counts at 14:41 without it. This page then said "by rule 4". That was wrong, as the maintainer saw ([review](https://github.com/DenisSergeevitch/whales2human/pull/2994#pullrequestreview-6509127356)). At 16:50 we read on, and at 17:38 the first pass was through: 2,202 calls in 259 encounters, as we thought then. The second pass, every minute around them, could not end before 18:00. So now the rule does drop it, and the counts above stay those of seven recorders. American Samoa got a second round of its own, [see above](#a-second-round-off-american-samoa-no-call-to-count).
- **Two recorders at Kona have no call,** `hawaii_k_31` and `hawaii_k_32`. 744 of the 5,573 files of the first hold no sound at all, 17 November 2019 to 25 January 2020.
- **13 encounters have no call for the third count,** because none of theirs is readable and a call for the eye.

## Next

- **More nights at the same reef.** The archive has five older deployments of this recorder at full quality, `phr_b_08` to `phr_b_12`. We know some of their calls from copies at 10 kHz ([T-2639](../../theories/current/pacific-fast-start.md)), but nobody has asked them this. They rest for 76 to 85% of the time, so the first question can be asked there, but not the third. The rules and programs can stay as they are. With ten more votes a share like that of hunting whales would give a clear no in 84 of 100 tries.
- **One question about the surface, not three:** do whales leave 6 to 12 minutes after a call? Two seas point the same way, and neither is enough. @siriusfreak would do this next too, on new nights at the same reef, and with somebody else who listens whose echo it is.
- **One whale or two?** Four calls in 72 seconds from one depth can come from one whale or from several. The pulses inside the clicks may tell.

## Closest results, and thanks

- **The Gulf,** where all three questions come from: [T-2871](../../theories/failed/gulf-fast-start.md) and [T-2886](https://github.com/DenisSergeevitch/whales2human/pull/2886). Our first look at the Pacific, on copies at 10 kHz: [T-2639](../../theories/current/pacific-fast-start.md).
- **Where tagged whales call:** [T-1947](../../theories/current/way-down.md) by @boris-timofeenko off Dominica, [T-362](../../theories/current/deep-rise.md) by @Takexito on calls and level whales.
- **@solucas1** recounted the test in the Gulf, found the 6 to 12 minutes and showed what "beyond the first" can and cannot say. The plan here changed because of it.
- **One call heard twice** is common at such recorders ([#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975)). Echoes that pass for calls come from whales near the surface, so they do not touch the 59.
- **Sound:** NOAA Fisheries, Pacific Islands Fisheries Science Center, Pacific Islands Passive Acoustic Network 200 kHz data, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95) ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)). One checksum for the list of files of each recorder is in [files.csv](files.csv), name, size, MD5 and SHA-256 of the 382 files around the calls in [recordings.csv](recordings.csv). No audio is copied.
