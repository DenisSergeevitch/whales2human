# Details: what does the copy of a click tell about the sea floor?

What stands behind the [page](../../theories/current/seabed-copy.md) and would make it too long. The numbers are those of the first count of 25 December, word for word as they stood on the page, with what changes once our two slips are mended. 26 December 2026, @Tenischev with Claude Code (Claude Opus 5.6), [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959). [Plan](plan.md) · [Replay](../README.md#what-the-copy-of-a-click-tells-about-the-sea-floor)

## The numbers

The first count is the one of the plan, made with the programs as they were. "Own pulse out" leaves out all that may be the whale and not the sea floor ([why](#all-301-samples-of-the-gulf-and-a-reason-for-each)).

| What we count | First count | Own pulse out | Slips mended | Slips mended, own pulse out | In plain words |
| --- | ---: | ---: | ---: | ---: | --- |
| **The test: does the strength of the copy put the places in the right order?** | **+0.51, p = 0.055** | +0.41, p = 0.107 | **+0.15, p = 0.341** | +0.26, p = 0.230 | Undecided at first, a no since the slips are mended. A yes needed p of 0.05 or less, a no is anything below +0.3 |
| the test, if Kona is taken as rock, as sonar and dives suggest | +0.66, p = 0.015 | +0.56, p = 0.037 | +0.42, p = 0.101 | +0.51, p = 0.053 | One place tips the first count into a yes. It does not tip the mended one |
| the test, without Kona | +0.60, p = 0.036 | +0.48, p = 0.082 | +0.30, p = 0.206 | +0.42, p = 0.115 | The same |

*p is the share of tries in which chance does as well. Outputs: [first count](compare.txt) with its heights [as planned](forecast.txt) and [without the pulse](forecast_clean.txt), [slips mended](compare_mended.txt) with its heights [as planned](forecast_mended.txt) and [without the pulse](forecast_mended_clean.txt).*

![Twelve places by the height of the copy in the first count. Pearl and Hermes B and Saipan, known as rock, stand on top. Kona is third but counts as sediment. Pearl and Hermes A and Wake, known as rock, stand among the mud of the Gulf](rank.png)

*How to read it: the first count, one row for each place, the strongest copy on top. If the sound told the ground perfectly, all squares would stand above all dots. Three places are out of order. The lines are 90% ranges.*

## Two slips of ours, and what they change

Both came to light through second readings by @GusevV1987. Neither has to do with whales or mud.

1. **Where a minute begins.** Our reader begins each piece of sound up to half a second before the second asked for, mostly a quarter, and the minutes count from there. @GusevV1987 got 11 steep samples at Kona where we had 12, and that led us to it ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561)).
2. **How loud the noise is.** Our click finder adds up the energy of the sound with numbers of 32 bits. After a very loud moment a rounding error stays in the sum. Then the noise is read wrong, and with it how far each click stands out ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069)).

So we read all 189 recordings again ([exact_cut.py](exact_cut.py) mends the first slip, [mended_sum.py](mended_sum.py) the second) and changed nothing else.

| Mended | The test | Own pulse out | In plain words |
| --- | ---: | ---: | --- |
| nothing, the first count | +0.51, p = 0.055 | +0.41, p = 0.107 | undecided |
| only where a minute begins ([output](compare_exact.txt)) | +0.31, p = 0.184 | +0.41, p = 0.107 | undecided |
| only the noise ([output](compare_sum.txt)) | +0.36, p = 0.141 | +0.15, p = 0.341 | undecided, and a no with the own pulse out |
| **both** ([output](compare_mended.txt)) | **+0.15, p = 0.341** | +0.26, p = 0.230 | a no |

**Why does this move the answer so much?** In 164 of the 189 recordings the number of clicks changes by less than 3 in 100. In four about four of five fall away, as they were fainter than we had taken them for: one in the Gulf, one at Pearl and Hermes A, two at Saipan ([table](clicks_mended.csv)). And a place is judged by the middle of a few samples. Pearl and Hermes A has five steep ones. It falls from the fourth seat to the eleventh. Kona, sediment by the map, climbs from the third to the first.

**What stays, what moves.** The sound of the Gulf still fits mud. The two strong places beside islands come nearer to it.

| | First count | Slips mended |
| --- | ---: | ---: |
| Gulf, height of the copy at flat angles, seven places | 0.13 to 0.22 | 0.13 to 0.23 |
| Gulf, at steep angles | 0.033 to 0.077 | 0.037 to 0.101 |
| Wake and Pearl and Hermes A, rock, at steep angles | 0.045 and 0.078 | 0.059 and 0.037 |
| Pearl and Hermes B and Saipan, rock, at steep angles | 0.290 and 0.209 | 0.175 and 0.176 |
| Samples of the Gulf on the side of mud, nothing left out | 161 of 226 | 161 of 225 |
| the same, only where the sign is sure | 64 of 68 | 56 of 63 |
| The angle at which the copy in the Gulf turns over, own pulse out | 11 degrees (9 to 21) | 20 degrees (10 to 27) |

*Outputs with the slips mended: [heights](forecast_mended.txt), [samples by group](places_mended.txt) with [their picture](places_mended.png), [own pulse](second_pulse_mended.txt), [turn-over](mud_mended.txt).*

**The sections below keep the numbers of the first count.** Every control of theirs is made again with the slips mended, and each says the same: the [second program](second_program_mended.txt), the [copies laid in by hand](laid_in_mended.txt) and [their signs](signs_mended.txt), [where nothing can be](nothing_there_mended.txt), [one sound or more](one_or_two_mended.txt). Only the [layers below the sea floor](#the-mud-in-numbers) move.

## The known ground

The table of the twelve places is on the page, every source with its distance and depth in [ground.csv](ground.csv).

- **Ship's sonar** ([spot.csv](spot.csv)) was looked at after the test and has no vote. It also covers Kauai, where two whales had said soft. There it says hard. So it agrees with the sound at two spots of four.
- **Where the sources differ.** The plan takes the first source that has something: samples, then photos, then world maps, then papers. The world maps name sediment at all five islands, sand at Saipan and ooze or clay at the others. At four of them samples or photos come first, and those say rock. At Kona nothing comes before the maps, so it counts as soft.
- **The photos at Wake lean to rock.** They come from a list of deep-sea corals, and corals like hard ground. The plan wanted this said where that source decides, and it was missing here until 26 December. It decides at Wake only: of 89 notes on the ground 72 say bedrock, 10 boulders, 6 sediment and 1 something else.
- **The queries.** For the ten places that samples or photos decide the exact query is in [SSEAFLOOR](../../SOURCES.md#sseafloor-known-sea-floor-at-the-recorders). After the review of 25 December we ran these queries again and every count was the same. One name was wrong in our table: the second dredge at Pearl and Hermes B is `KK720702` station 10. It also brought up volcanic rock.

## Does a weak copy tell mud from rock?

**By the equation it should. At our known places it does not.** The numbers are the height of the copy over that of the click, in the middle of all samples of a place ([output](forecast.txt)).

| Place | Flat angles | Steep angles | Samples, flat and steep | In plain words |
| --- | ---: | ---: | ---: | --- |
| seven places in the Gulf, mud | 0.13 to 0.22 | 0.033 to 0.077 | 119 and 120 | weak, as the equation says for mud |
| Wake, rock | 0.12 | 0.045 | 3 and 10 | as weak as the mud |
| Pearl and Hermes A, rock | 0.19 | 0.078 | 2 and 5 | as weak as the mud |
| Pearl and Hermes B, rock | 0.23 | 0.290 | 2 and 21 | stronger, but only at steep angles |
| Saipan, rock | none | 0.209 | 0 and 27 | stronger |
| *rock and sand by the equation* | *0.9* | *0.2 or more* | | *a mirror when the sound comes in flat* |

At flat angles no place known as rock sends back anything near 0.9. They have only seven such samples, so this is thin. Rough rock may scatter the sound, or the sample a few kilometres away is not the ground under the microphone. Either way, **how weak the copy is does not name the ground.** What is left for the Gulf is which way up the copy is. That fits mud, but by our own table sand would turn a copy over as well, near 14 degrees.

## All 301 samples of the Gulf, and a reason for each

![Nine panels with every sample. In the seven places of the Gulf black dots lie on a blue line that starts upside down and turns over between 8 and 20 degrees. Rings and grey dots are scattered on both sides of zero. Four orange diamonds in the Gulf and two beside islands lie off the line](places.png)

*How to read it: each mark is one whale at one angle, the more to the right the steeper. Below the zero line the copy is upside down. The blue line is what the equation gives for the mud of that place.*

Our [first picture](heights.png) put all places of the Gulf into one panel with one line, 301 samples in all. @Tenischev saw two lines in it, circled clusters off the curve, and asked for a reason for every single sample. So here they all are, each at the same spot as before.

| In the picture | Gulf | Islands | What it is |
| --- | ---: | ---: | --- |
| black, on the line | 69 | 10 | The sea floor. **Each place has its own mud, so its own line.** At S9 the copy turns over at 12 degrees, at S1, S3 and S6 nearer 19 to 20. In one panel this looks like two lines. *With the slips mended S1 turns first, at 13 degrees, and S9 last, at 19. So which place turns where is not firm.* Beside the first three islands black means: as rock does it |
| orange, off the line | 4 | 2 | **Not explained** |
| rings | 120 | 22 | **The whale itself.** A click bounces once inside the head, and a second pulse leaves the whale about 3 ms after the first. Here that looks like a copy at 9 to 22 degrees. The copy off the bottom moves when the whale swims, the second pulse stays. For 96 of the 120 it is there, for 24 it cannot be ruled out |
| grey | 108 | 56 | **The sign cannot be read.** More than one sound arrives within a quarter of a millisecond. In 29 of the 108 there are also fewer than three minutes to read it from |
| all in the first picture | 301 | 90 | |
| no sign at all, so not even in the first picture | 16 | 20 | The copy stands out in fewer than two minutes |

*Each sample with its group is in [every_sample.csv](every_sample.csv), the counts by place in [places.txt](places.txt).*

**Did we pick what fits?** Mud has a clear side under 12 degrees (upside down) and from 22 degrees on (right way up). 226 of the 301 samples lie there. The other 75 lie where the copy turns over, 35 upside down and 40 the right way up.

| Samples of the Gulf | Flat, upside down | Steep, right way up | Together | In plain words |
| --- | ---: | ---: | ---: | --- |
| **all, nothing left out** | **90 of 117** | **71 of 109** | **161 of 226** | 71 in 100 are on the side of mud, chance gives 50. The result does not hang on our choice (p = 0.00001) |
| without the rings | 61 of 73 | 59 of 87 | 120 of 160 | 75 in 100 |
| only black and orange, where the sign is sure | 37 of 39 | 27 of 29 | 64 of 68 | 94 in 100 |
| only rings and grey, what the line above leaves out | 53 of 78 | 44 of 80 | 97 of 158 | 61 in 100. If we had thrown out what speaks against us, this would be below 50 |

No rule for rings or grey looks at the side on which a sample lies. But the blue lines are drawn through the black dots, so that these lie on them proves nothing. The table does not use the lines.

**Why so many signs cannot be read.** Not because of noise. Copies that we laid into the same sound by hand kept their sign in 697 of 697 readings ([output](signs.txt)). They have the shape of the click itself: one copy of it explains 98% of their energy. Of the real ones it explains 74% where the sign is sure and 69% where it is not ([output](one_or_two.txt)). So something else comes with them. Bumps and thin layers would do that, and so would a click that is not the same in all directions. At S3 moved, where much comes back from below the sea floor, 24 of 37 signs are in between. At S1 moved, where little does, 6 of 18.

The height needs no sign, and there grey samples agree with black ones: signs in between lie at 1.06 times the line of their place in the middle, sure ones at 1.01.

**The second pulse is no guess.** 273 of 298 whales of the Gulf have a line that stays at its delay, 3.05 ms in the middle (half of them 2.85 to 3.35). By [Growcott and others 2011](https://doi.org/10.1121/1.3578455) that is a whale of 9.6 m. The program was meant to take it off and did not always. The rule that finds the rest was made after we had seen the heights ([program](second_pulse.py), [output](second_pulse.txt)).

## What else could explain it

- **Sand or rock in the Gulf.** Our plan says that neither turns a copy over. **That was wrong.** By our own table sand does it too, near 14 degrees, and limestone near 30. By the equation mud sends back less, and in the Gulf little comes back: 0.17 of the click at flat angles and 0.05 at steep ones. But two of our known rock places send back as little ([table](#does-a-weak-copy-tell-mud-from-rock)), so this does not rule rock out.
- **A program that finds what is not there.** Between 13.7 and 19.3 ms nothing can come from the bottom. There it finds a line for 4% of 364 whales, before that for 39%. Copies laid in by hand are found in 97 of 100 cases in the Gulf, but only in 68 in the Pacific ([output](laid_in.txt)).
- **One program.** A [second one](second_program.txt) confirms the flat part in the Gulf, 104 of 131 upside down. It does not confirm the steep part, 17 the right way up and 13 upside down. It did not read the islands. @GusevV1987 read Kona with programs of their own ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561)). At 11 of its 12 steep steps the sound holds something above the noise, .17 of the click in the middle where we have .12, and the first count comes out the same. Without the steps that may be the whale's own second pulse it is +0.31 with their heights and +0.41 with ours. That it is the sea floor they find likely at two or three of these steps and open at the rest.
- **Rules made while looking.** The way to measure was found on this same sound. So heights that lie near a curve prove nothing. Only the maps were a blind test.
- **Ground that changes over a short way.** Samples and photos at the islands lie 2 to 12 km from the microphone. A slope can be lava here and sand a few hundred metres on. So a wrong word may be the fault of the sound or of the sample.

## The mud in numbers

If the ground is mud, the angle at which nothing comes back tells how fast sound is in it, once its weight is known. Cores of the International Ocean Discovery Program from the same slope weigh about 1.25 times as much as water at the sea floor ([Site U1322](https://publications.iodp.org/proceedings/308/106/106_7.htm), 21 km from one of our places, and [U1324](https://publications.iodp.org/proceedings/308/108/108_7.htm)). Then our angle of 11 degrees (9 to 21) makes sound in the mud 1.0% slower than in water (0.7 to 3.4%). The cores say 2 to 3%. So the two agree, but our range is wide. With the slips mended it is 20 degrees (10 to 27) and 3.2% (0.8 to 5.2%), which agrees as well.

**Below the sea floor.** Sound that goes into the ground comes back a little later from the layers there.

![Shaded bars for eleven places, from the sea floor to 9 m below it. In the Gulf and at Wake, Pearl and Hermes A and Kona sound comes back from the first 5 m. At Saipan and Pearl and Hermes B almost nothing does](layers.png)

*How to read it: the darker, the more sound comes back from that depth. S9 moved has too few whales. This is a sketch and no test. Rough ground to the side also sends late sound. With the slips mended the picture is alike, but the dark bands of Kona and Pearl and Hermes A lie at other depths ([table](layers_mended.csv)). So they name no layer. We found no record of the upper metres to check it with.*

## What it does not give

- **No map of the sea floor.** The simple guess does better than the sound.
- **Few places, and few whales at some. The "ten whales" of Kona are ten tracks, not ten animals.** A whale that falls silent and starts again gets a new number. Seven of the ten numbers lie in one recording, 1 February 2016. They carry 9 of the 12 steep steps, and as far as @GusevV1987 can tell from the echo off the surface [they are one animal](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561). With probably one on 23 December 2015 and one in 2019 the ten are perhaps three. The plan asks for three whales and five steps, so Kona counts only just. Nobody has looked at this for the other places. Kauai and Tinian had too few to count.
- **The microphone may hang higher than NOAA's tables say.** At Kona a copy moves from 16.1 to 6.0 ms, so @GusevV1987 puts it at 12 m or more over the ground there, not 10. Then three of its steps are flatter than 22 degrees, and the first count still comes out the same.
- **No word on sand.** By the rule of the plan none of the twelve places is sand. So that part of the equation was never tried.

## Of use to others

- **Whales are measured by their second pulse. A copy off the bottom can pass for it.** At a microphone 10 m above the ground both come 2 to 5 ms after the click, and both are of like height. Look at which one stays while the whale swims.
- **How to see a weak copy:** multiply what follows two neighbouring clicks, delay by delay, and take the mean over a minute. Noise and other whales drop out ([program](pairs.py)).
- **The angle to 347 whales without a tag,** minute by minute in steps, is in [steps.csv](steps.csv). A whale that is lost and found again counts twice.
- **Two slips in the archives.** The recorder at Wake stands at about 166.69 E and not at 166.31 ([Baumann-Pickering and others 2014](https://pmc.ncbi.nlm.nih.gov/articles/PMC3899217)). The third S1 of the Gulf stands at 88.5604 W and not at 89.5604 ([how we know](../gulf-recorder/README.md)). The sea floor there fits the listed 2,148 m.
