# T-3250 · In raw sound from the Gulf of Mexico a rapid call ends as W01 says, once only its caller's clicks count (planned test; no verdict for the Pacific Islands)

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Plan](../experiments/own-clicks/plan.md) · [Details](../experiments/own-clicks/details.md) · [Replay](../experiments/README.md#when-the-pace-breaks)

**[W01](closing.md) says: once a rapid call has its first gap of a tenth of a second, at most two more clicks follow. It was found in tables of calls that people or programs had cut out before. We took raw sound, followed one caller at a time and listened on past the end. In the Gulf of Mexico W01 was right in 795 of 846 calls, 94 of 100. But if every click counts that the microphone hears, it cannot even start in 92 of 100 of these calls.**

- **It held in the Gulf,** by both rules of our plan and for both of our readers.
- **No verdict for the Pacific Islands.** W01 was right in 754 of 930 calls there, 81 of 100, and the count passes both rules. But in a look by eye before the count 4 of 13 calls were read otherwise. Our plan allows one in four.
- **The sign seems to be a break in the pace, not a length.** That rule held, too, but narrowly.
- **Most rapid calls in the Gulf end without any sign.** In 62 of 100 no gap of a tenth of a second comes at all, and W01 says nothing.

![Five bars for each sea. With every click that is heard W01 cannot start in 2,987 of 3,243 calls of the Gulf and in 1,825 of 1,951 of the Pacific. With the caller's clicks alone it is right in 795 and wrong in 51 in the Gulf, right in 754 and wrong in 176 in the Pacific](../experiments/own-clicks/ways.png)

*How to read it: each bar is the same set of calls, heard in another way. Blue: W01 is right. Orange: it is wrong. White: it cannot start, because echoes and other whales fall between the clicks. Dark grey: a click may be missing, and that would change the word. Light grey: the call ends without a gap of a tenth of a second, so there is no forecast. The fourth bar is the test, the fifth one a second reader that works by other means.*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. *Right* means: at most two more clicks. In brackets stand 95% ranges, from drawing whole encounters by lot. All numbers but the counts are in 100 calls. The second reader gives the same verdicts ([its numbers](../experiments/own-clicks/details.md#the-four-rules-with-both-readers)).

| Question | Asked for | Gulf of Mexico | Pacific Islands | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. More than counting? | more right ones than among calls that had not slowed at that click | 537 of 663 right, 389 expected: **+22** (13 to 29) | 543 of 683, 350 expected: +28 (22 to 35) | Gulf **held**, Pacific **undecided** | after such a gap a call is over sooner than its number of clicks would say |
| 2. As good as published? | 80 or more once our own misreading is taken out | 94 as read (92 to 96), **100** (95 to 100) without our misreading | 81 as read (73 to 90), 84 (73 to 97) | Gulf **held**, Pacific **undecided** | off the Caribbean islands it had been 95, in the Pacific tables 94 |
| 3. Does the ground's echo help to find the end? | in made-up calls, more last clicks found than by the voice alone | 75.5 against 65.7 | 57.2 against 51.5 | **held**: +7.9 (6.4 to 9.5) | the echo that others filter away is of use |
| 4. Is the sign a jump, and not a length? | more right ones if the gap is 1.5 times the pace before it or more | 741 of 784 after a jump, 54 of 62 without one | 702 of 827, 52 of 103 | **held, narrowly**: +25.3 (2.5 to 38.3) | the call breaks its own pace, a tenth of a second is only where we notice it |

## Why ask

W01 is the project's best forecast of a sound. But its page names two doubts. The cut of the tables could make the ending. And nobody could say whether the clicks after the gap are the caller's own. [T03](../theories/current/endings.md) asks for a test in new sound that goes on after the supposed end.

@Tenischev set the goal and gave the tool: whoever accounts for the echoes should read the pattern better. Near the ground a microphone hears every click again and again, off the ground and off the surface, and other whales click in between. Two had tried raw sound before, and the calls ran together ([T-1564](../theories/current/blind-audio-w01.md) by @meowfield, [T-1765](../theories/current/gulf-codas.md) by @ponikarovskii). We see the same: with every click that is heard W01 speaks in 198 of the 3,243 Gulf calls and is right in 54.

## How one caller is followed

1. **Take a row of clicks that are alike,** as loud as each other and at a steady pace.
2. **Walk on, click by click.** A sound belongs to the caller if it sounds like the caller's nearest clicks, is about as loud, is not another whale, and does not come where the caller's own echo off the surface would come.
3. **Ask the ground.** What arrives in the 20 thousandths of a second (ms) after a click has come by way of the ground. It is the same for all clicks from one place. So a click that has the caller's echo behind it is probably the caller's.
4. **Go on past the end,** until no click of the caller comes for .6 s. The program knows nothing about how calls end.
5. **Look again at holes.** Where the pace asks for a click and none was heard, the program lays the caller's nearest clicks over the sound once more.

Then W01 is asked, unchanged. If an unheard click could change its word, the call is *open*. All rules stand in the [plan](../experiments/own-clicks/plan.md).

![Three calls in raw sound with the caller's clicks in blue and all other sounds in grey. In the Gulf a gap of 139 ms, 2.1 times the pace before it, then one more click. At Pearl and Hermes Reef a gap of 280 ms, then none. Off Saipan a gap of 239 ms, then three more clicks, while a louder whale begins to call](../experiments/own-clicks/call.png)

*How to read it: three calls drawn by lot, a right one in each sea and a wrong one. Up: how loud the sound is over the noise. Blue: what we take for the caller's clicks. Grey: echoes and other whales. In the last call a louder whale begins just when the pace breaks, and the three clicks that make W01 wrong lie among its clicks.*

## Every call has its place

5,194 calls pass the opening of W01, and none is left out. Of the 3,243 in the Gulf W01 is right in 795 and wrong in 51, 376 are open, and 2,021 end without a wide gap. In the Pacific it is right in 754 and wrong in 176, 208 are open, and 813 end without one. **Of the 227 wrong ones 112 are rows of more than 25 clicks,** as hunting whales make them, and 88 are calls that jump and then go on slowly. [Every reason, every recorder, every encounter](../experiments/own-clicks/details.md#every-call-with-a-reason).

If W01 were wrong in every open call that can be read so, it would still be right in 79 of 100 calls of the Gulf and 73 of the Pacific.

## What could fool us

- **Many calls are short anyway.** So every forecast is held against calls of the same encounter that had not slowed at that click, with the same time and pace. Of those, 59 of 100 end within two clicks, after the wide gap 81.
- **Our reader could stop at wide gaps by itself.** It also read made-up calls whose gaps were shuffled. There the wide gap foretells nothing, and nothing is what comes out: −1 of 100 (−6 to +5) in the Gulf, +1 (−5 to +7) in the Pacific.
- **One big encounter has 176 of the 846 Gulf forecasts.** Without it 633 of 670 are right. The 846 come from 68 encounters at 16 recorders.
- **The last click could be an echo of the one before it.** Then something would come at that delay after the other clicks, too. It does after 4.9 of 100 of them, 4.4 by chance.
- **The eye.** Before the count Claude marked the end in 68 pictures and was sure of 40. The reader had said right or wrong in 29 of these, and in 7 the eye gave another word. Two show that the reader loses callers that go on slowly, two more that it misses clicks in long rows. Both make W01 look better than it is, above all in the Pacific.

[All checks](../experiments/own-clicks/details.md#how-we-tried-to-break-it) · [what the eye says, call by call](../experiments/own-clicks/details.md#what-the-eye-says)

## A jump, or a length?

![Three panels of dots. Off Dominica nearly all calls lie right of the dashed line. In the Gulf most do, and nearly all of them are blue. In the Pacific many orange dots lie left of the line](../experiments/own-clicks/jumps.png)

*How to read it: each dot is one call with a sure forecast, none is left out. To the right: how many times wider its first gap of a tenth of a second is than the pace just before it. Up: how many clicks still follow. Blue ends as W01 says, orange does not. Right of the dashed line the pace breaks. Left of it the call was slow already.*

Off Dominica 73 of the 74 forecasts of W01 came after a jump, so nobody could tell the two apart. In raw sound we can. If it is true, W01 can be said without a clock: a rapid call ends soon after it breaks its own pace. **We would not build on it yet.** One encounter off Saipan carries most of it, and in neither sea alone does the range stay above zero ([more sides of it](../experiments/own-clicks/details.md#a-jump-or-a-length)).

## What it does not show

- **Whose clicks they are, for certain.** There is one microphone and no tag. Two whales side by side with one voice would still be one to us.
- **That a call is over for the whale.** We say that no further click of the caller can be heard for .6 s. It may click on more softly, or turn away.
- **That the ground's echo helps in real calls.** In made-up calls it does. In real ones nobody knows the end, and [we see no sign of it](../experiments/own-clicks/details.md#does-the-ground-help). W01 does not hang on it: by the voice alone it is right in 93 of 100 Gulf calls.
- **Anything about shorter calls,** and most calls of sperm whales are shorter.
- **Meaning.** Not why the pace breaks, nor whether another whale listens for it. Hunting buzzes slow down before they end, too ([T-2436](../theories/current/ending-without-listener.md)).

## How it was checked

The [plan](https://github.com/Tenischev/whales2human/blob/4c320cf102ac52ed430f190cf173122d918e1e5c/experiments/own-clicks/plan.md) with all programs and the SHA-256 of every recording was public at 03:32:01 UTC on 26 December, before the sound was read. Rule 4 was added at 03:42:16, while the sound was being read and before anything was counted. A second program, written from the words of the plan, gives the same verdicts. We had used these recordings for other questions, but never looked at endings. All counts run without sound. [Every time, every recording and its SHA-256](../experiments/own-clicks/details.md#how-it-was-checked).

## What comes next

- **The test that T03 asks for has been done once in one sea,** and W01 keeps its gain there. The cut of the tables did not make it.
- **The Pacific needs a better reader for slow endings,** and a new look by eye. Both need a plan first, and calls that we have not looked at.
- **Hear the caller first.** Whoever counts rhythms in raw sound can use [ear.py](../experiments/own-clicks/ear.py). It gives the clicks of one caller.

The sound is that of BOEM, Cornell University and the Woods Hole Oceanographic Institution in the Gulf ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)) and of NOAA in the Pacific ([SPIPAN](../SOURCES.md#spipan-pacific-islands-seabed-recordings), [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95)). The times of the made-up calls are those of whales off Dominica, marked by Sharma and others ([S01](../SOURCES.md#s01-dominica-dialogues)).
