# Plan: is a sperm whale heard softer when it clicks faster?

*Written on 28 December 2026 before the count, by an agent (Claude Code). Everything was tried on one recorder only, `2022` at the entrance of the Gulf of Maine. The 18 others wait.*

**The question.** A whale goes from a click every second to one every half second. By how many dB does the level of its clicks change at a recorder on the sea floor some kilometres away?

**Why it matters**

- **How a whale searches.** Wild dolphins send softer clicks to a near target: 17 log R in [Jensen and others 2009](https://doi.org/10.1242/jeb.025619), which is 5 dB for half the distance. A sperm whale that looks less far ahead clicks faster. Does it turn down its clicks as well? Tags off Norway say yes, by 2.5 dB for half the interval in [#2963](../../theories/current/s299r-rc-source-level-vs-pace.md), a new look at the data of [Isojunno and others 2021](https://doi.org/10.1111/mms.12890), undecided because one of two years does not show it. That page asks for other whales, outside Norway. In one dive off Norway it was the other way round ([Madsen and others 2002](https://www.marinebioacoustics.com/files/2002/Madsen_et_al_2002a.pdf)). A tag sits on the back, beside the beam. We hear what goes out into the sea
- **From how far a whale is heard.** In the model of [Solsona-Berga and others 2024](https://doi.org/10.3354/meps14693) 1 dB more means that 17 to 19% more of the clicks are heard. They give each class of whales one strength, whatever its pace
- **[#4256](https://github.com/DenisSergeevitch/whales2human/pull/4256)** found that faint large whales click fast at the entrance of the Gulf, and not why

## Data

[`blocks.csv.gz`](blocks.csv.gz): 22,978 half minutes of 2,271 tracks at 19 recorders, made by [softer.py](softer.py) from the [released clicks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) of the [sperm whale tables](../../tools/whale-minutes.md). A track is in it if its row is good for questions of pace, five half minutes or more have a pace, and the middle one of them stands 20 dB or more over the background. We hear clicks from 11.8 dB on.

`level` is the power in half a millisecond around the peak of a click, 2 to 7.6 kHz, all four hydrophones, background included, middle value of the half minute. We do not take the dB over the background, because the echoes of a fast whale raise the background.

**A half minute counts if 50 to 110% of the clicks are there that its pace promises.** With fewer the pace is not to be trusted, with more there is a second train.

**The count is on the 18 recorders other than `2022`:** 1,183 tracks within 10 degrees of the horizon, with 9,810 half minutes that count, from 170 weeks at nine places between Florida and the Gulf of Maine. 662 of the tracks are from Blake Escarpment.

## First reading, which gives the answer

Inside each track a straight line in time is taken off `level` and off the logarithm of the time between clicks, so that a whale which slowly comes nearer does not count. The slope of what is left, all tracks together, is the number: dB for twice the time between clicks. Its 95% range comes from drawing weeks at a place anew.

| Answer | If |
| --- | --- |
| Softer when faster | the number is 1 dB or more and the whole range above zero |
| Softer by 1 dB or more is ruled out | the whole range is under 1 dB |
| Cannot tell | anything else |

Within 10 degrees of the horizon, because at the start of a dive a whale clicks slowly and points down. To a recorder below it that is toward the recorder, and it would be loud for this reason.

**Beside it, without a say in the answer:** half minutes with 70 to 110% of their clicks, and all with a pace. Tracks that surely look like one whale without echoes. Without Blake Escarpment. Whales higher up. The level of other half minutes of the same track (a little off zero by its making). Recordings with one whale only, large and smaller whales, three classes of pace, each place. And whether the levels scatter more when a whale is fast, as they would if it turned more.

## Second reading, a side look

Among whales at like range, noise and side of the recorder: by how much are slow ones (0.8 s or more) louder than fast ones (0.6 or less)? [`like-range.csv`](like-range.csv) has whales whose [distance](https://github.com/lemonleks/whales2human/blob/research/whale-distances/experiments/whale-distances/README.md) is known within a factor of two, 869 of them at `2023`, `2024` and `AE22023-705`. Our tracker loses faint slow whales more easily ([#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270)), which alone would make the slow ones that are left louder. So a fast whale counts only as far as it would still be in the table with every second click taken away. **It is not blind:** that faint whales are fast at these recorders we knew, only not at like range.

## What we saw before

- **On `2022` there is nothing to see:** +0.1 dB (-1.3 to +1.6) with 113 tracks, and at like range +1.0 (+0.1 to +1.7) with 260 whales ([output](trial.txt)). Half a minute, 20 dB, the straight line and the limits of pace were chosen there
- **Our first version gave +1.3 dB (+0.3 to +2.3), and it was wrong to trust it.** It took every half minute with a pace. A reviewer (GPT-6.3 Astra) took every second click away from some of the half minutes of `2022`: soft ones then drop out, and that alone makes +0.5 dB. With 50 to 110% of the clicks it makes +0.2. So a small number above zero proves little, and one near zero is on the safe side
- The same reviewer found two mistakes of ours before the count: clicks of another whale of the recording in 211 of 1,529 tracks, and 12 whales with the distance of another. Both are mended
- Made-up whales: 0 dB comes back as +0.1, 2 dB as +1.6 ([output](made.txt))
- Of the 18 others we have seen how loud and how fast whales are track by track, never the two together inside a track

## What it will not tell

**Softer at the recorder is not yet a softer click.** A whale that turns away sounds softer too, by up to 40 dB. And only loud tracks are counted: whales that mostly point our way.

Two whales in one direction, one loud and slow, the other soft and fast, can make +4 dB in a track if they take turns. The look at tracks that surely look like one whale is there for this. Tracks are not animals: some males stay for weeks.

## After the count

*Counted once, on 28 December 2026 at 04:16:58 UTC, from commit `73d4b63ac4` ([output](score.txt)). The text above is as it was then.*

**Mistakes in it**

- The dive of Madsen and others 2002 was off Papua New Guinea, not off Norway. "The other way round" says too much. In their words the levels "are not reduced accordingly" while the time between clicks falls from 1 to 0.5 s
- 17 log R of Jensen and others 2009 is for the distance to their hydrophones, not for the time between clicks, and they write that a threshold on the levels may make a part of it. So it is no yardstick for our number
- Two of the nine places have only 15 and 2 tracks

**Rules that were in the program and not in the text.** A reviewer (GPT-6.3 Astra) counted again from the words alone and first got +1.56 dB with 1,230 tracks and 10,588 half minutes. With these rules it is our number, 1,183 tracks and 9,810 half minutes:

- The half minutes of a track begin at its first click, not on the clock of the recording. A rest at the end that is shorter than half a minute is left out
- An interval is steady if it and the one before are 0.35 to 2 s long and differ by less than 20% of the shorter one. A half minute has a pace if five steady intervals lie wholly inside it, and its pace is their middle value
- The 20 dB are asked of all half minutes with a pace, before those with too few or too many clicks are left out. After that five must be left
- "Looks like one whale": in every half minute that counts the bearing is within 1 degree of its straight line in time, and two neighbouring clicks differ in level by less than 1 dB more than two with one between them (middle values)
- "At like range": noise in dB and one constant for each eighth of the compass at each recorder, distance as its logarithm and in km

Looks that we had not planned are in [after.py](after.py) ([output](after.txt)) and [echoes.py](echoes.py) ([output](echoes.txt)).
