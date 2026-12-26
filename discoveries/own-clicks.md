# NEW · In raw sound from the Gulf of Mexico a rapid call ends as W01 says, once only its caller's clicks count (planned test; no verdict for the Pacific Islands)

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [PR to follow](https://github.com/DenisSergeevitch/whales2human/pulls/Tenischev) · [Plan](../experiments/own-clicks/plan.md) · [Replay](../experiments/README.md#when-the-pace-breaks)

**[W01](closing.md) says: once a rapid call has its first gap of a tenth of a second, at most two more clicks follow. It was found in tables of calls that people or programs had cut out before. We took raw sound, followed one caller at a time and listened on past the end. In the Gulf of Mexico W01 was right in 795 of 846 calls, 94 of 100. But if every click counts that the microphone hears, it cannot even start in 92 of 100 of these calls.**

- **It held in the Gulf,** by both rules of our plan and for both of our readers. It tells more than counting: calls at the same click, time and pace that had not slowed end that soon in 59 of 100 cases, calls with the gap in 81.
- **No verdict for the Pacific Islands.** W01 was right in 754 of 930 calls there, 81 of 100, and the count passes both rules. But we had looked at some calls by eye before the count, and the eye read 4 of 13 otherwise. Our plan allows one in four.
- **The ground helps to hear where a call ends.** In 2,112 made-up calls with a known end we find the last click in 67 of 100 if we also ask what the ground sends back, and in 59 if we do not. In real calls nobody knows the end, and there we cannot show which of the two readings is better.
- **The sign seems to be a break in the pace, not a length.** If the gap is at least 1.5 times the pace before it, W01 is right in 1,443 of 1,611 calls. If the call was slow already, in 106 of 165. This rule held, too, but narrowly, and one encounter off Saipan carries most of it.
- **Most rapid calls in the Gulf end without any sign.** In 62 of 100 no gap of a tenth of a second comes at all, and W01 says nothing.

![Five bars for each sea. With every click that is heard W01 cannot start in 2,987 of 3,243 calls of the Gulf and in 1,825 of 1,951 of the Pacific. With the caller's clicks alone it is right in 795 and wrong in 51 in the Gulf, right in 754 and wrong in 176 in the Pacific](../experiments/own-clicks/ways.png)

*How to read it: each bar is the same set of calls, heard in another way. Blue: W01 is right. Orange: it is wrong. White: it cannot start, because echoes and other whales fall between the clicks. Dark grey: a click may be missing, and that would change the word. Light grey: the call ends without a gap of a tenth of a second, so there is no forecast. The fourth bar is the test, the fifth one a second reader that works by other means.*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. *Right* means: at most two more clicks. In brackets stand 95% ranges, from drawing whole encounters by lot. All numbers but the counts are in 100 calls.

| Question | What was asked for | Gulf of Mexico | Pacific Islands | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. Does the first wide gap tell more than counting? | more right ones than among calls that had not slowed at that click, and more than in made-up calls whose order was drawn by lot. Both ranges above 0, for both readers | 537 of 663 right, 389 expected: **+22** (13 to 29). Over the made-up calls **+23** (13 to 32). Second reader +8 (3 to 15) and +14 (7 to 24) | 543 of 683, 350 expected: +28 (22 to 35), and +28 (19 to 37). Second reader +15 (7 to 24) and +13 (3 to 24) | Gulf **held**. Pacific **undecided**: the count passes, the eye does not | after such a gap a call is over sooner than its number of clicks would say |
| 2. Is W01 as good as published? | 80 or more once our own misreading is taken out, its range from 70 up, for both readers | 94 as read (92 to 96), **100** (95 to 100) without our misreading. Second reader 88, and 100 (96 to 100) | 81 as read (73 to 90), 84 (73 to 97). Second reader 76, and 89 (71 to 100) | Gulf **held**. Pacific **undecided**, for the same reason | off the Caribbean islands it had been 95, in the Pacific tables 94 |
| 3. Does the ground help to find the end? | in made-up calls, more last clicks found than by the voice alone, range above 0 | 75.5 against 65.7 | 57.2 against 51.5 | **held**: +7.9 (6.4 to 9.5) | the echo that others filter away is of use |
| 4. Is the sign a jump, and not a length? | more right ones after a jump, range above 0, for both readers | 741 of 784 after a jump, 54 of 62 without one | 702 of 827, 52 of 103 | **held, narrowly**: +25.3 (2.5 to 38.3). Second reader +17.3 (2.7 to 24.6) | the call breaks its own pace. A tenth of a second is only where we notice it |

## Why ask

W01 is the project's best forecast of a sound. But it was found in tables, and its page names two doubts. The cut could make the ending. And nobody could say whether the clicks after the gap are the caller's own. [T03](../theories/current/endings.md) asks for a test in new sound that goes on after the supposed end.

@Tenischev set the goal and gave the tool: whoever accounts for the echoes should read the pattern better. Near the ground a microphone hears every click again and again, off the ground and off the surface, and other whales click in between.

Two had tried raw sound before. @meowfield could not decide, because the calls of several whales run together ([T-1564](../theories/current/blind-audio-w01.md)). @ponikarovskii counted every click that a program found in the Gulf: 15 of 31 right ([T-1765](../theories/current/gulf-codas.md)). We see the same. With every click that is heard W01 speaks in 198 of the 3,243 Gulf calls and is right in 54. Take away the copies of each click but not the other whales, and it is right in 121 of 608.

## How one caller is followed

1. **Take a row of clicks that are alike,** as loud as each other and at a steady pace.
2. **Walk on, click by click.** A sound belongs to the caller if it sounds like the caller's nearest clicks, is about as loud, is not another whale, and does not come where the caller's own echo off the surface would come.
3. **Ask the ground.** What arrives in the 20 thousandths of a second (ms) after a click has come by way of the ground. It is the same for all clicks from one place. So a click that has the caller's echo behind it is probably the caller's.
4. **Go on past the end,** until no click of the caller comes for .6 s. The program knows nothing about how calls end.
5. **Look again at holes.** Where the pace asks for a click and none was heard, the program lays the caller's nearest clicks over the sound once more.

Then W01 is asked, unchanged. If an unheard click could change its word, the call is *open*, and we show the range. The second reader works in another way and does not know the echoes of the ground. All rules stand in the [plan](../experiments/own-clicks/plan.md).

![Three calls in raw sound with the caller's clicks in blue and all other sounds in grey. In the Gulf a gap of 139 ms, 2.1 times the pace before it, then one more click. At Pearl and Hermes Reef a gap of 280 ms, then none. Off Saipan a gap of 239 ms, then three more clicks, while a louder whale begins to call](../experiments/own-clicks/call.png)

*How to read it: three calls drawn by lot, a right one in each sea and a wrong one. Up: how loud the sound is over the noise. Blue: what we take for the caller's clicks. Grey: echoes and other whales. In the last call a louder whale begins just when the pace breaks, and the three clicks that make W01 wrong lie among its clicks.*

**How often do the readers err?** We laid made-up calls with a known end into the same sound, each beside a real call. Of those that end as W01 says our reader reads 97 of 100 so in the Gulf and 98 in the Pacific. Of those that go on it takes 10 and 18 for ended (calls with a sure word). We take that out of the count for question 2. The second reader is weaker: 88 and 88, 14 and 12.

## Every call, with a reason

We read 57,186 calls in 126 hours of sound. 19,096 of them are 22 dB or more over the noise, 17,418 of these are no dolphins, 16,290 of these no echo of a louder call, and 5,194 pass the opening of W01 ([output](../experiments/own-clicks/collect.txt)). All of this is known at click nine. None of the 5,194 is left out. Each one that W01 does not get right has the first reason that fits, by rules that were public before the count ([every one of them](../experiments/own-clicks/reasons.csv), [output](../experiments/own-clicks/reasons.txt)).

| What happened | Gulf | Pacific | In plain words |
| --- | ---: | ---: | --- |
| **Right:** 0, 1 or 2 more clicks | 795 | 754 | in 929 of these 1,549 calls the wide gap comes before the very last click |
| Wrong: the row has more than 25 clicks | 22 | 90 | hunting whales click in such rows. No call off Dominica that W01 was made from is so long |
| Wrong: a jump, and then the call goes on slowly | 21 | 67 | here W01 itself is wrong, or we took a strange click for the caller's |
| Wrong: no jump | 6 | 15 | the call was slow already, and a tenth of a second meant nothing |
| Wrong: a jump, and then the quick pace comes back | 2 | 4 | a pause inside the call, or clicks that nobody heard |
| Open: a hole | 254 | 143 | the pace asks for a click, and the sound does not show it |
| Open: a click could hide in a wide gap | 122 | 65 | another whale clicks just there |
| No gap of a tenth of a second | 2,021 | 813 | W01 says nothing |
| **All** | **3,243** | **1,951** | |

**The range with the open calls.** If W01 were wrong in every open call that can be read so, it would be right in 918 of 1,167 calls of the Gulf (79 of 100). If it were right in every one that can be read so, in 1,000 (86 of 100). In the Pacific 819 to 893 of 1,117 (73 to 80).

**Recorder by recorder,** right ones of the sure forecasts. Gulf: dep01_s1 11 of 11, dep01_s3 5 of 5, dep01_s7 2 of 2, dep02_s1 50 of 51, dep02_s3 6 of 6, dep02_s6 12 of 12, dep02_s9_2 74 of 81, dep03_s1 81 of 87, dep03_s3 43 of 46, dep03_s6 194 of 209, dep03_s7 48 of 52, dep03_s9 54 of 55, dep04_s3 154 of 160, dep04_s6 14 of 17, dep04_s7 0 of 1, dep04_s9 47 of 51. Pacific: phr_a_01 10 of 10, phr_b_08 0 of 1, phr_b_09 3 of 3, phr_b_12 1 of 1, phr_b_13 255 of 276, phr_b_15 107 of 137, phr_b_16 225 of 262 (all Pearl and Hermes Reef), saipan_a_03 0 of 2, saipan_a_07 137 of 216, hawaii_k_28 1 of 1, hawaii_k_33 4 of 8, hawaii_k_36 2 of 3, kauai_a_05 8 of 8, cross_a_02 1 of 2.

**Where the wrong ones sit.** In the Pacific 79 of the 176 come from one encounter off Saipan (20 March 2017), 52 of them long rows. Without it W01 is right there in 617 of 714 calls (86 of 100). Another 30 come from Pearl and Hermes Reef on 6 March 2023, mostly calls that go on slowly. In the Gulf the largest encounter (10 August 2019) has 14 of the 51. In 86 of the 227 wrong calls W01 misses by a single click.

## Is it more than counting?

Many calls are short anyway. So we hold every forecast against up to three calls of the same encounter that had not slowed at that click, with the same time and pace. Of those, 59 of 100 end within two clicks. After the wide gap it is 81. (Here every call counts as it was read, also the open ones.)

**A second trap lies in our reader.** If it stopped at wide gaps by itself, every wide gap would look like an ending. So it also read made-up calls whose gaps after click nine were shuffled. There the first wide gap foretells nothing, and nothing is what comes out: −1 of 100 (−6 to +5) in the Gulf, +1 (−5 to +7) in the Pacific.

**Late forecasts do as well as early ones.** At click 9 to 11 W01 is right in 192 of 209 Gulf calls, from click 12 on in 603 of 637. Over calls that had not slowed it gains +22 both times (11 to 34, and 12 to 30).

## A jump, or a length?

![Three panels of dots. Off Dominica nearly all calls lie right of the dashed line. In the Gulf most do, and nearly all of them are blue. In the Pacific many orange dots lie left of the line](../experiments/own-clicks/jumps.png)

*How to read it: each dot is one call with a sure forecast, none is left out. To the right: how many times wider its first gap of a tenth of a second is than the pace just before it. Up: how many clicks still follow. Blue ends as W01 says, orange does not. Right of the dashed line the pace breaks. Left of it the call was slow already.*

Off Dominica 73 of the 74 forecasts of W01 came after a jump, so nobody could tell the two apart. In raw sound we can. We added this question to the plan while the sound was being read, before anything was counted.

It held by its letter. **We would not build on it yet:**

- One encounter off Saipan carries most of it: 41 of the 59 wrong calls without a jump. Without this recorder the difference is +8.7 (.4 to 18.4), and +9.7 (−.9 to 20.8) for the second reader.
- In neither sea alone does the range stay above zero: +7.4 (−.5 to 16.0) in the Gulf, +34.4 (−.4 to 44.6) in the Pacific.
- More than half of the calls without a jump come from the Pacific recorders, where our eye and our reader disagree too often.
- With our misreading taken out it is +31.0 (−2.5 to 49.9), and +14.2 (−5.4 to 57.7) for the second reader. For these we had asked only that the difference itself lies above zero, not its range.

The plan had promised to show it from more sides ([output](../experiments/own-clicks/jump.txt)):

| The first wide gap, in times of the pace before it | below 1.15 | to 1.3 | to 1.5 | to 2 | to 3 | above |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| W01 right | 5 of 8 | 15 of 29 | 86 of 128 | 497 of 566 | 506 of 562 | 440 of 483 |
| of 100 | 63 | 52 | 67 | 88 | 90 | 91 |

Within the 43 encounters that have both kinds the difference is +17 of 100, for the second reader +6 (37 encounters). Against calls that had not slowed W01 gains +26 after a jump (21 to 31) and +13 without one (1 to 32), so even there it is not without use. The pace just before the gap matters little up to 80 ms. Slower than that 85 of 118 are right.

If it is true, W01 can be said without a clock: a rapid call ends soon after it breaks its own pace. @maksim201242 had asked for such a sign in hunting buzzes and did not find it there ([T-2436](../theories/current/ending-without-listener.md)). @aklto had seen in the Pacific tables that W01 loses nothing if every first wide gap of 1.6 times the single gap before it and more is dropped ([missed clicks](../experiments/w01-missed-click-results.md)). That speaks against us.

## Does the ground help?

In made-up calls yes, in both seas: +9.8 of 100 last clicks in the Gulf (7.6 to 12.1) and +5.7 in the Pacific (3.7 to 7.7). But the ground's echo of these calls is our own work.

**In real calls we see no sign of it.** 1,091 real calls end at another click if the ground is not asked. The second reader, which knows nothing of the ground, ends 159 times with the one reading, 147 times with the other, and 785 times elsewhere. The eye was sure in 8 of 20 such calls: twice it ended with the ground, never with the voice alone, six times with neither.

**W01 itself does not hang on the ground.** By the voice alone it is right in 714 of 767 Gulf calls, 93 of 100. What makes the difference is to follow one caller at all.

## How we tried to break it

| What else could make the result in the Gulf | What we found |
| --- | --- |
| Our reader ends calls at wide gaps by itself | shuffled made-up calls gain nothing (above) |
| **The last click is only an echo of the one before it** | then something would arrive at the same delay after the other clicks, too. It does after 4.9 of 100 clicks, 4.4 by chance. In none of the 524 calls with one last click after the gap does it after half of them ([output](../experiments/own-clicks/echoed.txt)) |
| A strange click after the end looks like a last one | of 232 made-up calls that end without slowing none was read as a right forecast. The second reader read 14 so |
| One big encounter | it has 176 of the 846 forecasts. Without it 633 of 670. Without any one encounter 94 of 100. Each encounter counted alike 92.5 |
| One recorder | 16 recorders. The one with most forecasts has 194 of 209 right, the lowest with more than two 14 of 17. At dep04_s7 there is one forecast, and it is wrong |
| Only the loud calls | 285 of 303 at 22 to 26 dB over the noise, 315 of 333 up to 32 dB, 195 of 210 above |
| Only calls that are easy to read | without a hole 585 of 609. Where the ground changed the end 143 of 162 |
| The recording stops | after every one of these calls we read on for more than .6 s |
| The two readers together | where both are sure and agree 421 of 437 |

([Output for both seas](../experiments/own-clicks/around.txt))

## What the eye says

68 pictures of calls, drawn by lot, showed only the first nine clicks. Claude wrote down where the whale clicks on before the key was opened and before anything was counted ([output](../experiments/own-clicks/look.txt), [every picture](../experiments/own-clicks/looked.csv)). It was sure of 40. The plan holds it against the reader where the reader had said right or wrong. These are all the calls where the two disagree:

| Call | Reader | Eye | What differs |
| --- | --- | --- | --- |
| 3, Gulf | wrong, 3 left | right | one click more or less |
| 39, Gulf | right | no wide gap | the reader missed four clicks of a long row, so gaps look wide |
| 59, Gulf | wrong | no wide gap | the row goes on beyond the end of the picture |
| 5, Pacific | right | wrong | the call goes on slowly for eight more clicks, the reader stopped |
| 47, Pacific | right | wrong | the same, with four more clicks |
| 43, Pacific | right | no wide gap | the reader missed one click |
| 38, Pacific | wrong | no wide gap | the row goes on beyond the end of the picture |

Two of the seven are no real disagreement, because the picture was too short for a long row. Without call 38 the Pacific would have passed. We keep to the plan. **The others show two weak spots of our reader. It loses callers that go on slowly (5 and 47). And in long rows it misses a click and takes the hole for a wide gap (39 and 43). Both make W01 look better than it is.** Of the calls read as right of which the eye was sure this concerns 3 of 7 in the Pacific and 1 of 9 in the Gulf.

## What it does not show

- **Whose clicks they are, for certain.** There is one microphone and no tag. "The caller's clicks" are those that sound alike, are about as loud and come by the same way. Two whales side by side with one voice would still be one to us.
- **That a call is over for the whale.** We say that no further click of the caller can be heard for .6 s. It may click on more softly, or turn away.
- **A clean reading of whole calls.** Of the made-up calls the reader gets every click right in 46 of 100 in the Gulf and in 23 in the Pacific. For W01 it only has to find the wide gap and the end.
- **Rapid calls only.** W01 speaks of calls with nine clicks and more at a pace of 30 to 60 ms. Most calls of sperm whales are shorter, and nothing here is about them.
- **Many whales, for certain.** The Gulf forecasts come from 68 encounters on 63 days at 16 recorders, 2018 to 2020. The same group can have passed twice.
- **Meaning.** Not why the pace breaks, nor whether another whale listens for it. Hunting buzzes slow down before they end, too, with nobody to talk to ([T-2436](../theories/current/ending-without-listener.md)).

## How it was checked

- **When what was public.** The [plan](https://github.com/Tenischev/whales2human/blob/4c320cf102ac52ed430f190cf173122d918e1e5c/experiments/own-clicks/plan.md) with all programs, the list of stretches and the SHA-256 of every recording was online at 03:32:01 UTC on 26 December. The test sound was read from 03:32:06. The fourth rule was online at 03:42:16 ([version](https://github.com/Tenischev/whales2human/blob/3c011f9b9fb5c9df129b6dc4aaafe85a3ec4fa8d/experiments/own-clicks/plan.md)). All calls as read and the words of the eye were online at 04:56:29 ([version](https://github.com/Tenischev/whales2human/tree/c7e13f7078b92913ec4f806d9cbae139c5b434b1/experiments/own-clicks)). The first count ran at 05:07:08, that of rule 4 at 05:10:38.
- **A second program** written from the words of the plan, in plain Python without libraries, gives the same words for 5,188 of the 5,194 calls and the same verdicts ([recount.py](../experiments/own-clicks/recount.py), [output](../experiments/own-clicks/recount.txt)). In the other six a gap lies right at a limit, and the table is rounded to a tenth of a millisecond. For the same reason it compares 539 of 666 calls in the Gulf and not 537 of 663.
- **The recordings are not new to us, the endings are.** We had used them for other questions: when whales make rapid calls ([T-2871](../theories/failed/gulf-fast-start.md)), what the others do after a call ([T-2886](../theories/failed/after-a-call.md)), the callers' voices ([#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086)). The finder behind these lists stops at nine clicks. We knew how many of its calls have a gap of 100 ms at click nine (the plan names the numbers), and nothing of what follows.
- **What needs no sound.** All counts run from tables in [this folder](../experiments/README.md#when-the-pace-breaks). The [603 recordings](../experiments/own-clicks/recordings.csv) are listed with size, MD5 and SHA-256. The five behind most forecasts:

| Recording (start, UTC) | Sure forecasts | SHA-256 |
| --- | ---: | --- |
| `20170320_053130` at saipan_a_07 | 91 | `4d033f4c3777abdcc9c535e034ed87002490d6537d7ff01211f01e2e7d62e14b` |
| `20190810_015712` at dep03_s6 | 78 | `7939a4fa33a2aa7d9483c1b99d658792309ff0cd0c75fe3b3f3b6bf136594277` |
| `20170320_034630` at saipan_a_07 | 74 | `480b91a17cf0df59a126371948a4d7e1f9bbd0a79caa6b274c5ae4d1bbeaa038` |
| `20190810_025714` at dep03_s6 | 49 | `6fa97af1e55d8fe90e18ed4845e1216e125f74f1468eb33775c15e187082e650` |
| `20170320_044000` at saipan_a_07 | 49 | `a51cfd597328e709c0cb0ffc17acdfa71943de8857300695463b8c6283ec0540` |

## What it means for W01 and T03, and what comes next

- **The test that T03 asks for has been done once in one sea.** The calls were marked by a program that knows nothing of endings, the sound goes on after the end, a second reader and the eye checked it, and W01 keeps its gain over matched calls. The cut of the tables did not make it.
- **The Pacific needs a better reader for slow endings,** and a new look by eye with pictures that are long enough. Both need a plan first, and calls that we have not looked at.
- **A jump or a length:** any table of calls with their gaps can test that again. It takes calls that are slow before the gap.
- **Hear the caller first.** Whoever counts rhythms in raw sound can use [ear.py](../experiments/own-clicks/ear.py). It gives the clicks of one caller. Without that W01 could not even start in nine of ten calls here.

## Thanks

The sound is that of BOEM, Cornell University and the Woods Hole Oceanographic Institution in the Gulf ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)) and of NOAA in the Pacific: Pacific Islands Passive Acoustic Network at 200 kHz, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95) ([SPIPAN](../SOURCES.md#spipan-pacific-islands-seabed-recordings)). The times of the made-up calls are those of whales off Dominica, marked by Sharma and others ([S01](../SOURCES.md#s01-dominica-dialogues)). W01 and T03 are the work of many here. @ponikarovskii (T-1765) and @meowfield (T-1564) had tried raw sound before us, @aklto had asked what missed clicks do to W01, and @maksim201242 had asked for a sign in times of the pace in hunting buzzes (T-2436).
