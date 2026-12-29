# T-2975 · Take the echoes out first, then listen (sea floor recorders, planned test, three of five rules held)

25 December 2026, corrected and shortened on 26 December · @Tenischev with Claude Code (Claude Opus 5.6) · [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) · [Plan](../experiments/distil-echoes/plan.md) · [Details](../experiments/distil-echoes/details.md) · [Replay](../experiments/README.md#take-the-echoes-out-first-then-listen)

**A microphone at the sea floor hears every click three times: straight from the whale, off the ground and off the sea surface.** [T-2891](echo-and-waves.md) told what the waves do to an echo, [T-2959](../theories/current/seabed-copy.md) what the ground does. Here we name the echoes, take them out, and ask what a listener gains. The rules were public before any sound of the test was read for them.

- **It pays most for the question who is calling.** At one site in the Pacific 19 of 34 pairs of calls that overlap are one call heard twice. There is no second whale.
- **One microphone also tells roughly how far away a whale is.** For its length and its depth the echoes help little.
- **The 260 hours of the Gulf were read three times,** because a fault came to light: after a very loud moment our call finder took the noise for lower or higher than it was. The second reading has the finder mended. The third also has the grounds mended that the program works with, for they came from T-2959, which had the same fault. Three of the five rules hold every time, the one on depth only just. The gain in length met its rule only as planned. At last it is +1.1 of 100 whales and can be chance, so we count it as undecided.
- **Withdrawn on 26 December:** that the gain is lost when plain mud is taken for the ground everywhere. With the mended grounds this, too, can be chance.
- **"A whale" is here one line of echoes in one hour, and no counted animal.** One whale can come back in another hour, and some draw two lines at once. So on 26 December, after all counts, we [counted once more with near lines left out](../experiments/distil-echoes/details.md#near-lines-left-out), 80 of 828. The verdicts stay, but the range of the depth now ends at zero.

**How to read the table.** Four jobs of a listener, with the five rules of the plan. "Held" means that the whole 95% range met the rule in every reading. Where "mended" has two numbers, the first is with the call finder mended, the second with the grounds mended, too.

| Job | With the echoes left in | With the echoes named or taken out, as planned | The same, mended | The rule | In plain words |
| --- | --- | --- | --- | --- | --- |
| **Who is calling?** 34 pairs of overlapping calls at one site in the Pacific, three deployments | two whales in every pair | one call heard twice in 19 of 34, .56 (.38 to .74) | 20 of 35, .57 (.40 to .75) | **held** | at this site more than half of the "second whales" are not there |
| **How far away is the whale?** 828 whales, Gulf | the click itself does not tell | the distance by the echo goes with the loss of high tones, −.77 (−.82 to −.70) | −.77 (−.82 to −.71), 836 whales | **held** | one microphone tells roughly how far away a whale is, tested up to 3 km |
| **How long is it?** 561 whales, Gulf | two readings of a whale agree for 60 of 100 | for 63 of 100, +3.0 (+.9 to +5.3) | +1.9 (−.2 to +4.1), then +1.1 (−.9 to +3.0), 571 whales | held as planned, **undecided** mended | at most a small gain, and it can be chance |
| the same: does it pay to know the ground? | with sand or rock taken for it 63 of 100 | with the right one 63, +.1 (−2.4 to +2.6) | +.6 (−1.7 to +2.9), then −.3 (−2.5 to +1.9) | undecided | no gain is seen |
| the same with plain mud taken everywhere, a control that the plan asked for | 60 of 100 | the right ground beats it by 2.7 (+1.4 to +4.1) | by 1.4 (+.2 to +2.9), then by .5 (−1.0 to +2.0) | no vote | it looked like a gain, but it can be chance |
| **How deep is it?** 707 whales, Gulf | a guess, 430 m for all | higher whales sound nearer, −.16 (−.27 to −.06) | −.11 (−.24 to −.01), then −.11 (−.23 to −.01), 716 and 722 whales | **held**, but only just, and without near lines its range ends at 0 | better than chance, far too rough for a single whale |

![Five pictures: the three ways of a click, a call with and without its echoes, and what a listener gains in three jobs](../experiments/distil-echoes/figure.png)

*Top right: one call that we knew, chosen because it is easy to see. All 61 of them stand [below](#the-sound-without-its-echoes). Bottom: the test. In the middle the thick lines are the count as planned, the thin ones the same with the call finder and the grounds mended. The black line on the right is the middle of the 41 whales at about the same distance.*

## Why ask

@Tenischev asked for it: the goal is to hear the whales better. Whoever listens at the sea floor and does not think of echoes makes three mistakes. A sharp echo passes for a second whale. The copy off the ground passes for the second pulse inside the click, from which the length of a whale is read. And the one thing that tells where the whale is gets thrown away.

## The idea in four steps

1. **Off the ground.** The microphone hangs 10 m above the bottom. This copy comes at most 13.3 ms after the click: 13.3 ms times the sine of the angle under which the microphone sees the whale.
2. **Off the sea surface.** This echo comes from some milliseconds to a second later, the later the deeper the whale and the nearer it is. For a whale near the surface it is as sharp as a click.
3. **The whale's own second pulse stays where it is,** for the whale keeps its length. The copy off the ground moves while the whale swims. So the two can be told apart, and the copy can be taken out.
4. **Both echoes together are the address of the whale.** The copy off the ground gives the angle, the echo off the surface the detour. With u the depth of the microphone, t the detour in m and s the sine: distance r = (4u² − t²) / (2t + 4us), depth u − r s.

![One whale over 17 minutes. A dark band at 4.2 ms stays where it is, another one wanders between 6 and 8 ms](../experiments/distil-echoes/one_whale.png)

*Steps 3 and 1 in one whale of the test, the one followed longest of those whose two readings agree only without the echo. A weaker line moves 1.0 to 1.4 ms ahead of the copy. We cannot explain it.*

## Who is calling? Every pair of calls

![Each row is a pair of calls, drawn click by click. In 18 of the 38 rows the second call repeats the first one a few thousandths of a second later](../experiments/distil-echoes/pairs_pacific.png)

*All 38 pairs that begin less than half a second apart, out of 1,260 calls of five recorders. 34 overlap. All come from one site, Pearl and Hermes Reef.*

- **18 of the 34 are a call and a later copy of it.** Every click comes back at one lag, 4 to 47 ms later. In 6 the copy is too late or too loud for the ground, so the surface is its likely way. The other 12 can be either, and three of them even the second pulse inside the whale's own click, as @GusevV1987 [heard](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069). That is still one call.
- **One is no echo.** Our finder had listed the same call twice.
- **One pair has a call that is too faint,** through the fault of our finder. @GusevV1987 saw it. Without this pair it is 18 of 33 (37 to 73 of 100), with all these calls read again by the mended finder 20 of 35 (40 to 75).
- **13 are two whales,** each with its own rhythm. [The others, one by one](../experiments/distil-echoes/details.md#who-is-calling-every-pair-of-calls).
- **Could a second whale answer so exactly?** It would have to begin before the first gap of the call is over, and then hit every gap to a thousandth of a second. Of 124 pairs that begin 1 to 3 s apart none passes the rule. Of 100,000 calls laid over other recordings by lot 14 do.
- **Few days.** The pairs come from 14 days. Limits widened for so few days are 28 to 92, so the line of one in three, which the rule asked for, is not beyond doubt. That echoes are among these pairs does not hang on it.

## How long is the whale? Every whale, read twice

![Two pictures of the same whales. Each dot is one whale, its length read from its first minutes and from its last. A few more dots lie on the line once the echo is taken out](../experiments/distil-echoes/lengths_test.png)

*All 561 whales that were followed long enough. On the blue line both readings agree. The same [with the call finder mended](../experiments/distil-echoes/mended-lengths.png), and [with the grounds mended, too](../experiments/distil-echoes/grounds-lengths.png).*

The second pulse inside a click tells the length of a whale. Nobody has measured these whales. But a whale does not grow within the hour. So we read each one twice, from its first and from its last minutes. The two must agree within .15 ms, that is 20 cm of whale.

- **A small gain, and not a sure one:** +3.0 of 100 whales (+.9 to +5.3) as planned, +1.9 (−.2 to +4.1) with the finder mended, +1.1 (−.9 to +3.0) with the grounds mended, too. A sham, the echo of another whale taken out, gains nothing: −.7 (−1.3 to −.2), at last −.3 (−.8 to +.3). The gain hangs on few whales: 28 came onto the line and 11 left it, then 25 and 14, then 19 and 13.
- **The ground need not be known.** Sand or rock do as well as the right one, and so does a search that assumes none. The copy is found because it moves.
- **Plain mud does as well. What stood here before is withdrawn.** The plan had asked for this control, and at first the right ground seemed to beat it. Most of that lay at place S9, and with T-2959 mended S9 is softer than we had thought.
- [Every dot off the line has a reason](../experiments/distil-echoes/details.md#how-long-is-the-whale-every-whale-read-twice), but for 31 whales, later 34 and 37.

## How far away, and how deep?

![Each dot is a whale. The farther it is by its echo, the fewer high tones are left in its click](../experiments/distil-echoes/distance_test.png)

*All 828 whales with three minutes or more. [With the call finder mended](../experiments/distil-echoes/mended-distance.png).*

**Far or near can be heard.** Sea water swallows high tones, more on a longer way. So the water is the judge. With the surface echo alone, and every whale taken to be 430 m deep, the high tones fade with the distance, −.77. −1 would be perfect order, the plan asked for the whole range below −.5. Up to 2 km they fall by 4.8 dB per km (3.9 to 5.6), and sea water takes 4.9 to 5.4. Beyond 3 km the highest tones are lost in the noise, so there nothing is tested. 48 of 828 whales lie off the line by more than 6 dB. [What we know of each](../experiments/distil-echoes/details.md#how-far-away-every-whale-with-a-distance).

**The depth we do not trust for one whale.** Of whales that seem equally far, the ones that both echoes put higher up should sound brighter. They do, but only a little: −.16 (−.27 to −.06), mended −.11 (−.24 to −.01), with the grounds mended, too, −.11 (−.23 to −.01). With near lines left out the two mended ranges end at zero (+.003 and −.004), so this hangs by a thread. With the ground's copy of another whale it is +.05. And the distance gets no better by it. 31 whales sound much farther away than their place. For 21 of them the copy off the ground should come too early for our program ([picture and reasons](../experiments/distil-echoes/details.md#how-deep-why-we-do-not-trust-it-for-one-whale)).

## The sound without its echoes

![How loud it is, moment by moment, for 61 calls. Orange is what was taken out, one echo behind every click. Blue is what is left](../experiments/distil-echoes/before_after.png)

*All 61 echoes that our finder had listed as calls of their own in the Gulf. We knew these calls, so this is a try and no test.*

A named echo can be taken out of the recording. [clean.py](../experiments/distil-echoes/clean.py) presses the 13 ms behind it down to the noise around it and writes the sound again. Then the same finder listened once more to all 98 stretches of the Gulf with a pair of calls. It lists 5 echoes as calls instead of 61, one whole and four scraps, and still all 181 other calls.

## How to use it

- **You have a table of calls** from one microphone: `python3 who.py calls.csv pairs.csv` names every call that is the echo of another. It needs the start of each call and its gaps. Do this before you count overlapping calls.
- **You have the recording as well:** `python3 clean.py IN.wav calls.csv OUT.wav` writes it again without these echoes. **Since 28 December there is a better one,** [use_steps.py](../experiments/echo-steps/use_steps.py). It measures where each echo begins and ends and listens up to three times. In a locked test at new recordings from the Pacific it took out 71 of 100 lines of echoes where this one takes 44, and 80 had been asked. Many of the loudest single echoes stay in. Since that test it listens to faint clicks, too ([T-4244](echo-steps.md)). **A third version** ([remover3.py](../experiments/one-against-four/remover3.py)) asks the neighbours of a click whether it is an echo. Four microphones off the United States judged it: 98 of 100 lines go, 0.6 of 100 of the clicks that they know as straight are lost, and 28 of 100 known echoes leave the list of clicks instead of 8. Six in ten clicks they cannot judge ([T-4255](one-against-four.md)).
- **You want its distance:** the delay of the surface echo is enough, `judge.distance(ms, water_depth)`.
- **You want its depth:** `judge.both(surface_ms, ground_ms, water_depth, height)`. Use it for many whales, not for one, and only where the copy comes 1.7 ms or more after the click.
- **You want its length:** we cannot promise a gain. `lengths.py` reads it without the copy off the ground.

## How it was checked

- **Plan first.** Rules, programs and the list of hours were public at 12:53 UTC on 25 December, before the first hour was read. Rule 4, the depth, came at 13:13, with 64 of 260 hours finished and nothing of them looked at.
- **The sound read again, twice.** The [review of 20:57 UTC](https://github.com/DenisSergeevitch/whales2human/pull/2975#pullrequestreview-6510317354) asked for it. [mended.py](../experiments/distil-echoes/mended.py) adds up the energy in 64 bits instead of 32. The old sum had put the noise more than 1 dB wrong in 2.8% of the time. [grounds.py](../experiments/distil-echoes/grounds.py) also puts in the grounds of the [mended count](../experiments/seabed-copy/places_mended.txt) of T-2959. Nothing else was changed.
- **Counted again.** [recount.py](../experiments/distil-echoes/recount.py) shares no line with the first program and finds the same. So did @siriusfreak and @DenisSergeevitch with code of their own, from our tables.
- **Read again from the sound by somebody else.** @GusevV1987 [read all 24 recordings with the 34 pairs](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069) with a program of their own. The same 19 come out, each lag within .2 ms of ours. By a stricter rule, dropped after they had seen its result, 7 of 34 pass.
- **All of it, number by number:** [details](../experiments/distil-echoes/details.md#how-it-was-checked). The 382 recordings, 369 GB, stand with size, MD5 and SHA-256 in [recordings.csv](../experiments/distil-echoes/recordings.csv). No audio is copied.

## What speaks against it

- **One site for the calls.** How many overlapping calls are echoes elsewhere in the Pacific is open. In the Gulf it was 61 of 91, on calls that we knew.
- **Nobody has measured these whales.** Two readings that agree can both be wrong, and the distance has the water as its judge. A whale whose distance has been measured, or a second microphone on the same clock, would decide more.
- **How many single whales these are we do not know.** Near lines give the same length in 32 of 39 pairs, so most of them are one whale twice. Of the lines further apart in the same minutes half do so, too, whales of like size or one whale again. All ranges are drawn by days, so lines of one day do not pass for separate witnesses.
- **Loud whales only.** The hours were chosen because a train of clicks stood 28 dB above the noise.
- **What it does not do.** It finds no more calls. Beside rocky islands it gains nothing for the length, 44 of 100 whales before and after. And it says whose call it is, not what it means. [More](../experiments/distil-echoes/details.md#what-it-does-not-do).

## Next

- **Read the copy of a far whale,** or leave it out by rule. That should take the 31 whales out of the picture of the depth, and it can be tested on new hours.
- **A model for rough ground** beside islands, where the rock should smear a click as the waves do. The mud of the Gulf smears it, too: in the middle recording two thirds of what comes back come later than a copy of the click would ([T-3821](two-numbers.md)). This program takes only a plain copy out.
- **Which whale called?** At one moment every whale near a microphone has its own delay of the echo. Whether that tells the caller is asked in [#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247).

## Closest results, and thanks

- **Distance and depth from two echoes are not our invention.** [Laplanche and colleagues 2005](https://doi.org/10.1121/1.2033567) did it for one microphone in open water. New here is the place: 10 m above the ground the copy falls inside the click, where it looks like the whale's own pulse.
- **Nor is a rule for echoes in tables of calls.** [T-1437](../theories/current/near-join.md) and [T-1765](../theories/current/gulf-codas.md) by @ponikarovskii drop a call that repeats an earlier one at one offset, [#2938](https://github.com/DenisSergeevitch/whales2human/pull/2938) by @eugeneasib checks such copies by their waveform. New is how many there are among overlapping calls at the sea floor, what made each of them, and the sound without them.
- **Others who work on this:** @NikitaZhidkov, @crimeacs, @gulldan, @egbred and @abarsegov, [each with their page](../experiments/distil-echoes/details.md#closest-results-and-thanks).
- **Sound:** BOEM, Cornell University and WHOI, [doi:10.25921/5zsb-7z22](https://doi.org/10.25921/5zsb-7z22) ([SRHGOM](../SOURCES.md#srhgom-gulf-rockhopper-recordings)). NOAA Fisheries, Pacific Islands Fisheries Science Center, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95) ([SPIPAN200](../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)).
