# NEW · Does the echo off the ground tell who made the call? It tells the place, not the whale (Pearl and Hermes Reef, planned test, main rule failed)

26 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [PR to follow](https://github.com/DenisSergeevitch/whales2human/pulls/Tenischev) · [Plan](../../experiments/echo-tells-who/plan.md) · [Replay](../../experiments/README.md#does-the-ground-tell-who-called)

**A microphone near the sea floor hears every click twice: straight, and a moment later off the ground. This echo is a fingerprint of the place from which the call came. We had hoped that it also tells who called. In our planned test it did not.**

- **The fingerprint is real.** In 85 of 100 calls the echo of one half of the clicks looks like that of the other half. With a call from another hour it is alike in only 3 of 1,000.
- **It does not name the caller.** The pulses of the whale's own head say whether two calls have one voice or two. The echo guesses that no better than a coin: .47, where .50 is chance and we had asked for .65. On the sound on which we made the rules it was .78.
- **Two voices often share one echo.** That is the reason, and we found it afterwards. In 9 of 17 pairs of calls with two different voices both had the same echo. Whales that call one after the other are probably close together, and one place has one echo.
- **Still, place and voice go together.** Calls with one echo sound more alike than calls with two (.71, this rule held). So the echo can help the voice. It cannot replace it.

![Four panels of dots, known sound left, the test right. In both the blue dots, one voice, lie above the grey band in two of three cases. The orange dots, two voices, lie mostly below it on the known sound, but 9 of 17 lie above it in the test](../../experiments/echo-tells-who/pairs.png)

*How to read it: each dot is two calls up to 20 s apart, none is left out. Blue: the pulses of the head say "one voice". Orange: they say "two voices". The higher the dot, the more alike are the two echoes. If the echo told who called, all blue dots would lie above the grey band and all orange ones below it. Blue does as well in the test as before, 65 of 100 lie above. Orange does not. The marks give [the reason for each dot on the wrong side](#every-pair-with-a-reason).*

**How to read the table.** Each row is one question, with the line that we had drawn before the count. *Told apart* means: how often a pair of the one kind has a higher value than a pair of the other. .50 is chance, 1.00 is never wrong. In brackets stand two 95% ranges. The first comes from drawing whole encounters by lot, the second from drawing stretches of five minutes.

| Question | What was asked for | Known sound | **The test** | Held? | In plain words |
| --- | --- | --- | --- | --- | --- |
| 1. Is there a fingerprint? | 50 of 100 calls steady, at most 2 of 100 alike by chance | 84, and .4 | **85, and .3** | held | the ground marks nearly every call with its place |
| 2. Does it tell who, judged by the spacing of the head's pulses? | told apart .65 or more, both ranges above .50 | .78 (.71 to .89; .70 to .87), 190 and 68 pairs | **.47** (.26 to .72; .27 to .71), 51 and 17 pairs | **not held** | no better than a coin |
| 3. Does it tell who, judged by the whole row of pulses? | the same | .72 (.66 to .75; .66 to .77), 533 and 463 pairs | **.71** (.64 to .75; .62 to .78), 245 and 96 pairs | held | calls with one echo also sound more alike |
| 4. Does a quick next call come from the same whale? | from one place: both lower ends above 50 of 100. With one spacing: above 37 | 69 (62 to 83; 60 to 78) and 86 (71 to 93; 76 to 94) | **77** (64 to 88; 64 to 89) of 64 next calls, and 9 of 9 | held, but it counts for nothing | by our plan it speaks of whales only if rules 2 and 3 hold. Now we know why: "from one place" is not "from one whale" |

**Rules 2 and 3 were to carry the question together. One of them failed, so the answer is no.**

## Why ask

Most recordings of sperm whales come from one microphone near the sea floor. It has no direction, so nobody knows which whale made which call. @Tenischev set the goal and gave the reason to hope: whoever accounts for the echoes should know better who called. We asked it first [behind a ship](https://github.com/DenisSergeevitch/whales2human/pull/3137), where echoes hardly disturb. Near the sea floor they come with every click.

@vezmenov had asked near the Bahamas whether reflected paths tell two callers apart. There one late pulse fitted two whales, and no caller could be named ([T02](../current/bahamas-echo.md)). We knew of no test with the ground's echo of calls.

## How it works

1. **The witness is the ground.** What arrives 7.2 to 40 thousandths of a second (ms) after a click is mostly the same click, sent back by the ground. We divide the click out. The answer of the ground is left, and that depends on where the caller is.
2. **The judge is the whale's head.** A click is a row of pulses, because the sound runs to and fro in the head. The time between them, the *spacing*, differs from whale to whale ([T-2686](../../discoveries/who-clicks.md)). We read it from the first 6.4 ms alone. So the judge does not hear the witness.
3. **The question.** Take two calls up to 20 s apart. If both have one spacing, are their echoes more alike than if they have two? We hold only pairs of equal age against each other, because the shorter the time, the more alike everything is.
4. **Rules from two recorders, test on seven others.** All hang near the sea floor at Pearl and Hermes Reef in the Hawaiian Islands, 2010 to 2024. 1,707 calls were known, 814 are the test. The plan, all programs and the list of the 302 recordings were public before the test sound was read for this question.

## Every pair, with a reason

68 pairs stand behind rule 2. Each gets the first reason that fits. We set the reasons after the count ([every pair](../../experiments/echo-tells-who/every-pair-explained.csv), [output](../../experiments/echo-tells-who/explain.txt)). A second reader that works by other means finds the same two spacings in 63 of the 68.

| The head says | The ground says | Pairs | Reason |
| --- | --- | ---: | --- |
| one voice | one place | 33 | as we had hoped |
| one voice | not one place | 6 | the echo of one of the two calls is not even like itself, it is too faint or disturbed |
| one voice | not one place | 8 | 10 s or more apart: the whale has moved on, or its echo has changed |
| one voice | not one place | 4 | **we do not know** |
| two voices | two places | 6 | as we had hoped |
| two voices | **one place** | **8** | **two whales in one place, or one whale that has turned** |
| two voices | between the lines | 1 | the echoes are half alike |
| two voices | one place, or between | 2 | the spacings differ, but the rows of pulses are alike. The judge may have misread one whale |

**The 8 pairs of two voices in one place come from five moments, each in an encounter of its own.** These are all calls with a clear spacing around them:

| When (UTC) | Spacings one after the other, in ms | What we make of it |
| --- | --- | --- |
| 6 May 2023, 14:05 | **2.40**, 4.08, 4.02, **2.30** within 30 s | two voices in turn. The echoes of the last three are alike (.64 and .42), that of the first is half like the second (.16) |
| 26 May 2024, 09:29 | 4.10, 4.10, **3.16**, 4.04 within 44 s | in turn, alike .36 and .69 |
| 26 June 2024, 22:47 | 3.92, **4.46**, 3.92 within 47 s | in turn, alike .26 |
| 26 June 2024, 21:25 | 3.34, **2.82** within 9 s | two voices, once each, alike .39 |
| 3 June 2023, 03:42 | 2.44, 2.40, 2.40, **2.26**, **2.52** within 34 s | perhaps one whale whose spacing is hard to read. Then the echo is right here (.70 and .59) and the judge wrong |

## Why it failed

![Three pairs of calls. In the first the pulses of the head and the echo off the ground are the same in both calls. In the second both differ. In the third the pulses differ, 3.16 and 4.04 ms, but the echoes look the same](../../experiments/echo-tells-who/three.png)

*How to read it: left the pulses of the head, right what the ground sends back. The first call goes up in blue, the second one down in orange. Where the two mirror each other, they are alike. In the third pair the heads differ and the ground is the same.*

1. **Two whales in one place have one echo, and that does happen.** Seventeen times two calls ran at the same moment, 12 times on the known sound and 5 times in the test. There two whales called for sure. Their echoes are not alike in 9 cases, half alike in 5 and alike in 3. Of 2,512 pairs of calls an hour or more apart 9 are alike.
2. **The ground is not blind.** If every place sounded the same, that would explain our result, too. But two calls of one encounter, 3 to 10 minutes apart, are alike in only 6 of 100 cases in the test (127 of 2,034) and in 3 of 100 on the known sound (225 of 7,780). Two voices within 20 s are alike in 9 of 17 cases, and in 16 of 68 on the known sound. So if the judge is right, a whale that calls shortly after another one is often where that one is.
3. **At this spot the echo is mostly one single copy.** At phr_b_15 and phr_b_16 the strongest copy holds about 40 of 100 parts of the whole echo, at phr_a_04 only 17. One copy says little more than the angle at which the sound arrives. By our estimate two callers have the same echo if their angles differ by less than about .3 degrees, some 5 to 10 m for whales 1 to 2 km away.
4. **The judge may err.** The pulses of a head look different from the side ([Zimmer and others 2005](../../SOURCES.md#s-oax-off-axis-pulse-structure)). One whale that turns between two calls could count as two. The voices in turn speak against it in three of the five moments, but they do not rule it out.
5. **It is not only the small number.** The known sound did better than the test by .31 (.07 to .54, whole encounters drawn by lot).

All of this was asked after the count ([output](../../experiments/echo-tells-who/after.txt)). It explains, it does not prove.

## Two faults of our own

**The witness heard a little of the voice.** The pulses of a head come again at twice and three times the spacing. If twice the spacing is later than 6.6 ms, the third pulse stands in our fingerprint. The plan had overlooked that, and the check that should have found it could not. So we counted again with a fingerprint that begins at 10.4 ms: rule 2 fails as before, .48 (.26 to .74; .27 to .72). Rule 3 holds, .66 (.58 to .72; .59 to .73). The first half of rule 4 no longer holds, 69 of 100 (48 to 88; 53 to 84). A weak fourth pulse may still be in it.

**The list of calls comes from our older finder,** which adds up energy in too few digits after a loud moment. @GusevV1987 [had found that](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069). Two calls of the test are not found again without the fault. Leaving them out changes no verdict: .47 and .70.

## How we tried to break it, or to save it

| Change | Rule 2, the spacing | Rule 3, the row |
| --- | --- | --- |
| **as planned** | **.47** (.26 to .72; .27 to .71) | **.71** (.64 to .75; .62 to .78) |
| *evened out*, so that faint calls are not at a loss. Asked: .60 | .54 (.34 to .71; .34 to .74) | .71 (.65 to .75; .64 to .77) |
| only spacings that show a second hump at twice the time, as a head does. Asked: .60 | .44, only 18 and 6 pairs | |
| lines drawn elsewhere | .00 to .53 | .67 to .80 |
| only pairs of the same encounter against each other | .54, 7 encounters | |
| without the encounter with the most pairs | .44 | .70 |
| without each encounter in turn | .44 to .53 | .69 to .72 |
| a second reader that works by other means | .47 (.27 to .76; .26 to .74) | .73 (.56 to .82; .61 to .82) |
| the spacing from the cepstrum, the common way | .55 (.43 to .77; .41 to .75) | |
| calls .5 to 5, 5 to 10 and 10 to 20 s apart | .21, .79, .35 (1, 4 and 12 pairs with two voices) | .75, .73, .67 |

The .00 comes from lines that leave only 14 and 4 pairs or fewer. Under the second reader rule 1 is not held, by one point: 49 of 100 calls are steady where we had asked for 50. It is the stricter one, on the known sound it found 53.

**What else tells the voices apart?** The echo competes with ears that know much less:

| An ear that knows only | Known sound | The test |
| --- | --- | --- |
| the echo off the ground | .78 | .47 (.26 to .72; .27 to .71) |
| how loud the two calls are | .54 | **.71** (.54 to .84; .54 to .86) |
| how long ago the first call was, within each class of age | .52 | .59 |
| how steady the two echoes are | .59 | .40 |

In the test loudness did better than the echo, by .24 (.00 to .45). On the known sound it was the other way round. We make no rule of it. But who builds on this should take loudness along. @rskvazh had found for hunting clicks that loudness and tone tell whales apart for some seconds ([T-2110](../current/s09-wideband-hear.md)).

## What it does not show

- **That the echo knows nothing of the caller.** The range of rule 2 goes up to .72, and rule 3 held. Shown is only that it does not name the caller by itself.
- **That the whales lay side by side.** This explanation came after the count. A test of its own has to show it.
- **Many places.** 64 of the 68 pairs behind rule 2 come from two recorders at one spot, phr_b_15 and phr_b_16, from March 2023 to June 2024. All 68 come from 16 encounters on 12 days at 4 recorders. Rule 3 stands on 25 encounters, 19 days and 6 recorders.
- **Other seas.** At 12 recorders off Hawaii, Saipan and Cross Seamount we looked without a vote ([output](../../experiments/echo-tells-who/other.txt)). There is a fingerprint, too, in 66 of 100 of the 219 calls. But only 2 and 2 pairs have two clear spacings, so nothing can be said about who. At the Kona recorder hawaii_k_33 none of 40 calls is steady. #3086 had already said that too many calls in its list are no calls. In the Gulf of Mexico the echo often comes so early that it falls among the whale's own pulses.
- **Whales that we do not hear.** If the second whale is too faint for our list, the next call in the list is again one of the first.
- **Meaning.** Not who answers whom, nor why.

## How it was checked

- **A second program** written from the words of the plan, in plain Python without libraries, counts the same: .47, .71, 77 and 100 ([recount.py](../../experiments/echo-tells-who/recount.py), [output](../../experiments/echo-tells-who/test-recount.txt)).
- **Two other readers** of the sound are in the table above ([second](../../experiments/echo-tells-who/test-second.txt), [cepstrum](../../experiments/echo-tells-who/test-cepstrum.txt)).
- **What the test could see.** Drawn by lot from the known sound, rule 2 holds in 84 of 100 tries and is undecided in 12. If the echo knows nothing of the caller, it holds in 4 ([output](../../experiments/echo-tells-who/power.txt)). The test had fewer pairs than these tries, 51 and 17 instead of 93 and 36, because the calls there stand further apart.
- **When what was public.** The [plan](https://github.com/Tenischev/whales2human/blob/9dbfe8d29/experiments/echo-tells-who/plan.md) with all programs was online at 23:57:52 UTC on 25 December. The test sound was read from 23:57:53 and counted from 23:59:12.
- **The recordings are not new to us, the question is.** We had used them before: the first 7 ms of these calls in #3086, their echo off the waves in [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994), the ground's echo of hunting clicks in [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) and of 14 calls in [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975). Nobody had held the ground's echoes of two calls against each other.
- **What needs no sound.** All counts of the test run from tables in [this folder](../../experiments/README.md#does-the-ground-tell-who-called). The [302 recordings](../../experiments/echo-tells-who/recordings.csv) are listed with size, MD5 and SHA-256.

## What it is good for, and what comes next

- **Place and voice together.** One echo and one voice: that is one whale. One echo and two voices: two whales in one place, or one that has turned. Two echoes say little, because the echo of one whale changes within some ten seconds. Whether a rule that uses both beats the voice alone needs calls that nobody has read for this. The calls off American Samoa in the same list are still unread.
- **Are whales that answer each other side by side?** One microphone can measure that, without a tag: two voices, one echo. We saw it in 25 of 85 pairs within 20 s, on both sets of sound together, and in 14 of 152 pairs 20 to 60 s apart. Two calls of one encounter 3 to 10 minutes apart have one echo in 4 of 100 cases. This is a lead from known sound and no result.
- **A test with known callers.** Our judge is the head of the whale, and it can err. A direct test needs a microphone some metres above the ground beside others that give the direction of each call. We know of no public recording of that kind with calls. Whoever has one can use the programs of this folder.

## Thanks

The sound is NOAA's: Pacific Islands Passive Acoustic Network at 200 kHz, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95) ([SPIPAN](../../SOURCES.md#spipan-pacific-islands-seabed-recordings)). The spacing as a judge goes back to [T-2686](../../discoveries/who-clicks.md) by @gulldan, the question to [T02](../current/bahamas-echo.md) by @vezmenov. The list of calls is that of [#3086](https://github.com/DenisSergeevitch/whales2human/pull/3086).
