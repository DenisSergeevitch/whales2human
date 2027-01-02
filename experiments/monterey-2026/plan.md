# Four counts off Monterey on new days: what is told beside them, and with which words

30 December 2026, 00:25 UTC, @lemonleks. Public before a find of these days was opened for one of the four counts. The detector had gone through 380 of the 1,159 days of 2023 to 2026.

Four plans wait for the same new days. **Their rules stay as they are, and each is counted once.** This page adds what is told beside them, and fixes the first sentence for each ending.

| Count | Plan | Days |
| --- | --- | --- |
| Are the clicks faster in winter? | [plan-pace.md](../monterey-sizes/plan-pace.md) | 1,159 of 2023 to 2026 |
| How long are the lone whales? | [plan.md](../monterey-lengths/plan.md), its last line | the same |
| Is the large male that we hear later the same one? | [plan.md](../monterey-stay/plan.md) | the same and 347 of 2016 |
| More days with whales after El Niño? | [plan.md](../monterey-days/plan.md) | February to July 2023 and 2024 |

GPT-6.3 Astra read the four plans on 29 December and looked for ways in which a rule could hold without a whale being the reason, or say more than it can. Then it read this page and stopped the first version. What it found stands below, with what we do about it. [`beside.py`](beside.py) does it, and [`made_up.py`](made_up.py) shows on made-up data what it sees and what it cannot tell.

## What had been seen of these days before

- **163 dates of 2023, yes or no.** On 29 December, at 14:15 and 17:55 UTC, we counted them with this detector, to compare them [with Oregon](https://github.com/DenisSergeevitch/whales2human/pull/5004). We saw the share of days with whales in each month from January to August 2023, 15 to 68%. Among them are 127 of the 177 dates of 2023 that the count on El Niño uses. Its line of 16 points was public before, on 28 December at 22:38 UTC
- **Some days by another detector.** [T-2734](../../theories/failed/killer-whales-monterey.md) names sperm whales on 7 June 2023 and on three dates of June and July 2026, and April 2026 was open while its detector was made. [T-5071](https://github.com/DenisSergeevitch/whales2human/pull/5071) read its minutes with whales on the days of possible killer whales. Nobody of us has looked at them by month
- **All 347 days of 2016** in [T-4915](../monterey-2016/README.md): yes or no, the number of rows of clicks, the longest row, how many had a pace rounded to 0.5 s and how many kept the beat of a clock, with both settings. And the first 20 minutes of eleven of them in [our copy of the detector](../../tools/raven-detector/README.md)
- **The noise of all days,** and how well whales laid into the sound are found (T-2734)

No date of 2024 or later has been counted with this detector. No pace of a train of the new days has been measured, and no spacing of the new days or of 2016.

**The hydrophones.** One was in the water from 13 June 2017 to 7 August 2024, at 890 m. The next came to the same place on 10 April 2025 (MBARI's files on deployments [2](https://bitbucket.org/mbari/pacific-sound/raw/master/MBARI_MARS_Hydrophone_Deployment02.json) and [3](https://bitbucket.org/mbari/pacific-sound/raw/master/MBARI_MARS_Hydrophone_Deployment03.json)). Between them there was none. So 2023 and 2024 were heard by the same one, but the new days together are from two: 302 in winter and 270 in summer on the first, 228 and 359 on the second.

## The order

1. The scan ends. The hours of sound of all days go public (`days.py effort`), and with them how many pairs of dates there are
2. The tables are made and checked, their digests written down
3. Each count once: the days, the pace, then the sound is fetched, the lengths and the stay. What is told beside a count comes after it
4. Everything goes public whatever it says

**The check of the tables.** By `beside.py settings` every table must be, byte for byte, what [`tables.py`](../monterey-2016/tables.py) makes of the scan of its day. In 2016 the authors had used other settings, and a table made with them has the same name. The digests of all tables are written down before the count and go public with it. The folder for the sound begins empty.

## What is told beside each count

**Pace.** The second hydrophone has fewer winter days than the first. If it hears slower trains for a reason of its own, summer looks slower without any season: with 0.7 s on one, 0.9 s on the other and as many visits on each date, winter over summer comes out as 0.965. So we tell

- winter over summer within each hydrophone, beside the number of the count: each by itself, and both pooled, with the weight winter × summer / (winter + summer) of their visits. If one hydrophone has no visit in one season, there is no pooled number. Pooled is not "both": one may say yes and the other no
- the two full years apart, May 2023 to April 2024 and May 2025 to April 2026
- which single visits, left out, would change what the rule says
- whether slow trains lack clicks, by [`between.py`](../monterey-sizes/between.py). It could read only known pieces of sound. Now it can read new ones once, writes down their digests, and gives each train to its own visit

*If the rule holds and there is no pooled number, or the pooled number is 1 or more, or fewer than 9,500 of its 10,000 drawings lie below 1, or one hydrophone alone is at 1 or more, the page says so in its first lines, with the numbers, or the missing comparison: then the season is not told apart from the change of the hydrophone.*

**Lengths.** The first rule asks whether two trains of a day have the same large spacing more often than by chance. For the chance the spacings change places between the days of a season. An echo or a fault could do this, too. So we tell

- the same with the spacings changing places within the season and the hydrophone. This would find a false spacing that one hydrophone gives to all its trains. **It would not find one that changes from day to day**
- for that, the third pulse, as in T-4622 (`lengths.py pulses`), for each hydrophone apart. An echo from one place gives none. We say that it is there if the energy two spacings after the loudest pulse is above that of 975 of 1,000 drawings with the spacing of another day, on ten days or more. **A machine whose clicks come back from two walls gives one as well**
- the control with other loud sounds, on days without even trains, for each hydrophone. For the years to 2018 none of 105 stretches had 7 ms or more. They were up to five from one day, so they are fewer than 105 independent ones. Below 60 stretches on 20 days we say that there is no control, over 5% we warn. None at all on 20 days still leaves up to 14% possible
- what the third rule says if at least 976 of the same 1,000 drawings must give a finite ratio below 1 for its first part, or a share above 10% for the second. A drawing without an answer, because it holds no fast train or no large spacing, counts against that part. This stricter choice of the limits can change an answer even if every drawing has one. If no fast train at all has a large spacing, the first part is open. **The page follows this line and gives the other beside it**

*Whatever these say, the page speaks of large spacings. That they are the lengths of whales rests on the reasons of T-4622, and it says so.*

**Stay.** The model has a narrow part, trains whose spacings are alike, and a wide one, trains weeks apart. We had read the narrow part as one whale. **But it cannot tell another male from the same one whose clicks have changed.** Made-up males that are heard twice, three days apart, and whose spacing has moved by 0.6 ms in between, pass both rules and all choices below (`made_up.py`). A slow wandering does it, too:

| Days that a male is heard | His spacing wanders each day by | 6 to 18 hours apart: pairs of one male | found | Rule 1 holds | 2 to 5 days apart: pairs of one male | found | Rule 2 holds | Both |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 7 | nothing | 81% | 71% | 95% | 68% | 59% | 0% | 0% |
| 7 | 0.05 ms | 81% | 72% | 85% | 69% | 60% | 0% | 0% |
| 7 | 0.1 ms | 80% | 71% | 80% | 69% | 51% | 0% | 0% |
| 7 | 0.2 ms | 81% | 67% | 57% | 67% | 28% | 42% | 22% |
| 7 | 0.3 ms | 81% | 60% | 30% | 68% | 17% | 92% | 28% |
| 14 | nothing | 66% | 59% | 18% | 62% | 54% | 0% | 0% |
| 14 | 0.05 ms | 67% | 58% | 20% | 61% | 53% | 0% | 0% |
| 14 | 0.1 ms | 65% | 59% | 20% | 61% | 46% | 0% | 0% |
| 14 | 0.2 ms | 64% | 53% | 8% | 60% | 25% | 68% | 2% |
| 14 | 0.3 ms | 68% | 51% | 10% | 62% | 15% | 95% | 10% |

40 histories a line, with 200 drawings for the limits where the count has 2,000. The wandering is a step at every midnight after the first day, up or down, drawn from a normal curve with this standard deviation. Trains that come under 7 ms are lost, as in the count. [One whale is known to vary by some 0.2 ms](https://doi.org/10.1121/1.5047657), how fast we do not know. The plan had said that both rules hold together *only if* a male is heard for half a day to two days. That was too strong.

Told beside it: the two shares with the differences between two whales from one season only, without the largest cluster of days, and with a narrow part up to 0.30 ms wide, not 0.15. If they agree, that does not show that another male is heard.

**Days after El Niño.** We tell

- the points of 2024 over 2023, two decimals, without each 28 days of the calendar from 1 February to 31 July: the lowest and the highest, and which weeks these are. This looks at the points alone and not at the number of months
- the noise of 2024 less 2023 on the same dates, by month, and the points on dates on which 2024 was quieter and on which it was noisier
- the points if rows of finds that keep the beat of a clock are left out ([`clocks.py`](../monterey-2016/clocks.py))

With too few pairs neither program opens a find. The hours of sound of all days go public before, as the plan says, those of 2026 too.

*If the rule holds, but the difference falls below 16 points without some four weeks or without the clocks, points alone and before rounding, the first lines say so.*

## The first sentence for each ending

| Count | If it holds | If not | If open |
| --- | --- | --- | --- |
| Pace | The trains of clicks that we can follow were faster in winter in the new years, too | In these days they were not faster in winter | In these days they were faster in winter, but the test stays open. If one season has no visit at all: the seasons could not be compared |
| Lengths 1 | Large spacings that agree within a day were measured again in winter and in summer | | The new days do not show this for both seasons |
| Lengths 2 | Among the visits with a length, the spacings were shorter (or longer) in winter | | They did not differ beyond doubt, or there were too few visits |
| Lengths 3, first part | Large spacings are seen less often in fast trains | | Whether they are, stays open |
| Lengths 3, second part | Among the trains with a large spacing more than one in ten has a pace of 0.8 s or less | | Whether it is more than one in ten, stays open |
| Stay, both rules | The narrow part of our model fits more than half of the pairs of trains with a large spacing 6 to 18 hours apart, and under 40% 2 to 5 days apart. This can be another male, or the same one whose clicks have changed | | Only the first held, only the second held, or neither: which one, in these words. The second alone does not show that trains grow less alike |
| Days | On X points more of the dates of 2024 than of 2023 the detector found rows of clicks, as foretold | Which of the two conditions failed: X points of the 16, or Y months of the four | Too few dates with sound |

None of these says how many whales there are, how long one stays, that small spacings are females, or that El Niño was the reason.

## One table for others

With the counts we publish one calendar in UTC, a row for every date from 1 August 2015 to 1 December 2026, also for those without sound: hydrophone, settings, hours of sound, noise, finds, rows of clicks and those that keep the beat of a clock, trains (all, and those that were measured), pace, trains with a spacing and with a large one, visit, and what the date had been used for before. An empty field means not measured, never zero.
