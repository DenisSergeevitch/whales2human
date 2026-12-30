# Does the program agree with a person? Where sperm whales were marked yes, where nothing was marked no

29 December 2026, @lemonleks. [The plan](#the-plan) stands below as it was written before any of these files was fetched. Counted once, on 29 December at 23:51 UTC ([output](analyst.txt)).

**Two of the three aims were missed. In April 2018 the rule marks 213 of 215 recordings in which a person had marked sperm whales. But it also marks 287 of 900 (32%) that stand in the person's table as "Vocalizations Absent".** So the two cannot take each other's place, and a mark of the rule is no sperm whale. Which of the two is right, the count itself does not tell.

| Marked by the person | The rule marks | Asked were | |
| --- | ---: | --- | --- |
| Sperm whales | 213 of 215 | 151 or more | held |
| "Vocalizations Absent" | **287 of 900** | at most 11 | **not held** |
| Dolphins | **39 of 175** | at most 17 | **not held** |
| Humpback or fin whales | 56 of 200 | told beside it | |
| A passing ship | 9 of 20 | told beside it | |

If each of the 900 stands for the 4.6 files that it was drawn from, the person had marked sperm whales in about 13 of 100 recordings that the rule marks. This is how far the two agree in that table. It is not how often the rule is right.

**It is not a matter of a few bad days.** @cheack [took the labels from the supplement with a program of their own](https://github.com/DenisSergeevitch/whales2human/pull/5004#issuecomment-8205460460), joined them to our answers, and got every number of the table. The 287 fall on 28 of the 29 days that have such recordings, and the three largest days hold 91 of them. On the middle day the rule marks 26% of these recordings.

**The two AI judges, by the plan:** both say sperm whale for 10 of 10 recordings that the rule and the person mark, for none of 10 that neither marks, and for 8 of 20 that only the rule marks, 7 of 15 among those that stand as empty ([answers](analyst-judged.csv)). They saw the loudest train that the rule had found, not the whole recording.

## What are the marks that the person does not have? Looked at after the count

**Some may be sperm whale encounters of the table that go on. Most of them we cannot name.** We asked two more things of the 900, with the answers known ([`analyst_after.py`](analyst_after.py), [output](analyst-after.txt)). They are a screen and no test.

**1. How far is the nearest recording that the person marked with sperm whales? And is there a repeated spacing inside the clicks?** A click of a sperm whale is a series of pulses. The time from one to the next, the spacing, is often fairly stable over a train and grows with the body. Angle, other clicks and echoes can change what we measure. We look for 5 to 10 ms, which fits sperm whales of about 12 m and more. At least 16 clicks must be more than 12 dB over the sound just before them, and the peaks for all of these clicks, the odd and the even ones must lie within 0.08 ms ([`pulses.py`](pulses.py)).

| Hours to the nearest recording that the person marked with sperm whales | "Vocalizations Absent", read here | marked by the rule | with 16 loud clicks in a train | with a spacing of 5 to 10 ms |
| --- | ---: | ---: | ---: | ---: |
| up to half an hour | 74 | 50 (68%) | 32 | **24** |
| up to 2 | 117 | 62 (53%) | 30 | **19** |
| up to 6 | 176 | 43 (24%) | 6 | 5 |
| up to 24 | 320 | 71 (22%) | 3 | 0 |
| more | 213 | 61 (29%) | 11 | 3 |

- **Within two hours of a marked encounter** more than half of the empty recordings are marked by the rule, and 43 of 191 have such a spacing. On nine days with both, 66 of 74 trains from the empty recordings (48 recordings) lie within 0.05 ms of a marked train of the same day. If the day to compare with is drawn at random, the true one among them, it is 29.4 of 74 in the mean. So they may belong to the same encounters. Neither the spacing nor the date identifies a whale
- **More than six hours from any** the rule still marks 132 of 533, one recording in four. Three of them have such a spacing, all on 27 April, all near 8.9 ms. **What these marks are we do not know:** ships, an echosounder, other animals, rain, chance or faint whales. Of the 20 recordings with a ship the rule marks nine
- **The spacing agrees with the person better than the marks do, and not well:** with the same weighting as above, the person had marked sperm whales in about 39 of 100 recordings that pass this screen (156 of an estimated 399). This too is agreement and no accuracy

**2. Can other loud sounds have such a spacing?** April gives no answer: of 100 recordings without a train only two have 16 loud sounds, and none of them a spacing ([`analyst-others.csv`](analyst-others.csv)). Of 60 recordings of all years in which the station's own frame knocks twelve have enough loud sounds ([`knocks.csv`](https://github.com/lemonleks/whales2human/blob/research/oregon-days/experiments/oregon-days/knocks.csv)). Five of these gave 2.0 to 3.0 ms, four no spacing, and three 7.6 to 8.5 ms. These three also hold trains that pass the rule, and we did not set the knocks apart from them. So this is a weak control. **A loud sound that comes back from a wall after 5 to 10 ms would pass.** One such echo of the station cannot explain the days above, on which the spacings are 7.2, 7.9, 8.0, 8.4 and 8.9 ms and change with the marked whales.

**What it does not tell:** only 82 of the 287 marked recordings have a train with enough loud clicks for this question. For the other 205 the screen says nothing. The first and the last half of the clicks agree, too, in 199 of the 326 trains that pass.

**Why the table can lack whales** we can only guess. PAMGuard's class for usual clicks asked for a peak between 5 and 12 kHz, and an analyst sorted what it had found. The authors write that they are "confident that all possible sounds from marine mammals" were marked. They did not mark echosounders. Recordings with fewer calls than the mean were left out of the table, not called empty.

## What follows for the other pages

- **What we had called "recordings with a sperm whale" on them are marks of the rule.** The share of false ones is not known, and in April 2018 it can be large. It may change with the season, and trains laid into the sound do not measure that
- **The spacing is a second question to every mark, and no rescue of this test.** Without it nothing is said. With it a sperm whale is likely to us, and nobody has shown it

<a id="the-plan"></a>

# Plan: does the program agree with a person?

29 December 2026, @lemonleks. Written before any of these files was fetched.

**Why.** [T-1778](../oregon-pair/README.md) found sperm whales off Oregon with a program, and [our count of the seasons](plan.md) uses its rule for one hydrophone. No person has listened. T-1778 says it plainly: "The false share is not known." But a person has marked a month of the same hydrophone, for another purpose. [Ferguson, Clayton and Sakai 2023](https://doi.org/10.3389/fmars.2023.1025464) went through April 2018 with PAMGuard, a program that finds clicks and calls. An "experienced bioacoustic analyst" sorted what it had found, and they published for each file of five minutes what was in it (supplement 1, CC BY 4.0).

**The question.** Does the rule rarely hear a sperm whale where the person marked nothing, and often where the person marked sperm whales? We measure how far the two agree in these files of April 2018. This is no share of false whales for other seasons, and it cannot tell how much our count of the seasons may be off.

## The files

[`analyst.csv`](analyst.csv), made by `python3 analyst.py files SUPPLEMENT.csv ARCHIVE.csv` ([their table](../../SOURCES.md#s5004f-a-persons-marks-for-april-2018), and [OOI's list of files](../../SOURCES.md#s-ooi-oregon-offshore-hydrophones) of 29 December 2026) from the 4,792 files of HYDBBA105 in their table that OOI's archive lists with 30 MB or more on a five-minute mark:

| Marked by the person | Files | Read here |
| --- | ---: | ---: |
| Sperm whales, 26 of them with dolphins | 215 on 17 days, 55 of them on 16 April | all |
| Dolphins without sperm whales | 175 | all |
| Only humpback or fin whales | 200 | all |
| Only a passing ship | 20 | all |
| "Vocalizations Absent" | 4,182 | 900, drawn by `random_state=2018` |

- **"Vocalizations Absent" is a mark, not a blank or a missing file.** But the person looked at what the program had found, so whales that it missed are possible
- **Files with few calls are not in their table at all:** it keeps only those with as many calls as the mean of the species or more. So the 189 files with sperm whales alone have 156 clicks or more. How many quiet whales the rule finds, this cannot tell
- April 2018 was heard by the same instrument as the seasons of 2021 to 2022
- 18 of the 1,510 files are also on the grid of a table of all years that we want to make. They will not be counted twice

**The rule under test** is that of the count ([`measure.py`](measure.py)): a train of clicks passes as a whale on hydrophone 105, and the station does not knock. *(Changed at 12:09 UTC with [the count](plan.md#what-the-first-version-gave-and-why-there-is-a-second), before any of these files was opened. In [the first version](https://github.com/lemonleks/whales2human/blob/963329d0f0/experiments/oregon-seasons/analyst.md) the pings of the station were looked for at the period of 2023 and 2024. In April 2018 it was 2.150 s, seen in eight files of February, March, May and June.)* We have seen the marks, but no answer of the rule in any file of 2018.

## What must come out

| | Held if the rule hears a sperm whale in |
| --- | --- |
| Marked with nothing | at most 11 of the 900. Then it is at most 2% of all 4,182, by the one-sided 95% limit |
| Marked with dolphins | at most 17 of the 175 |
| Marked with sperm whales | 151 or more of the 215 |

- A file under 290 seconds is unknown and not a no. If the unknown files could turn an answer, it is open
- If in truth 1% of the files with nothing are flagged, the first line holds in 83% of the drawings
- These are aims for April 2018, not proofs for other months
- Counted once: `python3 analyst.py tell`

**Told beside it:** humpback and fin whales, and ships, each by itself. The share if every day counts alike, and without 16 April. The range if the days are drawn again. The files with sperm whales alone, by the number of clicks, and those with dolphins. And of 100 files in which the rule hears a sperm whale, how many the person marked so. In this estimate each of the 900 stands for 4.6 files.

**Then two judges.** Up to 20 files in which the rule hears a sperm whale and the person marked none, up to 10 in which both have one, and 10 with "Vocalizations Absent" in which the rule finds no train and no knocking go as pictures to two AI judges of different makers, in one mixed row, without a word on which is which (`python3 analyst.py draw`). They change nothing in the numbers above.

## What it cannot tell

- One month of one spring. In autumn there may be other sounds
- Who is right where the two disagree. The person had a program's help, and the judges are AI

*GPT-6.3 Astra found that this table has the same hydrophone. It stopped our first plan: with its limits both sentences could have held although four in ten flagged files had no mark of a sperm whale.*
