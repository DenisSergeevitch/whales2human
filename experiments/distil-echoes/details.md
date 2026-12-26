# Details: take the echoes out first, then listen

What stands behind the [page](../../discoveries/distil-echoes.md) and would make it too long, word for word as it stood there until 26 December 2026, with the last counts of that day added. @Tenischev with Claude Code (Claude Opus 5.6), [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975). [Plan](plan.md) · [Replay](../README.md#take-the-echoes-out-first-then-listen)

## Who is calling? Every pair of calls

All 38 pairs of calls that begin less than half a second apart. 34 of them overlap. We searched 1,260 calls of five recorders, and all pairs come from one site: three deployments at Pearl and Hermes Reef, with 20, 7 and 7 of the 34. The two recorders at Hawaii gave 22 calls and no such pair. The same picture for the [114 pairs of the Gulf](pairs_gulf.png), which we knew before.

**Of 34 "whales that call over each other" at Pearl and Hermes Reef 19 are one call heard twice,** 56 of 100 (95% limits 38 to 74). The plan asked for the whole range above one in three, so the rule is met.

**The line of one in three is not beyond doubt.** The pairs come from 24 recordings, but from 14 days only. Drawn by days the limits are 38 to 80. Widened for so few days, as @cheack and @abarsegov do in [#2716](https://github.com/DenisSergeevitch/whales2human/pull/2716) and [#2969](https://github.com/DenisSergeevitch/whales2human/pull/2969), they are 28 to 92 ([days.txt](days.txt)). That echoes are among these pairs at all does not hang on it, for by chance there would be none.

- **18 are a call and a later copy of it, mostly an echo.** Every click comes back at one lag, 4 to 47 ms later. In 6 of them the copy cannot come off the ground, because it is too late or too loud for that. For "too loud" we took the ground's copy at Pearl and Hermes B as T-2959 had it first, .29 of the click, and allowed twice as much. The mended count has .18 (.08 to .31). We keep the larger one, it is the careful side. With the smaller one 15 of the 18 would be too late or too loud for the ground. The sea surface is its likely way, but which way a single echo took is an open question ([T-2800](../../theories/current/echo-direction.md)). The other 12 can be either. Three of these, at 4.4 to 5.5 ms, can also be the second pulse inside the whale's own click, as @GusevV1987 [heard](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069). That is still one call. In one pair both calls of our list are copies, of a louder call that the list does not have.
- **One is no echo.** The finder had listed the same call twice, with one click more or less. Without this pair it is 18 of 33 (38 to 73 of 100).
- **One pair should not be in the list, by a fault of our call finder.** @GusevV1987 saw it in the sound: the second call at 660.58 s of `PHR_B_13_200623_151615` is only about 10 dB over the noise, and a call needs 24. We measured it again, 9.5 dB. The finder adds up the energy of the sound in a running sum of 32 bits. After a very loud moment an error of rounding can stay in that sum until the piece of four minutes ends. Then it takes the noise for nothing and lets every click pass. **Without this pair it is 18 of 33 (37 to 73 of 100), and without the call that is listed twice 17 of 32 (35 to 72).** The rule is met each time ([output](faint.txt)). Then we read all 449 pieces of four minutes with one of the 1,260 calls once more, with a sum of 64 bits. 10 calls fall out, 12 come in, nearly all of these at the edge of 24 dB, and it is **20 of 35 (40 to 75)**.
- **13 are two whales,** each with its own rhythm. One more pair is there only because of an echo: the same two whales, once with the call and once with its echo. In the last one four of six clicks stand at one lag. That may be an echo that the finder cut wrongly.
- **The 4 that do not overlap** are one call after the end of another.

**Could a second whale answer so exactly?** It would have to begin before the first gap of the call is over, and then hit every gap to a thousandth of a second. Of 124 pairs that begin 1 to 3 s apart, where no such echo can be, none passes the rule. Of 100,000 calls laid over calls of other recordings by lot 14 do. And an echo has lost something on its way: the later one is the weaker one in 15 of 19, by 6.6 dB in the middle. Where two whales call it is 10 of 15, by .9 dB.

**What it means for others.** Whoever counts calls that overlap, or answers that come within a tenth of a second, at a recorder on the sea floor, should lay the clicks of one on those of the other first. One lag for all clicks is an echo. [who.py](who.py) does it for any table with the start of a call and its gaps.

## How long is the whale? Every whale, read twice

The second pulse inside a click tells the length of a whale. Nobody has measured these whales. But a whale does not grow within the hour. So we read each one twice, from its first and from its last minutes. The two must agree within .15 ms, that is 20 cm of whale ([Growcott and colleagues 2011](https://doi.org/10.1121/1.3578455)).

**How to read the table.** The echo that is left in is where we start. A sham, the echo of another whale taken out, should gain nothing. The gain is given with its 95% limits, drawn by days. The last two columns came on 26 December: the finder mended and the grounds of the mended count of T-2959 put in.

| Two readings of one whale agree | of 100 whales, as planned | gain | of 100, call finder mended | gain | of 100, grounds mended, too | gain | In plain words |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| echo left in | 60 | | 59 | | 59 | | for four whales in ten the readings differ |
| the echo of another whale taken out | 59 | −.7 (−1.3 to −.2) | 58 | −.7 (−1.3 to −.2) | 59 | −.3 (−.8 to +.3) | the sham gains nothing |
| **the right echo, and the ground known** | **63** | **+3.0 (+.9 to +5.3)** | **61** | **+1.9 (−.2 to +4.1)** | **60** | **+1.1 (−.9 to +3.0)** | a small gain, and not a sure one |
| the right echo, but the ground taken for sand or rock | 63 | +2.9 (+.4 to +5.5) | 60 | +1.3 (−1.2 to +3.8) | 60 | +1.3 (−1.2 to +3.8) | about the same |
| the right echo, but plain mud taken everywhere | 60 | +.4 (−1.7 to +2.4) | 60 | +.5 (−1.4 to +2.4) | 60 | +.5 (−1.4 to +2.4) | no gain is seen |
| the right echo, nothing assumed about the ground | 63 | +3.6 (+1.0 to +6.2) | 62 | +3.3 (+.2 to +6.4) | 62 | +3.3 (+.2 to +6.4) | about the same |
| the right echo and ground, whales followed 10 minutes or more (166, mended 177) | 69 instead of 65 | +3.6 (.0 to +7.2) | 65 instead of 62 | +2.8 (−1.1 to +6.6) | 64 instead of 62 | +1.7 (−2.7 to +5.8) | |

- **Rule 1, held as planned, undecided once mended.** The rule asks for two ranges above zero. Right ground less echo left in: +3.0 (+.9 to +5.3) as planned, +1.9 (−.2 to +4.1) with the finder mended, +1.1 (−.9 to +3.0) with the grounds mended, too. Right ground less the sham: +3.7 (+1.7 to +5.8), then +2.7 (+.6 to +4.8), then +1.3 (−.6 to +3.2). On sound that we knew the gain was 7.5, because more readings stood on the echo there.
- **How can so small a repair change the answer?** The old sum put the noise more than 1 dB wrong in only 2.8% of the time ([every piece of sound](mended-noise.csv)), but small changes move the first and the last minute of many whales: only 326 begin at the same moment in both readings. And the gain hangs on few whales. As planned 28 came onto the line and 11 left it, then 25 and 14, with the grounds mended, too, 19 and 13. **So 561 whales are too few to be sure of a gain of this size.**
- **The search that assumes no ground keeps its gain,** +3.3 (+.2 to +6.4). But no rule asked for that, and it is not better than the right ground beyond chance. So it is a hint and no result.
- **Rule 2, undecided every time.** Right ground less the wrong ones (sand, rock) +.1 (−2.4 to +2.6), mended +.6 (−1.7 to +2.9), with the grounds mended, too, −.3 (−2.5 to +1.9). The copy is found because it moves, so a search that assumes no ground does as well: the right ground less no ground is −.5 (−3.0 to +1.9), mended −1.4 (−3.8 to +1.0), at last −2.3 (−4.9 to +.3).
- **Plain mud everywhere seemed another matter.** The plan promised this control, and the first version of this page left it out, until the [review](https://github.com/DenisSergeevitch/whales2human/pull/2975#pullrequestreview-6509126777) of 25 December. It gains nothing, and the right ground beats it by 2.7 (+1.4 to +4.1), mended by 1.4 (+.2 to +2.9). That is 15 of 561 whales: 9 at place S9, 5 at S6 and 1 at the moved S3. Mended it is 8 of 571: 7 at S9 and 1 at the moved S3. There [T-2959](../../theories/current/seabed-copy.md) found a ground that sends back more than plain mud, most of all at S9. A program that expects a faint copy there follows the wrong line. Where the ground is like mud, both do the same.
- **This does not stand, and we withdraw it (26 December).** The program had the right grounds from the first count of T-2959, and that count used the same sum of 32 bits. With it mended some grounds come out different, as density and speed of sound over those of the water ([places_mended.txt](../../experiments/seabed-copy/places_mended.txt)): S9 1.18 and .98 instead of 1.42 and .98, S1 1.34 and .98 instead of 1.10 and .9875, S3 1.12 and .99 instead of 1.14 and .985, S6 1.18 and .9875 instead of 1.16 and .9825, the moved S3 1.20 and .98 instead of 1.30 and .9725, the moved S1 1.20 and .9775 instead of 1.12 and .9975. The moved S9 stays, and S7 was never measured. [grounds.py](grounds.py) read all 260 hours with these grounds. Now the right ground beats plain mud by .5 (−1.0 to +2.0). It wins 9 whales, 4 at S3, 3 at S9 and 2 at S6, and loses 6, 4 at S6 and 2 at S9.
- **So does it pay to know the ground?** We cannot see that it does: not against sand or rock, not against plain mud, and not against a search that assumes nothing. And the ground of a place is itself known only roughly. For S9 the mended count allows a density from 1.12 to 1.58.

**Every dot off the line has a reason in the picture.** 28 whales come onto the line when the echo is taken out, 11 leave it. One reading lay on the echo for 69 whales, afterwards for 36: there the copy is wider than our cut, or its way is a little off. For 69 whales two peaks are about as high, for 52 one part has 3 minutes or fewer, for 21 one reading is double the other or half as much again. For 31 we have no reason, but 20 of these miss the line by less than .3 ms. Every whale is a row in [every_whale.csv](every_whale.csv).

**The same with the call finder mended:** 25 whales come onto the line, 14 leave it. One reading lies on the echo for 63 whales before and 35 after. Two peaks are about as high for 75, one part has 3 minutes or fewer for 57, one reading is double the other or half as much again for 22, and for 34 we have no reason ([every whale](mended-every_whale.csv)).

**And with the grounds mended, too:** 19 whales come onto the line, 13 leave it. One reading lies on the echo for 53 whales before and 28 after. Two peaks are about as high for 76, one part has 3 minutes or fewer for 64, one reading is double the other or half as much again for 23, and for 37 we have no reason ([every whale](grounds-every_whale.csv)).

## The weaker line ahead of the copy

The page shows one whale over 17 minutes. A weaker line moves 1.0 to 1.4 ms ahead of the copy. Only 4 of 95 whales at this recorder show one, so it is not the ground. We cannot explain it. The whale was chosen by rule: of the whales whose two readings agree only without the echo it is the one that was followed longest.

## How far away? Every whale with a distance

Sea water swallows high tones, more on a longer way. So the water is the judge. **Rule 3, held both times.** With the surface echo alone, and every whale taken to be 430 m deep, the high tones fade with the distance, −.77 (−.82 to −.70), mended −.77 (−.82 to −.71). −1 would be perfect order, the plan asked for the whole interval below −.5.

**It fits the water in km too.** Up to 2 km the tones fall by 4.8 dB per km (3.9 to 5.6), and sea water takes 4.9 to 5.4 ([scale.py](scale.py), written after the count). With the call finder mended these numbers stay the same. Beyond 3 km the highest tones are lost in the noise, so there nothing is tested.

**The dots off the line,** 48 of 828 by more than 6 dB (mended 47 of 836: 11, 17 and 19 of the three kinds; [with the grounds mended, too](grounds-distance.png), the same, for the surface echo does not touch the ground):

- **10 are too bright, and higher up.** Both echoes put them above 300 m, so they are nearer than whales at 430 m would be. In the right picture all 10 come back to the line.
- **20 are too bright, and our rule for the reasons did not catch them.** For 7 we have both echoes. 6 of these lie at 316 to 378 m, just under our line of 300 m, and come back to the line on the right. For 13 the copy off the ground was not found. 10 of these were heard in the same hour as another bright one, so a group near the surface is likely.
- **18 are too dull.** 14 of them are within 1.3 km, where a third of all whales are. A near whale is heard even when it faces away, and then its high tones go elsewhere.

## How deep? Why we do not trust it for one whale

![All whales with both echoes, drawn in the water. A cluster of rings under the surface marks whales that sound much farther away than their echoes say](depth_test.png)

*All 707 whales with both echoes, as planned. In the middle they are 456 m deep, half of them between 350 and 554 m. The same picture for the [716 whales with the call finder mended](mended-depth.png): 457 m, half of them between 352 and 553 m. And for the [722 whales with the grounds mended, too](grounds-depth.png): 456 m, half of them between 349 and 553 m.*

**Rule 4, held, but weak, and only just once mended.** Of whales that seem equally far, the ones that both echoes put higher up should be nearer and sound brighter. −.16 (−.27 to −.06), mended −.11 (−.24 to −.01), with the grounds mended, too, −.11 (−.23 to −.01). With the ground's copy of another whale it is +.05, then +.08 and +.09, and none of 200 such shams is as low, all three times. Limits widened for few days end at .00 for both mended readings, and so do the plain ones [with near lines left out](#near-lines-left-out). So there may be some truth in the depth, but it hangs by a thread. But the distance gets no better by it: −.71 from both echoes, −.79 from the surface echo alone for the same whales.

**The cluster of rings has a reason.** 31 whales sound much farther away than their place. 25 of them had been on the line with the surface echo alone. If they are as far as that one says, the ground's copy comes less than 1.7 ms after the click for 21 of the 25, too early for our program (131 of the 653 others). So it took something else for the copy, and that put them near and high. The other 6 are dull in the first picture too. 4 whales sound much nearer. For 3 of them the program took a line that comes too early, one we cannot explain. We found all this after the count. With the call finder mended 35 whales sound much farther away than their place. 26 of them had been on the line, and for 18 of these the copy would come too early. 7 sound much nearer. With the grounds mended, too, it is 34, 25 and 16, and 8 sound much nearer.

## Near lines left out

Added on 26 December, after all counts. The [review of #3248](https://github.com/DenisSergeevitch/whales2human/pull/3248#pullrequestreview-6515169385) had asked how many single whales stand behind lines of echoes, and the same question belongs here.

"A whale" on this page is one line of surface echoes in one hour of sound. That is no counted animal. One whale can come back in another hour. And some draw two lines at once: when the echo moves fast, our program can join the pieces of one line to two, and the echo has a copy of its own off the ground, up to 13.3 ms later.

So we counted once more with near lines left out. Of two lines of one hour that lie 14 ms apart or less, in the middle over the time that both run, only the longer one stays ([near_lines.py](near_lines.py), [output](near_lines.txt)). Nearness alone decides, so a whale that swims beside another one can go, too. This is a conservative check and no count of animals.

**How to read the table.** Every row is a rule of the plan, counted by the same program, first with every line as on the page and then without the near ones.

| | Every line, as on the page | Near lines left out | In plain words |
| --- | --- | --- | --- |
| **As planned:** lines, and how many are read twice | 828, 561 | 748, 522 | |
| rule 1, the gain in length, of 100 | +3.0 (+.9 to +5.3) | +2.9 (+.6 to +5.3) | the same |
| rule 2, the right ground less sand or rock | +.1 (−2.4 to +2.6) | +.7 (−1.9 to +3.3) | no gain is seen |
| rule 3, the distance | −.77 (−.82 to −.70) | −.77 (−.82 to −.70) | the same |
| rule 4, the depth | −.16 (−.27 to −.06) | −.15 (−.27 to −.06) | the same |
| **Call finder mended** | 836, 571 | 755, 534 | |
| rule 1 | +1.9 (−.2 to +4.1) | +2.1 (−.2 to +4.4) | undecided, as before |
| rule 2 | +.6 (−1.7 to +2.9) | +.8 (−1.4 to +3.1) | no gain is seen |
| rule 3 | −.77 (−.82 to −.71) | −.78 (−.83 to −.72) | the same |
| rule 4 | −.11 (−.24 to −.01) | −.10 (−.22 to +.003) | **its range reaches zero** |
| **Grounds mended, too** | 836, 571 | 755, 534 | |
| rule 1 | +1.1 (−.9 to +3.0) | +1.1 (−1.0 to +3.3) | undecided, as before |
| rule 2 | −.3 (−2.5 to +1.9) | −.1 (−2.3 to +2.0) | no gain is seen |
| rule 3 | −.77 (−.82 to −.71) | −.78 (−.83 to −.72) | the same |
| rule 4 | −.11 (−.23 to −.01) | −.10 (−.22 to −.004) | **its range ends at zero** |

**What it means.** Distance and length say the same with and without near lines. The depth had held only just, and now it hangs by a thread. We leave its verdict as the rule of the plan gives it, and trust it for no single whale.

**Are near lines one whale?** Then both should give the same length, within .15 ms. They do in 32 of 39 near pairs. For lines further apart in the same minutes it is 106 of 206 pairs, and for lines of different days 15 of 100. So most near lines are one whale twice. That half of the others agree, too, may mean whales of like size that swim together, or one whale again. We cannot tell. **How many single whales draw these lines stays open.**

The 34 pairs of overlapping calls are not touched by this, for they are compared call by call.

## The sound without its echoes

A named echo can be taken out of the recording. [clean.py](clean.py) presses the 13 ms behind it down to the noise around it and writes the sound again. We did this for all 98 stretches of the Gulf with a pair of calls and let the same finder listen again.

| The call finder lists | before | after | In plain words |
| --- | ---: | ---: | --- |
| echoes as calls | 61 | 5 | one whole, four scraps that stand 5 to 47 ms behind a call |
| the calls themselves | 181 | 181 | none is lost |

## How it was checked

- **Plan first.** Rules, programs and the list of hours were public at 12:53 UTC on 25 December, before the first hour was read. Rule 4 came at 13:13, with 64 of 260 hours finished and nothing of them looked at. The last hour was read at 13:53, all 260 count.
- **The sound read again with the fault mended.** The [review of 20:57 UTC](https://github.com/DenisSergeevitch/whales2human/pull/2975#pullrequestreview-6510317354) asked for it. [mended.py](mended.py) reads the same 260 hours with the energy added up in 64 bits instead of 32 and changes nothing else. The old sum had put the noise more than 1 dB wrong in 197 of 1,820 pieces of sound, in 87 of the 260 hours: too low in 1.7% of the time, too high in 1.1%. No rule was changed, and the numbers stand beside the planned ones above. Outputs: [the rules](mended_whales.txt), [the second count](mended_recount.txt), [limits by days](mended_days.txt), [the scale of the distance](mended_scale.txt).
- **A third reading, with the grounds mended, too.** T-2959 was [corrected](../../theories/current/seabed-copy.md) on 26 December, and the program works with the grounds of that page. So [grounds.py](grounds.py) read the 260 hours once more, with the finder of mended.py and the grounds of the mended count, between 11:12 and 11:47 UTC. Nothing else was changed, and nobody had looked at a number before the last hour was read. Only the lengths and the depths can change by it, for the calls and the distance do not use the ground. Outputs: [the rules](grounds_whales.txt), [the second count](grounds_recount.txt), [limits by days](grounds_days.txt).
- **A second count.** [recount.py](recount.py) shares no line with the first. It moves the whale through the water until both echoes come right, where the first uses a formula. It finds 19 of 34 pairs, 335 and 352 of 561 whales, −.77 for the distance and −.16 for the depth, the same as the first. For the mended reading it finds 337 and 348 of 571 whales, −.77 and −.11, for the one with the grounds mended, too, 337 and 343, −.77 and −.11, each time the same as the first.
- **Counted twice more, by others.** @siriusfreak [wrote programs of their own](https://github.com/DenisSergeevitch/whales2human/pull/2975#pullrequestreview-6508523780) and found the same 19 of 34 pairs, 335 and 352 of 561 whales, −.77 and −.16. So did @DenisSergeevitch [with code of their own](https://github.com/DenisSergeevitch/whales2human/pull/2975#pullrequestreview-6509126777): 19 of 34 (38 to 74 of 100 by recordings, 37 to 80 by days), +3.0 for the length (.7 to 5.3), −.77, −.16, and all 260 hours meet our rule for loud trains. Both worked from our tables, not from the sound.
- **Read again from the sound, by somebody else.** @GusevV1987 [read all 24 recordings with the 34 pairs](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069) with a program of their own. By our rule the same 19 pairs come out, each lag within .2 ms of ours, and of 65 pairs that begin 1 to 3 s apart none passes. They call it a second reading and not a blind one: at first two pairs got a wrong peak and one faint copy was missed, and they mended that knowing our answers. A stricter rule of their own asked for two of three signs more, that the copy is weaker, duller and alike in its wave. By that rule 7 of 34 pass (.09 to .34) and the answer would be "undecided". They dropped the signs after they had seen this, and say so. **So that these pairs are one call heard twice no longer rests on our finder alone.**
- **Limits by days,** widened as for the calls: rule 1 +.7 to +5.4, rule 2 −2.6 to +2.7, rule 3 −.82 to −.70, rule 4 −.28 to −.05. Mended: −.4 to +4.3, −1.9 to +3.0, −.83 to −.70, −.25 to .00. With the grounds mended, too: −1.1 to +3.2, −2.7 to +2.1, −.83 to −.70, −.24 to .00.
- **Places where no echo is.** The same width taken out .8 and 1.2 ms before or after the copy costs .9 to 2.1 of 100, mended .2 to 2.1, with the grounds mended, too, from a gain of .2 to a loss of 1.9.
- **By chance** 13 of 100 agree: first reading of one whale, second one of a whale of another day.
- **Single minutes,** each held against the whale's other minutes at least 5 minutes away: 54 of 100 agree with the echo left in, 58 with it out, +4.3 (+2.8 to +6.0, 2,241 minutes of 114 days). Mended 51 and 55, +3.7 (+2.2 to +5.5, 2,247 minutes of 113 days), with the grounds mended, too, 51 and 54, +3.3 (+2.0 to +4.8, 2,242 minutes of 113 days). This count was in the plan as a look and has no rule.
- **After the count** we packed the table of minutes and made the lots of the shams of rule 4 come out the same every time. Before and after none of 200 was as low.

## What speaks against it

- **The gain in length may be nothing.** One of our three readings of the same hours says it is there. The other two are the better ones, and they cannot tell it from chance.
- **A copy that stands still fools both readings.** A whale that keeps its angle keeps the delay, so both halves agree on a wrong number. Taking the copy out then costs an agreement. This works against us.
- **The program guards the whale's own pulse.** A way that stays on the commonest delay of the whale is not taken for the copy. That rule was made on known whales. The sham does not need it, so part of the gain could come from it.
- **High tones also fade when a whale faces away.** That blurs the picture of the distance. It cannot draw it, for the delay of an echo does not care where the whale looks.
- **How many single whales these are we do not know.** "A whale" is one line of echoes in one hour ([near lines left out](#near-lines-left-out)). All ranges are drawn by days of a recorder, so lines of one day do not pass for separate witnesses.
- **Loud whales only.** The hours were chosen because a train of clicks stood 28 dB above the noise.
- **One site for the calls.** How many overlapping calls are echoes elsewhere in the Pacific is open. In the Gulf it was 61 of 91, on calls that we knew.
- **Nobody has measured these whales.** Two readings that agree can both be wrong. And the distance has the water as its judge, not a second microphone. What would decide more, says @siriusfreak too, is a whale whose distance or depth has been measured, or a second microphone on the same clock.

## What it does not do

- **It does not find more calls.** We tried. A program that marks echoes click by click in dense stretches found 30 new calls in 56 hours and lost 27. A sham that looks for echoes before the clicks did the same.
- **It gains nothing for the length beside islands.** On rough rock 44 of 100 whales agree before and after (109 whales that we knew). There the echo is smeared and does not pass for a pulse of the whale: of 40 wrong readings only 4 lie on it, in the Gulf 42 of 113.
- **Deep callers.** Only the echo of a caller near the surface is sharp enough to pass for a call. Two whales that call together at depth are heard as two either way.
- **Nothing here says what a call means.** It says whose it is, and from where it came.

## What changed on the way

- **Rule 4 came later.** We wrote it into the plan at 13:13 UTC, while the hours were being read and before anybody looked at them. In the known sound seven whales of one hour were far too bright for their distance. Both echoes together put all eight whales of that hour at 80 to 230 m, not at 430 m.
- **Which way up is an echo?** The sea surface turns a sound upside down, which would tell surface from ground. We tried it on the 18 echoes of the Pacific and the 61 of the Gulf. It cannot be told, the clicks of a call hold too few tones.
- **After the review of 16:34 UTC** the control with plain mud is on the page, the calls are said to come from one site, and "read right" became "two readings agree". No number of the test changed.
- **After the reading of @GusevV1987, 19:22 UTC,** the pair with the faint call is named and counted out beside the planned number, and the 18 are called copies, for three of them may be the whale's own second pulse.
- **After the review of 20:57 UTC** all 260 hours were read again with the call finder mended, and rules 1 to 4 stand on the page twice. The headline went from four to three of five rules held.
- **On 26 December** the hours were read a third time, with the grounds of the mended count of T-2959. Three of five rules held again. That plain mud loses the gain is withdrawn, and the page was made half as long.
- **On 26 December, 15:09 UTC,** we counted once more with near lines left out, and say what "a whale" is here.
- **The sound without its echoes** was added at 13:32 UTC. What we had tried before stands in the [plan](plan.md), also what did not work.

## Next

- **Read the copy of a far whale,** or leave it out by rule. That should take the rings out of the picture of the depth, and it can be tested on new hours.
- **A model for rough ground.** Beside islands the rock should do to a click what the waves do: smear it. The equation of [T-2891](../../discoveries/echo-and-waves.md) gives 1 to 3 ms for slopes of 15 to 25 degrees, 10 m under the microphone. So there one has to look for the energy of the copy, not for its shape. It would not mend the length. It would tell where the whale is.
- **Who answers whom.** At one moment every whale near a microphone has its own delay of the echo. So the echo of a call can tell which whale has called, and whether the next call comes from the same one.

## The recordings

The hours of the Gulf and every Pacific recording with a call, 382 files of 369 GB, stand with name, size, MD5 and SHA-256 in [recordings.csv](recordings.csv). Each file was read once from the public bucket for that and had the MD5 that the bucket gives. No audio is copied.

## Closest results, and thanks

- **The waves and the ground:** [T-2891](../../discoveries/echo-and-waves.md) and [T-2959](../../theories/current/seabed-copy.md), on which this rests.
- **Distance and depth from two echoes are not our invention.** [Laplanche and colleagues 2005](https://doi.org/10.1121/1.2033567) did it for one microphone in open water. New here is the place: 10 m above the ground the copy falls inside the click, where it looks like the whale's own pulse.
- **Nor is a rule for echoes in tables of calls.** [T-1437](../../theories/current/near-join.md) and [T-1765](../../theories/current/gulf-codas.md) by @ponikarovskii drop a call that repeats an earlier one at one offset, with nearly the same rule. [#2938](https://github.com/DenisSergeevitch/whales2human/pull/2938) by @eugeneasib checks such copies by their waveform at a second receiver. New is how many there are among overlapping calls at the sea floor, what made each of them, and the sound without them.
- **Is the second voice a second whale?** [T-2524](../../theories/current/second-voice.md) by @NikitaZhidkov asks this on tags off Dominica, where the pulses inside the clicks leave it open and a check by direction speaks for two whales. At the sea floor the lag of the clicks decides it.
- **One lag leaves the distance open,** say [T-2591](../../theories/current/echo-image-constraint.md) by @eugeneasib and [T-2800](https://github.com/DenisSergeevitch/whales2human/pull/2800) by @crimeacs. A guess of the depth closes it better than we had thought, the copy off the ground less well.
- **The pulses inside a click:** [T-2686](../../discoveries/who-clicks.md) by @gulldan tells two whales apart by them, [T-748](../../theories/current/audio-ipi.md) by @egbred asks how far published ones can be trusted.
- **Where loud whales are:** our 260 hours come from the list of [T-2666](../../discoveries/pace-hours-apart.md) by @abarsegov.
- **Sound:** BOEM, Cornell University and WHOI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). NOAA Fisheries, Pacific Islands Fisheries Science Center, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95) ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)).
