# Plan · Names for callers: does the pause tell who calls next in the Pacific?

@Tenischev with Claude Code (Claude Opus 5.6) · 25 December 2026, 17:50 UTC · fixed before two calls of the Pacific were compared by their voices, and before any of the new recordings was opened

## The question

Off Dominica the pause before a call tells who makes it ([T-1268](../../theories/current/shared-pause.md)). After less than 2.5 s it is mostly another whale, after more than that mostly the same one. The callers there are labels given by people, and that page says what is missing: "Annotators may have used timing to split roles". It asks for a test of the 2.5 s step on new recordings with callers that are known in another way.

**We know the callers by their voice.** A click of a sperm whale is a row of pulses, because the sound runs back and forth in the head. Copies off the ground and the surface come on top. So the first 7 thousandths of a second after the main pulse differ from caller to caller. We call this row the *voice*. It knows nothing of the pauses.

**Does the same whale call next more often after a pause of 2.5 to 10 s than after one of .6 to 2.5 s?** With the limits of this plan the table behind T-1268 says yes: the same role calls next in 31% after short pauses and in 67% after long ones (676 and 1,649 pairs, calls of four clicks or more), a step of +36 points ([dominica.py](dominica.py)). It is above 0 on all 15 tags that have five pairs or more of both kinds (+6 to +94).

The acoustic event is a call, the outcome is who makes the next one. The unit is the encounter. No answer of a listener can be shown this way, so no check of the progress bar is at stake.

## What was seen before this plan

**The Gulf, all of it known sound.** Voices were made up and tuned there, on the 4,202 calls of [T-2871](../../theories/failed/gulf-fast-start.md) ([gulf.csv](gulf.csv), 4,077 of them with a voice, 75 left out as echoes): the window of 1.5 to 6.6 ms, the smoothing, the likeness. The measure for this was how well one half of a call finds the other half, not who calls next. One half finds its own call in 95 of 100 tries against another call at the same moment and in 97 against one of another day. Then we looked at who calls next there:

| Pause | Next calls | Likeness, two halves of a call = 1 | One whale alone | The same whale |
| --- | ---: | ---: | ---: | ---: |
| .6 to 1.5 s | 232 | .57 | .84 | 57% (47 to 67) |
| 1.5 to 2.5 s | 388 | .56 | .82 | 57% (50 to 65) |
| 2.5 to 4 s | 418 | .53 | .81 | 54% (47 to 60) |
| 4 to 6 s | 297 | .48 | .78 | 47% (37 to 55) |
| 6 to 10 s | 380 | .43 | .75 | 41% (33 to 47) |

*How to read it:* the column "one whale alone" is what a whale keeps of its own voice over such a pause. The last column puts the likeness between that and the likeness of calls that are minutes apart (.22).

- **By the count of this plan the Gulf shows no step like Dominica's:** 58% after short pauses, 45% after long ones, −13 points (−20 to −6), 60 encounters.
- **A trap that we nearly fell into.** At first we compared calls with the halves of one call. Then every longer pause looked as if another whale called. But one whale that clicks alone also sounds less like itself after a few seconds: it keeps .84 of its likeness over a second and .75 over eight. Half of the fall comes from this. Rule D takes it out.
- Calls 1 to 5 minutes apart are less alike than two calls at the same moment, which are two whales for sure (.22 against .26, 42 pairs). Calls of other days have .07. So the place that callers share adds little.

**The Pacific.** Five recorders of [T-2994](../../theories/current/deep-callers.md) with calls, its practice recorder `phr_a_04`, and `amsam_a_01`, which gets a second round there: their calls, times, gaps and loudness are known, and [T-2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) listened to 18 of them. For this plan we counted from the times alone how many calls follow each other: 275 after .6 to 2.5 s and 498 after 2.5 to 10 s at the first six, 25 and 83 off American Samoa. No two calls were compared by voice. The other 32 recorders: the times of calls in copies at 10 kHz, from [T-2639](../../theories/current/pacific-fast-start.md). Many of those are humpback song and mooring noise, as that page says.

**Our bet:** no step like Dominica's.

## Recordings

NOAA Pacific Islands Fisheries Science Center, *Pacific Islands Passive Acoustic Network (PIPAN) 200 kHz Data*, [doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95), CC0 1.0, folder `pifsc/audio/pipan_200` of the public bucket `noaa-passive-bioacoustic`.

1. **Already read** for T-2994: `phr_b_13`, `phr_b_15`, `phr_b_16`, `hawaii_k_33`, `hawaii_k_36` with all calls of its second pass ([whole.csv](../deep-callers/whole.csv), 1,770 calls), and `amsam_a_01` with all calls of its first pass (2,202).
2. **New** ([read.py](read.py)): all recorders of T-2639 that this collection also holds at full quality, 33 of 51 ([recorders.csv](recorders.csv)), in the order of the number of their calls at 10 kHz. We read the four-minute stretches in which such a call lies, 3,055 of them, and at `phr_a_04` also those of the practice run. While a stretch holds something like a call (a hint, rule C of T-2994), the stretches on both sides are read too, also across files.
3. **End:** when the list is done, or at 21:00 UTC on 25 December. Recorders that are not finished then are dropped, by the order of the list. While reading we look only at how many calls there are.

## Rules

**A. Calls:** rules A to C of [T-2994](../deep-callers/plan.md), with the same program. A call has 5 to 9 clicks and stands alone: no click of its shape and loudness lies up to .6 s before its first or after its last click.

**B. Voice** ([voice.py](voice.py)). The reader keeps 444 samples of each click at 50,000 samples a second. The main pulse is the largest one of samples 24 to 95. Take 20 samples before it to 400 after it. Match them with their own first 80 samples (the outer 12 on either side faded with half a Hann window) at shifts of 0 to 339 samples, and divide by the value at shift 0. Take the mean over the odd clicks of a call, and over the even ones. Of each mean the envelope (analytic signal), a running mean of 5 samples, the natural logarithm of it plus .001, less its running mean over 81 samples. The voice is what this curve shows at 128 delays from 1.50 to 6.58 ms, in steps of .05, 0 for all that is below. So every call has two voices, an odd and an even one.

**C. Likeness.** Take the mean from a voice and scale it to length 1. The likeness of two calls is the mean of two products: odd of the first with even of the second, and the other way round. The likeness of two halves is the product of the two voices of one call, not below 0. A group of pairs is given *in parts of what two halves have*: the sum of the likenesses over the sum of the roots of (halves of the first × halves of the second).

**D. One whale alone** ([alone.py](alone.py)). A run of 12 or more clicks in the stretches that were read: each click .2 to 1.6 s after the last one, within 6 dB of their running level (a fifth of the new one, four fifths of the old), gaps that change by a factor of .7 to 1.43 at most, nothing between them but clicks 10 dB weaker or less than 60 ms after a click of the run. All pairs of groups of five clicks that do not overlap are compared like calls, by the silence between them: .6 to 1.5, 1.5 to 2.5, 2.5 to 4, 4 to 6 and 6 to 10 s. For each run and class the mean, then over all runs the sum of the likenesses over the sum of the roots. This is what one whale *keeps*. These whales mostly hunt and swim on, and they click during the silence that we compare over. So callers may keep more, hardly less.

**E. Echoes out.** Two calls that start within .5 s are one call and its echo if at least four clicks, and all but one of the shorter call, stand at one lag within 1.5 ms ([who.py](who.py), T-2975). The later one is left out.

**F. Next calls.** Calls less than 6 h apart at one recorder are an encounter. The next call is the one that starts next. The pause runs from the last click of a call to the first click of the next one. *Short:* .6 up to 2.5 s. *Long:* 2.5 up to 10 s. Under .6 s the finder cannot hear two calls of one whale (rule A), so these are left out.

## The count ([next.py](next.py))

1. Encounters with both kinds of pairs count, with the weight ab/(a + b) for a short and b long pairs, at most 5.
2. In each the mean likeness and the mean root of the halves, for short pairs, long pairs and all pairs of calls 1 to 5 minutes apart. Over the encounters the sums with these weights give r (short or long) and o (minutes apart), in parts of what two halves have.
3. k is what one whale keeps (rule D) over the pauses of these pairs, each pair by its class.
4. **The same whale calls next** in the share (r − o) / (k − o). The *step* is the share after long pauses less the share after short ones.
5. *Limits:* 2.5% and 97.5% of 10,000 drawings of whole encounters, each with one of 200 drawings of the runs of rule D.
6. *The flat reading:* the same with k of the short pauses for both, as if a whale kept its voice over ten seconds as well as over one.

The truth lies between the two readings. So each verdict must hold in the one that goes against it:

| Verdict | Condition |
| --- | --- |
| **As off Dominica** | the lower limit of the step is above 0 in the flat reading |
| **No step like the one off Dominica** | the upper limit of the step is below +18 points, half of Dominica's, with rule D |
| **Undecided** | anything else, or fewer than 12 encounters with both kinds of pairs |

If the upper limit is below 0 as well, the page says so: after a long pause more often another whale. The second program has to come to the same verdict, else it is undecided.

## The blind look

Pieces of the clicking of one whale can pass for calls, and then "the same whale goes on" is no finding. 120 pairs by lot, 60 short and 60 long, at most three of a kind from an encounter, give up to 240 calls. Each is shown alone, in an order drawn by lot, without date, place, pause or partner, as in T-2994. The agent writes "call" or "not". The words go online before the count. We print the share of "not" for short and for long pairs, the count without the calls that were struck out, and the count that is left if every recorder with more than a third of "not" is dropped.

## Second program

Written from this text, not from our programs. It reads the sound around every call of a short or long pair from the archive again, with a filter of its own (3 to 22 kHz), finds the clicks near the given times itself and takes as voice the plain envelope of each click in dB from 1.5 to 6.6 ms after its main pulse, without matching. Encounters, pairs, weights, shares and limits are its own code. Runs of rule D it reads for 300 whales by lot.

## What could this study detect?

We put callers into the real times of the 2,496 calls of the recorders of T-2994 (five recorders and `phr_a_04`, without American Samoa) by lot, with likenesses drawn from the Gulf ([plant.py](plant.py), 200 tries each). The limits are 13 points either way.

| If the truth were | step | the count says |
| --- | ---: | --- |
| as off Dominica | +36 | "as off Dominica" in 99 of 100 |
| as there, but our finder misses half of the calls | +28 | "as off Dominica" in 90 |
| half of Dominica's step | +18 | "as off Dominica" in 57, "undecided" in 40 |
| no step | 0 | "no step" in 74, "undecided" in 26 |
| as in the Gulf | −13 | "no step" in 100 |

Our finder misses calls. If only 35 of 100 calls are heard, the step off Dominica still is +24 points (.35 and .59, from the same table with calls taken out by lot). The new recorders add pairs. Before any voice is opened we print this table again with the times of all calls of the test.

## Strongest rivals

- **The place and not the whale.** Whales in one place share the copy off the ground. Then two calls at the same moment, two whales for sure, would be nearly as alike as next calls. We print both.
- **A voice changes with time.** Rule D, and two readings that bracket the truth. We also say how fast a caller would have to change for the verdict to fall.
- **One whale alone in an encounter** can show no step. We print the count without encounters whose calls 1 to 5 minutes apart have more than half of the likeness of two halves.
- **Missed calls** make a step smaller, see above.
- **Whales of one size** look like one whale. That lifts the share after short and long pauses alike.

## What we show, whatever comes out

The table by pause as above, all pairs alike. By place. Without the biggest encounter. The step of every encounter in the picture, none left out. Two calls at once, other days. Every recorder that was read, with its number of calls, also those with none. Every call with the reason why it counts or not. How well the voice works in the Pacific: how often one half of a call finds the other half. And one evening with names: every call a dot, a row for each voice, without a vote, saying that a name holds for minutes and not for days. SHA-256 of every recording that holds a call of a pair that counts.

**One question has a vote.** Everything else is there to read and to doubt.

## How to run it

`work.py WORK` puts everything into one folder. There: `read.py OUT 16` (new sound), `voice.py make KEEP calls.csv voices.csv 50000`, `alone.py KEEP 50000 alone.csv deployment ...` for what was read before, `plant.py calls.csv`, `next.py calls.csv voices.csv alone.csv looks.csv`. Python 3 with numpy, scipy, numba and soundfile.

## Dated notes

*Note of 18:26 UTC, 25 December 2026. Two recorders are read, a third one is being read. No two calls of the Pacific have been compared by voice.* What we have seen since the plan: the number of calls (`kauai_a_01` 0, `phr_a_04` 726, the same as in its practice run), and pictures of clicks off American Samoa.

- **Rests inside the files.** A file of this collection is 30 pieces of 75 s put together. Many of the older recorders rest between them, `kauai_a_01` for 15 of every 20 minutes, and only the head of the file knows when each piece began. [read.py](read.py) took a file for one piece without rests. So at such recorders it read the wrong minutes, and its times were wrong. We saw this at 17:57, after `kauai_a_01`. Now it asks the head ([rests.py](../deep-callers/rests.py), found for this test and used in T-2994 too): it reads the right minutes, gives the right times, takes no call that lies across a rest and follows no whale across one. `kauai_a_01` was read again from 18:12. `phr_a_04` has no rests and stays. A call whose time at 10 kHz falls into a rest is passed over.
- **American Samoa has no vote.** In its second round in T-2994 the eye looked at 112 of the 2,202 calls of `amsam_a_01`, and none is a call. They are pieces of evenly spaced clicking, about seven a second, and noise of the recorder.
- **So the blind look decides which recorders vote.** The plan wanted to print the count without recorders where more than a third of the looked-at calls are none. This is now the count that has the vote, for pieces of the clicking of one whale would say "the same whale goes on". Besides the 60 short and 60 long pairs we look at calls of every recorder by lot until twelve of each are seen, or all that it has in pairs ([look.py](look.py)). The count with all recorders is printed too, and so is the one without the single calls that were struck out.
- **Rule D takes its whales from the recorders that vote.** At a recorder without calls, evenly spaced clicks may be humpback song or a knocking mooring, and those keep their sound better than a whale does.
- [recount.py](recount.py) is the second program. We tried it on 343 calls of the Gulf that everybody knows. The 300 whales of rule D are the ones with the smallest SHA-256 of recorder, file, stretch and start.

*Note of 18:40 UTC, 25 December 2026. All 33 recorders are read, from 18:12 to 18:38. No two calls of the Pacific have been compared by voice, and no card has been drawn.*

- **Few of the new recorders hold calls.** 16 of them hold 976, 726 of these at `phr_a_04`. Then `saipan_a_07` 51, `kauai_a_05` 46, `hawaii_k_29` 42, `phr_b_09` 37, `phr_b_08` 22, `phr_a_01` 21 and nine with 9 or fewer. 17 hold none. With the five recorders read before and without American Samoa that makes 2,745 calls. From their times alone: 291 next calls after short pauses and 546 after long ones, both kinds in 29 encounters.
- **The two recorders with the most calls at 10 kHz after `phr_a_04` have none:** `kauai_a_01` with 1,633 and `phr_a_05` with 560. We looked at the sound of 16 of these places. Below 4 kHz it drops out for some hundredths of a second, again and again, and the copy had taken the edges for clicks. To see that the reader can hear at a recorder that rests, we let it look for the known calls of `hawaii_k_33`: it finds 40 of 41, and across the 41st lies a rest.
- **A call without a voice.** Rule B did not say what happens when the main pulse changes within a call, so that one of its clicks was listed 3 ms or more away from where it stands. Such a call has no voice and is not counted, here 57 of 2,745, in the Gulf 125 of 4,202.
- **Programs.** [gather.py](gather.py) puts all calls into one table and leaves out the one across a rest. [alone.py](alone.py) now follows no whale across a rest at recorders that were read before. Calls off American Samoa are not shown to the eye again: the words of T-2994 have taken the vote from that recorder. In the count with all recorders the whales of rule D are the same as in the one that has the vote. [recount.py](recount.py) reads only the recorders that vote.

*Note of 18:45 UTC, 25 December 2026, after the blind look and before its key was opened.* 120 pairs and 41 more calls gave 265 cards. The words are in [words.txt](look/words.txt): 230 "call", 35 "not". The key says which card belongs to which recorder, pause and partner. Its SHA-256 is `7b3dee3d36afdc467f3cf304df4f336b5b1231565ee84db60976b611f7b9ad92`. The rule of the eye, the same as in T-2994: "call" is a group that stands by itself. "Not" is a piece of a train, where evenly spaced clicks go on before or after, clicks of several animals, noise, or a part of a group of ten or more clicks.

*Note of 18:47 UTC, 25 December 2026. The key is open. No two calls of the Pacific have been compared by voice.*

- **The eye struck out 35 of 265 calls:** 15 of the 114 in short pairs, 10 of the 117 in long pairs, one of them in both, and 11 of the 41 that were drawn beside them ([look.txt](look.txt), [the cards](look/)).
- **Three recorders lose their vote:** `hawaii_k_36` (7 of 7 are none), `saipan_a_07` (5 of 10) and `hawaii_k_33` (1 of 2), and `amsam_a_01` before them. The whales of rule D come from the recorders that were looked at and keep their vote.
- **What the test can detect, with the real times.** 2,631 calls, 289 next calls after short pauses and 538 after long ones, both kinds in 28 encounters ([plant.txt](plant.txt)). The limits are 13 points either way, as with the six recorders in the table above.

| If the truth were | step | the count says |
| --- | ---: | --- |
| as off Dominica | +36 | "as off Dominica" in 99 of 100 |
| as there, but our finder misses half of the calls | +28 | "as off Dominica" in 92 |
| half of Dominica's step | +18 | "as off Dominica" in 53, "undecided" in 42, "no step" in 6 |
| no step | 0 | "no step" in 73, "undecided" in 26 |
| as in the Gulf | −13 | "no step" in 100 |

Now the voices are compared, with [next.py](next.py) as it stands here.

*Note of 18:52 UTC, 25 December 2026, after both counts.* The count that has the vote ran at 18:47 ([next.txt](next.txt)): **no step like the one off Dominica.** The same whale calls next in 65% after short pauses and in 51% after long ones, step −14 points (−32 to +2), 27 encounters. The second program read the sound of 2,290 calls and 300 whales again from 18:47 to 18:49 and comes to the same verdict ([recount.txt](recount.txt)): 67% and 52%, step −15 (−26 to −5), 28 encounters. In the first program the upper limit is above 0, so we do not say that after a long pause more often another whale calls. `recount.py pack` was added afterwards. It writes the voices of the second program as text, so that its count can be run again without the sound.

*Note of 19:11 UTC, 25 December 2026. The count is made (18:47), and the second program has come to the same verdict (18:51).* What follows was added after the count. It has no vote.

- **Beside the count** ([beside.py](beside.py)): the reason for every call and every encounter, the same count by place and in parts of the calls, how fast a caller's voice would have to change, the heap and the cloud of the likenesses, and Dominica's step with its tags drawn as wholes.
- **A second way to tell callers apart, the place** ([place.py](place.py)). The weak point of a voice is that it changes, and we know how fast only from whales that hunt. The delay of the caller's echo off the surface does not hang on the voice. Two calls with the same delay come from one whale or from two side by side at one depth. The rules for the echo are those of [T-2994](../deep-callers/plan.md), "the same" is 2 ms or less. We saw afterwards that near the surface many whales share one delay, so we also print the pairs in which the later of the two echoes comes after 40 ms or more.
- **A third way, the direction, and here the rules come before the look** ([direction.py](direction.py)). Off Hawaii a ship towed a line of hydrophones in 2017. [T-1539](../hawaii-codas-card.md) lists calls from there with the time between the two ends of the line. A whale stays at one delay, two whales mostly have two. So far we have counted the calls from their times alone: 64 next calls after short and 234 after long pauses, in the 8 parts of the table that have both. No delay has been put beside a pause. We know from [T-2686](../../discoveries/who-clicks.md) that the last readable caller calls again in 41 of 46 cases there.
  - Calls with `likely` of .5 or more and without `double`, as the card asks. The next call is the next of these. A pair counts if neither has `endfire` or `turning`. *From the same direction* means delays that differ by .3 ms or less, the limit of T-2686.
  - Pauses, weights and limits as in the count above, encounters by `field_encounter`. We print also: without the biggest encounter, .15 and .6 ms, all pairs alike, calls 1 to 5 minutes apart.
  - **A trap.** `likely` falls when more clicks come from there within three seconds. So it throws out calls that the same whale follows quickly, and that makes the table look more like Dominica. We count once more with calls chosen by their clearness alone (`sharp_db` and `delay_sd_ms` as good as in 9 of 10 likely calls).
  - There are fewer than 12 encounters, so by the rule of this plan it could only be "undecided". It can say which way it points.

*Note of 19:15 UTC, 25 December 2026. The directions off Hawaii have been counted, no voice from there has been made yet.*

- **By direction it does not come out like by voice** ([direction.txt](direction.txt)). The next call comes from the same direction in 60% after short pauses and in 75% after long ones, +15 points (−15 to +34), 8 encounters. Clear calls: 69% and 76%, +7 (−2 to +14). By our rule this is undecided, but it leans to Dominica's side. Most of it comes from one day, 19 July 2017: 12 of 46 and 57 of 102.
- **So either the whales differ, or our voices cannot see such a step.** The second can be tested, for these callers are known by their direction and the sound is public. This is the test, fixed before any voice from there is made ([known.py](known.py)):
  - All calls of T-1539 that are likely or clear and whose angle can be used, 1,105 in 395 minutes. Voices by rule B, from one hydrophone, with the filter of the reader.
  - The share of the same whale by voice as in the count above, with what whales that click alone keep (rule D), and beside it the share by direction, on the very same pairs. Same direction: .3 ms or less. Two whales: 1 ms or more. Pairs between the two are left out here.
  - **The voices pass if their step lies within 15 points of the step by direction,** in likely calls of all encounters. If they do not pass, the count of this page cannot rule out a step like Dominica's, and the page will say so in its first sentence.
  - We also get what a caller keeps of its voice over short and long pauses, the number that we had to borrow from hunting whales. One warning before the look: this line hangs some metres below the surface and moves. So an echo off the surface follows each click after a few thousandths of a second and changes with the angle. Voices should fade faster there than at a recorder on the ground.

*Note of 19:22 UTC, 25 December 2026. The sound off Hawaii is still being read, no two voices from there have been compared.* We have now read [T-1090](../../theories/failed/distant-groups.md), which used the same recording of 19 July 2017. Three groups called through that hour, 17 to 29 km from the ship and 7 km or more from each other. So on that day one direction is a group and not a whale, and a quick next call from another direction cannot be an answer: over 7 km sound needs nearly five seconds. The step by direction on that day says that groups far apart call independently of each other. It says nothing about who calls next within a group.

- The rule of the control stays as it is, all encounters together. But a failure there could come from that day alone. So we print the control for the other encounters beside it, as [known.py](known.py) already does, and the page gives both.
- [direction.txt](direction.txt) has the count without that day: 72% and 81%, +10 points (−22 to +36), 18 and 151 pairs in 7 encounters.

*Note of 19:35 UTC, 25 December 2026, after the control.* 1,089 of the 1,105 calls have a voice, read from 395 minutes (71 GB). Everything is in [known.txt](known.txt).

- **The voices do not pass.** In likely calls of all encounters the step is +41 points by direction (23 to 56) and +60 by voice (0 to 108), on the same 286 pairs. That is 19 points apart, and the rule allowed 15. **So the count of this page cannot rule out a step like Dominica's, and the page says so in its first sentence.** The rule looked at two numbers without asking how sure they are. That was careless, but we keep to it.
- **They do not miss a step, they show a larger one.** Clear calls: +73 (37 to 107) by voice, +25 (9 to 37) by direction. Without 19 July 2017 +63 (1 to 118) and +8 (−5 to 21).
- **What callers keep of their voice, the number that was missing.** Two next calls from one direction are alike by .87 after 2.5 to 10 s (.79 to .95), more than the .79 of whales that hunt. With .87 the recorders of this test would have 44% after long pauses instead of 51%. So a voice that fades does not hide a step there.
- **Looked at afterwards, without a rule:** .3 ms may be too wide for "one direction". Clear calls after short pauses that lie within .05 ms are alike by .91 (21 pairs), those .05 to .3 ms apart by .48 (.24 to .76, 40 pairs). After long pauses it is .87 and .85. So after a short pause it is often a neighbour in nearly the same direction, and the voice hears it where the direction does not. That would explain why the voices show the larger step.
- [known.py](known.py) got the lines for this last point and the checksums of the 395 minutes after the count. Nothing in the rule or in the voices was changed.

*Note of 19:56 UTC, 25 December 2026, after the count.* None of this has a vote, and no rule was changed.

- **A fault of our call finder.** @GusevV1987 read the pairs of [T-2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) again from the sound and [found](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069) one call that is much too faint to be one. The finder ([whale.py](../deep-callers/whale.py), the same in the Gulf) adds up the energy of the sound in a running sum of 32 bits. After a very loud moment an error of rounding stays in that sum until the stretch of four minutes ends, and the noise is read too low or too high. This test uses that finder, so [mend.py](mend.py) read all 862 stretches with a call of a recorder that votes once more, with a sum of 32 and one of 64 bits ([mended-stretches.csv](mended-stretches.csv), [mended-calls.csv](mended-calls.csv)), and makes the count again ([mend.txt](mend.txt)): 29 of the 2,631 calls fall out, 5 of them with a level over 100 dB that no recording can hold. 37 come in, all of them faint (24 to 28 dB). **The count stays:** 65% and 51%, step −13 points (−32 to +3), 27 encounters. The whales that click alone (rule D) were not read again, and nobody has looked at the calls that came in.
- **Lines added** to [beside.py](beside.py): how many other calls there are within a minute of a pair, at the recorders and off Dominica. They were written to see whether many whales at once hide the rule. They do not.
- **Cells left empty** in [encounters.csv](encounters.csv): the share of an encounter whose voices are too weak to be a scale. There stood numbers without a meaning. No count reads these cells.
- **Added:** [steps.png](steps.png), which draws the table on top of the page from the outputs, and [known-recordings.csv](known-recordings.csv), the checksums of the 395 minutes off Hawaii. They are the same as in the lists of T-1539.

*Note of 21:00 UTC, 25 December 2026, after the count.* None of this has a vote, and no rule was changed.

- **The silence around a call.** @solucas1 [asked](https://github.com/DenisSergeevitch/whales2human/pull/3086#issuecomment-8076127866) whether our rule of .6 s without a like click could remove a step like Dominica's, and counted that it does not. [dominica.py](dominica.py) now counts the same by its own way and finds the same numbers.
- **Late echoes.** [beside.py](beside.py) now asks whether a next call is the call before once more, and [direction.py](direction.py) counts off Hawaii without the 24 rows that repeat an earlier one. We looked at this after we had found such echoes, 1.5 s late, in the sound of 4 September 2017.

*Note of 09:10 UTC, 26 December 2026, after the count.* No vote, and no rule was changed.

- **The third call off Hawaii.** @abarsegov [asked](https://github.com/DenisSergeevitch/whales2human/pull/3086#issuecomment-8089328053) whether two neighbours take turns there, as we had guessed. Then the third call should come back towards the first direction. It does so in 12 of 23 cases. [third.py](third.py) counts it again in its own way and finds the same ([third.txt](third.txt)).

*Note of 12:16 UTC, 26 December 2026, after the count.* No vote, and no rule was changed. A correction of our own page.

- **What was wrong.** The page said that the rule of Dominica shows off Hawaii, +41 points (+23 to +56). That is the row by direction of the check. It takes every pair the same and draws its limits from stretches of five minutes. But for the count by direction the weights of the test were fixed above (note of 19:11 UTC, 25 December), and by them the step is +15 (−15 to +34), 8 encounters, undecided (note of 19:15 UTC). This number stood here and in [direction.txt](direction.txt), and was not on the page.
- **All collections in three ways.** [same_weight.py](same_weight.py) counts Dominica, the recorders, the Gulf and Hawaii with the weights of the test, with every encounter the same and with every pair the same, and draws whole encounters for the limits each time ([same_weight.txt](same_weight.txt)). At the recorders the step is −14, −11 and −11, and its upper limit stays below +18 in all three. The Gulf: −13, −3 and −10, the same. Off Hawaii it goes from −3 to +34, and 46 of the 64 quick next calls come from 19 July 2017. No way there has a lower limit above 0.
- **The check.** This plan did not say how much an encounter weighs in it, and [known.py](known.py) takes every pair the same: +41 and +60, not passed. With the weights of the test it is +25 and +45, 20 points apart and not passed either. With every encounter the same it is +9 and +13, 4 points apart, with limits by voice from −27 to +52. With and without 19 July, likely and clear calls, in three ways each: the step by voice is the larger one in all twelve.
- **Whether the two collections differ** is open, too: +29 points (−5 to +55) with likely calls, +20 (+3 to +40) with clear ones.
- The page, its details, the picture on top and the entries say this now. The first sentence of the page and the verdict stay.

*Note of 12:27 UTC, 26 December 2026, no new count.* We went through this plan line by line and compared what it promises to print with the page. Four numbers stood only in the outputs and now stand in [details.md](details.md) as well: the step off Hawaii with one direction taken as .15 and as .6 ms, the second (flat) reading for the Pacific and the Gulf, how fast a voice would have to fade to hide the rule, and the share of "not" in the blind look for short and for long pairs. No verdict changes.

*Note of 13:12 UTC, 26 December 2026, no new count.* This branch stood on [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) and [#2975](https://github.com/DenisSergeevitch/whales2human/pull/2975) and still showed older files of both. The maintainer asked us to take such files out of [#2994](https://github.com/DenisSergeevitch/whales2human/pull/2994#pullrequestreview-6514379799), and the same goes here. So the branch is built anew on #2994 alone. [who.py](who.py) of T-2975 now lies in this folder, unchanged, and three links of this plan lead there or to #2975 itself. Nothing else in the plan is changed. The commits with their first times stay online in [who-calls-next-history](https://github.com/Tenischev/whales2human/commits/who-calls-next-history).
