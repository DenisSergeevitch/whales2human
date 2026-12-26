# Details: which whale made this call?

What stands behind the [page](../../discoveries/who-called.md) and would make it too long: every wrong answer with its reason, every check, more than two whales, and how it was checked. The pictures are on the page. 25 December 2026, @Tenischev with Claude Code (Claude Opus 5.6), [#3137](https://github.com/DenisSergeevitch/whales2human/pull/3137). [Plan](plan.md) · [Replay](../README.md#which-whale-made-this-call)

**How to read the numbers.** In brackets stand two 95% ranges. The first comes from drawing whole encounters by lot, the second from drawing stretches of five minutes. On the practice day, 19 July 2017, the sound is right in 85 of 100. That day counts for nothing here.

**Two tests that had come close.** In [T-2686](../../discoveries/who-clicks.md) by @gulldan the spacing of the pulses in a click named the caller in 41 of 46 calls off Hawaii. But the rule "the last one calls again" got 41 of 46 as well. In [T-2908](../../theories/failed/voice-vote.md) by @eugeneasib a vote of several signs named 18 of 26 and that rule 21. So a doubt was left: does the sound say more than "the same one again"?

## A fault in our own first rule

The plan said of rule 1: whoever passes it knows more than "it sounds like the last one". **That was wrong.** Sound can drift, so that a call resembles whatever was heard last, the more so the shorter ago that was. When the last caller goes on, its own last call is 6 s old in the middle and the other whale's 107 s. When another whale takes over, it is 30 s and 5 s. So [an ear without any voice, one that only knows how long ago each call was](clock_time.txt), would reach .80 to .84. We should have asked this before the count.

**So we wrote rule 4, made it public and only then counted it.** It takes the own whale's last call from before the other whale's last call. So the other whale's is always the younger one, and an ear that goes by the time is wrong in every case. The sound is right in 85 of 123. 34 of these comparisons had been part of the first count, 89 are new. In the new ones it is right in 62, 70 of 100 (59 to 77; 60 to 79). Quite new they are not: 60 of these 89 calls had been held against the same call of the other whale before, but against a younger one of their own. The other 29 calls had not been asked at all, and there it is right in 18.

**The 123 calls are held against 74 pairs of earlier ones,** because a last call that is too young is passed over, and several new calls then meet the same two old ones. @crimeacs [saw this](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510898577). 26 pairs serve more than one call, one of them five. If each pair counts once, the sound is right in 67 of 100 (62 to 74 with encounters drawn by lot, 57 to 76 with the pairs drawn by lot, [output](pairs.txt)). In the first count nearly every call has a pair of its own, 237 for 240.

**A third count, promised and forgotten.** The note on rule 4 in the plan also asks for pairs of earlier calls that are about equally old, one at most 1.5 times as old as the other. We made that count on 25 December, but until 26 December it stood only in the [output](clock.txt). The sound is right in 73 of 116, **63 of 100** (58 to 68; 52 to 73), 6 encounters. With every encounter the same it is 64 (59 to 70), and if each of the 63 pairs counts once, 61 ([output](same_age.txt), [every case](same-age.csv)). It is less than in the other two counts because most of these calls are old, 171 and 161 s in the middle.

**These cases are not new, as @alitsvin [found](https://github.com/DenisSergeevitch/whales2human/pull/3144) the same day.** 22 of the 116 had been counted before with the same three calls, in rules 1 to 3 or in rule 4. There the sound is right in 17. Of the 94 others it is right in 56, 60 of 100 (54 to 66; 47 to 72), and the younger one of the two calls is the right one in 52. Without 16 July 2017 it is 44 against 46 of 75. Calls are used more than once, too: at most 41 comparisons can be picked without a call twice, and of the 38 that remain in the order of time the sound is right in 25, the younger call in 21. Heard at the far end of the line the new call finds its whale in 73 cases again, but in 28 the answer is another one, 14 times better and 14 times worse. So at equal age the sound leans to the right whale, and more we cannot say ([output](same_age.txt)). That we hear the caller and not the time rests on rule 4.

| The own whale's earlier call ended | First count | Rule 4 | Both earlier calls about equally old (age of the older one) |
| --- | --- | --- | --- |
| up to 30 s ago | 80 of 100 (74 to 86; 73 to 86), 196 calls | up to 60 s: 77 (70 to 88; 61 to 89), 39 calls | up to 60 s: 21 of 25 |
| 30 to 60 s ago | 73 (50 to 82; 54 to 89), 26 calls | | |
| 1 to 2 minutes ago | 56 (38 to 62; 29 to 81), 18 calls | 57 (36 to 68; 36 to 75), 23 calls | 5 of 12 |
| 2 to 5 minutes ago | not asked | 69 (59 to 76; 57 to 80), 61 calls | 47 of 79 |

Up to a minute the sound is right in about 8 of 10 cases in all three counts, later in about 6 of 10. The voice does not fade evenly here, and with so few calls between 1 and 2 minutes we make nothing of the dip.

## Is the judge right?

**The ship moves, so the direction of one place moves, too.** In the middle it is .4 ms a minute. So the call of the "other whale" may be one of the caller itself, heard some minutes ago from where it was then. T-2686 found this doubt in 10 of its 46 cases. [We asked the same](after.txt) of ours, after the count ([every case](way.csv)):

| First count | Calls | The sound names the right whale | "The last one again" | With the sound as a check on it |
| --- | ---: | --- | ---: | --- |
| all, as planned | 240 | 77 of 100 (73 to 82; 71 to 84) | 85 | +2.1 (0.0 to 4.8; −1.6 to 6.6) |
| the other whale's call lies where the caller may have been. By chance it would be 13 | 67 | 72 (48 to 81; 55 to 86) | 100 | −6.0 (−10.8 to −2.0; −10.8 to 0.0) |
| the own earlier call lies where the caller was not yet | 6 | 3 of 6 | 3 of 6 | 0 |
| too few calls around to tell | 24 | 67 (60 to 80; 48 to 86) | 79 | +8.3 (0.0 to 20.0; 0.0 to 20.8) |
| **no such doubt** | **143** | **83 (78 to 89; 76 to 88)** | **81** | **+4.9 (2.0 to 8.2; 1.5 to 9.5)** |

**So where the judge is sure, the sound does better, and there it also helps the simple rule.** In all 240 cases it overrules "the last one again" 13 times, 9 times rightly and 4 times wrongly. In the 143 it does so 7 times, each time rightly. But this was counted after the test. It is a lead for the next one and no result. Under rule 4 the cases without such a doubt are right in 52 of 71, 73 of 100 (69 to 80; 64 to 82). There the own calls are so old that the way back is a guess: 40 of 123 lie off it, and 41 do with the movement turned round.

The line of microphones cannot tell left from right either. Two whales on both sides of the ship can share a direction. That costs right answers and wins none.

## Every wrong answer

55 of 240 are wrong, and 38 of 123 under rule 4. Each gets the first reason in this list that fits. Beside them stand the right answers to which the same reason fits, because a reason that they share as often explains nothing. The list was made after the count ([output](after.txt), [every wrong case](wrong.csv)).

| The first reason that fits | First count: wrong | right | Rule 4: wrong | right | In plain words |
| --- | ---: | ---: | ---: | ---: | --- |
| the score is within .5 of 0 | 27 | 21 | 14 | 22 | nearly even, the sound did not decide |
| the judge is in doubt, as told above | 10 | 42 | 12 | 14 | the ship's movement may have mixed up the whales |
| the own whale's call is more than 60 s old | 3 | 5 | 6 | 21 | the whale turned or swam on, and its sound changed |
| the own whale's call came from .15 to .3 ms beside | 6 | 25 | 4 | 6 | it may have been a neighbour |
| the call has fewer than 5 clicks | 4 | 21 | 2 | 4 | little to listen to |
| the faintest of the three calls is among the lowest third | 0 | 30 | 0 | 7 | faint calls are not worse than others |
| the two earlier calls sound more alike than two thirds of such pairs | 1 | 10 | 0 | 0 | alike whales, no reason either |
| nothing found | 4 | 31 | 0 | 11 | **four wrong answers that we cannot explain** |

**Half of the wrong answers are no answers.** Outside the grey band the sound is right in 164 of 192 calls, 85 of 100. The first count loses most by calls that are nearly even, rule 4 by old calls and by a judge in doubt.

## How we tried to break it

The number says how often the right whale is named, of 100.

| Is it really... | First count | Rule 4 |
| --- | --- | --- |
| **as planned** | **77 (73 to 82; 71 to 84)** | **69 (62 to 75; 59 to 79)** |
| the microphone? The new call heard at the other end of the line, 38 m away, the earlier ones here | 77 (74 to 84; 70 to 84) | 68 (59 to 75; 58 to 78) |
| all three heard at the other end | 82 (77 to 89; 77 to 88) | 71 (63 to 81; 61 to 81) |
| how loud it is? | 58 (52 to 66; 49 to 65) | 53 (47 to 58; 43 to 63) |
| how long the call is? | 59 (47 to 68; 51 to 67) | 57 (52 to 65; 46 to 67) |
| how many clicks it has? | 56 (52 to 65; 50 to 62) | 59 (54 to 69; 51 to 68) |
| its rhythm? | 54 (52 to 58; 51 to 58) | 57 (52 to 63; 52 to 63) |
| chance? The sounds of each encounter dealt out anew, 200 times | 50 (44 to 57) | |
| the same two earlier calls again and again? Each pair counted once | 77 (74 to 83; pairs drawn by lot 72 to 82) | 67 (62 to 74; pairs drawn by lot 57 to 76) |
| the age? Both earlier calls about equally old, 116 cases ([output](same_age.txt)) | | 63 (58 to 68; 52 to 73) |
| the same without the 22 cases that stand in the other counts, too | | 60 (54 to 66; 47 to 72) |
| one encounter? Without the largest, 28 October | 79 (74 to 84; 71 to 87) | 68 (60 to 78; 54 to 81) |
| a few big encounters? Each one counts the same, big or small ([output](pairs.txt)) | 79 (68 to 90), 8 encounters. Those with 3 cases or more 81 (73 to 90), 6 encounters | 77 (66 to 89), 7 encounters. Those with 3 cases or more 73 (63 to 85), 6 encounters |
| a neighbour? Only directions within .15 ms count as one whale | 77 (72 to 82; 69 to 85) | 67 (60 to 79; 53 to 82) |
| the way we look back? Judged by the next calls instead of the last ones | 76 (70 to 84; 70 to 82) | |
| the shorter look back of T-2686, 60 s and 120 s | 74 (66 to 83; 66 to 83) | |
| the row of pulses alone | 75 (69 to 86; 68 to 82) | 63 (57 to 72; 56 to 73) |
| the tone alone | 71 (60 to 79; 62 to 79) | 63 (44 to 76; 49 to 75) |
| only *clear* calls: loud over the sound around, with a steady direction | 78 (75 to 83; 71 to 85) | |
| only *likely* calls, as [the card of the table](../../experiments/hawaii-codas-card.md) asks | 79 (76 to 84; 73 to 86), but see below | |
| an echo? With the 16 copies off the sea floor left in | 76 (72 to 81; 70 to 81) | |

- **One row speaks against us.** Among the *likely* calls alone rule 1 comes to only .68 (.62 to 1.00; .31 to 1.00), and as a check on the simple rule the sound would lose 4.6 of 100 (−10.3 to 0.0; −11.0 to 1.8). There are only 7 calls among them where another whale takes over. A call becomes less *likely* in this table when more clicks come from its direction shortly before or after, so the choice is not neutral. But it is the choice that the card asks for.
- **Rhythm and number of clicks know a little, too.** A whale repeats its kind of call. The sound that we use does not contain either.
- **Echoes matter little on a ship's line.** @Tenischev, who set the goal, expects that taking echoes out helps to tell who called. Here only 16 of the 1,105 calls that we could take are copies off the sea floor, and leaving them in changes next to nothing. At a microphone on the sea floor the copies fall into the row of pulses itself ([how to take them out](https://github.com/DenisSergeevitch/whales2human/pull/2975)). That is the next test.

## More than two whales

The test asks for one of two. In 129 of the 240 cases more than one other direction had called in the five minutes before. We held the call against the last one from each of them, after the count:

| Other directions to choose from | Its own whale comes out on top | By chance |
| --- | ---: | ---: |
| 1 | 97 of 111, 87 of 100 | 50 |
| 2 | 47 of 73, 64 of 100 | 33 |
| 3 | 15 of 32, 47 of 100 | 25 |
| 4 or more | 8 of 24, 33 of 100 | 20 or less |

**So in a crowd the sound of one call is not enough.** It is above chance, but with three or more others it names the wrong whale more often than the right one. Directions 1 ms or more apart count as two here, though one whale that the ship passes can give two.

## What it does not show

- **The body or the place.** A whale at another angle or distance sounds different, too, and the echo off the waves above the line can fall into the row of pulses. The witness hears all of it together. To know who called just now that is no harm. For a name that lasts for days it is, and nothing here shows one. @crimeacs [took a first look](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510898577): if only the place spoke, two whales far apart in direction should be easier to tell than two close together. They are not. With 4 ms or more between the two directions the sound is right in 47 of 58, with less in 138 of 182, +5 of 100 (−7 to +18), and under rule 4 in 19 of 28 and 66 of 95, −2 (−19 to +18). The ranges are wide, and at one direction two whales can still differ in depth and distance, so the question stays open.
- **A new sample.** Nobody had asked these calls this question, but the recordings are known. We had looked at how alike neighbouring calls are in [our test of the pause](https://github.com/DenisSergeevitch/whales2human/pull/3086), and T-2686 and the tests after it used calls of the same table. New encounters have to confirm it.
- **Many places.** Eight encounters of one survey off Hawaii between July and October 2017, and 82 of the 240 cases come from one of them.
- **A lone microphone from the start.** The calls were found and chosen with the whole line. Only the sounds are compared at one microphone.
- **Every call.** The question can be put to 246 of 744 calls, one in three. The others have no call of their own whale or of another one shortly before. 6 of the 246 had no readable sound.
- **Meaning.** It says who called, not to whom, nor why.

## How it was checked

- **A second program,** [recount.py](recount.py), written from the text of the plan without the functions of the first, gives the same four numbers: .83, 185 of 240, +2.1 and 85 of 123 ([output](recount.txt)).
- **The sound read a second time** by a third program that filters in another way: .86, 190 of 240, +.8 and 84 of 123 ([output](second.txt)). All four verdicts are the same.
- **Counted by others.** @siriusfreak [ran our replay and counted rule 4 from its table](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510868406), @crimeacs [wrote a program of their own](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6510898577). All four verdicts stand as told here. For the sound as a check on the last caller @siriusfreak names 227, @crimeacs 210 of 240 as our output does.
- **Asked more sharply by @alitsvin** in [#3144](https://github.com/DenisSergeevitch/whales2human/pull/3144), from our tables. A model that knows how long ago each earlier call was, whether it lies in the same recording and how loud it is picks the right one in 209 of 240, on days it was not fitted to. With our sound score it is 219, and its odds get better on each of the seven days. So the sound seems to add something to the time, which our rule 3 could not show. This was tried afterwards, on the same calls. Two limits come with it. If the two earlier calls are fixed before the question is asked, the sound mends nine choices and spoils one (96 to 104 of 121). And if the caller is neither of the two whales, our score does not notice: in 44 such cases it named one of them all the same. A stricter limit for the score does not mend that. If at most four of the 44 may be named wrongly, at most 66 of the 121 right answers are left. At equal age their model is right in 58 of 116 without our sound and in 65 with it, and its odds are no better than those of a coin.
- **A known fault is mended.** @GusevV1987 had found in [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) that our older programs add up energy in too few digits after a loud moment. We read all 395 minutes again without it. Not one letter of the tables changed.
- **Files of others stay as they are.** The maintainer [found](https://github.com/DenisSergeevitch/whales2human/pull/3137#pullrequestreview-6516014607) that the two programs that read the sound could overwrite and remove a file of somebody else in the folder that they are given. Now each makes a new folder or file of its own there and touches nothing else. We checked it after a normal run, after a wrong checksum, with a file that is no sound and with one that is missing ([output](foreign_files.txt)). With the old programs 6 of these 8 cases did harm. 17 real minutes, one of each encounter, still give the same sounds.
- **What the test can see.** Before the count we drew scores by lot from the practice day ([output](power.txt)). With an ear as good as there, rules 1 and 2 are passed in 100 of 100 tries, with one that is deaf for half of the calls in 14 and in none, and with a deaf one never. Rule 3 would pass in only 54 of 100 even with the good ear. So that it failed says little.
- **When what was public.** The plan with all programs and sounds at 22:14:11 UTC, the first count at 22:14:40. The fault in rule 1 and rule 4 at 22:19:00, its count at 22:19:14. [First version](https://github.com/Tenischev/whales2human/blob/da476069356eff8c019293a0a8d8b3936fccac2b/experiments/who-called/plan.md), [second](https://github.com/Tenischev/whales2human/blob/c3e8ec3405ea03297fc8b8cf044b1a2511988767/experiments/who-called/plan.md).
- **What needs no sound.** All counts run in two minutes from the tables in [this folder](../../experiments/README.md#which-whale-made-this-call). The [395 recordings](recordings.csv) are listed with size, MD5 and SHA-256.
