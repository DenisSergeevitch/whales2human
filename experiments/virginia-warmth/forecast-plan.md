# Plan: can the temperature foretell the gap in a summer nobody has measured?

Written on 27 December 2026, before any gap of VAC2018-506 was looked at. Follows [T-3830](../../theories/current/virginia-warmth.md) · @codeproger with Claude Code (Claude Opus 5.6) · stage `SENDER` (who makes the sound)

## The question

Off Virginia something near the sea floor makes double clicks. In the springs of 2019 and 2020 the two beats lay closer together when the water was warmer, by 4.7% per degree. But we knew all those clicks before we saw the temperature. A fair test needs clicks nobody has measured.

**We foretell two things for July and August 2018, from the temperature alone:**

1. **The change:** the gap shrinks by **4.7% per degree**.
2. **The level:** at 11 °C the gap is **4.35 ms**.

Each gets its own verdict. The strongest other explanation of a change is that other animals call when the water is warm. This test cannot rule it out, see the end.

## The recordings

- **Clicks:** hydrophone 1 of VAC2018-506, the first 297 s of all 1,682 recordings from the 62 nights of 1 July to 31 August 2018, as listed in [the summer plan](../virginia-summer/plan.md), set `night`. We call this a piece. The sound ends at 4 kHz.
- **The same place, another year.** VAC2018-506 stood 15 m from the spot where VAC2018-510 stood in 2019, at the same 212 m ([positions](../whale-minutes/recorders.csv)). The same animals may live there. So this tests new clicks of a new season, not a new place.
- **Temperature:** the echosounder `en626-vac-55144` of the same months at the same station, from 20 June 2018, 13 h, to 12 November 2018, 13 h UTC. The recorder ran from 20 June to 12 November, 12:19. We found no paper that says in so many words that both sat on one frame. All 3,480 files carry the hour of their name, the first ping is at minute 47 in all but the first two. We use the hours from 20 June, 20 h, to 12 November, 8 h, when it lay at the floor ([table](results/VAC2018-506-floor.csv)).

**What we have seen.** The temperature of that summer, read before this plan to see whether the test can work: in the hours of the pieces it lies between 10.3 and 12.7 °C (5 and 95%). Of the clicks of that summer: nothing about the gap. The [summer plan](../virginia-summer/plan.md) by another session of the same contributor counts the same pieces by its own rule and was scored before this plan was public. From it we know that 618 of the 1,682 pieces hold a row by that rule, 229, 194, 123 and 72 in the four halves of the two months, that a piece with a row holds 98 double pulses in the middle, and that the sea there is 10 to 13 dB louder by night than by day. Its program also writes a coarse gap into its table. That session has not looked at it and took the column out before publishing.

## The measure

The gap of one piece, by [`forecast.py`](forecast.py). The first steps are those of the summer plan.

1. **Filter** at 8 kHz from 1.2 to 3.7 kHz (Butterworth, `scipy.signal.butter(4, …, "band")`, forwards and backwards). Envelope by Hilbert, running mean of 12 samples, from 6 before to 5 after.
2. **Background:** the median of the envelope in each second, at most three times the median of these medians.
3. **Loud pulse:** a peak of the envelope at least 12 dB over the background, and not within 200 samples of the start or 400 of the end. Of peaks less than 20 ms apart the one highest over the background stays, chosen from the highest down (`scipy.signal.find_peaks`, distance 160 samples). Of more than 6,000 the loudest, again over the background.
4. **Autocorrelation** of the filtered sound from 80 samples before the peak to 140 after, the first 8 and the last 16 samples smoothed by half a Hann window of 16 and 32 samples that ends in 0 (`numpy.hanning`). In steps of 1/64 ms (spectrum of 1,024 samples, eight times finer on the way back), divided by its value at zero.
5. **Gap of the pulse:** the highest point of the envelope of the autocorrelation (Hilbert, over the first 125 samples) from 2.8 to 6.6 ms, then the highest value of the autocorrelation itself within 2 samples of it.
6. **Double pulse:** the gap is more than 3.0 and less than 6.4 ms, the autocorrelation there is above 0.3 and at least 0.85 of its highest value anywhere from 1.5 to 9 ms, and within 3 samples of twice the gap it is below 0.15, with its sign. Of more than 1,500 the loudest.
7. **Row:** double pulses with steps of 1.4 to 3.1 s, and each step differs from the one before by less than 12% of itself. One pulse may be missing between two others, then half of the distance is the step, but not twice running. A distance of 2.8 to 3.1 s fits both ways, as one step or as two. It may count one way towards the pulse before and the other way towards the pulse after.
8. **A piece counts** if its longest row has 12 double pulses or more. No piece is left out for its noise. Its gap is the median over all its double pulses. Often several animals call at once, and one hydrophone cannot tell them apart.

The gap may lie from 3.0 to 6.4 ms, not only from 3.6 to 5.2 as in the summer plan, so that short gaps in warm water are not cut off.

**On recordings we know** ([output](results/forecast-known.txt), [table](results/known-pieces.csv)). 597 recordings opened for T-3654, brought to 8 kHz. 292 of the pieces of Virginia Canyons from March to July hold a row.

| With this measure | Change per degree | Gap at 11 °C |
|---|---:|---:|
| VAC2018-510, 2019, the same spot | −4.2% (−4.9 to −3.6) | 4.35 ms |
| VAC2019-510, 2020, 4 km away | −5.3% (−6.3 to −4.2) | 4.53 ms |
| Both | **−4.7%** (−5.3 to −4.0) | |

These intervals are made as on the page of T-3830, with 1.96 errors. With the wider ones of the test below, −3.6 becomes −3.5 and −6.3 becomes −6.4. The one for both stays.

At other places, without this caller, 4 of 158 pieces hold a row. So rows like these also come by chance, in some 2 to 3% of pieces. Of the 618 pieces with a row that the summer plan found that would be some 40.

**Why these two numbers.** For the change we take both recorders together, because the two do not differ clearly, and it is the number we already gave. We foretell −4.7% with its interval, **−5.3 to −4.0%**. For the level we take the same spot, because there the two do differ. It is the mean over its pieces of the logarithm of the gap, less −4.7% times the degrees above 11.

## The test of the change

The time of a piece is its start plus 148.5 s. A night runs from noon to noon UTC, 0 is the first night with a row. The temperature is drawn as a straight line between the readings before and after.

1. The logarithm of the gap against the temperature, 100 times the slope is what we call % per degree, by least squares over the pieces, all with the same weight. First we take out of both a level, a line for the hour since noon UTC, and a line and a square for the night. The error comes from what is left over, summed in blocks of 7 nights, its square times m / (m − 1) for m blocks. The interval is the slope ± that error times Student's factor for 95% with m − 1 degrees of freedom. A block can begin on 7 different nights, we take the middle one of the 7 half widths.
2. The same with one level for every 14 nights in place of the line and square for the night. The levels can begin on 14 different nights. We take the middle slope and the middle half width, each the mean of the two middle ones.
3. The correlation of gap and temperature after step 1 has taken out level, hour and night, with the temperature moved by whole days, 7 or more to either side, wherever its record still covers all pieces with a row. There are about 70 such moves, neighbouring ones much alike.

**It follows** if the intervals of 1 and 2 lie below 0 and fewer than 5% of the wrong dates give a correlation as low.

| Verdict | When |
|---|---|
| **The forecast holds** | it follows, the slope of step 1 is −2.3% or steeper, and its interval touches −5.3 to −4.0% |
| It follows, but less than foretold | it follows, and the slope is weaker than −2.3% or its interval lies wholly above −4.0% |
| It follows, more than foretold | it follows, and the interval lies wholly below −5.3% |
| **The forecast fails** | it does not follow, and the interval of step 1 lies wholly above −4.0% |
| Unclear | it does not follow, and the interval reaches −4.0% or below |

These five cover every case. A clear link with a slope of −3%, for example, whose interval ends at −3.6%, is "less than foretold".

"Holds" means that the interval of the summer touches the one we foretell. It does not mean exactly −4.7%: a true −3.5% or −6.0% would also hold in half of all cases or more, see below. So we give the slope and its interval next to the verdict and say whether −4.7% lies in it. The −2.3%, about half of the forecast, is there so that a wide interval alone cannot make a "holds".

On the page of T-3830 we had first written, in a version that was never published, that less than 3% is a failure. That was before we had tried the measure.

**No verdict** on change or level with fewer than 20 nights or 60 pieces with a row.

## The test of the level

For each night the mean over its pieces of the logarithm of the gap, less the forecast 4.35 ms × exp(−0.047 × (temperature − 11)). Nothing is fitted to the new data.

**The level holds** if the mean over the nights is within ±2%. Otherwise **it does not hold**. Nothing else counts, so the gap can lie where we say and still not move with the water. The two known recorders lie 4% apart. So ±2% asks that the summer lies nearer to the same spot than to the other one. We know that spot from one year only and cannot say how much its level changes from year to year. So "does not hold" alone does not mean another animal.

**Told beside it, without a vote: does it help to know the temperature?** By how much the forecast misses the nights (root of the mean square), and by how much a forecast without temperature does, 4.21 ms for every night, the mean of the same spot in 2019.

## Can it see the effect?

We made up gaps for the real hours and the real temperatures of that summer, with the scatter of the known pieces: 2.8% inside a night, 1.5% from night to night, two thirds of it left on the next nights. 1,000 trials each ([output](results/forecast-power.txt)).

| True change per degree | A row in 37% of the pieces, 618 of 1,682 by the published count of the summer plan | in 5% | in 37%, scatter × 1.5 |
|---|---|---|---|
| none | fails 98%, holds 0% | fails 98%, holds 0% | fails 96%, holds 0% |
| −1.0% | less than foretold 68%, fails 32% | fails 71%, less than foretold 28%, holds 1% | fails 62%, less than foretold 37%, holds 0% |
| −2.3% | less than foretold 99%, holds 1% | less than foretold 68%, holds 23% | less than foretold 78%, holds 18% |
| −3.5% | holds 69%, less than foretold 31% | holds 84%, less than foretold 15% | holds 79%, less than foretold 21% |
| −4.2% | holds 98% | holds 97% | holds 98% |
| −4.7% | holds 100% | holds 99% | holds 99% |
| −6.0% | holds 50%, more than foretold 50% | holds 76%, more than foretold 24% | holds 71%, more than foretold 29% |

With no change at all the rule says "it follows" by chance in 2 to 4%, nearly always as "less than foretold". The intervals hold the true value in 89 to 93% of trials, a little less than the 95% they aim at, because two months give only 9 to 10 blocks.

**The level.** If the caller has the level we foretell, it holds in 100% of trials. If its gap is 2% off, in about half, at 3% in 0 to 7%, at 4%, the distance of the two known recorders, never. This is the same whether the gap moves with the water or not.

The scatter from night to night comes from two springs. If that summer was much more uneven, the numbers are worse.

## What the answers would mean

| Change | Level | Reading |
|---|---|---|
| holds | holds | The temperature foretells how the gap changes in clicks nobody had measured. Its size is that of the spring at the same spot. The temperature adds little to that, because the summer is on average only 0.3 °C colder than the spring was: 4.21 ms for every night would pass too. |
| holds | does not | The gap follows the water, but is another one at the same temperature. The callers may be larger, smaller or of another kind. It may also drift with the season, or the two thermometers may differ: 0.4 °C between them would make 2%. |
| fails | holds | The gap of the summer lies where that of the spring does, but we do not see it move with the water as foretold. Either something else made the link of the spring, or another mix of callers hides it, or it is much weaker here. |
| fails | does not | Nothing of the forecast carries over to this summer. |

- **"Less than foretold"** and **"more than foretold"** mean that the gap follows the water, but not clearly by the number we gave. We then do not call the forecast right, whatever the level does. A weaker link can also come from several animals calling at once or from rows that come by chance.
- **"Unclear"** means that the pieces were too few or too uneven, or that wrong dates do as well as the right one. Nothing follows from it.
- **None of this names the animal.** And if animals with a shorter gap come whenever the water is warm, both forecasts can hold without any muscle in it. For that, one animal must be followed through one night. Here it cannot be done: the directions of VAC2018-506 are lost from 26 June 2018 on.

## Order

1. This plan, the program, the two tables and their outputs are public.
2. `forecast.py hear` measures the pieces once, `forecast.py score` gives the verdicts.
3. A second program, written by another agent from an earlier version of this text alone, measures and counts again. On the 597 known recordings it differed at first in small things that the text had left open. With the measure as it now stands both give the same number of double pulses, the same row and the same gap in every one of them.
4. A change after step 1 is written below with its date and reason. A rule changed after step 2 changes no verdict.

```sh
python3 forecast.py known SOUND     # results/forecast-known.txt, known-pieces.csv
python3 forecast.py water           # VAC2018-506-floor.csv, 3 minutes
python3 forecast.py power           # results/forecast-power.txt, 5 minutes
python3 forecast.py hear PIECES     # after this plan is public
python3 forecast.py score
```

`SOUND` holds the recordings opened for T-3654, `PIECES` the pieces of the summer plan, both as `RECORDER.TIME.flac`. Needs numpy, scipy, numba and soundfile, and `summer.py` of the [summer plan](../virginia-summer/summer.py).

## Notes, 27 December 2026, after the score

No rule was changed.

- The note under the table of known recordings leaves out one end: with the wider interval −4.2% at VAC2019-510 becomes −4.1%.
- Step 6 does not say what "the loudest" means: over the background, as in step 3. No piece had more than 315 double pulses, so it never mattered.
- The sentence under "Order" on the two programs was written before the second agent had brought its own program in line with the last wording. It has since done so, and the two agree on all 597 known recordings and on all 1,682 of the summer.
- The result is on [the page of T-3830](../../theories/current/virginia-warmth.md#the-forecast-for-the-summer-of-2018).
