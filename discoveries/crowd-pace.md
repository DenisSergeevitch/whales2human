# T-2564 · Where more sperm whales hunt they click faster in two seas, but it is not sure in either

A hunting sperm whale clicks about twice a second. **In the Gulf of Mexico it leaves about 2.3% less time between clicks for each doubling of the whales around it** (1.2 to 3.6%). A whale with no other in earshot clicks every 0.48 s, one among eleven or more every 0.46 s. Off Virginia to Florida it is 2.6% (1.3 to 4.0%). At the entrance of the Gulf of Maine, where mostly large males are heard, there is nothing of the kind.

**Corrected on 2026-12-24.** The test planned beforehand held in both seas, with 3.2% in the Gulf of Mexico. Later we found that some of the "whales" there were chance rhythms in the clicks of dolphins, above all among those heard alone. Without them the effect is smaller, and **the check on whales heard alone no longer holds**. So the Gulf of Mexico is less sure than we wrote. Off Virginia to Florida nothing changes.

**Corrected again on the same day.** Off Virginia to Florida the direction was not new to us. We had [reported before](shared-pace.md) that whales with no other in the recording click 7 to 8% more slowly there, and the plan did not say so. Without the recorders on which that was seen the effect stays, -2.3% (-4.6 to -0.6).

**Corrected on 27 December 2026.** 36 slow "whales" at Virginia Canyons, 31 of them alone in their recording, are likely [callers on or near the sea floor that nobody has seen](https://github.com/DenisSergeevitch/whales2human/pull/3654), as @codeproger found. Without [all 42 tracks that click every 1.4 s or slower](../experiments/night-callers/README.md), these 36 and six elsewhere, it is -2.1% (-3.4 to -1.0) off Virginia to Florida, -2.3% (-3.6 to -1.0) with only even tracks, and the test still holds. Virginia Canyons alone gives -4.4% (-7.6 to -1.3) instead of -10.1%.

**Checked on 2026-12-25: does our way of counting make it? Not all of it in the Gulf of Mexico, undecided off Virginia to Florida.** Slow whales are lost more easily, and this makes company look fast.

- **Gulf of Mexico:** counting may make part of it. Mixed-up clicks and the whales lost in our own test do not explain it, but the harder test below was not run there. @cheack's [own test](../experiments/lost-slow-arrays/README.md) ([#2869](https://github.com/DenisSergeevitch/whales2human/pull/2869)) takes out slow whales at the worst rate we had measured. That makes -0.6 to -0.8% by itself and leaves -1.5 to -1.7% of -2.3%.
- **Off Virginia to Florida:** in made-up seas, corrected for the slow whales that they lose too rarely, some of the effect was left in all cases but one. There it could be chance (-1.1%, -2.3 to 0.1). By our rule that is undecided, [see below](#does-our-way-of-counting-make-it).

**Tested again in the Gulf of Mexico.** Added on 2026-12-25 by @cheack, [#2852](https://github.com/DenisSergeevitch/whales2human/pull/2852). At five deep places, with a new plan and a coarser count of whales, [it held](../experiments/crowd-deep-gulf/README.md): -1.6% (-2.3 to -0.9) for each doubling, where these arrays give -1.4% with that count. About 40% of it is size: large whales click slowly and are more often alone. **But it does not settle the question:** made-up whales without any link to company, counted in the same way, can show as large a slope ([#2864](https://github.com/DenisSergeevitch/whales2human/pull/2864)). For the arrays of the Gulf of Mexico this was tested afterwards, and [lost slow whales do not explain the slope there](../experiments/lost-slow-arrays/README.md) ([#2869](https://github.com/DenisSergeevitch/whales2human/pull/2869)).

**A second test off the coast.** Added on 2026-12-25 by @cheack, [#2876](https://github.com/DenisSergeevitch/whales2human/pull/2876). In other made-up seas, with the [loss measured on the real clicks](#does-our-way-of-counting-make-it) put in, [some of the effect is left](../experiments/lost-slow-coast/README.md) in every sea where whales of one recording are as alike as real ones (-1.5 to -1.8% of -2.3%), and in almost none with a stronger common pace (-0.9 to -1.2%). By its rule that is undecided as well.

**We do not think that whales speed up when company comes.** Among whales of one day little of it is left. So it is more a matter of which days and which whales: large slow males often hunt alone, and days with many whales are fast days.

Owner @abarsegov, with a Claude Code agent. Continues [the pace of the hour](pace-of-the-hour.md).

![Left: against whales with none around, the interval between clicks is 7 to 9% shorter with four others or more in the Gulf of Mexico, 4 to 5% in any company off Virginia to Florida, and no shorter at the Northeast Channel. Right: compared within one day, less than 1% for each doubling is left in the Gulf of Mexico and off Virginia to Florida.](../experiments/crowd-pace/crowd.png)

## The planned test

The [plan](../experiments/crowd-pace/plan.md) (6fe98f8789, its message reads "x" by mistake) was public before the score. It was shaped with 355 whales of the Gulf of Mexico, where we had seen -3.3%.

| Interval for each doubling | As planned | Whales, days | We expected | | Only even tracks, after the score |
| --- | --- | --- | --- | --- | --- |
| **Gulf of Mexico, new hours, main test** | **-3.2% (-4.5 to -2.1)** | 1,010 on 99 | held | **held** | **-2.3% (-3.6 to -1.2)**, 923 whales |
| The same, whales with nobody else at the same time | **-5.1% (-8.2 to -2.1)** | 199 on 91 | held | **held** | **-2.8% (-5.9 to 0.2)**, 127 whales |
| Off Virginia to Florida | **-2.3% (-3.6 to -1.2)** | 8,459 on 714 | not held | **held** | -2.6% (-4.0 to -1.3), 7,193 whales |
| Northeast Channel, entrance of the Gulf of Maine | +0.2% (-1.5 to 2.1) | 4,992 on 437 | not held | not confirmed | +0.6% (-1.4 to 2.7), 3,751 whales |
| Inside the Gulf of Maine | -0.9% (-7.3 to 5.0) | 1,885 on 280 | not held | not confirmed | -1.6% (-7.8 to 4.4), 1,829 whales |

**The last column** leaves out tracks in which one interval differs from the next by 10% or more ([output](../experiments/crowd-pace/even.txt)). A sperm whale differs by about 3%, clicks at random by 17%. A question of @solucas1 [in #2560](https://github.com/DenisSergeevitch/whales2human/pull/2560#issuecomment-8032806941) led us to it. The main test had two conditions. With only even tracks the first holds and the second just misses. Limits of 6, 8 and 12% say the same, with 15% both hold. In the Gulf of Mexico the whales heard alone fall from 199 to 127, the others only from 811 to 796. For 1,241 whales of the Northeast Channel the clicks were not at hand.

**What had been seen off Virginia to Florida.** Six recorders of 2018 to 2020 had already shown slower clicks of lone whales while we [developed the shared pace](../experiments/adeon/pace-plan.md). They hold 5,013 of the 8,459 whales. For 14 more recorders the direction stood in outputs we had published before this plan, though small and not remarked on: the middle interval of all whales against that of whales with company is 0.56 and 0.55 s, 0.56 and 0.51 s ([lines 2 and 14](../experiments/adeon/pace-test.txt)) and 0.68 and 0.66 s ([line 2](../experiments/adeon/pace-test-3.txt)). Only the 189 whales of the other two recorders are in neither. So this row is no first test of the direction, and "not held" in it was a poor guess of ours, which makes the result no stronger. The rows below show that the six recorders do not carry the result. **They are no check on unseen data.** Left out after the score, at 98.33% ([output](../experiments/crowd-pace/seen-before.txt)):

| Off Virginia to Florida | All tracks | Only even tracks |
| --- | --- | --- |
| Without those six recorders | **-2.3% (-4.6 to -0.6)**, 3,446 whales on 330 days | -2.9% (-5.2 to -1.2), 2,783 whales |
| Also without the two recorders of our first look at paces there | -2.3% (-4.6 to -0.5), 3,257 whales on 285 days | -2.8% (-5.2 to -1.0), 2,612 whales |

@DenisSergeevitch [found this](https://github.com/DenisSergeevitch/whales2human/pull/2564#pullrequestreview-6499775477).

The last three rows of the first table have 98.33% intervals. In the Gulf of Mexico the others are whales heard within half an hour, elsewhere those in the same recording. The second row is there because a program can mix up the clicks of two whales, which shortens the interval. A whale heard alone, with others only before or after it, cannot be mixed up.

Off California [the same was seen](https://github.com/DenisSergeevitch/whales2human/pull/1979) after another test: companies of four or more clicked every 0.50 s, one to three whales every 0.63 s.

## What it says about listening

**Were both tracks detected at the same time?** A [coastal recheck](../experiments/crowd-overlap/README.md) by @raphaelorlev with OpenAI Codex in [#3514](https://github.com/DenisSergeevitch/whales2human/pull/3514) used newer minute tables. Of 807 recordings with two retained tracks, 134 contained two disjoint tracking windows. Matching deployment, recording length and track duration gave 242 such tracks versus 814 solo tracks, with intervals 1.08% shorter (5.27% shorter to 3.31% longer). Comparing tracks with a shared minute against solo tracks gave −3.70% on a different mix of track lengths. With the same mix for all three groups, none of the three differences was clear. Whether overlap matters stays open.

**Nothing speaks for it.** After the score ([output](../experiments/crowd-pace/after.txt)). All numbers from here on are with all tracks, unless they say "even":

- **Same day:** against other whales of the same day it is -1.1% (-2.5 to -0.2) in the Gulf of Mexico and -0.3% (-1.0 to 0.2) off the coast. Even tracks: -0.7% (-1.5 to 0.0) and -0.4% (-1.1 to 0.3).
- **Large males:** they click slowly and are often alone. Without intervals above 0.8 s the coast has -1.0% (-1.8 to -0.2) left, the Gulf of Mexico -2.4% (-3.5 to -1.6), even tracks -1.6% (-2.6 to -0.6).
- **[The same male alone and in company](https://github.com/DenisSergeevitch/whales2human/pull/2389)** clicked alike at the entrance of the Gulf of Maine.

**It does not explain why whales of one hour click alike.** With the number of whales taken out, whales heard at once in the Gulf of Mexico are alike by +0.49 (0.31 to 0.65), against +0.52 before. As a forecast, the number of whales takes 8% off the squared error of a whale's pace.

## Does our way of counting make it?

Added on 2026-12-25 in [#2903](https://github.com/DenisSergeevitch/whales2human/pull/2903). In a crowd the program may mix up clicks, or lose slow whales more easily. Both would make company look fast. The [plan](../experiments/crowd-pace/known/plan.md) was public before any slope below was seen. **By its first two parts the result stood in both seas. A third and harder part made it undecided off Virginia to Florida.**

**One known whale in a real crowd.** We took each published whale out of its recording. In its place we put the clicks of another real whale, one that had been alone, at a pace that has nothing to do with company. Then our programs looked for it ([output](../experiments/crowd-pace/known/score.txt)).

| Interval for each doubling, only even tracks, 95% | Off Virginia to Florida | Gulf of Mexico |
| --- | --- | --- |
| Published | -2.6% (-3.7 to -1.6) | -2.3% (-3.6 to -1.2) |
| The method alone, known whale put anywhere | +0.2% (-0.3 to 0.6) | +0.1% (-0.1 to 0.3) |
| The method alone, put beside another whale | -0.7% (-1.2 to -0.2) | +0.1% (-0.1 to 0.4) |
| **Left of the published one, the worse of the two** | **-1.8% (-2.9 to -0.8)** | **-2.4% (-3.6 to -1.3)** |
| Not voting: left if it is put nearly on top of another | -0.7% (-1.8 to 0.3) | -2.6% (-3.9 to -1.5) |

"Beside" is about 10 degrees off the coast and 0.04 in sine in the Gulf of Mexico, "on top" 2 degrees and 0.008. Off the coast most of the -0.7% comes from slow whales that are lost more often in company, not from mixed clicks ([output](../experiments/crowd-pace/known/after.txt)).

**All whales ours, off Virginia to Florida only.** @cheack showed [in #2864](https://github.com/DenisSergeevitch/whales2human/pull/2864) a way that the first test cannot see: whales of one hour click alike, fast ones are found more easily, so a fast hour looks full. So we replaced every whale in 4,335 recordings. Whales of one hour now share a pace, and no pace knows of company. In twelve such seas the slope is -0.4 to +0.5%. **Left are -2.1 to -3.0%, below 0 in all twelve** ([output](../experiments/crowd-pace/known/seas.txt)).

For the Gulf of Mexico we did not make such seas, and the harder part 3 below was not run there. @cheack made seas of their own for it, with our program ([#2869](https://github.com/DenisSergeevitch/whales2human/pull/2869), [page](../experiments/lost-slow-arrays/README.md)). As they come, they make almost no slope. With slow whales taken out by force at 1.9% for each 1% of slower clicking, the worst rate we had measured, they make -0.6 to -0.8%, and -1.5 to -1.7% of -2.3% is left. **So counting does not make all of it there, but it may make part.**

**Do slow whales go missing more easily in reality than in our seas? Yes, and that leaves it undecided.** @cheack [asked for this number](https://github.com/DenisSergeevitch/whales2human/pull/2876): how many whales do the programs lose when the clicks come more slowly? We stretched the click times of all 4,335 recordings by 10%, and in a second test left out 10% of the clicks. For each 1% of longer intervals **0.88% of the real whales are lost** (0.77 to 1.00) with slower clicks and 1.19% (1.04 to 1.37) with clicks left out. Our seas lose 0.23 to 0.77% and 0.96 to 2.24% ([output](../experiments/crowd-pace/known/loss-rate.txt)). So we made the twelve seas again and took out by force what they lacked. That is a calculation: we did not count again whether the seas then lose as many. With clicks left out, six of them lose more than the real recordings already and stayed as they were.

| Left of -2.6% in twelve seas | Made up for what they lack | Made up for the upper end of it |
| --- | --- | --- |
| Loss by slower clicks | -1.4 to -2.7%, below 0 in 12 | -1.1 to -2.5%, below 0 in **11** |
| Loss by clicks left out | -2.0 to -3.0%, below 0 in 12 | -1.7 to -3.0%, below 0 in 12 |

Our rule asked for all 24 of the right column, and 23 pass ([output](../experiments/crowd-pace/known/loss-score.txt)). The one that fails, -1.1% (-2.3 to 0.1), is the sea in which most unheard whales are close to a heard one, whales of an hour are most alike and no more clicks are missed than in the clicks of lone whales. **So our counting may make more than half of it, and that it makes all of it is not ruled out.** What makes it is slow whales that are lost, and close neighbours. Clicks left out make almost nothing (-0.05% on average, slower clicks -0.44%). @GusevV1987 [recounted this](https://github.com/DenisSergeevitch/whales2human/pull/2903#issuecomment-8068250433) with a program of their own. At 98.33%, the level of this coast in the first table, 44 to 47 of all 48 pass, depending on the draws. In their own seas for this coast @cheack also came to [undecided](https://github.com/DenisSergeevitch/whales2human/pull/2876).

**Recordings with one whale each, added together.** @GusevV1987 [asked](https://github.com/DenisSergeevitch/whales2human/pull/2564#issuecomment-8062801554) whether such false company looks fast. Joined alone they gave +0.25% (-0.03 to 0.53) there, and -0.3 to +0.2% in our own four draws with even tracks ([output](../experiments/crowd-pace/known/asked.txt)), so this alone does not make the slope. Their planned number, with single recordings mixed into real company, was -2.25%, but as they showed, it cannot tell the two apart.

**Does a louder companion hide slow tracks?** In [the same mixtures at Blake Escarpment](../experiments/neighbour-level/README.md), @ormeilu ([#4367](https://github.com/DenisSergeevitch/whales2human/pull/4367)) found 20 quiet slow tracks 55.4% of the time with a louder companion and 64.4% with a fainter one. After the background comparison the difference was −16.8 percentage points (−64.3 to +30.6). No second recorder covered those 20 targets. This leaves the question open.

**What the seas say about uneven tracks.** With 15% more clicks missed and most unheard whales close to a heard one, 8, 11, 16, 18, 19 and 19% of the tracks are not even when one to six whales are heard. The real shares are 8, 11, 15, 21, 18 and 27%. So close neighbours can explain most of them, and that sea has a slope of only -0.1%. We noticed this after the score.

**What stays open:**

- Off the coast the result would not be clear of 0 if whales in company nearly always lay in one line from the recorder. Of the whales heard with others 13% are within 3 degrees of another, and 26% where six or more are heard ([output](../experiments/crowd-pace/known/asked.txt)). That is far from "nearly always". An earlier version said 17% and 29%: it also counted 1,212 second tracks of the same clicks, which are no published whales, as @DenisSergeevitch [found](https://github.com/DenisSergeevitch/whales2human/pull/2903#pullrequestreview-6508690723). Two whales within 6 degrees in the same minute count as one, so there may be more.
- A true slope does not always come back in full. Planted at -2.3% in the Gulf of Mexico, it is found as -1.9 and -1.5%.
- This is about counting only. Size, food and season can still make the slope.

## Tried to break it

- **Noise.** A noisy hour hides whales and clicks. With the noise in six bands held fixed -3.1%, with lost clicks, loudness and noise -3.7%. Off the coast -2.6%.
- **Fast whales are easier to count.** True, and it adds to the effect, so counting may make part of it. We [slowed the clicks down](../experiments/crowd-pace/thin.txt) and lost 0.5 to 0.7% of the whales for each 1%. Put right, -2.8% (-4.0 to -1.7) is left. When clicks are left out at random the loss is up to 1.9%, and then -1.7% (-2.7 to -0.7) is left. **Tested with made-up whales too.** Added on 2026-12-25 by @cheack, [#2869](https://github.com/DenisSergeevitch/whales2human/pull/2869): whales whose pace has no link with company show [almost no slope](../experiments/lost-slow-arrays/README.md) in this program. With slow whales taken out by force at that worst rate, -1.5 to -1.7% is left with even tracks, below 0. So counting does not explain the result in the Gulf of Mexico.
- **Season and hour.** With a curve for the season -2.8%, for the hour of the day -3.0%. Off the coast, against whales of the same 30 days, -1.5% (-2.4 to -0.7).
- **Mixed-up clicks.** Whales far from any other in angle -3.1% (-5.2 to -1.1). With only even tracks -1.2% (-3.0 to 0.7), so this check no longer helps us. [Known whales](#does-our-way-of-counting-make-it) do.
- **One place?** The two arrays of 2019 to 2020 alone are not sure: -5.3% (-8.0 to 9.0) and -6.8% (-17.0 to 0.9). Off the coast Blake Escarpment, Hatteras and the Virginia Canyons show it. Jacksonville, Savannah Deep and Wilmington are not sure.
- **Recount.** A [second program](../experiments/crowd-pace/recount.py) that shares no code gives the same five results. It is by the same agent.
- **Other animals?** Not off Virginia to Florida. Without the 71 days on which pilot whales or dolphins were probably heard it is [-2.5% (-4.0 to -1.3)](../experiments/which-animal/README.md#faster-clicks-in-company-not-made-by-other-animals), by a plan made before that score. For the Gulf of Mexico the days are not sorted.

## Weak points

- The paces of all these whales had been used for other questions. Off Virginia to Florida slower clicks of lone whales had been reported on six of the 22 recorders and could be seen in published outputs of 14 others, see above. In the Gulf of Mexico this had been done with the first files only. For the two places of the Gulf of Maine we find no record of it. For the Atlantic we had also seen that the number of whales hardly changes how alike two whales are.
- The two rows of the Gulf of Maine rest on paces from [#2022](https://github.com/DenisSergeevitch/whales2human/pull/2022), [#2233](https://github.com/DenisSergeevitch/whales2human/pull/2233) and [#2273](https://github.com/DenisSergeevitch/whales2human/pull/2273), which are not part of this pull request.
- The new hours of 2018 lie between the first ones, partly with the same groups. **27 of the 52 test days of that season are days of the first files too, with 64% of its whales.** Added after the score, without those dates: -4.1% (-6.0 to -2.9), 449 whales on 72 days, and -6.5% (-10.8 to -2.1) for the 124 with nobody else at the same time ([output](../experiments/crowd-pace/shared-days.txt)). Even tracks: -2.8% (-4.9 to -1.4), 374 whales, and -4.8% (-11.4 to 0.7) for 59. So the shared dates do not carry the result. @DenisSergeevitch asked for this and found the same.
- Off the coast it is no steady rise: one companion makes as much difference as eight.
- **Mixed-up clicks in the Gulf of Mexico.** The two checks against them, whales heard alone and whales far from others in angle, are open with only even tracks. The test with known whales, added on 2026-12-25, speaks against them.
- **Off Virginia to Florida we do not know what the uneven tracks are.** Dolphins were shown for the Gulf of Mexico only. Off the coast the uneven share grows with company, from 8% of the whales alone to 27% of those with five others or more. Clicks of several whales mixed up would do that. Only even tracks still give -2.6%, but a mix that happens to be even stays in. @DenisSergeevitch saw this. Added on 2026-12-25: such mixes do not make the slope in our seas, and close neighbours can explain most uneven tracks.
- **Nine of the "whales" are machines, very likely echosounders:** seven off Virginia to Florida and two in the Gulf of Mexico. Their intervals repeat to less than 0.1%, the most regular whale to 0.5% ([list](../experiments/crowd-pace/known/machines.txt)). Without them both slopes are the same, -2.6 and -2.3% with even tracks. Added on 2026-12-25, after @crimeacs [found such a device](https://github.com/DenisSergeevitch/whales2human/pull/2666#issuecomment-8060118769) in recordings off Madeira.
- "Whales around" means whales we heard. One whale can be counted twice when it dives again.
- Nobody was seen. Which whales are large males is a guess from their slow clicks.

**What would refute it:** a season in the Gulf of Mexico with 200 whales or more in which the interval does not fall with the number of whales, or tagged whales whose size explains all of it.

[Commands](../experiments/README.md#clicks-and-company) · Sources: [S1812G](../SOURCES.md#s1812g-gulf-receivers), [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [S-AEON](../SOURCES.md#s-aeon-aeon-recordings)
