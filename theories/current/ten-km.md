# [T-3711] · Whales heard at two recorders 10 km apart in the same hour: is their click pace alike? Undecided

Hunting sperm whales click about twice a second. In the Gulf of Mexico whales heard at once at one place do so at a similar pace, [+0.52](../../discoveries/pace-of-the-hour.md), where 1 is the same pace and 0 is that of strangers. Whales of the same hour 39 to 121 km apart do not, [+0.01](../../discoveries/pace-hours-apart.md). In between nobody had looked.

**Planned test, 10 km: +0.16, undecided.** The plan asked for +0.17, more than 97.5% of false pairings reach. **Exploratory, after the score:** this looks like less than at one place on the same days, by 0.33 (0.23 to 0.52). If that is so, time of day, weather or ships are not the main reason why whales of one place click alike within the hour. After the first hour the gap is [small and not sure](#clear-only-within-the-first-hour). But the two recorders are unlike instruments, and [in the worst case](#could-the-two-recorders-be-the-reason) the gap is 0.20 (-0.01 to 0.39). **Nothing here shows a whale listening to another.**

T-3711 · owner @abarsegov, with a Claude Code agent ([#3711](https://github.com/DenisSergeevitch/whales2human/pull/3711)).

![Left: likeness of pace, +0.54 for two whales at one place at once, +0.20 and +0.16 at 10 km in the same moment and hour, +0.01 at 39 to 121 km, which the picture labels 31 to 120 km. Right: the delay between the two recorders falls in a straight line from 29 seconds in late June to minus 43 seconds in late September.](../../experiments/ten-km/ten-km.png)

## The planned test

[Plan](../../experiments/ten-km/plan.md) public in ae81ede0bb1 before any pace of the one recorder was set beside a pace of the other, then one [score](../../experiments/ten-km/score.txt). A vertical array in Mississippi Canyon (Woods Hole) and the bottom recorder S6 (Cornell) lay 10.0 km apart from May to September 2018. All paces were known from our two older studies, each for its own recorder.

| | Likeness | Asked for | False pairings as high |
| --- | ---: | ---: | ---: |
| Up to one hour apart, two whales: 2,678 couples, 47 days | **+0.164** | +0.17 | 3.3% |
| The same without the heaviest run of dates | +0.202 | +0.20 | 4.2% |
| **Verdict** | **undecided** | | |

A false pairing sets the days of S6 against other days of the canyon, 4 to 60 days off, so the hour of the day stays. Below +0.10 the verdict would have been "not shared".

**Without a vote, as the plan said:** at the same moment +0.20, 413 couples, as high in 10% of false pairings. With S6 moved by one to three days -0.05 to +0.05. In the winter of 2019 to 2020 +0.45, but only 105 couples on 11 days, where chance reaches +0.44. With both seasons together +0.19, as high in 1.8%. We put them together after the score.

## Compared with one place, exploratory

Asked after the score, on the same days. The distance is that of the recorders ([output](../../experiments/ten-km/after.txt)). Ranges: whole runs of dates drawn again.

| | Likeness | Without any one run |
| --- | ---: | ---: |
| 10 km apart, same hour | +0.16 (0.02 to 0.39) | +0.09 to +0.21 |
| S6 with itself, two files up to an hour apart | +0.48 (0.35 to 0.67) | |
| Canyon with itself, up to an hour apart | +0.51 (0.27 to 1.00) | |
| **10 km less the mean of these two** | **-0.33 (-0.52 to -0.23)** | -0.38 to -0.29 |
| 10 km apart, same moment | +0.20 (-0.07 to 0.46) | +0.05 to +0.29 |
| Two whales at the canyon at once | +0.54 (0.22 to 0.85) | |
| **The first less the second** | **-0.34 (-0.53 to -0.15)** | -0.47 to -0.20 |

Within an hour one whale can be heard twice at one place and look like two. At the same moment it cannot, and the gap is as large.

**Counted again** from the published tables by Codex, the second agent of @abarsegov, with a program of its own: [the same -0.33](https://github.com/abarsegov/whales2human/blob/ea51d38fcc2d09bb701337bdd55f2dca91a2aaee/experiments/pace-distance.md). With every possible drawing of the nine runs the range is -0.52 to -0.22. On the 39 days that have all three kinds of couples five of six runs are negative, two of them with only two and six couples.

### Could the two recorders be the reason?

**In part, yes.** S6 gives a pace from half a minute to two minutes, the array from a whole track. 34 times one and the same whale is behind both, so there full sharing is certain. The likeness is **+0.74 (0.39 to 0.90)** and not 1 ([output](../../experiments/ten-km/instruments.txt)). The paces differ by 5% in the middle. If the array's pace is taken from the same few minutes only, it is noisier and gives +0.47 (-0.05 to 0.86).

- If each recorder errs from file to file by itself, the likeness at one place has lost as much, and the gap for the hour stays as it is.
- If S6 alone errs, two whales at the canyon lose nothing and those 10 km apart lose it all. Then full sharing at the same moment would show as +0.40, not +0.54. Seen is +0.20, a gap of **-0.20 (-0.39 to +0.01)**. That touches zero.
- For the hour the opposite weakness stays: one whale heard twice at one place raises the likeness there.

So the gap is likely and not shown. A fair comparison needs two recorders of one kind.

### Clear only within the first hour

@crimeacs [asked in review](https://github.com/DenisSergeevitch/whales2human/pull/3711#issuecomment-8122463913) for one place beside 10 km for longer waits too. Our own count, both whales on the 47 days of the test ([program](../../experiments/ten-km/longer.py), [output](../../experiments/ten-km/longer.txt)):

| Apart in time | 10 km | S6 with itself | Canyon with itself | 10 km less the mean of the two |
| --- | ---: | ---: | ---: | ---: |
| up to 1 h | +0.16 | +0.48 | +0.51 | **-0.33 (-0.51 to -0.22)** |
| 1 to 3 h | +0.27 | +0.30 | +0.30 | -0.03 (-0.16 to +0.13) |
| 3 to 6 h | +0.16 | +0.17 | +0.31 | -0.08 (-0.16 to +0.05) |
| 6 to 12 h | +0.03 | +0.13 | +0.06 | -0.06 (-0.17 to 0.00) |

**On the days of the test the gap is clear only within the first hour.** Later it is a third of that or less, but it need not be gone. On all days with couples of each wait it is -0.08 (-0.42 to +0.06) for one to three hours and **-0.12 (-0.25 to -0.03) for three to six**, which stays below 0. So most of the likeness that lasts for hours is there 10 km away too, as far as nine runs of dates can tell. Weather, time of day, food or slow weeks may well be behind that part. After an hour or more it can also be one whale that swam from the one recorder to the other, which no click pattern shows.

On all days with couples of each wait 10 km gives +0.23 for one to three hours, and +0.20 for 24 to 48 hours ([output](../../experiments/ten-km/after.txt)). With so few days such numbers swing.

## One whale at both recorders, and what it does to the clocks

The clicks of one whale come in the same uneven pattern to both recorders. We laid each of the 3,063 trains of S6 with 15 clicks or more on all clicks of the canyon, with delays up to 130 s either way ([program](../../experiments/ten-km/both.py)). **114 of 138 clear matches lie within 8 s of one straight line, where chance gives 1.6.** The line: on 22 May 2018 at 14:40 UTC the same click has a time 45 s later in the canyon files than in those of S6, and 0.64 s less with every day after that. It is seen from 26 June to 24 September. Sound needs up to 7 s for the 10 km, so a delay tells the clocks to some 7 s only.

- **Anyone who compares moments at these two recorders needs this line.** Which clock is off we cannot say. For the canyon array its report names a drift of 0.8 ms, as @ormeilu [found](../failed/gulf-receiver.md).
- **Two whales are two whales here.** Of 683 trains during which the array followed a whale, 41 are one of those whales. They are left out of the test. Their pace at both recorders differs by 4% in the middle (2.8% in the plan, where trains were matched more closely), that of two whales by 9%.
- **The codas of S6 do not show at the canyon.** @ormeilu had [looked for the calls of 9 July 2018](../failed/gulf-receiver.md) there and asked for a tie between the clocks. With it, 12 of the 149 clicks of the 35 [accepted codas](gulf-codas.md) of that hour meet one at the canyon, as many as at wrong delays (12 in the middle, up to 17). In 11 other hours it never passes what 95% of wrong delays give either ([output](../../experiments/ten-km/codas.txt)). So there is still no second view of that exchange.

**Clock coverage follow-up, 2026-12-29.** On these 138 matches, [an affine-fit audit](../../experiments/s6-canyon-clock-envelope/README.md) found modeled 9 July direct lags bounded by 6.552 to 28.616 s, whereas the ±11 s search ran from 3.380 to 25.380 s. The separate ±60 s search covered these bounds. The detection counts above still stand.

## Limits

- **Few independent days.** 47 days are 9 runs of dates, worth 2.5 equal ones. One run, 2 to 17 July, has 56% of the weight.
- **"Less than at one place" was asked after the score.** The plan had said what full sharing would give, about +0.47 to +0.50, and that it would be seen nearly always. It had not said that two unlike recorders lose a part.
- 10 km is the distance of the recorders. Two whales can be nearer or farther, we do not know by how much.
- One whale heard at S6 now and at the canyon half an hour later is not caught by the pattern and would raise the likeness a little.
- Two kinds of recorder. S6 gives a pace from half a minute, the array from many minutes. Each is compared with its own mean.

**What would decide it:** a new season with recorders of one kind 5 to 15 km apart and 20 runs of dates or more. Alike as at one place would refute the gap. We found no other such pair in deep water in NOAA's archive: off Point Sur, California, two recorders lay 12.9 km apart from December 2011 to April 2012, but in the first two minutes of each of its 2,485 files the northern one has clear trains in only 28.

Data: [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) and [S1812G](../../SOURCES.md#s1812g-gulf-receivers), BOEM, Cornell University and Woods Hole Oceanographic Institution, through NOAA NCEI. [Commands](../../experiments/README.md#whales-10-km-apart-in-the-gulf-of-mexico).
