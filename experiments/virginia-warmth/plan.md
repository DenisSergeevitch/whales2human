# Plan: does the double click of Virginia Canyons follow the temperature at the sea floor?

Written on 27 December 2026, before any temperature of these two recorders was looked at. The idea is @crimeacs's, under [T-3654](https://github.com/DenisSergeevitch/whales2human/pull/3654).

## Why

Off Virginia something on or near the sea floor clicks every 1.5 to 3 s, mostly by night. Each click is two beats, 4 to 5 ms apart. Nobody has seen the caller. In our tables of clicks it passes for a sperm whale and spoils other tests.

The body of a fish, a crab or a squid is as warm as the water. Its muscles work faster when the water gets warmer. A whale keeps its own temperature. So we ask: **do the two beats move closer together when the water at the floor is warmer?**

## What is known about fish

| Sound | Change of the period per degree | From |
|---|---:|---|
| Cusk-eel *Ophidion rochei*, females, one beat to the next | −4.6% | slope −0.020 in log10, under Fig. 2c, 81 sounds in the sea, water of 13.5 to 25 °C ([Kéver et al. 2015](https://doi.org/10.1111/jfb.12730)) |
| The same, males, short and long period | −3.7% and −3.0% | slopes −0.016 and −0.013, under Fig. 3c and 3d, 44 sounds |
| Catfish *Platydoras armatulus*, drumming | −4.1% | 14.4 ms at 22 °C, 10.4 ms at 30 °C, Table 2, in a tank ([Papes and Ladich 2011](https://doi.org/10.1371/journal.pone.0026479)) |
| Toadfish *Opsanus tau*, tone of the call | about −5.5% | 11 Hz per degree, taken at 200 Hz, the middle of the 140 to 260 Hz they heard. At the ends it is −7.9% and −4.2%. In the sea ([Ricci et al. 2017](https://doi.org/10.1371/journal.pone.0182757)) |

We read the numbers in the three papers themselves, Kéver et al. in the [copy of the University of Liège](https://orbi.uliege.be/handle/2268/184282). The percentages are ours. So we expect −3.0 to −5.5% per degree. The females of the cusk-eel come closest to our sound: from the line under Fig. 2c (log10 of the period = 1.008 − 0.020 × temperature) we get 5.5 ms from beat to beat at 13.5 °C.

**This need not hold for our caller.** It holds for beats that are each one pull of a muscle. The length of a single beat did not change with temperature in the cusk-eel, and in the toadfish temperature explained little of the number of calls (r = 0.24). If our two beats come from one pull, or from something that swings by itself, the gap may stay the same in a fish too.

## Data

- **Clicks:** the double trains of T-3654 as published at [`5ebd77f29b`](https://github.com/codeproger/whales2human/tree/5ebd77f29bbbdd277fecef6c0a768eace6be0dd4/experiments/virginia-ticks/results), columns `twin_ms` (gap) and `interval` (pace). From March to July these are 112 trains on 67 nights at VAC2018-510 (2019) and 119 on 59 nights at VAC2019-510 (2020). 7 trains stay out, 6 from October 2019 and 1 from February 2020.
- **Temperature:** the thermometer in the echosounder on the same frame ([SADEONE](../../SOURCES.md#sadeone-adeon-echosounders)), one file an hour, 13,003 files. Whole they are 44.5 GB. We read only the first 124 bytes of each, 1.6 MB in all, with the formula of [T-2135](../instruments/echosounder.py). All hours with a double train have a file. The temperature at a train is drawn as a straight line between the two hours around it.
- **The thermometer** belongs to the echosounder. We found no paper that says whether it sits in the water or inside the housing, so it may follow the water late. For a comparison of nights a constant error does not matter. With a thermometer that creeps after the water by 12 or 24 hours the test still finds the weakest effect in 91 and 88% of trials ([output](power.txt)).
- **The rule that picks the trains does not cut the gaps.** It looks for the second beat from 1.9 to 9 ms, and all 231 gaps lie between 3.8 and 5.4 ms. They were measured in steps of 1/16 ms, about 1.4%.

**What we have seen.** The gaps, the paces and their dates, and that gap and pace go together. No temperature. `warmth.py check` read 20 files and printed only that they can be read, carry the right hour and give 0 to 30 °C. T-2135 made a table with temperatures of other hours, we read its first line with the names of the columns.

## The test

1. Per recorder, the natural logarithm of the gap against the temperature, by least squares. First we take out of both what the hour of the night and the date explain: a level, a straight line for the hour (counted from noon UTC), a line and a square for the night (from one noon UTC to the next, 0 is the night of the recorder's first train). The recorders are never compared with each other. The time of a train is the start of its recording plus `first` half minutes.
2. One slope for both. Each recorder is weighted by 1 / variance of what step 1 leaves of its gaps, before the temperature is used (sum of squares divided by the number of trains less the number of terms). Interval: slope ± 1.96 standard errors. The error comes from what the slope leaves over, summed in blocks of 7 nights, its square times m / (m − 1) for m blocks. A block can begin on 7 different nights, the same for both recorders, we take the middle one of the 7 errors.
3. The same with one level for every 14 nights in place of the curve. The line for the hour stays, and the weights come from what this step leaves. The levels can begin on 14 different nights, we take the middle slope of the 14 and add and subtract the middle one of their 14 half widths, each time the mean of the two middle ones.
4. Step 2 with wrong dates: the temperature of each recorder moved by whole days, 7 or more to either side, wherever its record, from the first hour to the last, still covers all its trains, every move of one with every move of the other. We compare correlations, not slopes, so here it does not matter whether the water was calmer or livelier then: the weighted products summed over both recorders, divided by the root of the weighted squares of the gap times those of the temperature. Missing hours are bridged by the straight line, here and in step 1. Neighbouring days are much alike, so these are far fewer independent tries than their number says. If either recorder has no such move there can be no yes and no "other way round".

| Verdict, the first that fits | When |
|---|---|
| **It follows, closer together when warmer** | the intervals of 2 and 3 lie below 0, fewer than 5% of the wrong dates give a correlation as low, and the slope of step 2 is below 0 at each recorder alone |
| The other way round | the same with above and high |
| **Less than in fish, if at all** | the intervals of 2 and 3 lie above −3.0% |
| Unclear | everything else |

Beside a yes we say whether −3.0 to −5.5% touches the interval of 2. If it does, the strength does not speak against a fish. More it does not say: a true −1.5% can look like that too.

**Second test, only for a yes: callers of one place.** In warmer water other animals may come from elsewhere, and then the gap changes without any muscle. T-3654 found that callers come back to the same directions. So we take all pairs of trains from one direction (5° apart or less), 1 to 7 nights apart, 372 pairs, and set the difference of the logarithm of the gap against the difference of the temperature, nothing taken out, a line through zero over the pairs of both recorders, all with the same weight. "Also among callers of one place" needs a slope below 0 and fewer than 5% of the wrong dates of step 4 with a correlation as low. The pairs carry no weights, so livelier water at only one recorder can still move this share a little. **It cannot tell another animal at the same place.** If one animal takes the spot of another when the water changes, a yes can still come from that.

## Can it see the effect?

We tried the whole rule on the real gaps with water from elsewhere: two moorings on the same slope off North Carolina, 130 to 150 km south, at 212 and 257 m, April to November of 2024 and 2025 ([OOI Pioneer Array](https://erddap.dataexplorer.oceanobservatories.org/erddap/tabledap/ooi-cp14nepm-wfp01-03-ctdpfk000.html)). Their temperature mostly spreads by 0.5 to 1.2 °C inside a month (standard deviation). In case the water off Virginia is calmer, also with 0.6 of that spread. 1,000 trials each ([output](power.txt)).

| Planted change per degree | It follows | with 0.6 of the spread | with a thermometer 24 hours late |
|---|---:|---:|---:|
| none | 1% | 1% | 2% |
| −1.5% | 56% | 25% | 38% |
| −3.0%, the weakest in the table | 96% | 72% | 88% |
| −4.0% | 100% | 89% | 97% |
| −5.5% | 100% | 98% | 100% |

"Late" means that the thermometer creeps after the water, with a time constant of 24 hours. With nothing planted the rule says "less than in fish, if at all" in 95%, 81% and 94%, and "the other way round" in 3 to 4%. With −3.0% planted it says "less than in fish", wrongly, in 1%, 4% and 3%. The second program, in trials with the rule before its last changes, found a yes by chance in 2 to 3%.

**The pace is too weak for a verdict.** It scatters more, and a change of −3% would be seen in 46% of trials. We also know of no fish whose slow rhythm of 1.5 to 3 s was measured against temperature. We tell its slopes beside the test and give no verdict.

**How the rule came about.** All of it was settled on borrowed water. A first rule had blocks of 5 nights and said yes too often. A second agent then wrote [its own program](second.py) from an earlier text of this plan alone, without seeing ours, and showed that the next rule called too much "as strong as in fish", had no place for a gap that grows, and hung on the night a block begins with. The rule above answers these three. The second program, brought in line with this text, gives the same numbers on eight practice sets.

## Told beside it

The slopes of the pace. The slope with the temperature 6, 12 and 24 hours before the train. The spread of the temperature that was left after step 1, on the true dates and in the middle of the wrong ones.

## What an answer would mean

- **It follows, also among callers of one place:** the gap goes with the water. This speaks against a whale, whose head stays warm, unless other animals take over the same place in warmer water. It does not say fish: crabs and squid are as warm as the water too.
- **It follows, not shown among callers of one place:** the gap goes with the water, perhaps because other animals call.
- **Less than in fish, if at all:** the gap is probably not timed by a muscle that behaves like those of the table, if the thermometer shows the water the caller sits in. This is no proof of a whale, see above.
- **The other way round:** none of the sounds in the table does this. Then something else that comes with the water is at work, or chance.
- **Unclear:** the data cannot tell, and nothing follows for the caller.
- What moves together with the temperature within days, such as currents or another water mass, cannot be told from the temperature itself.

## Replay

```sh
python3 warmth.py water WATER            # 21 s
python3 warmth.py power TRAINS WATER     # power.txt, about two minutes
python3 warmth.py check                  # yes or no, no value
python3 warmth.py read OUT               # after this plan is public
python3 warmth.py score TRAINS OUT
python3 second.py TRAINS OUT             # the second program
```

Python 3 with numpy. `TRAINS` is a folder with `virginia-measured.csv`, `listed-measured.csv` and `fresh-measured.csv` of T-3654, the other two are empty folders outside the repository.

## Correction, 27 December 2026, after the score

**The thermometer reads at minute 47 of each hour, and our programs put it at minute 0.** The plan said "one file an hour" and that the temperature at a train is drawn between the two hours around it. It did not say at which minute the thermometer reads, and we took the full hour without looking. `warmth.py check` compared only the hour.

- **How it was found:** after the score an independent agent, asked to break the page, read the heads of 217 files. Another 120, drawn at random, all said the same. We then read all 13,003 again: the first ping is at minute 47, second 0, in all but the first one or two files of each recorder. The temperatures are the same as before, only their time has changed.
- **What was changed:** the tables have a new column `minute`, and one line in `warmth.py` and one in `second.py` add it to the hour. **The rule is the same.** `power.txt` rests on borrowed water with its own times and does not change.
- **What came out first, with the full hour:** −3.98% per degree (−4.93 to −3.03), "it follows, also among callers of one place" ([first program](results/score-full-hour.txt), [second](results/second-full-hour.txt)). With the right time it is −4.72% (−5.53 to −3.90), and the verdict is the same ([first](results/score.txt), [second](results/second.txt)).
- **Why two programs did not see it:** both read the same table of temperatures. A second program finds faults of the count, not of the table.

The plan also missed that the thermometer went on after the recorders had been lifted, on 11 July 2019 and 30 June 2020. No train is from that time, but some wrong dates fell into it. Without those hours the numbers of the gap are the same ([output](results/after.txt)).
