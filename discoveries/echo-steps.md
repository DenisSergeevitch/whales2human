# T-4244 · All five echo steps at new recordings of Pacific islands: finding, distance and waves hold, taking out falls short, the ground stays open

28 December 2026 · @Tenischev with Claude Code (Claude Opus 5.6) · [#4244](https://github.com/DenisSergeevitch/whales2human/pull/4244) · [Plan](../experiments/echo-steps/plan.md) · [Details](../experiments/echo-steps/details.md) · [Replay](../experiments/README.md#all-five-echo-steps-at-new-recordings)

**A single microphone near the sea floor hears each click of a sperm whale several times: straight, off the sea surface and off the ground. On these echoes we have built five steps. They find a whale, take its echoes out of the sound, tell how far away it is, how rough the sea is, and what the ground gives back. @Tenischev asked whether they are robust or have to be tuned further, and for a test of all five at new recordings. So we locked every setting in public and only then read 296 recordings, 184 hours, from ten places at islands of the Pacific, and 587 stretches with calls. Three steps hold. One passes five of its six rules and misses the first. One stays undecided, because there was too little to compare.**

- **Finding holds.** For 100 lines of echoes the search gives 5.6 false ones (3.4 to 8.2). 10 were allowed.
- **Distance holds.** The farther away the echo puts a whale, the more of its high tones the water has swallowed: -.60 for 157 whales (-.76 to -.37), where -1 is full agreement. Up to 2 km it is 4.6 dB a km (1.3 to 6.3). The books say 4.8 to 5.4. **This is borne out up to about 3 km** (-.65, 94 whales). Beyond that nothing is seen (-.08, -.44 to +.39, 63 whales).
- **Waves hold, but they lean on Saipan.** In more wind the echo has a longer tail, +.33 in 86 recordings (chance .002, without Saipan .019, and .01 was asked). We fetched the weather only after the tails were public.
- **Taking echoes out falls short.** 71 of 100 lines of hunting whales go, and we had asked for 80. The remover of [T-2975](distil-echoes.md) takes 44. Behind calls all 36 sure echoes went, and what is no echo stays.
- **The two numbers for the ground are open.** Two hydrophones could be compared, and we had asked for five.

![Four panels with one row for each place. Find: seven of nine places lie left of the limit of 10 false lines, Kauai and Pearl and Hermes B, south, just right of it. Take out: only Pearl and Hermes B, south, reaches 80 of 100 with enough recordings, most stand between 60 and 78, Kona at 36. Distance: all five places with enough whales lie left of the limit. Waves: Pearl and Hermes B, north, Saipan and Wake, east, pass, Pearl and Hermes B, south, and Ladd Seamount do not](../experiments/echo-steps/figures/steps.png)

*How to read it: one dot for each place, with the range if its recordings are drawn again. In the light blue field the place passes. Grey: too few whales or recordings to say. The verdicts of the test are not in the picture. They were made with all places together.*

## Step by step

| Step | What had to come out | What came out | Verdict |
| --- | --- | --- | --- |
| **1 Find** | at most 10 false lines for 100, upper end 15 | 201 for 3,575 = 5.6 (3.4 to 8.2) | **held** |
| **2 Take out,** all six: | | | **not shown in full** |
| lines of hunting whales gone | 80 of 100, lower end 70 | 906 of 1,270 = 71.3 (65.7 to 76.4) | **no** |
| the same cuts 40 ms too late, a control | at most 30 | 92 of 1,270 = 7.2 | yes |
| strange clicks laid into the echoes, still found | 95, lower end 90 | 5,739 of 5,779 = 99.3 (98.7 to 99.8) | yes |
| sure echoes of calls gone | 80, lower end 70 | 36 of 36 | yes |
| calls that are no echo, found the same | 95, lower end 90 | 38 of 39 = 97.4 (91.9 to 100) | yes |
| strange calls laid over an echo, still found | 80 | 15 of 16 | yes |
| **3 Distance** | 99 of 100 draws below 0 | -.60 (-.76 to -.37) | **held,** up to 3 km (below) |
| **4 Waves** | chance .01 or less | +.33, chance .002 | **held** |
| **5 Two numbers** | chance .025 for each, five hydrophones or more | two hydrophones | **undecided** |

## Place by place

✅ passes the mark of the plan, ❌ does not, · too little to say. The marks have no vote. They ask for 10 of 100, 80 of 100, -.25, +.25, and closer than two hydrophones with nothing in common (5.6 dB and .20).

| Place | Recordings, clean | 1 Find: false of 100 | 2 Take out: lines gone, echoes of calls gone | 3 Distance: whales, tie | 4 Waves: recordings, tie | 5 Two numbers: old and new differ by | In plain words |
| --- | ---: | --- | --- | --- | --- | --- | --- |
| Kauai | 13, 5 | ❌ 13.1 (23 of 176) | ❌ 34 of 51, 4 of 4 | · 5, +0.60 | · 5, +0.60 | · 1 recording | loud echoes of one whale count as false lines |
| Pearl and Hermes A | 15, 7 | ✅ 0 (0 of 128) | ❌ 46 of 61, 2 of 2 | · 3 | · 5, −0.10 | · 1 recording | no false line, only three whales |
| Pearl and Hermes B, north | 31, 16 | ✅ 8.1 (27 of 335) | ❌ 98 of 143, 6 of 6 | ✅ 11, −0.83 | ✅ 10, +0.46 | · 3 recordings | faint clicks keep some echoes |
| Pearl and Hermes B, south | 42, 21 | ❌ 11.2 (90 of 805) | ✅ 231 of 288 | ✅ 37, −0.66 | ❌ 16, +0.19 | ✅ 3.8 dB and .15, 2 hydrophones | loud whales, but a machine that ticks 50 times a second |
| Kona | 50, 7 | ✅ 1.4 (1 of 72) | ❌ 21 of 59, 18 of 18 | · 0 | · 0 | · 0 recordings | clicks too faint for the remover, no whale stays three minutes |
| Saipan | 80, 21 | ✅ 6.2 (29 of 468) | ❌ 94 of 157, 6 of 6 | ✅ 13, −0.25 | ✅ 15, +0.59 | · 3 recordings | faint clicks keep some echoes |
| Wake, east | 42, 20 | ✅ 3.0 (18 of 599) | ❌ 166 of 242 | ✅ 37, −0.49 | ✅ 16, +0.58 | · 2 recordings | faint clicks keep some echoes |
| Wake, west | 3, 3 | · 0 (0 of 115) | · 40 of 42 | · 4, −0.80 | · 3 | · 0 recordings | only three recordings |
| Howland | 2, 0 | · no clean recording | · 0 of 0 | · 0 | · 0 | · 0 recordings | a machine in both recordings |
| Ladd Seamount | 18, 17 | ✅ 1.5 (13 of 877) | ❌ 176 of 227 | ✅ 47, −0.55 | ❌ 16, +0.17 | · 7 recordings | the best place, the remover misses its mark by six lines |

## What each step does

1. **Find.** When a whale clicks, each click is followed by its echo off the sea surface, for a while always after the same delay. In a picture of one minute that makes a line. The program looks for such lines, and once more with time turned round. No echo comes before its click, so all lines found that way are false, and they tell how many of the others are.
2. **Take out.** T-2975 cut 13 ms behind every click, once. The new program first measures where each echo begins and ends. Then it listens again, up to three times. Both are worth it: the old cut in three rounds takes 64 of 100, 7 fewer than the new one (4.5 to 10).
3. **Distance.** The later the echo off the surface, the nearer the whale. The judge is the water: it swallows high tones, so far whales sound duller. It knows nothing of echoes.
4. **Waves.** A rough sea stretches the echo off the surface ([T-2891](echo-and-waves.md)). The judge is the wind of the same hour from a weather archive.
5. **Two numbers for the ground,** @Tenischev's idea ([T-3821](two-numbers.md), [T-3987](../theories/current/rocky-islands.md)): how much of the click comes back from the ground, and how much it is stretched. Here we asked only whether a hydrophone gives the same two numbers again.

## Where it fails, and why

**Taking out: these whales were fainter than those of our rehearsal.** The remover cuts only behind clicks that stand 22 dB over the noise, but the finder hears them from 18 dB on. A whale between the two makes lines that the remover does not touch. Where 35 loud clicks or more stood in the minute, 92 of 100 lines went, as in the rehearsal (93). In all, the rehearsal had given 86, and our forecast had called this rule safe. Both rested on recordings that we knew as good ones. **Whoever practises on picked recordings reckons the chances of the test too high.**

**A line can be gone while its loudest echoes stay.** We saw this only after the count. These echoes stand in the list of clicks as clicks of their own. The remover takes most of them for another whale's and leaves half of them or more in ([counted here](../experiments/echo-steps/details.md#is-every-echo-gone-where-its-line-is-gone-no)). So the sound behind the clicks is clean, the list of clicks is not.

![Nine places, each with a picture of about five minutes before the cleaning and one after it. The lines of echoes are dark before and mostly pale after, and at Pearl and Hermes B, north, much of the line stays](../experiments/echo-steps/figures/before-after.png)

*How to read it: time runs to the right, downwards the time after a click. An echo is a dark line. At each place we show the recording in the middle, neither the best nor the worst.*

**Finding: the same loud echoes look like false lines.** At Kauai it is [one loud whale](../experiments/echo-steps/details.md#where-the-false-lines-come-from). With time turned round, each of its echoes follows another one at a steady distance, and that counts as a false line. At Pearl and Hermes B, south, a machine ticks 50 times a second in half of one recording, too. With the loud echoes off the list, .5 and 1.7 of 100 lines are false at these two places.

**Distance: it reaches to about 3 km.** @sergey-nechaev split the whales after the count, and [our own count](../experiments/echo-steps/near_far.txt) gives the same: -.65 (-.80 to -.48) for 94 whales within 3 km, -.34 (-.66 to +.04) for 40 at 3 to 8 km and -.02 (-.54 to +.54) for 23 beyond. The high tones are lost in the noise there, as in the [Gulf](distil-echoes.md#how-far-away-and-how-deep). The loudness does not help: the clicks of the farthest group arrive as loud as those from within 3 km, although 16 dB should be missing. We had this limit on the page about the Gulf and left it out here.

**Some whales lie far off the line.** [Each whale is a dot here](../experiments/echo-steps/figures/distance.png). Eight stand 10 to 14 km away and still have high tones that no click keeps over such a way, and they are 7 dB louder than whales within 2 km. They are probably close by, but near the surface, where the echo comes early, too. One microphone and one echo cannot tell the two apart. Two echoes may: the loud whale off Kauai is [a first case](../experiments/echo-steps/details.md#where-the-false-lines-come-from). All eight are in the count ([details](../experiments/echo-steps/details.md#distance-the-whales-off-the-line)).

**Waves: the height of the sea says more than the wind,** +.45 (looked at afterwards). Wind and sea change slowly, so shuffled days could flatter both. If the days keep their order and only their series is turned round, the chance is .003 for the wind and .00004 for the height ([check by @sergey-nechaev](https://github.com/DenisSergeevitch/whales2human/pull/4244#pullrequestreview-6525608706), [our count](../experiments/echo-steps/near_far.txt)). More wind also makes more noise. With the noise taken out +.21 is left for the wind (chance .04) and +.39 for the height (.0002).

**The ground:** a whale has to be high over the microphone, or this echo falls into the click. 27 of 296 recordings had such a whale. One hydrophone gave its old numbers again, the other only roughly.

## What we change

@Tenischev's rule for it: we must be able to say why, and nothing may get worse on the sound that we have already processed. Two changes follow from what failed. They came after the count, so they have no vote, and the verdicts above stay.

- **The remover listens to faint clicks, too,** from 18 dB on, like the finder.
- **The finder looks twice.** It takes the loud echoes off its list of clicks and looks again.

| Clean recordings, 117 new and 62 of the rehearsal | In the test | Changed |
| --- | ---: | ---: |
| Lines gone, of 100 | 71 and 86 | **95 and 98** |
| Strange clicks laid into the echoes, still there | 99 and 99 | 100 and 100 |
| the same with faint ones (18 to 22 dB) | not asked | 96 and 96 |
| Loudest echoes still there | 48 and 45 | 57 and 59, **worse** |
| False lines for 100 lines, by the rule of the plan | 5.6 and 6.7 | **0.9 and 1.6** |

[Why, and every number](../experiments/echo-steps/details.md#what-we-change-in-the-programs). How good the changed programs are, a locked test at other recordings has to show.

## What it does not show

- **That the finder misses nothing.** The recordings were chosen because an older reading of poorer copies had heard echoes in them. At full quality 179 of 296 are not clean, most of them because they have fewer than five lines.
- **That calls can be cleaned in unknown sound.** Our list of new stretches with calls held no call. That was [our mistake](../experiments/echo-steps/details.md#how-the-sound-was-chosen-and-who-had-opened-it). So the calls come from recordings that the remover had never met, but in which we had found these calls before.
- **New places.** Only Ladd Seamount is new to us at full quality. The other nine had been read before, at other times.
- **How many animals there were, or what they say or do.** A line of echoes is not a whale, and dolphins have echoes, too.

## How it was checked

The plan with all programs and lists was public at 16:24:57 UTC on 27 December ([version](https://github.com/Tenischev/whales2human/blob/f98b112f75696cdd6ae2f4d9686702854c55a201/experiments/echo-steps/plan.md)), before any of the new sound was read. **One thing changed after that:** the second list of stretches with calls, with a [dated note](../experiments/echo-steps/plan.md#notes-after-the-plan-went-online) at 17:36:36 UTC, before anything was counted. No setting, rule or program changed. The tables of the reading were public at 17:43:28 UTC ([version](https://github.com/Tenischev/whales2human/tree/727ec9f5fe2477b67e8cea70df87cc376dae4abc/experiments/echo-steps/new)), then came the weather, then one count. GitHub's list of pushes shows these times: `gh api "repos/Tenischev/whales2human/activity?ref=refs/heads/echo-steps"`. A second program that shares no line with the first counts the [same numbers](../experiments/echo-steps/recount.txt). The verdicts on finding, taking out and distance hang on no single place ([side counts](../experiments/echo-steps/details.md#side-counts)). Every recording has its [SHA-256](../experiments/echo-steps/recordings.csv). No person has checked the programs.

## How to use it

`python3 use_steps.py hunt IN.wav OUT.flac lines.csv 900` finds the echoes in your own recording of one microphone near the sea floor (here 900 m deep), says whether it is clean, writes the sound again without them, and lists how far away the whale was in each minute. `calls` in place of `hunt` does it for calls ([use_steps.py](../experiments/echo-steps/use_steps.py)). It works with the changed remover, and `hunt1` takes the one of this test.

- **Trust the word "clean".** It asks for five lines, and at most a fifth as many with time turned round. In all recordings, clean or not, 17.5 of 100 lines are false.
- **Do not count whales by the clicks that are left.** Many of the loudest echoes stay in.
- **Take a distance as rough, and only up to 3 km.** Beyond that a short delay can mean a far whale or one near the surface. The tones do not tell them apart there, and their clicks arrive as loud as those from within 3 km. Bright high tones say that the whale is near after all.

## Who did this before, and what comes next

- **Distance from echoes at one microphone** is not our invention: [Laplanche and colleagues 2005](https://doi.org/10.1121/1.2033567) followed a sperm whale by its echoes off the surface and the sea floor. **Taking echoes out** is not either: [Giraudet and Glotin 2006](https://doi.org/10.1109/ICASSP.2006.1661180) cancelled them before they followed whales with five hydrophones. What we add: both ends of each echo are measured, the sound itself is written again, and the test ran with settings that were locked before.
- **In this project:** @crimeacs drew [lines of echoes](../theories/current/echo-lines.md) through click counts (T-2730), @eugeneasib found [longer echoes in higher waves](../theories/current/ble-waves.md) at Blake Escarpment (T-3246), and @abarsegov saw there that [one echo in five does not come from where it should](../experiments/adeon/echo-check.md).
- **The sound** was recorded by NOAA's Pacific Islands Fisheries Science Center ([doi:10.25921/69ge-bc95](https://doi.org/10.25921/69ge-bc95)), the weather is ERA5 ([Hersbach and colleagues 2020](https://doi.org/10.1002/qj.3803)).
- **Next:** the same steps in the Atlantic off the United States, with the changed programs, locked anew, and one that knows loud echoes. Four microphones half a metre apart hear there from where each sound comes. An echo off the surface must come from the side of its whale, but from higher up. So the echoes can be checked one by one. **Done since:** [one microphone against four](one-against-four.md).
