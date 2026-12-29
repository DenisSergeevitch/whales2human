# T-2959 · Does a whale's click tell what the sea floor is made of? Not shown (twelve places, planned test)

25 December 2026, corrected and shortened on 26 December · @Tenischev with Claude Code (Claude Opus 5.6) · [#2959](https://github.com/DenisSergeevitch/whales2human/pull/2959) · [Plan](../../experiments/seabed-copy/plan.md) · [Details](../../experiments/seabed-copy/details.md) · [Replay](../../experiments/README.md#what-the-copy-of-a-click-tells-about-the-sea-floor)

**A microphone 10 m above the bottom hears each click of a sperm whale twice within a few thousandths of a second: straight, and off the sea floor. From this second one, the copy, we said for twelve places whether the ground is mud or rock. All of it was online before we opened any map. Then we looked the ground up. The strength of the copy does not put the places in order surely.**

- **The first count gave +0.51.** 1 is a perfect order, the strongest copies from the hardest ground, and 0 is none. Chance does as well in 5.5 of 100 tries, and the plan allowed 5. So it was undecided.
- **With two slips of our programs mended it is +0.15.** Chance does as well in 34 of 100 tries. The plan calls that a no. Both slips came to light through second readings by @GusevV1987 ([what they were](#two-slips-of-ours)).
- **Neither number is firm.** Some places rest on two or three recordings. If the recordings are drawn again by lot, the first number lands between +0.05 and +0.67 in 90 of 100 draws, the second between -0.10 and +0.56 ([output](../../experiments/seabed-copy/spread.txt)). The test was too small to tell a weak link from none.
- **The sound of the Gulf of Mexico is consistent with mud, but it does not identify it.** Where the sound meets the bottom at a flat angle, the copy comes back weak and upside down. Where it is steep, it is weaker still and the right way up. The equation says both for mud, and all seven places there are mud. But we had seen this before the forecasts were written, and two places known as rock send back as little.

![Twelve places by the height of the copy, with the slips mended. Kona stands on top but counts as sediment. Saipan and Pearl and Hermes B, known as rock, follow. Wake and Pearl and Hermes A, known as rock, stand among the mud of the Gulf. Open marks show the first count, where Pearl and Hermes A stood fourth and Kona third](../../experiments/seabed-copy/rank_mended.png)

*How to read it: one row for each place, the strongest copy on top. Filled marks are the count with the slips mended, open ones the first count. If the sound told the ground perfectly, all squares would stand above all dots. Three places are out of order: Kona, Wake and Pearl and Hermes A. The lines are 90% ranges.*

| What we count | First count | Slips mended | In plain words |
| --- | ---: | ---: | --- |
| **The test: does the strength of the copy put the twelve places in the right order?** | **+0.51, p = 0.055** | **+0.15, p = 0.341** | Undecided at first, a no since the slips are mended. A yes needed p of 0.05 or less, a no is below +0.3 |
| the same without all that may be the whale's own second pulse ([what that is](#every-sample-of-the-gulf-has-a-reason)) | +0.41, p = 0.107 | +0.26, p = 0.230 | The same |
| the test, if Kona is taken as rock, as sonar and dives suggest | +0.66, p = 0.015 | +0.42, p = 0.101 | One place tips the first count into a yes. It does not tip the mended one |
| the test, without Kona | +0.60, p = 0.036 | +0.30, p = 0.206 | The same |

*p is the share of tries in which chance does as well. Outputs: [first count](../../experiments/seabed-copy/compare.txt), [slips mended](../../experiments/seabed-copy/compare_mended.txt), heights in the [first count](../../experiments/seabed-copy/forecast.txt) and [mended](../../experiments/seabed-copy/forecast_mended.txt). [All counts in one table](../../experiments/seabed-copy/details.md#the-numbers).*

This page says nothing about what whales do or mean. It is about what their clicks can be used for.

## Why ask

The idea is @Tenischev's: a click and its echo are one wave, and what it bounced off has changed the second one. So the change should tell what it was. [The waves at the surface](../../discoveries/echo-and-waves.md) came first, and that held. This page takes the ground.

There is a use for it. The copy tells at what angle the sound came in. The echo off the surface adds distance and depth. So one microphone could place a whale that carries no tag.

## The idea, step by step

1. The copy travels a little further than the click. From a whale straight above it comes 13.3 ms late, from one far away hardly late at all. **So its delay is the angle.**
2. Rock and sand carry sound faster than water. For sound that comes in flat they are a mirror. At steep angles they still send back a quarter of its height or more.
3. Soft mud is heavier than water, but sound is a little slower in it. Then something odd happens. At flat angles the copy is upside down. At one angle nothing comes back at all. At steeper angles a little comes back, a twentieth of the height, the right way up.
4. **So the height of the copy at steep angles, and which way up it is, should tell the ground.** The [plan](../../experiments/seabed-copy/plan.md#the-equation) has the equation and its table.

## The twelve places

| Place | The sound said | Known ground, by the rule of the plan | Ship's sonar at the spot itself | In plain words |
| --- | --- | --- | --- | --- |
| Seven places in the Gulf | soft, all seven | mud, all seven | not looked at | right, but anyone would have said mud there |
| Pearl and Hermes B | rock | rock: volcanic boulders dredged 10 km away, more volcanic rock 12 km away | a little weaker than its surroundings, so rather soft | right by the rule. The closer look does not back it |
| Saipan | rock | rock: 100 kg of it, dredged 2 km away | the map ends before the spot | right |
| Kona | rock | sediment, by a world map that is only 45% sure. Submersibles on the same slope saw lava and sediment | stronger than four fifths of its surroundings, so hard | wrong by the rule, right at the spot |
| Pearl and Hermes A | soft | rock: the same boulders, 4 km away | a little weaker than its surroundings, so rather soft | wrong by the rule, right at the spot |
| Wake | soft, our bold forecast | rock: on most of 89 photos within 10 km | no map so deep | wrong |

*Every source with its distance and depth is in [ground.csv](../../experiments/seabed-copy/ground.csv). The sonar was looked at after the test and has no vote ([spot.csv](../../experiments/seabed-copy/spot.csv)).*

**Beside islands the sound has not earned trust yet.** It named two of five grounds right. A simple guess, "the Gulf is soft, islands are hard", is right for eleven of the twelve places. The sound is right for nine.

## Two slips of ours

1. **Where a minute begins.** Our reader begins each piece of sound up to half a second too early, and the minutes count from there ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561)).
2. **How loud the noise is.** Our click finder adds up the energy of the sound in 32 bits. After a very loud moment a rounding error stays in the sum. Then the noise is read wrong, and with it how far each click stands out ([comment](https://github.com/DenisSergeevitch/whales2human/pull/2975#issuecomment-8074478069)).

So we read all 189 recordings again with both mended and changed nothing else. The first slip alone gives +0.31 (p = 0.184), the second alone +0.36 (p = 0.141), both undecided. Together they give the +0.15.

**Why does this move the answer so much?** In 164 of the 189 recordings the number of clicks changes by less than 3 in 100. In four about four of five fall away, as they were fainter than we had taken them for ([table](../../experiments/seabed-copy/clicks_mended.csv)). And a place is judged by the middle of a few samples. Pearl and Hermes A has five steep ones. It falls from the fourth seat to the eleventh. Kona, sediment by the map, climbs from the third to the first. [More on both slips](../../experiments/seabed-copy/details.md#two-slips-of-ours-and-what-they-change).

## Does a weak copy tell mud from rock?

**By the equation it should. At our known places it does not.** The numbers are the height of the copy over that of the click, in the middle of all samples of a place, with the slips mended ([output](../../experiments/seabed-copy/forecast_mended.txt), [first count](../../experiments/seabed-copy/details.md#does-a-weak-copy-tell-mud-from-rock)).

| Place | Flat angles | Steep angles | Samples, flat and steep | In plain words |
| --- | ---: | ---: | ---: | --- |
| seven places in the Gulf, mud | 0.13 to 0.23 | 0.037 to 0.101 | 120 and 113 | weak, as the equation says for mud |
| Wake, rock | 0.07 | 0.059 | 3 and 13 | as weak as the mud |
| Pearl and Hermes A, rock | 0.25 | 0.037 | 1 and 5 | as weak as the mud |
| Pearl and Hermes B, rock | 0.25 | 0.175 | 2 and 24 | stronger, but only at steep angles |
| Saipan, rock | 0.18 | 0.176 | 3 and 29 | stronger, but only at steep angles |
| *rock and sand by the equation* | *0.9* | *0.2 or more* | | *a mirror when the sound comes in flat* |

At flat angles no place known as rock sends back anything near 0.9. They have only nine such samples, so this is thin. Rough rock may scatter the sound, or the rock found a few kilometres away does not reach the microphone. Either way, **how weak the copy is does not name the ground.** What is left for the Gulf is which way up the copy is. That fits mud, but by our own table sand would turn a copy over as well, near 14 degrees.

**Added on 27 December 2026:** the height of the first return is not a good number for a place. [T-3821](../../discoveries/two-numbers.md) asked for two others in 217 more hours of the Gulf: all that comes back within 2.2 ms, and the share of it that comes late. Both are alike on other days, though two of eight places carry that. The first return alone is not shown to be (chance .05).

## Every sample of the Gulf has a reason

![Nine panels with every sample. In the seven places of the Gulf black dots lie on a blue line that starts upside down and turns over between 13 and 19 degrees. Rings and grey dots are scattered on both sides of zero. Seven orange diamonds in the Gulf and four beside islands lie off the line](../../experiments/seabed-copy/places_mended.png)

*How to read it: each mark is one whale at one angle, the more to the right the steeper. Below the zero line the copy is upside down. The blue line is what the equation gives for the mud of that place. These are all samples with the slips mended, 297 in the Gulf. The [first count](../../experiments/seabed-copy/details.md#all-301-samples-of-the-gulf-and-a-reason-for-each) had 301. @Tenischev saw clusters off the curve there and asked for a reason for every single one.*

| In the picture | Gulf | Islands | What it is |
| --- | ---: | ---: | --- |
| black, on the line | 60 | 14 | The sea floor. Each place has its own line, as its mud may differ. At which angle a single place turns over is not firm: at S9 it was 12 degrees in the first count, now it is 19 |
| orange, off the line | 7 | 4 | **Not explained** |
| rings | 118 | 32 | **The whale itself.** A click bounces once inside the head, and a second pulse leaves the whale about 3 ms after the first. Here that looks like a copy at 9 to 22 degrees. The copy off the bottom moves when the whale swims, the second pulse stays |
| grey | 112 | 50 | **The sign cannot be read.** More than one sound arrives within a quarter of a millisecond |
| all in the picture | 297 | 100 | |

**Did we pick what fits?** No. Mud has a clear side under 12 degrees (upside down) and from 22 degrees on (right way up). Of all samples there, nothing left out, 161 of 225 lie on the side of mud, where chance gives half (p = 0.00001). Of those that rings and grey leave out, 105 of 162 do. If we had thrown out what speaks against us, that would be below half ([tables](../../experiments/seabed-copy/details.md#all-301-samples-of-the-gulf-and-a-reason-for-each), [each sample with its group](../../experiments/seabed-copy/every_sample_mended.csv)).

## What else could explain it

- **Sand or rock in the Gulf.** Our plan says that neither turns a copy over. **That was wrong.** By our own table sand does it too, near 14 degrees, and limestone near 30.
- **A program that finds what is not there.** Where nothing can come from the bottom it finds a line for 5% of 368 whales, before that for 40%.
- **One program.** A [second one](../../experiments/seabed-copy/second_program_mended.txt) confirms the flat part in the Gulf, 105 of 139 upside down. It does not confirm the steep part, 19 the right way up and 12 upside down.
- **Rules made while looking.** The way to measure was found on this same sound. So heights that lie near a curve prove nothing. Only the maps were a blind test.
- **The island microphones hang higher than we took them** *(added on 27 December 2026)*. We took 10 m at every island but Pearl and Hermes B, as listed. The echoes say about 14.5 m everywhere ([T-3987](rocky-islands.md)). So the angles given here for the other islands are too steep, and echoes later than 13.3 ms were not looked for. This page has not been counted again with it.
- **Ground that changes over a short way.** Samples and photos at the islands lie 2 to 12 km from the microphone. A slope can be lava here and sand a few hundred metres on. So a wrong word may be the fault of the sound or of the sample.

[More on each](../../experiments/seabed-copy/details.md#what-else-could-explain-it), with how fast sound is in the mud and what comes back from [below the sea floor](../../experiments/seabed-copy/details.md#the-mud-in-numbers).

## What it does not give

- **No map of the sea floor.** The simple guess does better than the sound.
- **Few places, and few whales at some.** The "ten whales" of Kona are ten tracks and perhaps three animals, as [@GusevV1987 found](https://github.com/DenisSergeevitch/whales2human/pull/2959#issuecomment-8073887561). Nobody has looked at this for the other places.
- **No word on sand.** By the rule of the plan none of the twelve places is sand. So that part of the equation was never tried.

## Of use to others

- **Whales are measured by their second pulse. A copy off the bottom can pass for it.** At a microphone 10 m above the ground both come 2 to 5 ms after the click, and both are of like height. Look at which one stays while the whale swims.
- **The angle to 358 whales without a tag** is in [steps_mended.csv](../../experiments/seabed-copy/steps_mended.csv). [More](../../experiments/seabed-copy/details.md#of-use-to-others): how to see a weak copy, and two slips in the archives.

## The test that would settle it

**New places, and sonar at the spot as the judge.** Six places of the same Pacific network have not been heard here at full quality: American Samoa, Howland, Kingman, the deep recorder at Ladd, and two at Palmyra. Kauai and Tinian need more whales.

1. Take the whale's own second pulse out from the start, by the rule of this page.
2. Put online the height of the copy at 22 degrees or more for each place, before any map of it is opened.
3. Then read the ship's sonar within 250 m of each recorder: the share of all ground of like depth that sends back less.
4. Use eight recordings or more at each place. Here some had two or three, and the answer moved with them.
5. **Yes** if the two orders agree with a one-sided p of 0.05 or less over eight places or more. **No** if the agreement is below 0.3.

## Closest results, and thanks

- **The lines of echoes** go back to @crimeacs in [#2730](https://github.com/DenisSergeevitch/whales2human/pull/2730) and [#2800](https://github.com/DenisSergeevitch/whales2human/pull/2800).
- **The physics:** [Holland 2002](https://pure.psu.edu/en/publications/geoacoustic-inversion-for-fine-grained-sediments/) read speed and weight of mud from the angle at which nothing comes back, with sound of his own. [Sternlicht and de Moustier 2003](https://doi.org/10.1121/1.1608018) print the numbers for each kind of ground. We found nobody who did it with the clicks of whales.
- **Second readings:** @GusevV1987, who read our sound again twice and found what we had not.
- **Sound:** BOEM, Cornell University and WHOI ([SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings)), NOAA Pacific Islands Fisheries Science Center ([SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality)).
- **Known ground:** the collections, maps and dives in [SSEAFLOOR](../../SOURCES.md#sseafloor-known-sea-floor-at-the-recorders), each with its terms, its version and, for the ten places that samples or photos decide, the exact query.
