# Plan: are clicks that fit large male sperm whales heard off Oregon in most summers?

29 December 2026, @lemonleks. Written before any clicks of these five summers were measured.

**Why.** In July and August 2024 [T-4927](../oregon-lengths/README.md) measured clicks that fit sperm whales of 15 to 17 m, in the sound of a station on the slope off Oregon, 581 m deep. It was so on 25 of the 30 days on which whales were heard. Only grown males become so large, females reach at most 12 m ([sources in Posdaljian and others 2024](https://doi.org/10.1371/journal.pone.0285068)). That is one summer. Whether large males use this slope in other summers too, no published table tells, as far as we found.

## The question

**In the summers of 2016, 2017, 2018, 2022 and 2023: do we measure clicks of a large whale on several days?**

- **The days:** 5 to 18 July and 2 to 15 August. OOI's archive has files from these dates in all five summers. From 2019 to 2021 it has none
- **The files** ([`summers.csv`](summers.csv)): one of five minutes every 520 minutes, on days with 100 files or more of full size and two or more on this grid. That is 273 files on 109 days, 20 to 24 days a summer
- **More files on days with a whale.** If the rule hears a whale in a file of the grid, but no large one is measured on that day, we read other files of the day, those 260, 130 and 390 minutes beside the grid, up to the first large one. That is fair for "any on this day", and not for how often whales are heard or how long they are. The grid by itself is told too
- **Not independent of our other plans:** 191 of the 273 files are also in the count of [winter and summer](../oregon-seasons/plan-winter.md). It asks whether a whale is heard, this plan asks how long it is. This plan is public before that count is read. And August 2016 and July 2017 were heard by the same instrument

## What is a large whale here?

A click of a sperm whale is a series of pulses. The time from one to the next grows with the body. 7 ms make about 14.5 m, 10 ms about 18 m ([Growcott and others 2011](https://doi.org/10.1121/1.3578455)).

In T-4927 two hydrophones had to give the same time. Before 2023 there is only one. So a train of clicks must pass a rule that we fixed before we tried it ([`lengths.py`](lengths.py)):
- it passes as a sperm whale by the rule of [T-1778](../oregon-pair/README.md) for hydrophone 105, with the station's pings taken away at the rhythm of their time ([`period.txt`](period.txt)), the station does not knock, and the train is no echo of a better one
- it has 16 clean clicks or more: 12 dB over the sound just before, no ping of the station and no click of another train beside them
- all clicks, every other one, the rest, the first half and the second half each give a time of 7 to 10 ms, with less than 0.08 ms between the largest and the smallest

**How well does it work?** We tried it on the 294 files of 2023 and 2024 in which T-1778 found whales with both hydrophones ([`calibration.txt`](calibration.txt)):

| | Large with two hydrophones | With one | Of these, at the same time as one of the two, within 0.08 ms |
| --- | ---: | ---: | ---: |
| July and August 2024 | 142 trains, 87 files, 25 days | 43 trains | 42, on 18 days |
| April to June 2024 | 24 trains, 22 files, 16 days | 13 trains | 12, on 10 days |
| October to December 2023 | 11 trains, 6 files, 4 days | 6 trains | 4, on 2 days |

- **What it calls large is nearly always what two hydrophones call large,** 58 of 62 trains. Both use hydrophone 105, so this is no proof from outside
- **It misses more than half.** Often two whales click at once, and with one hydrophone their clicks get into one train
- **It fell short of what we had asked for.** At first we wanted to ask for large whales on two days in July and on two in August, in each summer. For that the rule should find 20 of the 25 days of summer 2024 and 44 of the 87 files. It finds 18 and 37, and the old question would hold in 18% of the cases even if every summer were like that of 2024. So we ask the smaller question above. Its rule was chosen after we saw how the rule for one hydrophone works in 2023 and 2024, and before we measured anything in the five summers
- **Small whales are not taken for large ones** in 30 recordings from the Atlantic with a whale of 10 m or less, laid into sound of this station: none is called large, but only 20 of them had a train with 16 clean clicks
- **One more test comes before the count:** 32 other recordings of 32 other days, with whales of 8 to 14 m, each laid into another file (`python3 lengths.py fresh`). In 11 of them a whale has pulses 3.5 to 5 ms apart, and every second pulse of such a whale could be taken for a large one. **If more than one recording is called large, we stop and say so.** This is only a screen: a rule that errs in one of 20 passes it half of the time. *(Read on 29 December at 15:53 UTC, after this plan was public: none of the 32 is called large, and 21 of them have a train with 16 clean clicks. So we go on.)*

**A fixed echo would pass.** If the frame or the sea floor sent every sound back after 8 ms, each train would show this time. GPT-6.3 Astra laid invented ticks with such a copy into quiet sound from the station, and our rule took them for a large whale. But then all trains would give the same time as long as one instrument stands there. So for each instrument we leave out the trains of any 0.16 ms, whichever hurt most, and look at what is left. The instrument was changed on 22 July 2016, 10 August 2017, 25 June 2018, 23 August 2021 and 20 August 2022.

## The rule

- **A summer counts** if a large whale is measured on four days or more, and if two days or more that lie three days apart are left, whichever 0.16 ms we leave out for each instrument
- **It holds if four of the five summers count.** If not, it is open, not proved wrong. A summer with too few files or days stays among the five
- Counted once: `python3 summers.py tell`

How often would it hold? We filled the days and hours of these summers with days of July and August 2024 (`python3 summers.py power`, [`power.txt`](power.txt)). In summers without a large whale we let the rule err by chance, in each file with a whale:

| Summers like that of 2024 | The rule errs in 3 of 179 files with a whale | It errs in one of 20 |
| --- | ---: | ---: |
| all five | holds in 88% | holds in 88% |
| three | 1% | 30% |
| two | 0% | 12% |
| none | 0% | 1% |

*How often the rule errs we do not know, so both columns are made up. In 3 of the 179 files of 2023 and 2024 with whales in which two hydrophones gave no large train, one gave one. Errors that come together, such as those of a machine, are not in this table.*

**Told beside it, without a verdict:** by the files of the grid alone. Without 8.28 ± 0.08 ms, three times the distance of the pulses in a ping of the station. July and August apart: days, days with a whale, with 16 clean clicks in a train, with readings that agree, and with a large whale. The times of all large trains.

## What it cannot tell

- **Whether the same males come back,** or how many there are. Two males can have the same length, and days beside each other can be one visit
- **That females are missing,** or how large and small whales are divided. Small whales in company often give no time, and more than half of the large ones are missed
- **What they do there**
- One place, four weeks of a summer. A large whale is heard from farther away than a small one

*GPT-6.3 Astra proposed this question in place of two of ours, and stopped two drafts. The test of the first could be passed by a machine that always says 8.43 ms. The second took two instruments for one, and an echo at the edge of its 0.16 ms got through. Then it agreed. After that we asked for four days in place of three, which makes the rule stricter.*
