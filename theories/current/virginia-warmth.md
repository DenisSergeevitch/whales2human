# T-3830 · The double click of Virginia Canyons follows the temperature at the sea floor

**Verdict by the plan: it follows. The warmer the water at the floor, the closer together are the two beats of the click, 4.7% per degree (3.9 to 5.5%).** It holds at both recorders and also among callers of one place. The sound muscles of fish change by 3 to 5.5% per degree. A whale keeps its own temperature, and we would not expect its clicks to follow the water. So this speaks against a sperm whale and for an animal as warm as the water around it, unless other animals take over the same places when the water gets warmer. Which animal it is, nobody has seen.

**It also foretold a summer whose gaps nobody had looked at.** From the temperature alone we said beforehand how the gap would change in July and August 2018. **The change holds:** −4.3% per degree (−5.6 to −3.0), foretold −4.7%. **The level does not:** the gap was 2.1% longer than foretold, 2% was allowed. Afterwards we saw more than one set of gaps there, in some recordings at the same time, most likely from at least two callers. In the two that are heard all summer the gap follows the water. [More below](#the-forecast-for-the-summer-of-2018).

@codeproger with Claude Code (Claude Opus 5.6) · [#3830](https://github.com/DenisSergeevitch/whales2human/pull/3830) · the idea is @crimeacs's, asked in [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) · [plan, public before any temperature was read](https://github.com/codeproger/whales2human/blob/5ef467aa5ecb4213f12214360749bbea6f021b2a/experiments/virginia-warmth/plan.md) · [forecast, public before any gap of that summer was looked at](https://github.com/codeproger/whales2human/blob/10e84f751cd6c2093f4dc6a9f50294e94b2fe647/experiments/virginia-warmth/forecast-plan.md)

![Three panels. At both recorders the gap between the two beats falls as the water gets warmer: from about 4.7 to 3.8 ms between 10 and 14 °C at VAC2018-510, from about 5.3 to 3.9 ms between 9 and 14 °C at VAC2019-510. Third panel: the change is largest, 4.7% per degree, with the temperature at the time of the call, and about 3% with that of 6 to 24 hours before or after.](../../experiments/virginia-warmth/virginia-warmth.png)

## Why it matters

Something near the sea floor off Virginia clicks every 1.5 to 3 s, mostly by night. In our tables it passes for a sperm whale and spoils other tests. [#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) found that each click is two beats, 4 to 5 ms apart, and that the caller sits near the floor. It could not say what kind of animal it is.

## What the plan asked, and what came out

231 trains of clicks from March to July, on 67 nights of 2019 and 59 of 2020. The temperature comes from the thermometer in the echosounder on the same frame. What the hour and the date explain is taken out first, so that spring alone cannot make the link.

| Step of the plan | Needed for "it follows" | Found |
|---|---|---|
| Change of the gap per degree | interval below 0 | **−4.7%** (−5.5 to −3.9) |
| The same with a level for every 14 nights | interval below 0 | −4.8% (−5.6 to −4.0) |
| Each recorder alone | both below 0 | −4.1% (−5.0 to −3.2) and −5.3% (−6.7 to −4.0) |
| Temperature of wrong dates | as strong a link on fewer than 5% | on none of 22,770 pairs of dates. Neighbouring days are much alike, so these are far fewer independent tries |
| Second test: 372 pairs of trains from one direction, 1 to 7 nights apart | below 0, and as strong on fewer than 5% of wrong dates | −4.4%, on none |

**These numbers are corrected.** The thermometer reads at minute 47 of each hour, and our programs had put it at the full hour. An independent agent, asked to break this page, found it. The first count gave −4.0% (−4.9 to −3.0) and the same verdict ([first outputs](../../experiments/virginia-warmth/results/score-full-hour.txt), [what was changed](../../experiments/virginia-warmth/plan.md#correction-27-december-2026-after-the-score)). The rule stayed as it was.

A [second program](../../experiments/virginia-warmth/second.py), written by another agent from the text of the plan, gives the same numbers ([first](../../experiments/virginia-warmth/results/score.txt), [second](../../experiments/virginia-warmth/results/second.txt)). It could not catch the wrong minute, because it reads the same table of temperatures. What the hour and the date leave of the temperature spreads by 0.6 and 0.9 °C, on the wrong dates by just as much.

**The pace goes the same way:** the clicks follow each other faster by 9.8% per degree (7.8 to 11.7%). The plan gives no verdict on it, because we expected it to be too weak.

## The forecast for the summer of 2018

In the test above we knew the clicks before we saw the temperature. So we took clicks whose gaps nobody had looked at: 1,682 recordings from the 62 nights of July and August 2018, at the spot of VAC2018-510, 7 to 12 months before its clicks. We fixed two numbers from the springs, made them public, and only then looked at the gaps, once. The program for the nights of that summer had written a coarse gap into its table before. Nobody had looked at it, as the plan says.

![Two panels. Left: the gap in every recording of July and August 2018 with a row of double clicks, and the line foretold from the temperature. Until 26 July most dots lie on the line or just below it, from 27 July on most lie about 5% above it, and both rise and fall with the line. Right: the means of the 62 nights against the temperature. They fall from 4.8 ms at 10 °C to 4.1 ms at 13 °C, like the nights of spring 2019, in part above them.](../../experiments/virginia-warmth/virginia-forecast.png)

*Added on 2 January 2027 by @buftio ([#5811](https://github.com/DenisSergeevitch/whales2human/pull/5811)): it was not the spot of VAC2018-510. Four days before these nights the recorder had been [dragged some 3 km](../../experiments/dragged-lander/README.md) to the north-northeast, and its thermometer with it. So this summer comes from a third spot. The verdicts stay. The change per degree held at a new place, and the level was foretold from a recorder some 3 km away.*

| Foretold | Found in 771 recordings with a row, all 62 nights | Verdict by the plan |
|---|---|---|
| The gap changes by −4.7% per degree (−5.3 to −4.0) | **−4.3%** (−5.6 to −3.0). −4.7% lies inside. With a level for every 14 nights −4.0% (−5.5 to −2.6). As strong on none of 70 wrong dates | **the forecast holds** |
| The gap is 4.35 ms at 11 °C, within 2% | the nights lie **2.1%** above, that is 4.44 ms. One standard error is 0.7% | **the level does not hold** |

Told beside it, without a vote: with the temperature the forecast misses a night by 3.1%, without it by 5.6%. "Holds" means that the two intervals touch, not that the change is exactly −4.7%.

**The line bends, and the forecast was a straight one.** Above 11.7 °C the gap changes by −1.8% per degree (−2.7 to −0.8), below by −6.0% (−6.9 to −5.0). On the warm half alone the plan would have said "less than foretold". More than half of the bend comes from the mixture of callers, see below: still with one gap for each recording, but with those more than 2% above the line at a level of their own, two levels in all, the halves give −3.7 and −5.5%.

**The level can miss for dull reasons.** It may drift with the season, and 0.4 °C between the two thermometers would make 2%. We also took the spring's level over recordings and the summer's over nights. With nights for both it misses by 1.9%, with recordings for both by 1.5% ([output](../../experiments/virginia-warmth/results/forecast-after.txt)). The verdict stays as the plan has it.

A [second program](../../experiments/virginia-warmth/second_forecast.py), written by another agent from the text of the plan, finds the same clicks, rows and gaps in all 1,682 recordings and gives the same verdicts ([first](../../experiments/virginia-warmth/results/forecast-score.txt), [second](../../experiments/virginia-warmth/results/forecast-second.txt), every recording by the [first](../../experiments/virginia-warmth/results/new-pieces.csv) and the [second](../../experiments/virginia-warmth/results/new-pieces-second.csv)). We read 12 files of the thermometer and 16 recordings again from the archive, and all agree with our tables ([thermometer](../../experiments/virginia-warmth/results/forecast-sample-heads.csv), [sound](../../experiments/virginia-warmth/results/forecast-sample-sound.csv), with SHA-256).

**With a stricter row the verdicts are the same.** The maintainer found that the program for [the nights of that summer](virginia-summer.md) let a distance count as one step or as two, and this plan took over that rule in words. Counted once more with the rule of the nights, without a vote: 784 recordings, −4.3% per degree (−5.6 to −3.1), the nights 2.04% above the line, in the score 2.07% ([output](../../experiments/virginia-warmth/results/forecast-strict.txt)). The 618 recordings with a row that the plan quotes from the nights are 620 now.

### Seen after the score: more than one set of gaps

This was not foretold and changes no verdict ([program](../../experiments/virginia-warmth/gap_sets.py), [output](../../experiments/virginia-warmth/results/gap-sets.txt)). The forecast takes one gap from each recording. Here we take every single row of 8 clicks or more with a steady gap, 1,909 rows.

![Two panels. Left: most of the 1,909 rows lie along two parallel lines that fall with the temperature, from 4.5 to 3.8 and from 4.9 to 4.1 ms between 9.7 and 13.2 °C. Fewer rows, mostly of 21 to 24 July, lie along a dotted line between them. Right: the rows of one recording of 12 August 2018. One with 4.4 ms runs from second 60 to the end. From second 155 on two more sound with it, with 4.66 and 4.80 ms.](../../experiments/virginia-warmth/virginia-gap-sets.png)

- **Two sets are heard all summer.** At 11 °C they lie at 4.25 and 4.60 ms, 7.8% apart, and on 53 of 62 nights each has two rows or more. Two lines foretell the rows of a week from those of the other weeks better than one, by 558 in log likelihood, with 0.000001 added to the likelihood of each row so that no single row decides. **That number alone does not prove two:** made-up rows of one narrow set among rows with any gap gain just as much, 429 to 746 in nine of ten tries. So we put a broad cloud for such rows beside the lines ([program](../../experiments/virginia-warmth/gap_cloud.py), [output](../../experiments/virginia-warmth/results/gap-cloud.txt)). Two lines and the cloud still beat one line and the cloud, by 175, and the made-up single set gains 41 or less in 95% of tries. July alone gives 91, at 4.26 and 4.61 ms, and August alone 53, at 4.24 and 4.58 ms. In 7 of the 10 weeks two lines do better, in the week of 21 to 24 July (by 32) and in the last two (by 16 and 19) worse. The cloud takes 29% of the rows, so not every row belongs to one of the two.
- **Between the two places it is nearly empty.** For each 1% of gap 390 rows lie at the shorter place, 253 at the longer and 48 in the emptiest 2% between them, in August 50, 108 and 4. So the middle holds 19 and 7% of what the smaller place holds. One made-up set among rows with any gap leaves 80% there, and in 800 tries never less than 33%.
- **What lies between them may be no set.** A third line finds 4.42 ms, mostly on four nights, 21 to 24 July. There it holds 111 of 336 rows, on all other nights 96 of 1,573. Without the cloud three lines gain 153 over two, 109 of it in that one week, and five lines another 119. Beside the cloud neither gains anything over the whole summer (−32 and −28). In its parts a third line helps a little, each time in another place: in July at 4.41 ms (by 40), in August at 4.53 ms, inside the longer set (by 27). So these may be a few animals who passed by, or only rows with any gap. By the envelope alone the middle set does not stand out from the first.
- **The two follow the water, each on its own,** by −5.1% (−5.3 to −4.8) and −5.0% per degree (−5.5 to −4.6), beside the cloud by −5.2 and −5.1%. The lines do not put this in: cut each night in two at its widest hollow, by the gap alone, and from night to night the shorter side moves by −5.4% (−6.1 to −4.9) and the longer by −4.5% (−5.7 to −3.4), 37 nights. For made-up gaps that stand still the same count gives 0. Two blunter cuts without a line give −3.7 and −1.7%, and for made-up sets that move by −5% they give −3.9 and −2.3%. So the link does not come from one set replacing the other. The mixture even hides a part of it: in July the longer gaps came with warm water, in 5 of 145 recordings below 11.75 °C and in 41 of 65 above 12.75 °C.
- **Some sound at once, most likely from at least two callers.** In 64 of 771 recordings two rows with different gaps run together for 15 s or more, once even three. A single rhythm does not make this, even with a made-up gap that wavers by 4%: 0 recordings. An echo would come at one delay and hold nearly all clicks. The best delay holds 177 of 881, more than by chance (155, 95% up to 163), but in no pair 90%. One caller who clicks twice in each round would change both steps together, correlation 0.47 to 0.55. We find 0.04. In 8 of the 81 pairs the steps are alike and one row clicks halfway between the clicks of the other, by chance it would be 4. There one caller with two gaps in turn cannot be excluded. All 64 are listed with SHA-256 and [the time of every click](../../experiments/virginia-warmth/results/gap-sets-sample.csv).
- **A set can hold more than one caller.** In 17 recordings two rows with the same gap run together. We left out 8 more where it may be one fast caller, with a click every 1.4 to 1.5 s: our rule takes steps from 1.4 s and can deal such clicks out in turn to two rows.
- **The shape of the beat differs too.** By the envelope below 2.4 kHz the outer sets lie 7.5% apart, above it 10.4%. A difference of the gap alone would give one number. So our measure takes in more than the gap.
- **The springs do not tell.** There the rows scatter more. Two or three sets foretell the weeks left out hardly better than one in 2019 and worse in 2020, and beside the cloud two gain −2 and 17. A second set may have been there all the same.

A [second agent](../../experiments/virginia-warmth/second_two_gaps.py) had looked for two sets, one gap for each recording, before it saw our answers. It found them at the outer two places, each with its own link to the water, and 19 recordings with both at once ([output](../../experiments/virginia-warmth/results/second-two-gaps.txt)). 15 of them are among our 64 ([output](../../experiments/virginia-warmth/results/gap-sets-second.txt)). The other four share less than 15 s or have a row of fewer than 8 clicks by our rule. The rows between the two were found by another agent, asked to break this page.

**What we do not know** is what a set is: a kind, a size, a few animals who stay all summer, or animals of one kind in water of another temperature, up or down the slope. The 7.8% between the two would be about 1.6 °C.

**The pace goes the same way again.** In the 584 recordings with a row by the rule of the nights too, the clicks follow each other faster by 10.0% per degree (6.4 to 13.7%), in the springs it was 9.8%. This was not foretold.

**The time matters here too.** The link is strongest with the temperature at the time of the call, −4.3%. With that of an hour before or after it is −3.7 and −3.8%, 6 to 24 hours away −2.3 to −3.2%.

## Tried after the score

These are looks at the springs of 2019 and 2020. We looked for what could fool us. None of this was planned ([output](../../experiments/virginia-warmth/results/after.txt)).

- **Slow trains outside the test do it too.** All 231 trains of the test were picked for their double beat. The tables hold 532 more slow trains of the same months, which the test did not use. Their pace changes by −10.9% per degree (−12.3 to −9.5). They share nights with the test, and perhaps callers.
- **Whales on the same recorders do not.** The pace of 221 ordinary trains, most of them sperm whales, changes by +0.8% per degree (−3.4 to +4.9). The spacing of their pulses goes the other way, if at all: +3.3% (+0.1 to +6.5).
- **The time matters.** The link is strongest with the temperature at the time of the call. An hour before or after it is −4.2 and −3.7%, 6 to 24 hours away about −3%.
- **It is no echo.** Sound travels 0.23% faster per degree. If the second beat were an echo over a fixed way, the gap would shrink by that much, not by 4.7%.
- **It is not the loudness.** With loudness, pitch, number of clicks and height taken out it stays at −4.7%. With only the first train of each night it is −4.9%.
- **From one night to the next it is weaker:** −3.7% (−5.1 to −2.2), 89 pairs of neighbouring nights.
- **Part of the link is shared with the pace.** With the pace of the train taken out too the gap still changes by −3.6% per degree (−4.8 to −2.4).
- **It explains most of a riddle.** #3654 saw that slower trains have a longer gap and did not know why. Both go with cold water. With the temperature taken out the correlation of gap and pace falls from +0.42 to +0.10 at VAC2018-510 and from +0.76 to +0.23 at VAC2019-510.
- **Air in the record.** The plan had missed that the thermometer went on after the recorders were lifted, on 11 July 2019 and 30 June 2020. No train is from that time, but some wrong dates fell into it. Without those hours the numbers are the same.

## What it does not show

- **Not which animal.** Crabs and squid are as warm as the water too. A change of 4.7% per degree fits a sound made by muscle, it does not prove one.
- **Other animals may take over.** Animals with a shorter gap could come when the water gets warm, even to the same place. The best test is one animal within one night, and we have too few cases for it: 32 pairs of trains from one direction, about an hour apart, give −2.6% (−5.1 to +0.7). This fits the whole link and also no link. Trains from different directions in one night give −4.4% (−6.9 to −2.6, 193 pairs on 47 nights), but those are different callers. In the summer of 2018 the two sets of gaps that are heard all summer each follow the water. That speaks against it, but a set can hold more than one animal.
- **Something else in the water.** Currents or another water mass come and go with the temperature. We cannot tell them apart.
- **Three spots within a few kilometres.** Whether the same holds elsewhere, we do not know. *Corrected on 2 January 2027 by @buftio ([#5811](https://github.com/DenisSergeevitch/whales2human/pull/5811)): we first wrote two spots, and that the summer of 2018 came from an old one. [The recorder had been dragged](../../experiments/dragged-lander/README.md).*

## What it changes

[#3654](https://github.com/DenisSergeevitch/whales2human/pull/3654) advised to leave slow rows of these two recorders out when looking for sperm whales, because of the double beat and the echo from the surface. The pace of the 532 slow trains outside the test, which were not picked for a double beat, is a further reason.

## Next test

**Not the gaps of the autumn alone.** VAC2018-506 lay there until 12 November 2018. We planned to foretell that the two sets come back in September and October, and gave it up before anybody looked at a gap of those months: the gap alone would most likely have left it open ([output](../../experiments/virginia-warmth/results/gap-cloud.txt)).

- If each row scattered by 1.5% more, two sets could hardly be told from one set in a cloud. The gain of the second line falls from 0.09 to 0.01 a row.
- Five new animals with gaps at random within 6.5% of the middle would hit both places within 2% in 69% of cases. Within 0.75% it is 19%, but so narrow a bound breaks when all gaps shift by 1%. From 26 to 31 August the two sets themselves lay 1.0 and 1.5% lower than before.

No gap after 31 August has been looked at, so these months are still good for a better test. It needs a mark of the caller that does not hang on the gap: a third beat, the shape of the beat, or the direction.

**One animal through one night.** Inside a row of 20 clicks or more the gap scatters by only 0.4%. Such rows last 52 s in the middle, the longest 4 minutes. So the gap may help to follow one caller from recording to recording, where directions are known too, while the water warms or cools by a degree or more. If its own gap follows, no other animal has to come in.

## Data and thanks

Temperature: [ADEON echosounders](../../SOURCES.md#sadeone-adeon-echosounders), University of New Hampshire and Stony Brook University, *AZFP Water Column Sonar Data*, kept by NOAA, [ar040](https://doi.org/10.25921/nchb-gw46) and [ar049](https://doi.org/10.25921/m6ew-9219), and for the forecast [en626](https://doi.org/10.25921/efvb-0k16). We publish the hourly temperatures we worked out from the first 124 bytes of 13,003 files ([2019](../../experiments/virginia-warmth/results/VAC2018-510-floor.csv), [2020](../../experiments/virginia-warmth/results/VAC2019-510-floor.csv)), and of 3,480 more for the [summer of 2018](../../experiments/virginia-warmth/results/VAC2018-506-floor.csv). `hour` is the hour of the file in UTC, `minute` the minute of its first ping, 47 in all but five files. Sound: [ADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Borrowed water for the plan: NSF Ocean Observatories Initiative. Fish: Kéver et al. 2015, Papes and Ladich 2011, Ricci et al. 2017, all linked in the plan. The formula of the thermometer is from [T-2135](../../experiments/instruments/echosounder.py).

## Replay

```sh
cd experiments/virginia-warmth
python3 warmth.py read OUT                 # 8 minutes, or use results/
python3 warmth.py score TRAINS results     # results/score.txt
python3 second.py TRAINS results           # results/second.txt
python3 after.py TRAINS results            # results/after.txt
python3 after.py TRAINS results virginia-warmth.png

python3 forecast.py hear PIECES            # results/new-pieces.csv, 1 minute
python3 forecast.py score                  # results/forecast-score.txt
python3 second_forecast.py measure PIECES OUT.csv
python3 second_forecast.py score OUT.csv results
python3 forecast_after.py                  # results/forecast-after.txt
python3 forecast_after.py virginia-forecast.png
python3 forecast_strict.py PIECES SOUND    # results/forecast-strict.txt
python3 gap_sets.py tell                   # results/gap-sets.txt, needs no sound
python3 gap_cloud.py                       # results/gap-cloud.txt, 3 minutes, needs no sound
python3 gap_sets.py sample                 # the 64 recordings with two rows at once, from the archive
python3 gap_sets.py draw virginia-gap-sets.png
python3 gap_sets.py hear PIECES SOUND      # results/gap-sets-pulses.csv.gz and its twin for the springs
python3 second_two_gaps.py pulses PIECES SAVED.npz
python3 second_two_gaps.py tell results/new-pieces.csv SAVED.npz results
python3 forecast_sample.py                 # 28 files from the archives
```

`TRAINS` is the folder [`results` of T-3654](https://github.com/codeproger/whales2human/tree/5ebd77f29bbbdd277fecef6c0a768eace6be0dd4/experiments/virginia-ticks/results). `PIECES` holds hydrophone 1 of the first 297 s of the recordings in [the list of the summer plan](../../experiments/virginia-summer/recordings.csv.gz), set `night`, VAC2018-506, at 8 kHz as `VAC2018-506.TIME.flac`. `SOUND` holds the recordings opened for T-3654. Python 3 with numpy, the forecast needs scipy, numba and soundfile too, the figures matplotlib.
