# Plan: do hunting whales click faster by day off eastern Canada too?

Committed on 27 December 2026, before the pace of any whale off Canada was put beside its hour. Owner @codeproger, with a Claude Code agent (Opus 5.6). A frozen repeat of [T-2273](../../discoveries/pace-by-day.md) by @abarsegov, by other people, with other instruments, in another sea.

**Why.** At the entrance of the Gulf of Maine sperm whales leave 9% less time between clicks by day than in the evening, at Blake Escarpment about 5%. Four other places off the American coast show nothing, and [four in the Pacific](../../theories/failed/pacific-pace-hour.md) exclude 4% for intervals below 0.8 s. So is it a habit of two places, or of more? Nobody has asked it off Canada. We searched LOG.md, SOURCES.md, both theory folders and the open pull requests on 27 December.

**In short.** Six recorders off Newfoundland and Labrador, 2015 to 2017. No new search for clicks: their times are [published by @lemonleks](https://github.com/lemonleks/whales2human/releases/tag/air-gun-pause-tables) for the [air-gun study](../../discoveries/air-guns.md). One pace for each recording without shots, by day against evening, with the rule and the program of T-2273.

## The recordings

[ESRF recordings of JASCO Applied Sciences](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), stations 13 to 17 and 19, 11 min 18 s every 20 minutes at 8,000 Hz, one hydrophone about 25 m above the sea floor ([report](https://www.esrfunds.org/sites/esrf/files/2023-03/esrf215_delarue_j_et_al.pdf), appendix B.2), 550 to 2,000 m deep.

**Were they chosen by their shots? No.** The [program](../air-gun-pause/air_gun_pause.py) (`choose`) took **every** long recording of every day on which the authors of the archive found sperm whales at that station, from 14 August to 7 November 2015, 19 May to 14 November 2016 and 17 May to 20 July 2017. These seasons were chosen because ships were shooting then. Within a day nothing was chosen, so day and evening come in as they are. There is no winter. All 104,063 files have different checksums, so none is there twice.

**Are the times in the names UTC?** Everything we can check says so. They end in Z, but neither the report nor the deployment files say it in words, and the split into day and evening rests on it. Four checks, none with a pace ([program](clock.py), [output](clock.txt)):

1. **Dolphins, the only proof that does not come from the authors' own clock.** They click by night there. On the axis of figure 61 of the report the middle of their day without clicks lies at 11.1 to 12.4 hours at stations 14 and 19, where they are common. This axis is 3.5 to 4 hours behind the names (check 2). So noon should lie at about 11.5 if the names are UTC, and at about 8 if they are local time. Station 20, which we do not use, gives 9.2 and 9.6, closer to local time, but dolphins were found there on only 9 to 14% of days by night.
2. **The authors took the names as UTC.** Their plot of hours with sperm whales (figure 70) fits our tables best if it is moved back by 3.5 to 4 hours, so they turned the names into local time. Each of 11 deployments alone gives 3 to 4.5. The twelfth, station 14 from 2016, has too few whales to tell. Without a shift the fit is poor (0.07 against 0.34).
3. **They also print "UTC" on the axis of their spectrograms.** We looked for the pulses drawn there in the recording of that time. Station 16 on 3 November 2015 (figure 44, 16 pulses) and station 19 on 22 December 2015 (figure 40, 21 pulses) fit within 0.05 s and nowhere else in the file. Figure 40 has the date of station 16 in its caption, but its axis and its sound are those of station 19. Station 15 on 17 July 2016 (figure 37) fits too, but shots repeat every 10.6 s, so it says less. The authors may have taken this "UTC" from the name itself, so it shows what they believed.
4. **Stations 15 and 19 have the same clock.** They hear the same shots, and the changes in their number agree at a shift of 0 in both years (0.46 and 0.38, at most 0.03 more than two hours away). The reviewer had this idea. Station 13 agrees with both in the second year, but weakly (0.08 at 0 hours with station 15, 0.09 at 0.3 hours with station 19).

So the clock is confirmed for stations 14, 15 and 19. For 16 and 17, and nearly so for 13, we rely on check 2 and on one program having named the files of all devices.

T-2184 and T-2565 used stations 14 and 16 to set their rules on shots. For our question all six are new. Others have used stations 4, 6, 8 and 17 for the next click, not for the hour.

## The rule of T-2273, word for word

From its [plan](https://github.com/DenisSergeevitch/whales2human/blob/94629d5b53da2adc13e91656181b881af764482d/experiments/daylight/plan.md):

> **Measure.** Logarithm of a whale's middle interval between clicks, less the mean of all whales of that recorder within 7.5 days (five or more). Mean from 6 to 15 hours less mean from 18 to 24 hours, mean solar time at the recorder. Interval from 4,000 draws of whole weeks.

> Fewer than ten weeks with whales on either side: no verdict. An interval wholly above 0 is called the opposite.

We call its functions `usual` and `contrast` from [daylight.py](../daylight/daylight.py), unchanged. "Held" there meant an interval wholly below 0: 95% for its main test, 98.33% for each of the three others. We have one test and take 95%.

**What one hydrophone forced us to change:**

1. **One pace for a recording, not for a whale.** Without directions two whales cannot be told apart. The program of T-2184 follows one chain of clicks in each piece of 61.4 s, and we pool the pieces.
2. **Which intervals count** is as in the tables of T-2273 (an interval and the one before both last 0.35 to 2 s and differ by less than 20%, 60 or more of them), but they are taken along the chain and not along a direction. The pace is their middle value over the whole recording.
3. **At least three pieces with a whale**, in place of a track of about three minutes.
4. **The time** is the middle of the recording, not the beginning of the track.
5. **The line for "5% excluded" lies at 3.5%**, because one hydrophone may show as little as 69% of the difference ([below](#does-one-hydrophone-see-it-at-all)).
6. **A correction for company, a margin for noise and a check without slow callers** join the rule ([below](#rule)).

## Who counts

A recording counts if all of this holds:

- **No shots in it:** fewer than 8 found, as in T-2565.
- **None in the hour before:** the recordings of this station that began in the 63 minutes before are there, three or more, and each has fewer than 8. A whale may still be under the impression of shots that have just ended. If shots came within the hour, or if we do not know, **the recording is left out**. A reading without a vote lets these in.
- A whale in three pieces or more, and 60 steady intervals.

Solar time is UTC plus longitude / 15, with the longitude of each deployment from its `deploymentInfo.csv` (in the program). A week is a week of one recorder, seven days counted from 1 January 2016.

**Do ships shoot more by day?** No. Shots are found in 45.2% of recordings by day and 46.4% in the evening. The largest differences are at station 14 (42 and 37%) and 17 (33 and 37%).

| Station | Recordings by day, evening | Days by day, evening | Weeks with day, evening, both |
| --- | ---: | ---: | ---: |
| 13 | 882, 343 | 103, 64 | 39, 36, 31 |
| 14 | 223, 85 | 26, 18 | 17, 16, 12 |
| 15 | 481, 302 | 73, 57 | 33, 29, 22 |
| 16 | 1,365, 711 | 160, 109 | 47, 43, 41 |
| 17 | 2,300, 1,521 | 226, 185 | 50, 49, 49 |
| 19 | 1,145, 931 | 140, 114 | 40, 34, 33 |
| **All** | **6,396, 3,893** | **728, 547** | **226, 207, 188** |

Every one of them has 60 steady intervals, so that condition leaves none out. 15 by day and none in the evening have fewer than five recordings within 7.5 days and drop out ([output](schedule.txt)).

## Two whales on one hydrophone

**The main danger.** If more whales click by day, one hydrophone could give a shorter interval by day although no whale clicks faster.

**How the program holds on to one whale.** It looks for the chain of clicks that is worth most. Each click adds its loudness. A jump in the interval, a jump in loudness and a missed click cost something. The next click must come after 0.35 s or more. So clicks of two whales rarely make one chain. But a whale that clicks faster offers more clicks, and its chain is worth more. **The program does not mix two whales, it prefers the faster one.**

| Whales | Made-up recordings from Canada: pace against the mean of the whales in it | Below the fastest by 5% or more | A second whale noticed, share of pieces | Northeast Channel, whales told by direction | Noticed there |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | −0.3% (−0.4 to −0.1) | 2% | 2% | −1.1% (−1.8 to −0.3) | 11% |
| 2 | −3.5% (−4.3 to −2.6) | 0% | 21% | −1.4% (−2.2 to −0.5) | 26% |
| 3 | −5.7% (−6.6 to −4.9) | 0% | 41% | −2.4% (−4.2 to −0.7) | 36% |
| 4 | −7.5% (−8.4 to −6.6) | 1% | 57% | −5.1% (−7.8 to −2.0) | 54% |

- **Made-up:** real minutes of stations 14 and 16, laid over each other with their own loudness and echoes, searched again. Their files, days and hours were dropped on reading. These whales come from different days, so their paces differ more than those of real companions. That makes the bias larger than it should be.
- **Real:** [below](#does-one-hydrophone-see-it-at-all).

**So a second whale costs between 0.3 and 3.2%, seen here and at the Northeast Channel, and that can be more than 1%.** Leaving out the minutes in which a second whale is noticed does not help. In the recordings of two whales that pass such a rule the bias is still −3.1%. It would also need the peaks beside the chain, and the tables keep them only for recordings with shots. So we do not claim to have a clean set. We correct instead, by a rule fixed here:

- **Company** is measured where all peaks are kept: in the recordings with a clear row of 20 shots or more and a whale in three pieces or more, 5,562 by day and 3,994 in the evening. With 8 shots or more but no clear row (1,973 and 1,310) the tables have no peaks. A second whale is noticed if the same search finds another chain after the first one and its echoes are taken out. The share of such pieces is compared by day and in the evening with the same rule as the pace.
- **What it costs:** 0.18 in the logarithm for a share of 1, a little above the steepest that the made-up recordings give (0.17 from two whales, 0.14 from three and from four). So 5.5 points more company by day would make 1%.
- **The answer has to hold with and without this correction,** at the worse end of its own 95% interval, and with the margin for [noise](#a-noisier-day-or-evening) on top. If not, it is "not clear".
- **Next to the answer the program prints the difference in company that would overturn it,** beside the one we measured. So everyone can see how much room is left.

It rests on one assumption: that day and evening differ in company as much without shots as during a clear row of them. These are other recordings, and more of them come from station 19 (41% against 20% of those we score). We cannot test it with these tables. It would take 7.6 GB of sound for 800 recordings without shots, and we do not fetch it, because the correction is small beside the difference we look for. The number that would overturn the answer is there for those who doubt it.

## Does one hydrophone see it at all?

Yes, where the answer is known. We took the [published clicks](../../tools/whale-minutes.md) of the Northeast Channel from February 2023 to April 2025, threw the directions away and sent them through the same program.

| By day against evening, 1,122 recordings in 56 weeks | |
| --- | ---: |
| By direction, published in T-2273 (1,876 whales) | −9% (−13 to −4) |
| By direction, in these recordings | −10% (−14 to −6) |
| **With one hydrophone** | **−9% (−12 to −7)** |
| The second less the first | +1% (−1 to +3) |

**The method does not make a difference, it hides a little of it:** 0.097 of 0.109 in the logarithm, 89%. This share is uncertain itself. The difference between the two has an interval from −0.011 to +0.034, so the share lies between 69 and 110%. At the worst end 5% looks like 3.5%, and that is our line. If the share is 89%, the same line stands for 4%. In the evening more recordings there had two whales or more (39 against 28% by day), so company worked against the effect and not for it. Water, depth and frequencies differ off Canada, so this is a check of the program and no proof for the place. ([Program](before.py), [output](before.txt), [every recording](control.csv).)

## A noisier day or evening

**Noise alone can look like an answer.** The reviewer of this plan found it. In noise some recordings no longer show a whale, and slow callers go first, because they give fewer clicks. In the recordings that keep all their peaks we lowered every peak, took out those below 7 dB and searched again, all hours together. The mean pace of what is left becomes shorter by 1.0 to 1.1% at 1 dB, 1.2 to 1.6% at 2 dB and 1.3 to 2.0% at 3 dB (two separate sets, 1,897 and 3,826 recordings). The reviewer's own program gives 0.8, 1.0 and 1.0%. In the recordings that stay the pace does not become faster. So a noisy day can make a false yes, and a noisy evening can hide a real difference. The correction for company does not catch this.

**So the answer has to keep a margin, and we measure how large it must be.** The tables have no level of the background, only heights over it. This rule was committed (27877757f8) before any level was measured (5adc81a851):

- **Recordings:** 1,000 pairs, one by day and one in the evening of the same day of the same deployment, drawn with a fixed seed from all recordings without shots in them and in the hour before, **whether a whale was found or not**, because a whale is found more easily when it is quiet. The 810 days that have both give one pair each, days drawn at random a second one ([list](background-list.txt)).
- **Level:** the background over which the tables measure their clicks. Band 2 to 3.8 kHz as in T-2565, which made the tables. T-2184 used the 250 kHz recordings and another band. Middle of blocks of 2 s, then the middle of these over the first 16 s. Clicks and single shots do not raise it. No click is looked for.
- **Difference:** by day less in the evening in dB, 95% interval from 4,000 draws of whole weeks of a deployment, as for the pace.
- **Margin for a yes:** 0.011 in the logarithm for each dB of the **upper** end, because a noisy day is what makes a false yes.
- **Margin for a no and for the opposite:** 0.011 for each dB by which the **lower** end lies below 0, because a noisy evening is what hides a difference or turns it round.
- Neither is smaller than 0.003.
- **If the end that counts lies beyond 2 dB, we stop,** because 0.011 for each dB is not tested there.
- **If with these margins a yes at 3.5% or a no at no difference comes in fewer than 70% of made-up studies with the usual spread, this plan is not carried out.** Then there is only a line in LOG.md.

**What came out,** measured after that commit: **+0.04 dB (−0.29 to +0.36)**, 1,000 pairs in 220 weeks, none lost. That would make margins of 0.0040 and 0.0032.

**Then we made one of them stricter.** The pairs weigh every day alike, but in the score station 17 has 38% of the weight, station 19 has 21% and station 16 has 20%. The reviewer saw this after the measurement. With the weights of the score, and weeks drawn within each station, the difference is **+0.17 dB (−0.13 to +0.50)**, which gives 0.0055 and 0.0030. We take the stricter of both: **0.0055 for a yes, 0.0032 for a no and for the opposite**. This change came after the background was seen, but before any pace was, and it only makes a yes harder.

**The small difference rests on two stations that pull against each other.** Station 19 is louder by day by 1.0 dB (0.1 to 1.8), station 16 in the evening by 0.7 (0.1 to 1.4). Without station 19 the upper end is +0.31 dB, without station 16 it is +0.78, which would need a margin of 0.0086. So the margins hold for all six together only. **The readings of one station alone, or without one, get no verdict.**

[Program](background.py), [output](background.txt), [every level](background.csv).

## Power

Real hours of the Canadian recordings, made-up paces. Spread and memory are those of the Northeast Channel seen with one hydrophone: 0.186 in the logarithm, about half of it lasting for hours. 300 made-up studies for each line, scored with the whole rule, company known to 2 points.

| Seen with one hydrophone | Spread | Yes | No | Not clear |
| --- | --- | ---: | ---: | ---: |
| no difference | as there | 0% | **97%** | 2% |
| | half as large again | 0% | 77% | 22% |
| −2% | as there | 29% | 17% | 54% |
| **−3.5%, which is 4% by direction at a share of 89%** | as there | **93%** | 1% | 6% |
| | half as large again | 62% | 2% | 36% |
| −8%, which is 9% | either | 100% | 0% | 0% |
| no difference, but noise makes −1% by day | as there | 2% | 72% | 26% |
| −3.5%, but noise hides 1% of it in the evening | as there | 59% | 7% | 34% |

What is missing to 100% is "the opposite". "Yes, but under 5%" is almost never reached, because the interval is too wide for it. The error is 0.7%, and 1.1% with the wider spread. That spread is the worst case and decides nothing. The reviewer found 0.165 for the Canadian recordings of all hours together, less than the usual one here. Without stations 14 and 16 a yes at 3.5% comes in 85% and a no at no difference in 94%.

**What the margin does.** If noise alone made −1% by day, the rule without a margin would say yes in 13%. By the reviewer's formula it would be 30%, but the correction for company already takes away a part of the false ones. With the margin it is 2%.

## Rule

One score, made once. *lo* and *hi* are the 95% interval of the pace by day less in the evening, in the logarithm. *c.lo* and *c.hi* are the same for the share of pieces with a second whale. *L* = log(0.965) is the line for 5%. The correction for company is used only where it makes the answer harder: **up** = 0.18 *c.hi* if that is above 0, otherwise 0. **Down** = 0.18 *c.lo* if that is below 0, otherwise 0.

| Answer | If |
| --- | --- |
| **No verdict** | fewer than ten weeks |
| **Yes** | *hi* < 0, and *hi* + up < −0.0055, and *hi* < −0.0055 also without recordings of 1.4 s or more |
| **Yes, but under 5%** | the same, and *lo* + down − 0.0032 > *L* |
| **The opposite** | *lo* > 0, and *lo* + down > 0.0032 |
| **No, 5% excluded** | *lo* ≤ 0 ≤ *hi*, and *lo* + down − 0.0032 > *L* |
| **Not clear** | anything else, also when the interval lies on one side of 0 but company or noise could make it |

**What would overturn it.** Next to the answer stands the difference in company at which it would become "not clear": (−0.0055 − *hi*) / 0.18 for a yes, (0.0032 − *lo*) / 0.18 for the opposite, (*L* + 0.0032 − *lo*) / 0.18 for a no. A minus means more company in the evening. If the pace is unclear by itself, the number means nothing.

**The answer is about these six places together.** If stations differ by 3% around no difference at all, this rule says yes in 7% and the opposite in 7% of made-up studies, because it draws weeks and not places. So we write "at these six places together" and nothing about the sea in general.

**Why 1.4 s?** At Virginia Canyons [something clicks every 1.5 to 2 s near the sea floor, mostly by night](https://github.com/DenisSergeevitch/whales2human/pull/3654), perhaps a fish. It made the night look slow in T-2273 until it was taken out. One hydrophone cannot tell it from a whale. **This check protects little:** only 24 of the 16,359 recordings are that slow at any hour. It stands only before a yes. Nobody has shown such a sound here.

## Details for a second program

- **The chain** is the field `tc` of `pieces` in the tables, made by the rules of T-2184 ([spelled out](../air-gun-beat/plan.md#spelled-out-later)) with the change of T-2565 ([the whale](../air-gun-pause/plan.md)). We do not search it again. For the pace, the steady intervals of all pieces of a recording are put together, and none reaches from one piece into the next.
- **Steady:** with *d* the interval and *e* the one before it in the same piece, both from 0.35 to 2 s, limits included, and |*d* / *e* − 1| < 0.2.
- **Middle of the recording:** the time in its name plus 339 s.
- **Shots found** is the number of times in the field `shots`. Recordings marked `short` do not count.
- **A recorder is one deployment of a device,** 12 in all, and not a station. So the two years of a station never share a week or a usual pace.
- **Usual pace:** the mean of all recordings that count, at any hour, of the same deployment within less than 180 hours, this one included, five or more. For a reading that leaves recordings out, like the one without 1.4 s or more, it is **not** computed again.
- **Ten weeks:** weeks of a deployment with a recording by day or in the evening, 239 here. By day alone there are up to 226, in the evening 207, so the rule cannot bite.
- **Longitudes,** from the row of the device itself in its `deploymentInfo.csv` (the file lists all stations):

| Station | First year | Second year |
| --- | --- | --- |
| 13 | AMAR386, −54.19047 | AMAR507, −54.19012 |
| 14 | AMAR376, −53.46022 | AMAR504, −53.46050 |
| 15 | AMAR377, −49.19638 | AMAR506, −49.19592 |
| 16 | AMAR384, −53.27441 | AMAR510, −53.27477 |
| 17 | AMAR383, −48.73373 | AMAR505, −48.73358 |
| 19 | AMAR385, −49.38087 | AMAR509, −46.52543 |

- **A second whale:** from the field `peaks` of a piece take out the peaks within 1 ms of the chain. If fewer than 25 are left, there is none. Take out the echoes of the chain (function `echoes` of T-2565: up to four lags from 4 ms to 2 s after one of the four clicks before, each lag in a window of 12 ms that starts at a peak, its change over time tried from −0.0025 to +0.0025 s per second in steps of 0.0001). If 25 or more are left, search the best chain by the same rules, with the crc32 of the file's name modulo 2^31 plus the number of the piece from 0 as its seed. If one is found, a second whale is noticed. The share of a recording is that of its pieces with a chain. It takes the place of the pace in `usual` and `contrast`.
- **Draws:** 4,000, numpy generator with seed 0, as `contrast` does by itself.
- **The fullest week** is the one with most recordings by day and in the evening together. Thirds of loudness are cut at the quantiles of all recordings that count, loudness being the median of `q` over the chain.

## What README would say

In the row of T-2273, after "Inside the Gulf of Maine and in the Pacific it is not confirmed":

- **Yes:** "Off eastern Canada, at these six places together and with one hydrophone each, it is there too: X% (a to b) in a frozen repeat by others."
- **Yes, but under 5%:** "Off eastern Canada, at these six places together, a frozen repeat by others finds only a small one, under 5%: X% (a to b)."
- **No:** "Off eastern Canada, at these six places together, from May to November, a frozen repeat by others excludes a difference of 5%: X% (a to b)."
- **Not clear:** nothing in README. A line in LOG.md: "Off eastern Canada, at these six places together, X% (a to b), neither shown nor excluded." No pull request for that alone.

The opposite would be reported like a no, with its number.

## Without a vote

- **Each station alone, and all without each of them,** as numbers only, because the margins for noise do not hold there.
- **Without the fullest week** of a recorder, and without the fullest calendar week at all stations.
- Calendar weeks drawn at all stations at once, because whales, weather and ships may be shared.
- Every day once. Thirds of loudness. Each year. The curve of the day in steps of three hours.
- Only intervals below 0.8 s, as in T-2273.
- With shots allowed in the hour before.

## What it cannot show

- **Whether large males come in the evening.** They click more slowly, and that alone could make the difference. Size is read from the pulses inside a click, and at 8,000 Hz these cannot be read. We do not promise an answer. The reading below 0.8 s leaves out most large males and says little about the rest.
- **That a whale changes its pace.** Nobody is known by name here.
- **Why.** Food, light, depth and company would look the same.
- **Winter.** No recording lies between 15 November and 16 May.
- **Shots that the program missed.** Fewer than 8 found is not none.
- **Noise at one station.** The margins hold for all six together.
- **The clocks of stations 16 and 17** are not confirmed by anything but the authors' own use of them.
- **Echoes.** At 550 to 2,000 m a click comes back from the surface up to seconds later. If the chain takes some echoes for clicks and does so more often by day, for example because whales are deeper then, we would not see it.

## What we have seen before this plan

- **Hours, shots and which pieces have a whale,** for all recordings. More recordings have a whale by day than in the evening, 711 against 649 for each hour of the clock.
- **Which hours have a whale,** once more for the check of the clocks, against the plots of the report.
- **Click times of stations 14 and 16 without file, day and hour:** the spread of their paces and the made-up recordings above.
- **The published middle interval** of T-2565, 0.56 s.
- **The background by day and in the evening** in 2,000 recordings without shots ([above](#a-noisier-day-or-evening)). Their sound was not searched for clicks.
- **Three recordings** of the archive for the clocks, 27 MB.
- **By the reviewer,** who wrote a second program from this text and got the same recordings, weeks and chains: the paces of all hours together (middle 0.57 s, 5 to 95% from 0.47 to 0.79) and the share of second whales by station, both without the hour.
- **A trial of the whole score** with paces and company dealt out to other recordings at random, once as they are and once with 3.5% planted by day. It ran through ([output](trial.txt)): no difference gave "no", the planted one "yes".
- **Who drops out,** from that trial and a count after it: nobody for too few steady intervals, 20 recordings for too few neighbours. 6,381 by day and 3,893 in the evening are left, in 239 weeks.
- **T-4020 by @cheack** ([#4020](https://github.com/DenisSergeevitch/whales2human/pull/4020)), opened on 27 December while this plan was in review. From the 250 kHz recordings of these and other stations it shows that whales heard hours apart click at a similar pace. We read its description and the lines of its text that a search for the hour of the day brought up. They say that whales 1 to 3 days apart at the same hour are alike by +0.13, which does not tell day from evening. We found no comparison of day and evening there. Its table holds paces with their times, so **we did not open it, nor its `day.txt`**, and will not before our score.
- **Not seen:** any pace or second whale beside its hour or its day, nor how many clicks a recording has, except that all have 60 steady intervals. The program that made the table above drops the clicks while it reads.

## Run

Python 3.11 or later with numpy, scipy, numba and pyarrow, for `clock.py` also soundfile, pypdf and pillow. The inputs have their SHA-256 in [inputs.sha256](inputs.sha256): 20 parts of the [release](https://github.com/lemonleks/whales2human/releases/tag/air-gun-pause-tables) in `TABLES/test`, 20 of the [branch](https://github.com/lemonleks/whales2human/tree/56f27b1e614dbb383bea0c061d420504e53f7b3b/development) in `TABLES/development`, two files of the [clicks](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) in `CLICKS`. For the clocks the report as `REPORT.pdf` and three recordings of the archive in `SOUND`. `background.py fetch` gets the beginnings of 2,000 recordings, 0.8 GB.

```sh
python3 -I clock.py REPORT.pdf SOUND TABLES
python3 -I day_pace.py schedule TABLES
python3 -I before.py same TABLES && python3 -I before.py control CLICKS
python3 -I before.py mixtures TABLES && python3 -I before.py noise TABLES
python3 -I background.py choose TABLES && python3 -I background.py fetch HEADS && python3 -I background.py measure HEADS
python3 -I before.py power TABLES
python3 -I day_pace.py trial TABLES
python3 -I day_pace.py score TABLES        # once, after this plan is public
```

[chain.py](chain.py) is the search of T-2184 compiled. It gives the same chain in 150 of 150 minutes.
