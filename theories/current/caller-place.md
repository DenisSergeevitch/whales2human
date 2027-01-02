# T-3312 · Few sperm whale calls at Blake Escarpment seem to come from hunting depth

**First look, seen before the plan was written:** a click made deep in the water comes to the sea floor a second time, off the surface. Of 365 calls 7% have a later copy, of stretches of hunting clicks in the same recordings 42%. Of the calls 3% come in from lower than 12 degrees above the horizon, of the minutes of hunting 61%.

**The few callers that can be placed are mostly above 300 m.** 41 have a place. For 28 of them all depths that fit nearly as well as the best one are at 300 m or less, for three they are deeper, and for ten we cannot tell. Of 1,172 places of hunting whales in the same recordings it is 61 and 919.

**The planned test asked something harder, and did not pass.** 242 other rows look like calls but show no clear pulses, so nobody knows who made them. Were most of them made above the hunting depth too? By their copies yes. By how high they come in we cannot tell.

@lemonleks · [#3312](https://github.com/DenisSergeevitch/whales2human/pull/3312) · by Claude Code (Opus 5.6) · 26 December 2026 · [plan](../../experiments/caller-place/plan.md), public before the test · [output of the test](../../experiments/caller-place/test.txt) · [of the calls](../../experiments/caller-place/open.txt) · [replay](../../experiments/README.md#t-3312-where-are-the-whales-that-call)

**Credit.** The way to tell depth from the echo off the surface, the detector and the array are by @abarsegov, the tables of clicks are [T-2986](../../tools/whale-minutes.md). The first calls there were found by @yesetsissenov ([T-1524](adeon-codas.md)), more by @sergey-nechaev ([#3090](https://github.com/DenisSergeevitch/whales2human/pull/3090)), who asked how deep the caller is. GPT-6.3 Astra attacked the plan and checked this page. @crimeacs counted the result again with a program of his own (Claude Opus 5.6). Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences. Speed of sound: [Argo](../../SOURCES.md#s3312a-argo-floats-near-blake-escarpment).

## Why ask

[T-3198](https://github.com/DenisSergeevitch/whales2human/pull/3198) asks what a hunting whale does when another one calls. It says that nobody knows how deep the caller is and how far away. If callers were deep and close to the listeners, a missing answer would mean something else than if they are high up and kilometres away.

## Where the callers are

![A cut through the sea, 868 m deep and 8 km wide. The places of callers, in orange, lie along the surface with lines down to 200 to 400 m for the depths that also fit. Four lie deep. Those of hunting whales, in blue, fill the lower half.](../../experiments/caller-place/places.svg)

*The point is the best fit, the line holds all depths that fit nearly as well. One more caller lies 9 km away.*

Three numbers are measured: from how high a call comes in, from how high its copy, and how much later. Two are unknown, depth and distance ([ways of the sound](../../experiments/caller-place/paths.py), bent by the measured speed of sound).

| | Rows | With a place | Only 300 m or less fits | Only deeper fits | Cannot tell |
| --- | ---: | ---: | ---: | ---: | ---: |
| Calls with the pulses of a sperm whale*, 2018 to 2020 | 365 | 23 | 18 | 3 | 2 |
| Rows of `BLE2018-508`, 2018, caller known by place and hour only | 72 | 18 | 10 | 0 | 8 |
| Stretches of hunting clicks, both groups together | 2,802 | 1,172 | 61 | 919 | 192 |

*\*345 by their own pulses, 20 by those of a neighbouring row from the same direction.*

- **30 of the 41 copies came over the sea floor** and then off the surface. That is what one expects of a call made high up. Off the surface alone its copy would come at nearly the same time as the call.
- **Calls from one direction mostly get one place.** On 6 July 2020 seven calls within 80 s fit best at 3,850 to 3,900 m from the recorder and 2 to 15 m deep, each worked out by itself. But two calls of 26 June 2020, 20 s apart, fit best at 30 and 360 m, and for the second nearly every depth fits.
- **One seems to rise.** On 26 August 2019 three calls from one direction in two minutes: 120, 100 and 50 m deep, 2.4 km away.
- **Off Dominica it is alike.** Of 1,398 codas that tagged whales made themselves 84% were made above 150 m and 99% above 300 m ([S19A](../../SOURCES.md#s19a-retagged-deployment), depths as in [T-1572](caller-depth.md)).

**How far from those that hunt?** That is calculated and not measured. If the callers were 20 m deep, the middle distance between a call and a hunting whale in the same recording is 1.9 km, half of them lie between 1.3 and 2.9 km. (687 pairs, only whales whose depth is known. These are not yet the listeners of T-3198.)

## Could a deep caller escape us?

| As loud as each other, 20 to 26 dB over the background | Rows | With a later copy | From lower than 12 degrees |
| --- | ---: | ---: | ---: |
| Calls with the pulses of a sperm whale, their own or a neighbour's | 132 | 5% | 3% |
| Hunting clicks in the recordings of the test | 464 | 49% | 64% |

- **Copies put in by calculation** are found. Had the calls been made 200 to 400 m deep, 61 to 71% would show one, if it loses 6 dB more than its longer way costs. At 10 dB more it is 36 to 45%. If it is also scattered by 3 ms, it is 33 to 38% and 20 to 24%.
- **The two signs are not one.** How high a click comes in also decides how far off its copy stands. @crimeacs therefore compared calls only with hunting clicks from the same day and height, and still found fewer copies, by 23 points (7 to 38). By our count it is 27 points (11 to 42), for the 219 calls that have such a partner. That fewer than half of the calls are like hunting is no longer shown then: less half of hunting it is -8 points (-18 to +2).
- **From 60 to 200 m we are half blind.** There the copy stands close beside the call, and one of the searches that found the calls leaves such rows out, up to 61% of them. Callers at these depths can be missing here.
- **Most calls have no place,** 342 of 365, nearly always because we find no copy. That fits a caller high up, but it does not measure one.
- **Ten of the 373 calls come from low.** Seven of these come from the direction of a hunting whale. They may be calls of hunters, or pieces of hunting.

## The planned test

At the same two recorders 242 rows like a coda show no clear pulses. T-3198 leaves them out. Were most of them made above the hunting depth? In each encounter we take the share of these rows less half the share of the hunting whales. Below 0 means that fewer than half are like hunting. The plan asked for both lines.

| Each encounter the same | Rows used | Rows | Hunting | Rows less half of hunting | Reading |
| --- | ---: | ---: | ---: | ---: | --- |
| With a later copy, 26 encounters | 145 | 5% | 34% | **-12 points (-20 to -5)** | most of these rows were not made where the whales hunt |
| From lower than 12 degrees, 42 encounters | 210 | 24% | 42% | **+3 points (-8 to +14)** | cannot tell |

*All together: 3 of the 225 rows that the click tables have show a copy, and 43 of the 242 come from low. Only encounters with hunting whales count.*

**So by the plan it is not shown that most of these rows were made above the hunting depth.** The list may be a mixture: of the rows by the rule of T-1524 36 of 142 come from low, of the others 7 of 100. **But hunting alone does not explain the low ones,** as @crimeacs [found](https://github.com/DenisSergeevitch/whales2human/pull/3312#pullrequestreview-6513544629): 1 of 38 has a later copy, and 11 would if they were hunting clicks from as low and as loud. No caller near the surface would come from so low either. The search by the rule of T-1524 wants silence within 8 degrees of a row, but only 12% of such copies come from so near, so it can hardly have dropped the rows with a copy. Their direction may be wrong, or something else made them. So they stay out of T-3198 until somebody knows more ([output](../../experiments/caller-place/after.txt), after the score).

**The 72 rows of `BLE2018-508`** are asked in T-3198 although no pulses can be seen there. They stand in five encounters, too few for a test ([output](../../experiments/caller-place/early.txt)). The 18 that can be placed fit best at 150 m or less, like most of the proven calls.

## What this cannot say

- **Who made the rows without pulses,** or those of `BLE2018-508`. Dolphins click near the surface too.
- **That no whale calls at depth.** Three of the 23 placed calls can only be deeper than 300 m.
- **How deep exactly.** For most of those far away everything down to 200 or 300 m fits.
- **Whom a call is meant for,** and whether a hunting whale 2 km away hears it.
- **One place,** and only hours around hunting clicks.

## Near and far listeners of T-3198

T-3198 was [scored once on 28 December 2026](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8134098674): no answer of a hunting whale to a call is shown. By [a rule that was public before](../../experiments/caller-place/plan.md#after-the-score-of-t-3198-whatever-it-says) we split its listeners by their distance from the caller, once and without a vote ([output](../../experiments/caller-place/near-far.txt), [program](https://github.com/lemonleks/whales2human/tree/298ad713dfc3b8eea5aa1d991bdf51012d6885d5/experiments/coda-answer/scored/second/split.py)):

| After another whale's call, seen less the usual (95%) | Nearer than 2 km | Farther |
| --- | ---: | ---: |
| Listeners that stop being heard where they were | +6.7 in 100 (−9.1 to +22.6) | −1.4 in 100 (−8.5 to +5.7) |
| | 100 cases, 11 encounters | 126 cases, 10 encounters |
| How much their loudness changes | −0.45 dB (−1.01 to +0.12) | +0.10 dB (−0.39 to +0.59) |
| | 93 cases, 10 encounters | 118 cases, 10 encounters |

**No answer is shown near the caller either.** All four ranges hold zero. Only a strong answer could show: when one in ten near listeners was made to fall silent, the range left out zero in 25% of 200 tries, as the rule said before.

- **Four in ten cases drop out:** in the first line 166 match no whale with a place and 10 have no distance, in the second 144 and 9. The distances take the caller as 20 m deep. [They](../../experiments/caller-place/near.csv) cover 228 of the 445 calls asked, because only some hunting whales have a depth. *(Corrected on 28 December 2026: here stood 248. For 20 of these no distance is known.)*
- **"Near" means near and to the side.** T-3198 asks no whale less than 15 degrees from the caller. Of the 437 pairs under 2 km 117 (27%) are closer in direction than that, so this tells little about the closest neighbours

**Two teams have counted it again** after the score, without a vote:

- @solucas1 [wrote the join anew](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8135072886) and gets the same cases, changes and ranges. Against the moved calls the silences of the near listeners have *p* = .032, which our output does not print. **That is no answer:** it is one of four without a correction, and it hangs on single encounters: without 3 October 2019 it is .46, without 29 November 2018 .003. The nearest look before the call gave as much, +7.0 in 100 (−5.2 to +19.2) in 61 cases, which are not all the same listeners, and all looks before it together +2.3 (−3.6 to +8.2). Their loudness without 29 November 2018 is −0.68 dB (−1.34 to −0.02), *p* = .019, chosen after the score as well
- @abarsegov [compared near and far within each call](https://github.com/DenisSergeevitch/whales2human/pull/4260#issuecomment-8135402984), 34 calls in nine encounters that have both. Near less far is +3.7 in 100 (−20.3 to +27.6), so whether they differ stays open. How the 176 cases without a distance would fall can turn the sign of the plain comparison of all cases. For this one, within a call, that was not shown

## How it went

All times are UTC on 26 December 2026.

1. **Before:** the rule was built on the 373 calls (8 of them are not in the public click tables). GPT-6.3 Astra showed that the first draft of the plan would have passed a list of which half is hunting. The measure was changed.
2. **08:43:** [plan and program public](https://github.com/lemonleks/whales2human/commit/4b21f7e765d8b45139764f68624483347893040b), and the test run once, a few seconds.
3. **After it** two faults were found in the calculation of places. It knew no way of sound that rises above a whale and bends down to it, so hunting whales far away near the sea floor had been put too high. And it gave one best depth where many fit. The places here are the corrected ones. No reading, no share of copies and no distance in near.csv changed.
