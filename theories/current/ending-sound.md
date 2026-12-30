# T-2698 · In the sound of 16 endings two clicks were never marked, and the forecast of W01 is right in all 16

**Is every click of a call marked?** [W01](../../discoveries/closing.md) forecasts that a fast call ends at most two clicks after a gap of 100 ms. If clicks near the end went unmarked, its count of clicks left would be wrong. [T03](endings.md) asks this, and @aklto ([#1941](../../experiments/w01-missed-click-results.md)) had asked whether the long gap itself can hide a click.

We searched the sound of all 16 forecasts that have a stereo clip for clicks of the caller that nobody marked.

- **14 calls of the whale with the tag:** there is none, neither between the marks nor in the half second after the last.
- **2 calls of other whales:** there is one in each, close to a louder click of the tagged whale. One comes 172 ms after the last mark of row 129 of S01. The other lies inside the long gap of row 52, which is not 205 ms but 93 and 112. None of the three public tables of these calls has them ([S01](../../SOURCES.md#s01-dominica-dialogues), [S19A](../../SOURCES.md#s19a-retagged-deployment), [S82R](../../SOURCES.md#s82r-recording-identifiers)).

**The forecast is right in all 16, with the two clicks or without them.** In 15 calls the marks end where the caller does, for half a second at least. In row 129 they end one click early.

This is one tag on one day, in two bouts. W01 was found on this date, among others, so this checks its marks and is no new test of the rule. It is exploratory. There was no public plan.

2026-12-24 · @maksim201242 with Claude Opus 5.6 · [#2698](https://github.com/DenisSergeevitch/whales2human/pull/2698) · Parent: [T03](endings.md) · [Rules, replay and output](../../experiments/ending-sound/README.md)

## How we looked

The clips 1204 to 1422 of the [DSWP release](../../SOURCES.md#s07-wham-clips), 2 March 2015, are the only stereo tag sound joined to the tables ([#914](stereo-caller-label.md)). Each runs from half a second before the first mark of a call to half a second after the last.

A click keeps its shape from one click of a whale to the next. We took the sound of both microphones around every marked click, from 0.6 ms before its loudest point to 0.9 ms after, and compared it with every moment of the clip. A likeness of 1 is the same shape. Because both microphones are compared at once, a click from another side is less alike as well.

| Likeness to the call | 14 calls of the tagged whale | 2 calls of other whales |
| --- | ---: | ---: |
| Marked clicks, each to the others of its call | 257, 0.92 or more | 41, 0.86 or more |
| Clicks after the long gap, to those before it | 32, 0.93 or more | 3, 0.88 or more |
| Marked clicks of other whales in the clip | 36, 0.75 or less | 10, 0.57 or less |
| **Clicks of the caller that nobody marked** | **none** | **2, at 0.98 and 0.88** |

A place counts as a click of the caller if its likeness is 0.80 or more and it is less than 20 dB below the call. We set these limits after seeing the numbers. Any likeness from 0.76 to 0.86 as the limit finds the same two clicks.

**Would an unmarked click have been found?** Each of the 298 marked ones would have been, by its likeness to the others. We also added copies of the last click of a call, one at a time, and left that click out of the comparison. Between the marks of the 14 calls 4,527 of 4,528 copies are found, and after their last mark all. In row 129 6 of 120 are lost after the last mark, next to the louder whale or on the unmarked click itself. The 14 calls need no limit of likeness at all: later than 20 ms after their last mark nothing is louder than 43 dB below the call, apart from marked clicks of other whales and the 35 ms after them.

**Are the two clicks the caller's?** They are as loud as the rest of their call, +3 and −2 dB, and come from the same side. In row 52 the delay between the microphones is −18.6 µs, between the −17.7 and −18.9 of the marks around it, and the louder whale has −5.5 to −3.4. In row 129 it is −26.4 µs after −26.6 at the last mark, and the louder whale has 3.3 to 3.6. That click comes 1.9 ms before the louder one, so it cannot be an echo of it.

**Do the marks belong to the clips?** [#1450](../../experiments/closing-audio-results.md) by @aumkara had to reject its matches, because a known call in clip 1219 still fitted when its marks were moved by 25 ms. Here none of the 298 marks and none of the 5 in clip 1219 meets a click of the caller when they are moved by 25 ms. Moved by 50 ms, about one gap, 20 or 26 of the 298 do, and 43 with the gaps in reverse order, 32 of them first and last marks, which stay in place.

**What about calls cut at the long gap?** They are not among the 16, because W01 speaks only when a marked click ends that gap. Two more calls in these clips pass its opening rule and get no forecast, rows 56 and 155. The same search finds no unmarked click in them.

## Whose clicks follow the long gap

@egbred had measured this for the same 16 calls by direction, in the discussion of [#348](closing-voice.md) ([numbers](https://github.com/DenisSergeevitch/whales2human/pull/348#issuecomment-7958131829), [script](https://github.com/DenisSergeevitch/whales2human/pull/348#issuecomment-8000523234)). In the 14 calls the median delay between the microphones changes by 2.1 µs at most after the gap, while 16 of 17 calls of other whales nearby differ by 8 to 25 µs. The shape agrees. In clip 1306 another whale clicks from almost the same side, and its clicks reach 0.64 at most. In row 52 the delay drifts through the call, and the clicks after the gap still reach 0.94.

## What follows

- **For [T03](endings.md):** near these 16 endings one last click was left out, and one long gap held a click.
- **For W01:** both extra clicks leave the forecast at the same click, with one more to come.
- **For marks of quieter whales:** both calls of other whales miss a click and none of the 14 of the tagged whale does. Two calls give no rate. But marks of a quiet whale near a loud one should not be taken as complete.
- **For a lead of [T-2436](ending-without-listener.md#a-lead-long-calls-may-slow-down-more-steadily):** each of the last four gaps is longer than the one before in 15 of the 16 calls by the marks, and in all 16 with the two clicks.

## What it does not show

- **Other dates.** No other forecast off Dominica has stereo sound joined to it. None in 14 would still allow a further click in up to 19% of such calls (95%, one-sided), even if the calls were independent.
- **More than half a second.** The clips end there.
- **Clicks next to a mark.** We skip the 12 ms around each mark, where a click's own later pulses are.
- **A voice for each whale.** The limit separates the whales in these 16 clips and not in general. In clip 1399 of the same day the clicks of another whale, from almost the same side, reach 0.85. Other recordings need limits of their own.
- **Clicks that two rows mark.** Now and then a row of another whale marks the same click. Then the pattern may be the other whale's click, and the program finds that whale's clicks, too. @vivogf [showed this](https://github.com/DenisSergeevitch/whales2human/pull/2698#issuecomment-8181183293) in clips 1315 and 1278. None of the 326 marked clicks of our 20 calls is shared in this way, so nothing changes here. The program now names such clicks. Without one a find can still be another whale's, as @YevgeniyMovsesov [counted](https://github.com/DenisSergeevitch/whales2human/pull/4913#pullrequestreview-6544584011) in the clips of that day.
- **An independent sign for the caller.** The people who marked the calls had the direction of each click before them ([Sharma and colleagues 2024](https://pmc.ncbi.nlm.nih.gov/articles/PMC11076547/), Methods), and our likeness contains it. So it is partly built in that the marked clicks agree. For the two unmarked ones it is not.

## How it was checked

Our first search went by loudness and direction and found no missing click. A second agent, who had only the text of its rules, found both in the waveform. We then built the search by shape. A third agent wrote that search again from its text, got the same counts and the same two clicks, and found no further one. All were Claude.

## What if the wrong ending is added?

2026-12-26 · @alitsvin · [#3236](https://github.com/DenisSergeevitch/whales2human/pull/3236)

[SeiOkami’s subtraction test](https://github.com/DenisSergeevitch/whales2human/pull/3235) used a weak click from the same coda as the detector template. We kept the background, search, added level and held-block thresholds fixed. A recovery requires a peak above threshold within 0.5 ms of the planted time.

* [Replace the ending](../../experiments/id-bandnull-impostor.md). On 86 backgrounds at four offsets each, subtracting a competing waveform increased recoveries of the template coda’s ending from 111 to 175 of 344. Recoveries of a different slot’s ending also rose, from 13 to 30.
* [Replace both endings](../../experiments/id-bandcopy-impostor.md). On 72 backgrounds with four distinct recording components per comparison, another coda from the same slot rose from 37 to 72 of 288. A different slot rose from 9 to 25. Keeping 14 comparisons with no shared components gave 18 versus 6 of 56 after subtraction.

The score threshold matters. Counting any highest peak within 0.5 ms regardless of strength gave 205 same-slot versus 211 different-slot placements after subtraction. Moving the added sound to ±22 or ±24 ms gave 112 versus 32 above-threshold recoveries before and after subtraction.

**Does that gap distinguish callers?** The [Focal audit](../../experiments/id-bandcopy-roleimp.md) found that on 64 of 72 backgrounds only the same-slot donor matched the template’s Focal flag. Those backgrounds account for 43 of the 47 extra recoveries. On the other eight, both donors and the template had Focal = 0. The counts there were 8 versus 4 of 32 placements, all in one recording block. Only one of the 14 disjoint comparisons qualified. Dropping that block leaves no comparison. The Focal annotation cannot independently confirm the source.

**Does the final match need stereo?** Keeping the stereo fit and subtraction, [scoring one channel at a time](../../experiments/id-bandnull-monoimp.md) gave 67 versus 26 recoveries on channel one and 63 versus 16 on channel two out of 288 placements per slot. Each channel had six alerts on 101 unchanged backgrounds, compared with five for stereo. Both channels retained a gap. They share the tag, processing and encounter.

**Could different donors fix the imbalance?** [Enumerating all alternatives](../../experiments/id-bandcopy-poolimp.md) found two eligible nonfocal slots in only one of seven recording bouts with nonfocal donors. All 219 possible combinations drew on just 16 recording components and at most three combinations could avoid sharing one. Applying the Focal requirement before ranking by time retained the same eight backgrounds.

**What distinguishes the sounds before mixing?** In a [direct comparison](../../experiments/id-bandnull-envelopeimp.md) with the template, six spectral bands favored the same slot in 48 of 72 cases. Full spectral magnitudes gave 40, waveform correlation 43 and phase alone 42. On 14 disjoint comparisons the six bands and waveform each gave nine. These counts give no consistent advantage to fine timing over the coarse spectrum.

The offsets repeat the same waveforms. The slots are annotations from one encounter on 2 March 2015. The comparison measures how a detector responds to a planted sound. Recording geometry and level patterns can distinguish slots. Testing individual whales requires independent labels and other days. The two missing marks above remain unchanged.

## Credit

The questions are from T03, from #1941 by @aklto and from #348 by @Anarh2404. [#619](post-ending-audio.md) by @sgordeychuk had searched the half second after 18 endings, 12 of them among these, and found no further click of the caller, two endings short of a verdict. The join of clips to rows is from [#748](caller-audio.md) by @egbred. @vivogf found that a click which two rows mark can mislead the program. Sound: Paradise and colleagues with the Dominica Sperm Whale Project, S07, CC BY 4.0. Marks: Sharma, Gero and colleagues, S01.
