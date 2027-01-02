# Plan: does the coda finder hide whales that start calling together off Hawaii?

@rashevskiivv with Claude Code (Claude Opus 5.6) · 1 January 2027 · written before any coda was put within a second of another one in real sound · **exploratory**: these recordings were used before · a check of an instrument, no claim about whales
## The question
A *coda* is a short pattern of clicks. On tags off Dominica whales start codas within a second of each other about 1.4 times as often as a few seconds apart. Off Hawaii, where a towed array tells callers apart by direction, this was not seen ([T-1408](../../theories/current/joining-summary.md)). But the program that finds the codas may lose one of two that overlap. Then an answer of one whale to another would be missing on paper only.

**When two whales less than 4 degrees apart start codas within a second, how often does the finder still list both, compared with codas 3 to 10 s apart?** We take real codas out of the sound and add them beside other real codas. No whale heard them, so whatever goes missing is the program's doing.
## Closest result
[T-1475](../../theories/failed/hawaii-within-group-join.md) by @svetamorag ([#1475](https://github.com/DenisSergeevitch/whales2human/pull/1475)) counted whales of one group on 19 July 2017. It divided its counts by 0.938, the share that [T-1090](../../theories/failed/distant-groups.md) by @lemonleks ([#1090](https://github.com/DenisSergeevitch/whales2human/pull/1090)) had measured for callers **15 degrees apart or more**. T-1475 says itself: "Until overlap loss is calibrated specifically at `<4°`, this encounter cannot separate genuine absence of close-neighbour joining from detector masking." We measure this missing number. The sound, the finder, the table and the pair rules are theirs. The counts of whales stay as published.

Sister study: [T-5055](../../theories/current/near-starts.md) by @solucas1 did this for another finder at Blake Escarpment. There only 0.42 of the close pairs were left, and the answer hung on it. So a large loss here is possible.

| Callers less than 4 degrees apart, T-1475 | Value |
| --- | --- |
| Pairs .05 to 1 s apart, and 3 to 10 s apart | 10 and 117 |
| Ratio per second of lag, as counted | 0.630 (0.370 to 1.072) |
| Divided by 0.938, as published | 0.671 (0.393 to 1.146) |
| The same ratio on the tags (T-1090) | 1.425 |
## What separates the explanations

| Explanation | Share of near pairs kept, over the share of pairs 3 to 10 s apart (*K*) |
| --- | --- |
| The finder hides joining of the tags' size | below **0.752** = 1.072 / 1.425. Then 1.425 lies inside the corrected range |
| The finder does not. In this encounter it is absent | above 0.752 |

**The size that changes the published text is therefore fixed before the test.** The strongest rival to "absent" is the finder. If *K* is high, chance, one encounter and few whales remain.
## Sound and tables
NOAA PIFSC, HICEAS 2017, cruise 1706 ([S08](../../SOURCES.md#s08-hawaiian-array)), one night, one encounter, shared with T-1090, T-1437 (as a control), T-1475 and others. 35 one-minute files in four pieces: 00:36:46 to 00:44:46, 00:45:46 to 00:51:46, 00:58:46 to 01:08:46 and 01:35:46 to 01:46:46 UTC on 19 July. They hold 109 of the 117 pairs. SHA-256 in [far-groups.sha256](../far-groups.sha256). Times are seconds after 00:00 UTC, every file begins 60 s after the last. Of six hydrophones we keep 3, 4 and 5, thinned from 500 to 50 kHz (`resample_poly`, 1 to 10) and rounded to 16 bits. The known faults of S08 (phones 1 to 3 on 15 July, 11 short files) do not touch these files: all last 60.0 s.

Tables: [far-groups-codas.csv](../far-groups-codas.csv) (826b24fd…), [far-groups-ship.csv](../far-groups-ship.csv), [hawaii-within-group-ipis.csv](../hawaii-within-group-ipis.csv) (409be613…).
## The instrument, unchanged
Imported from [array_codas.py](../array_codas.py) (e4101755…) and [hawaii_within_group_join.py](../hawaii_within_group_join.py) (5142045d…), rules in the [plan of T-1090](../far-groups-plan.md) and [that of T-1475](../hawaii-within-group-join-plan.md). In short:

- **Click:** 2.5 to 15 kHz, energy over .5 ms on phones 4 and 5 at least 6 times the noise, peaks 6 ms apart or more. Noise is the median of each half second, drawn as a line between their middles. The wave must fit between phones 4 and 5 (correlation .6) and with phone 3 (.5) within 1 ms of the delay that the first two foretell (ratio −37.96). Repeats within 25 ms and .3 ms of delay are one click.
- **Coda:** 3 clicks or more within .12 ms of one delay, gaps up to .45 s, middle gap .06 to .33 s, up to 12 clicks and 2.5 s, or 25 clicks and 4 s if steady. No other click within .15 ms of its delay nearer than 1.5 times its longest gap. At most 8 stray clicks within .5 ms from 10 s before it on. Delay at least .4 ms below the largest in the table.
- **Bearing, leg, group** by the table of limits in the plan of T-1090.
- **Pair (Distinct-Combined):** same group and leg. Either both pulse spacings can be relied on and differ by .25 ms or more, or the bearings differ by 1.5 degrees and the delays by .4 ms or more and the spacings, if both can be relied on, by .15 ms. Left out: a click of each within 2 ms of the other, equal copies within 2 s (every gap within 10 ms), delays within .2 ms and starts within .05 s.

We measure the spacing anew in the changed sound, by the same rule, from the thinned phones 4 and 5.
## Plants
1. **Which codas.** A *host* stays where it is, a *donor* is copied to it. They are two codas of T-1475's table on one leg that begin **10 to 60 s** apart, a distance that T-1475 never counts. Both orders are used. Of each, the first click lies 5 s or more after the beginning and the last one 5 s or more before the end of a piece. No listed click with a delay more than .3 ms away may lie from 3 ms before to 14 ms after any of its clicks.
2. **Where.** The new start lies before or after the host's start, by lot, at a lag drawn evenly from **.05 to 1 s (near)** and another from **3 to 10 s (local)**. It lies 6 s or more after the beginning and 9 s or more before the end of the piece. At the new place the donor must fall into the limits of the same group and leg and form a pair with the host by the rule above, less than 4 degrees apart (*close*). No listed click within .15 ms of its delay may lie from 1.5 times its longest gap plus .05 s before it to as long after it: a whale does not call over itself. Up to 30 draws for each window. If one window has no room, another pair is drawn, up to 50 times.
3. **How many.** 1,500 pairs, each planted once near and once local, in separate copies of the sound. The legs get shares like T-1475's close pairs 3 to 10 s apart: 61, 21, 13 and 14 on legs 1, 2, 4 and 5b. Within a leg all ordered pairs are equally likely. Seed 20270101.
4. **How.** From 2 ms before to 14 ms after each click of the donor, with .5 ms cosine edges, the real sound of the three phones is copied, phone 3 later by the donor's delay, and added at the new place without any change of loudness. All pieces move by the same whole number of samples.
5. **Finding.** The finder runs anew on the piece from 3 s before to 3 s after the plant, rounded outwards to half seconds, with 1.5 s more on both sides. All other clicks stay as they were.
6. **Kept.** There is a listed coda within .5 s and .3 ms of the host and another one within 1 s and .3 ms of the donor's planned place (the closest two if there are several). Found anew they still form a close pair, with a lag inside the same window.

**K** = share kept near / share kept local. 95% limits: one block of two minutes (by the host's start) left out at a time, Student's *t* for the blocks less one, on the logarithm.
## Checks that can stop the reading
- **Check 1, the same as T-1090?** 1,500 of T-1090's made-up codas (`plant`, any direction, 9 to 22 dB), half of them within 1.2 s of a real coda, one at a time. Of their pairs with real codas 15 degrees away or more the finder should keep near (.15 to 1 s) over local 0.938 times as many. If the logarithm differs by more than 1.96 joint errors, our way of planting is another one and **there is no reading**.
- **Check 2, enough?** 1,200 near plants, 8 blocks, and half of the local pairs kept. Else no reading.
- **Check 3, the added background.** Each cut brings its own noise. The same cuts are taken 30 to 100 ms beside the donor's clicks, where no click is listed, and put in at the near place. If more than 5 in 100 hosts get lost, *K* is too low, and "can hide it" may not be said.
## Reading, the first that applies

| If | We say |
| --- | --- |
| check 1 or 2 fails | no reading |
| without one of the legs *K* falls on the other side of 0.752 | undecided, it hangs on that leg |
| the lower limit of *K* is above 0.752 | **the finder does not hide joining of the tags' size at less than 4 degrees.** T-1475's first limit falls. Its "inconclusive" stays, because that rests on leaving out leg 1 |
| the upper limit is below 0.752, and check 3 is fine | **the finder can hide it.** Then the Hawaii count says nothing against joining among close whales, and T-1408 should say so |
| else | undecided |

**No vote:** T-1475's ratios divided by the new *K*. 1,000 plants for whales of one group 4 degrees apart or more (legs 95, 21, 0, 8), and *K* for all of them together, where T-1475's planned limit of 1.42 is reached at 0.880. *K* for .15 to 1 s at less than 4 degrees, where the published 0.600 (0.373 to 0.967) stays below 1 only if *K* is above 0.905. 600 real codas moved beside codas of another group 15 degrees away. Below and above 1.5 degrees.
## What could it see

[Made-up studies](power.txt), 400 for each line, hosts and blocks unlike each other:

| True *K* | "does not hide it" | "can hide it" | undecided |
| ---: | ---: | ---: | ---: |
| 0.45, as at Blake Escarpment | 0% | 100% | 0% |
| 0.60 | 0% | 93 to 100% | 0 to 7% |
| 0.75, the line | 4 to 6% | 2 to 3% | 91 to 94% |
| 0.85 | 76 to 95% | 0% | 5 to 24% |
| 0.94, as published for far callers | 99 to 100% | 0% | 0 to 1% |

Five questions: 1 a perfect finder passes in over 99% · 2 at the line a word is said wrongly in 2 to 6% · 3 a loss like that of T-5055 is seen in 100% · 4 no forecast, the baseline is the local window · 5 blocks of two minutes, leg 1 has 56% of the plants, and each leg is left out once.
## Seen before this plan
- All published numbers of T-1090, T-1437 and T-1475. We ran T-1475's program again for the ranges as counted.
- [The table made again from the sound](rebuild.txt): all 356 codas of the three groups in these minutes come back with the same clicks, time and delay. Spacing relied on or not as published in 348 of 356.
- [The supply](supply.txt): 997 ordered pairs, 186 hosts, 12 blocks at less than 4 degrees.
- [A rehearsal in a made-up sea](rehearse.txt), noise and clean clicks without any real sound: *K* 0.96 (0.89 to 1.04) for close pairs. So the finder's logic alone hides little, and **we expect "does not hide it"**. Real sound has echoes, dolphins, ship noise and uneven clicks.
- 40 local plants in real sound to measure the time. Only the time was printed. No near plant was made in real sound.
## Limits known now
- One night, one array, mostly one group and one leg. *K* is a property of this finder in this sound, not of others.
- Donors are codas that the finder had found. Fainter ones are lost more often, near and local alike.
- Echoes later than 14 ms do not come along. We will try longer and shorter cuts after the score.
- A high *K* does not show that these whales ignore each other. Ten near pairs in one encounter are few, sound needs up to a second across the group, and whales of one direction with like pulses are not counted.
- A low *K* would not show that they join.
## Stage 2
Score once, then try to break it: cuts of 8 and 40 ms, donors 6 dB fainter and louder, other seeds, overlap apart from no overlap. A second program written from this text, without the first one's code, plants and counts again with the unchanged finder. Commands:

```sh
python3 -I experiments/overlap-loss/loss.py DATA fetch       # 35 files pass through, 600 MB stay
python3 -I experiments/overlap-loss/loss.py DATA plant OUT   # the planned run
python3 -I experiments/overlap-loss/loss.py score OUT
```
## Added before the score
*1 January 2027, after the plan was public as [#5599](https://github.com/DenisSergeevitch/whales2human/pull/5599) (track T-5599) and before the planned run. We held the text against the program line by line. Nothing in the program changed. These rules stood only in the code:*

- **Which pairs form the pool (1, 3).** An ordered pair of a host and a donor is in the pool of a class if the donor, put 2.0 s after the host, falls into the limits of its group and leg and forms a pair of that class with the host. After that every place that is drawn must pass the same test again.
- **When another pair is drawn (2).** Also if check 3 finds no quiet place beside the donor's clicks. The places are tried in the order +30, −30, +45, −45, +60, −60, +80, −80, +100 and −100 ms. Quiet means: no listed click on phone 4 or phone 3 from 3 ms before to the end of any cut. The background goes to the near place of the same pair.
- **Finding (5).** Runs of clicks are then made from all clicks from 25 s before to 25 s after the piece that was searched anew.
- **Heading (6).** The heading of the array is taken every 2 s.
- **Groups 15 degrees apart (no vote).** The legs get shares like the pairs of two groups 3 to 10 s apart in T-1475's table.
- **All whales of one group (no vote).** Close and wide plants count as 117 to 124, as T-1475's pairs 3 to 10 s apart do. A pair is kept if it is found as either.
- **Check 1.** The 1,500 are shared out by the length of the four pieces. Half are drawn within 1.2 s of the start of any listed coda of the piece, half anywhere from 12 s after its beginning to 15 s before its end. A draw outside these ends is left out, so there are a little fewer. The wave is the loudest click of the piece that fits between phones 4 and 5 at .95 or better. The piece searched anew is 10 s long and begins 3 s before the plant.
## After the review, before the score
*2 January 2027. The planned run had ended, and nobody had opened its tables. @DenisSergeevitch and @solucas1 [commented on the plan](https://github.com/DenisSergeevitch/whales2human/pull/5599). The reading, its line and the program do not change.*

- **What a low *K* would say** (@DenisSergeevitch). T-1475's range of 0.370 to 1.072 is divided by *K*. Below 0.752 its upper end goes over 1.425, so joining of the tags' size is **no longer excluded from above**. It lies **inside** the range only for *K* between 0.260 and 0.752. Below 0.260 even the lower end is over 1.425. At *K* = 0.20 it is 1.85, and then the count would speak for more than the tags show. "Can hide it" means the first. The page gives *K* with its range, and says in which of the three parts both ends lie. The corrected ratio of T-1475 takes in the error of *K* too.
- **Which codas the 356 are** (@DenisSergeevitch). Codas that begin less than 12 s after the beginning or less than 5 s before the end of a piece are not searched for. The four pieces hold 357 of the table. The one left out is of group A, leg 5a, at 5753.6411 s.
- ***K* for each lag, and weighted by the lags of the tags** (@solucas1). On the tags close starts crowd at short lags: 40% of them lie under .3 s, where an even draw has 26%. In the made-up sea short lags are lost more often. So [lags.py](lags.py) gives *K* for .05 to .15, .15 to .3, .3 to .5, .5 to .75 and .75 to 1 s, and one *K* in which each of them counts as on the tags (rates 2.9, 2.1, 1.8, 1.4 and 0.8 times that at 3 to 10 s, from his table). **No vote.** If the weighted *K* falls on the other side of 0.752, the page says so beside the reading.

## Result
*2 January 2027, after the run.* *K* is 0.928 (0.874 to 0.985): **the finder does not hide joining of the tags' size at less than 4 degrees** ([output](output.txt), [by lag](lags.txt), [attacks](attacks.txt), [second program](check.txt)). The five attacks of stage 2 lie between 0.95 and 0.98, the second program with its own plants gives 0.911 (0.852 to 0.975). Page: [overlap-loss.md](../../theories/current/overlap-loss.md).
*Added later on 2 January 2027:* how unusual the split at 4 degrees is once the choice of the border is counted ([border.py](border.py), [border.txt](border.txt)). Not planned, made from counts that T-1475 prints. It changes nothing about *K*.
*After the second review, 2 January 2027:* how many pairs the four other rich encounters hold and what they could show ([nights.py](nights.py), [nights.txt](nights.txt)). It reads no lag under 3 s. We had first written 36 and 61 pairs, with another conversion of delay to angle.
