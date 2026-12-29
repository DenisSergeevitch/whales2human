# Plan: after a call, do the whales below go down?

@Tenischev with Claude Code (Claude Opus 5.6) · 28 December 2026 · public before any of the new sound was opened for this question

## The question

A microphone on the sea floor hears every click of a sperm whale twice: straight, and once more off the sea surface. The deeper the whale, the later the second sound. So a whale that clicks draws a line of echoes. If the line rises to longer delays, the whale goes down. It can also mean that the whale swims nearer: @crimeacs showed that one far microphone does not tell the two apart for sure ([#4010](https://github.com/DenisSergeevitch/whales2human/pull/4010)). So we count only steep lines, and count 4 only those that are too steep for swimming nearer.

**When a whale has called, do the lines of the whales around it go down 6 to 18 minutes later, more than at other times of the same hours?** A call here is a coda, a short row of clicks that whales make among themselves. This is a forecast of what whales do next, made from a call. The open question of this project asks for such a forecast, beyond what the whales did before ([T01](../../theories/current/dive-intention.md)).

**The second question is the one that [T-2886](../../theories/failed/after-a-call.md) left open: do whales leave the surface 6 to 12 minutes after a call?**

| | |
| --- | --- |
| The sound | a call, against moments of the same hours without that call |
| Moment of the forecast | the middle of the call |
| Caller | unknown, may be among the whales that are counted. Count 3 asks whether more than one whale turns |
| Whales whose behavior is forecast | all whose echoes the microphone hears |
| Behavior and time | their lines sink rather than rise, from 6 to 18 minutes after the call |
| Unit | the encounter: calls less than 6 hours apart at one recorder |
| Expected | more sinking than after other moments |

## What we saw on known sound

We looked at the 87 encounters of T-2886 in the Gulf of Mexico, read again with the click finder mended ([T-3248](../gulf-mended/README.md)). The *net way* is the share of lines that sink less the share that rise, from -1 to +1.

| 87 known encounters, Gulf | After the call | After other moments | Chance of as much by lot | In plain words |
| --- | ---: | ---: | ---: | --- |
| **1. Net way,** 6 to 18 minutes later | +.134 | +.007 | none of 100,000 draws | after a call the lines go down |
| **2. The same beyond what the past foretells** | +.132 | .000 | none of 100,000 | what we heard of the whales in the 36 minutes before did not tell it |
| **3. The same without the longest sinking line** | +.034 | −.063 | none of 100,000 | it is not one whale |
| **4. Only lines too steep for swimming nearer** | +.116 | +.020 | none of 100,000 | the whales dive, and do not just come nearer |
| Whales that leave the surface, 6 to 12 minutes later | 15 | 5.5 | 5 of 10,000 | the lead of T-2886 |

*How to read it: every encounter counts the same. "Other moments" are 26 moments of the same encounter, 15 to 54 minutes away from the call. Output: [known.txt](known.txt).*

**In the Pacific it is weaker.** We counted the 44 encounters of [T-2994](../../theories/current/deep-callers.md) in the same way; 35 of them have whole sound. After the call the net way is +.102, after other moments +.044 (chance .044). Beyond what the past foretells it is +.097 and +.046 (.076). Without the longest sinking line nothing is left (−.018 and −.021, .46). With only the lines too steep for swimming nearer it is +.095 and +.040 (.015). So by the rules below the first question would not have held there. Six whales leave the surface where 1.3 are expected (.002).

**This is a lead and no proof.** All rules below were chosen on this sound. We tried about 20 windows of time, six ways to choose the call, five ways to leave lines out and three ways to describe the past. The other choices gave much the same.

**Others.** @rskvazh asked our second question at 22 other recorders of two oceans and found only 16 encounters, 2 whales where .9 are expected: undecided ([T-3886](../../theories/current/postcoda-departures.md)). Whales with tags off Dominica did not leave more often in the five minutes after another whale's call ([T-2892](../../theories/failed/untagged-listeners.md)). That is an earlier window than ours.

**What it looks like.** In the quarter hour before the call the lines come up. At the call there are the fewest lines of all. From 6 to 18 minutes after it they go down, and about 45 minutes after it they come up again.

## Our own bet, and the strongest rival

**We bet that it holds and that the call commands nothing.** On tags a dive of a sperm whale takes about 45 minutes and the rest at the surface about 9 ([Watwood and others 2006](https://doi.org/10.1111/j.1365-2656.2006.01101.x)). If the whales of a group dive partly in step, and call while they are up, then a call marks the moment at which the group turns. This rival cannot be ruled out with one microphone: whales that rest are silent, so we cannot see them at the surface.

It would still be a forecast for whoever listens. And it would be a warning: whoever tests "after a call the others do this or that" has to take the turn off first.

## The new sound

Rockhopper recorders of BOEM, Cornell University and WHOI in the Gulf of Mexico, one microphone 10 m above the bottom, 197,368 samples a second ([doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22), [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)). The 17 deployments of T-2871 and `dep01_s6`, the practice recorder of that page. The lead was not found there.

T-2871 looked for calls in four pieces of 14 seconds of every hour. So it missed most of them. We look in further pieces of the hours in which whales were heard:

1. **The closed list.** On 26 December a program looked at 1/8, 3/8, 5/8 and 7/8 of 30,471 hours: those in which the first look had heard 15 clicks or more in one of its pieces, in the hour itself or in the one before or after. It wrote down what may be a call. We know from it only numbers: such groups on 142 occasions more than 6 hours from every call known before. Nobody has looked at them. The check sums of the list are in [closed.sha256](closed.sha256).
2. **A further look** at 8 more places of 8,567 hours: 1/16, 3/16, 5/16 ... 15/16. These are the hours with 100 clicks or more in a piece of the first look, in the hour itself or in the one before or after. Hours that begin and end less than 6 hours from a known call are left out.

By what the first look gave we expect about 50 encounters from the closed list and 75 from the further look.

**Reading ends** with this look, or at 18:00 UTC on 28 December. Recorders that are not finished then are left out as a whole. No echo is looked at and nothing is counted before the reading of the calls and the blind look are over.

**What was opened before.** No new call lies less than 6 hours from a call known before. Some of the hours were opened for other questions, by others ([T-1765](../../theories/current/gulf-codas.md), [T-2666](../../discoveries/pace-hours-apart.md)) and by ourselves (T-2975, T-3821, in which lines of echoes were found, but no calls and no ways up or down were counted). The page will say how many, and count once without them.

## The test

| Question | Counts | Verdict |
| --- | --- | --- |
| **First:** do the lines go down 6 to 18 minutes after the call? | 1. net way (rule 4). 2. net way beyond what the past foretells (rule 7) | **held** if p ≤ .01 in both, else **not held** |
| May we say "whales", or only "a whale"? | 3. net way without the longest sinking line and what lies near its path (rule 6) | "whales" if the first question held and p ≤ .01 here as well |
| May we say "down", or only "down or nearer"? | 4. net way with steep lines only (rule 4, second part) | "down" if the first question held and p ≤ .01 here as well |
| **Second:** do whales leave the surface 6 to 12 minutes after the call? | a. against all other moments. b. against those before the call (rule 8) | **held** if p ≤ .025 in both, else **not held** |

If the first question is not held, we give the 95% limits of the difference between the call and the other moments, from encounters drawn by lot with replacement. A turn as strong as on the known sound (+.127) is excluded if the upper limit lies below it.

**What the counts can find.** We drew the known encounters again and again, and in a part of them we put the call at another moment ([power.py](power.py), [power.txt](power.txt)):

| Encounters | First question held, if the turn follows all calls | three in four | every second one | none | Second question, all calls | three in four | every second one |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 80 | 100 | 92 | 53 | 0 | 80 | 59 | 33 |
| 120 | 100 | 98 | 74 | 0 | 92 | 75 | 47 |
| 180 | 100 | 100 | 88 | 0 | 99 | 91 | 66 |

*How to read it: out of 100 tries so many say "held".*

## Method in full

**1. The call.** Calls are found as in rules 1 to 5 of [T-2871](../gulf-fast-start/plan.md), with the sum of 64 bits in the click finder. A group of clicks that may be a call (a *hint*), at least 6 hours from every known call, opens the four minutes in which it starts. While these hold a hint, the four minutes before and after them are read too. Calls less than 6 hours apart at one recorder are one **encounter**. In every encounter we take the cleanest readable fast call and the cleanest readable slower call that a blind look takes for a call (rule 7 there: pictures in random order, without place, date or echo). The cleaner of the two is **the call** of the encounter. Its moment is the middle between its first and its last click.

**2. Lines.** The sound from 68 minutes before the call to 72 minutes after it, as levels and clicks. From it the table of echoes of rule 9 of T-2871, in steps of 5 s and bins of .973 ms. A **piece** is a straight line of one minute with a score of 7 or more, found by rule 3 of [T-2886](../gulf-fast-start/plan-after.md). Its time is its middle, its delay the one in its middle, rounded to .1 ms, its way the change of the delay in ms/s. It **sinks** at +.3 ms/s or more and **rises** at −.3 or less.

**3. One line.** Two pieces belong to one line if the second comes more than 0 and at most 95 s after the first, their ways differ by 1 ms/s at most, and the delay of the second is at most 14 ms from where the first leads to with the mean of both ways. Whatever hangs together in this way, straight or through others, is one line.

**4. Net way** of a stretch of time: the number of pieces that sink less the number that rise, over the number of all pieces and 3. The 3 keeps a single piece from counting like many. *Second part, for count 4:* a whale that swims straight at the microphone with 2 m/s from 1,000 m away changes the delay by .002 of itself every second. So here a piece sinks or rises only if its way is at least .3 ms/s and at least .002 of its delay per second (.4 ms/s at 200 ms). A whale nearer than 1,000 m could still do it by swimming, so "down" stays a reading and no proof. For a moment the stretch runs from 6 to 18 minutes after it (more than 360 and at most 1,080 s).

**5. Moments.** The call, and every 3 minutes from 48 to 15 minutes before it and from 15 to 54 minutes after it. So no other moment shares its 12 minutes with the call. A moment counts if no step of 5 s from 19 minutes before it to 18 minutes after it is a hole (more than 95 of 100 levels are zero). An encounter counts if the moment of its call does and at least five others.

**6. Without the longest sinking line.** In the 12 minutes take the line with the most sinking pieces, of equal ones the one whose first piece comes first. Its path runs straight from piece to piece, over all its pieces, also those outside the 12 minutes. (If two have the same time, it takes the mean of their delays.) Three minutes more are drawn on at both ends, with the way of the piece there. Leave out all pieces of this line and all that lie within 60 ms of the path. The net way of the rest counts. If no line sinks, nothing is left out.

**7. What the past foretells.** For each of the six spans from 0.5 to 6.5, 6.5 to 12.5 ... 30.5 to 36.5 minutes before the moment take four numbers: rising pieces over all pieces and 3, sinking pieces over the same, ln(1 + all pieces), ln(1 + clicks). The forecast is a constant and the sum of these 24 numbers, each less its mean, over its spread and times its weight ([weights.csv](weights.csv)). The weights come from the known encounters, at moments 15 minutes and more from their calls (ridge regression, penalty 300 on the squares of the weights). With the encounter itself left out they explain 3.1% of the net way. The net way less the forecast counts. As the past takes 36 minutes, only moments from 30 minutes before the call on count here, and there may be no hole from 36.5 minutes before the moment on.

**8. Whales that leave the surface** are found by rule 9 of T-2871, over the whole 140 minutes. Such a whale leaves at the beginning of its curve. We count those that leave more than 6 and at most 12 minutes after the moment.

**9. The lot.** From every encounter draw one of its moments, the call among them, and add up what is counted there. p is the share of 100,000 draws that reach the sum at the calls. For b only the moments before the call and the call itself are drawn from.

**10. Two programs.** [look.py](look.py) looks and [around.py](around.py) reads. [turn.py](turn.py) makes the lines and counts. [recount_turn.py](recount_turn.py) does all from rule 2 on once more. It is written from this text and from the text of the two older plans, and starts from the same levels and clicks. Every recording around a call is read whole, and [around.py](around.py) writes down its SHA-256.

## Without a vote

- The net way by steps of 3 minutes, as a curve. The known and the new encounters side by side and together.
- Against the moments before the call only, and after it only. Fast and slower calls. Every place, and all without it. Every day once. Without the five encounters that weigh most. Without hours that were opened before.
- Every line once instead of every piece. Without the two longest sinking lines.
- **What a listener could know at the time.** Which call of an encounter is the cleanest is known only later. So the same count with every call that comes after half an hour or more without one, whatever the look says of it.
- All calls of an encounter alike, instead of the cleanest one. Against moments with no call within 15 minutes. After short exchanges of calls (up to 5 minutes, gaps up to 10) and after longer ones.
- Against moments that are as quiet as the call. If it were only the quiet of a group that is up, these would do the same.
- Callers that are deep themselves (own echo heard) and callers near the surface.
- Time turned round, where no echo can be. Echoes so loud that they are clicks themselves show there as mirror images. They are taken out: pieces that lie within 60 s and 15 ms of a line of the sound as it is.
- How many whales leave the surface by steps of 3 minutes.
- **A blind look at the lines.** 40 encounters drawn by lot, two pictures each: 20 minutes from the call on, and 20 minutes from another moment drawn by lot. In random order, without any word on them. For the time from 6 to 18 minutes the agent writes "down", "up", "both", "level" or "nothing".

## What the answer would mean

**Held** means: on new recordings a call foretells which way the whales around will go, and what we could hear of them before does not. It does not show that they heard the call, that it was meant for them, or that they would have stayed without it. The next steps would be another sea, and tags on two whales of one group.

**Not held** means that the lead came from the choice of rules or from luck, within the limits given.
