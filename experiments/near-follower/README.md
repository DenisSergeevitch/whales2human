# T-5622 · Could the forecast test exclude a hunting whale that follows a companion nearer than 1.2 km?

@lari4 · #5622 · T-5622 · 2 January 2027 · Exploratory · [plan](plan.md) · [program](near.py) · [count](count.txt) · [checks](check.txt) · [trial](trial.txt) · [counted beside](beside.txt)

*Grok (grok-4.7-build) wrote the plan, the program, the tests and the page, and made the runs. Claude Code supervised: it read the log of the run, ran every command again with the same output to the byte, and added the section "Counted beside".*

**No. On the 539 forecasts and 22 recorder-days whose companion is nearer than 1.2 km, a whale that closes a fifth of the true gap in sideways speed is called still excluded in 88 of 400 made-up studies when nobody follows. The gate asked for at least 320. It stays shut, so the real rows were not scored.**

**More days of this kind would not mend it.** The plan also counted how often a fifth that is there is wrongly called excluded, and got 0 of 400, and 393 and 0 with the days copied until there are 88. That count took the planted gain from the rows before the follower was added, which only a made-up study can keep. A real score has the rows after it. [Counted that way, after a review](#counted-beside), a fifth that is there is called still excluded in 39 of 400 studies on the 22 days, in 152 on 44 days and in 354 on 88. The rule plants its follower on rows that may already hold one. With more days it says more often that a follower who is there is excluded.

This is a trial of the test, on made-up speeds laid over the real minutes, bearings and ranges. It is not a score of the whales. The near subset was counted by [T-5544](../../theories/current/true-gap.md) and had not been scored. Its recordings were scored pooled in [T-2331](../../discoveries/neighbour-forecast.md). The subset was proposed after T-5544 saw where the bearing error is small. It can pass no check of the progress bar.

## The count

A forecast is one row of `forecast.py` for sideways speed. It is nearer than 1.2 km when the mean range of the companion, on the minutes that enter the companion's past, is strictly under 1,200 m. Under 1,000 m is the same rule. [count.txt](count.txt) matches the published 539, 22 days and 341.

| Season | Cut | Forecasts | Days | Recordings | Targets | Companions | Whales | Target-minutes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Test, both seasons | 1.2 km | 539 | 22 | 51 | 131 | 102 | 183 | 427 |
| Test, both seasons | 1 km | 341 | 21 | 40 | 101 | 77 | 140 | 301 |
| Development, 2018-2019 | 1.2 km | 213 | 16 | 34 | 76 | 55 | 106 | 181 |
| Development, 2018-2019 | 1 km | 129 | 14 | 22 | 46 | 34 | 69 | 116 |

The full forecast sets, before the cut, are 3,353 test rows and 1,565 development rows. The plan's count, made before this program, puts 396 of the 539 in 2017-2018 and 143 in 2019-2020. [count.txt](count.txt) prints the pool.

## The checks

[check.txt](check.txt). All seven lines pass: two say that the forecast rows are those of `forecast.py`, five are the checks described here. On the development season, with no range cut, the week-by-week formula prints 8.9802 and 4.8741 at zero error, which is 9.0 and 4.9 to one decimal, and 3.0022 and 2.4673 at the published error 0.679 m/s, which is 3.0 and 2.5. The copied world check gives 5.5773 and 5.5537, within 0.05 of the published 5.58 and 5.55. With no measurement error, the fixed-coefficient skill and the product formula differ by 0.0000 percentage points, inside the limit of 0.20. The development fit matches the three coefficients in the plan within `1e-12`.

## The trial

Four hundred studies in each world, at each error, at each cut, and with the days copied once, twice and four times. The error on a minute is 0.68 m/s at 2 km, and the same runs use 0.57 and 0.81. The rule does not see which of the three was drawn. It calls a share still excluded when the planted gain at 0.81 m/s lies above the upper end of the study, and could have hidden when the planted gain at 0.57 m/s does not.

On the real 22 days, cut 1.2 km, drawn error 0.68 m/s, the true added skill is 0.4875% when nobody follows, 2.1798% for a tenth, 3.9491% for a fifth and 7.3058% for two fifths. Across all 72 cells the day-bootstrap interval holds that truth in 355 to 384 of 400 studies.

Studies that call the share still excluded, out of 400, as the plan counts. A tenth, a fifth and two fifths in the world where nobody follows, and each world's own share where a follower is planted. The three columns on the right take the planted gain from the rows before the follower, and [do not say what a real score would do](#counted-beside).

| Cut | Days | Error at 2 km | Nobody, a tenth | Nobody, a fifth | Nobody, two fifths | A tenth is there | A fifth is there | Two fifths are there |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 1.2 km | 22 | 0.68 | 2 | 88 | 345 | 0 | 0 | 0 |
| 1.2 km | 22 | 0.57 | 0 | 88 | 350 | 0 | 0 | 0 |
| 1.2 km | 22 | 0.81 | 2 | 89 | 322 | 0 | 0 | 0 |
| 1 km | 21 | 0.68 | 1 | 61 | 292 | 0 | 0 | 0 |
| 1 km | 21 | 0.57 | 1 | 68 | 326 | 0 | 0 | 0 |
| 1 km | 21 | 0.81 | 0 | 45 | 291 | 0 | 0 | 0 |

Two fifths is not in the gate. Where nobody follows it is called still excluded in 345 of 400 studies on the 22 days, which is over 320. That does not make the 22 days able to exclude it: with the gain taken from the rows a score has, two fifths that are there are called excluded in 80 of 400.

The same gate question with the 1.2 km days repeated, drawn error 0.68 m/s. The truth does not change when the days are copied. The counts do. The last column is the count a real score would give, from [beside.txt](beside.txt).

| Days | Nobody follows, a fifth still excluded | A fifth is there, still excluded, as the plan counts | Meets the gate of the plan | A fifth is there, still excluded, from the rows a score has |
| ---: | ---: | ---: | --- | ---: |
| 22 | 88 | 0 | no | 39 |
| 44 | 253 | 0 | no | 152 |
| 88 | 393 | 0 | yes | 354 |

So 88 days meet the gate only as the plan wrote it. By the count of the last column no number of days does: the first half of the gate gets better with more days and the second half gets worse.

On those 88 days a tenth is still called excluded in 12 of 400 studies when nobody follows. Every other cell is in [trial.txt](trial.txt).

## The gate

Fixed in the plan before the trial, and not moved. Under either count of its second half the gate is shut on the 22 days, because the first half fails (88 against 320). Stage C runs only if, at 1.2 km, one copy of the days, and 0.68 m/s, a fifth is still excluded in at least 320 of 400 studies when nobody follows, and in at most 40 of 400 when every whale closes a fifth. The trial ends with `GATE open no`. `near.py score` reads that line, prints `score refused: the gate is shut`, and writes nothing. The real near subset was not scored.

## Counted beside

*By the supervisor, after the trial, with [beside.py](beside.py). Output: [beside.txt](beside.txt). None of it moves the gate.*

**The count again.** Code that does not call `near.py` finds the same 3,353 test forecasts, 539 under 1.2 km on 22 days and 341 under 1 km on 21 days.

**Does the made-up world look like the real one?** The machinery of the trial was run on the whole test layout, 3,353 forecasts on 36 days with no range cut, where real numbers are published. With nobody following, the upper end of what a made-up companion adds is 3.5% in the middle study (1.0 to 6.3 in nine studies of ten). T-2331 found 3.9% on the real whales. The planted gain of a fifth is 3.3% in the middle study and of a tenth 2.0%; T-5544 has 3.0% and 2.5% on the development season. A fifth is called still excluded in 41 of 400 such studies, which agrees with the "cannot tell" of T-5544. So the made-up whales are of the right size where that can be checked.

**Is the gate shut because of how the rule is built?** The rule takes the planted gain from the same rows as the upper end, so both are drawn anew in each study. With the gain fixed at its expected value, 3.71%, and only the upper end drawn, a fifth is still excluded in 149 of 400 studies on the 22 days when nobody follows, and wrongly in 17 of 400 when a fifth is there. That is more than the 95 of the rule (with these draws; the trial has 88) and still far under 320. On 44 days it is 230, and on 88 days 335, with 7 and 13 wrong. The first half of the gate does not hang on that choice. A real score cannot fix the gain this way either: the expected value needs to know how alike companions are when nobody follows.

**Does the second half of the gate ask what a real score can ask?** No. A review of this page found it. In a made-up study the program keeps a copy of the rows from before the follower was added, and the plan takes the planted gain from that copy. On real rows there is no copy: `near.py score` takes the gain from the measured rows, follower or not. If whales already close a fifth, the rule then plants a second fifth on top and compares that with the upper end. The trial was run again on its own random numbers with the gain taken both ways; the plan's way gives the counts of [trial.txt](trial.txt) again, line for line.

Studies of 400 that call the share still excluded, 1.2 km, error 0.68 m/s. Each cell: as the plan counts, then from the rows a score has.

| Days | What is there | A tenth | A fifth | Two fifths |
| ---: | --- | ---: | ---: | ---: |
| 22 | nobody follows | 2, 2 | 88, 88 | 345, 345 |
| 22 | a tenth | 0, **0** | 0, 86 | 223, 312 |
| 22 | a fifth | 0, 1 | 0, **39** | 37, 263 |
| 22 | two fifths | 0, 0 | 0, 4 | 0, **80** |
| 44 | nobody follows | 0, 0 | 253, 253 | 399, 399 |
| 44 | a tenth | 0, **2** | 1, 210 | 366, 392 |
| 44 | a fifth | 0, 0 | 0, **152** | 132, 375 |
| 44 | two fifths | 0, 0 | 0, 14 | 0, **173** |
| 88 | nobody follows | 12, 12 | 393, 393 | 400, 400 |
| 88 | a tenth | 0, **14** | 12, 375 | 398, 400 |
| 88 | a fifth | 0, 5 | 0, **354** | 324, 400 |
| 88 | two fifths | 0, 0 | 0, 100 | 0, **361** |

Bold: the share that is there, called excluded. Where nobody follows the two counts are the same, so the 88 of 400 that shut the gate stand. Where a follower is there, the rule as a score applies it calls that follower excluded more often the more days there are: a fifth in 39, 152 and 354 of 400. This is the rule of T-5544 step 3 and of T-2331 rule 2, which plant on the rows they score. This page did not check what that does to their verdicts on real rows.

**One cell was seen early.** Before the program was committed, one cell (22 days, 1.2 km, error 0.68, nobody follows) was run once with another seed to time it, and it printed its count for a fifth. The plan and the gate were already committed, and no line of the program changed after it.

## What should come next

Not more days. First a rule whose planted gain does not depend on whether a follower is already in the rows, tried on made-up whales in both worlds: where nobody follows it has to exclude, and where a follower is there it must not. Then the count of days that such a rule needs. The 539 forecasts stay unscored until then. Two tags with a compass on whales that hunt together remain the other way.

*Note of 2 January 2027 ([T-5636](../follower-share/README.md), [#5636](https://github.com/DenisSergeevitch/whales2human/pull/5636)). Such a rule was tried: the share estimated directly, with nothing planted. It is not fooled by a follower in the rows, and its gate stayed shut: a fifth is excluded in 56 of 400 made-up studies where nobody follows on these 22 days, and in 203 of 400 on 88 copied days.*

## What this cannot show

"Excluded" here is an average tendency, over these forecasts, for the next two minutes of sideways speed to move toward the companion's last two, seen from one recorder, beside the whale's own last two. It is not a turn in one minute, and it does not say that one whale heard the other. Two whales each 1.2 km from the recorder are not known to be near each other: the cut is the companion's range. The distance between the whales was counted in the plan and not used. Shared prey or water can make companions alike. The world with no follower already shares a recording-level course, of the size of the development turned product. A shut gate says these 22 days cannot separate that world from a fifth of the true gap. It does not say whether whales follow.

The count from the rows a score has was made after the trial and after a review, so it is exploratory. It is on made-up whales with one size of likeness between companions who do not follow. It shows that the rule can exclude a follower who is there. It does not show how often that happened on real rows.

The made-up speeds are independent of the kept bearings. The course was fitted to the turned product the score multiplies, not to the raw same-minute correlation. The plan records both. Days between 44 and 88 were not tried. The 1 km cut decides nothing.

Before `score`, the commands do touch the real speeds of the test seasons in one way: they build the forecast rows with the windows of `forecast.py`, which are means of real speeds, turn the companion's value, and compare the rows one by one with those of `forecast.py`. No product of a companion's value with a whale's later value, no skill and no mean over forecasts is computed or printed. The plan's sentence that no speed is summed is too strong, and a dated note says so.

## How to repeat it

From the repository root:

```sh
python3 -I -B experiments/near-follower/near.py count
python3 -I -B experiments/near-follower/near.py check
python3 -I -B experiments/near-follower/near.py trial
python3 -I -B experiments/near-follower/near.py score
python3 -I -B experiments/near-follower/test_near.py
python3 -I -B experiments/near-follower/beside.py | diff experiments/near-follower/beside.txt -
```

`count` took 0.2 seconds and writes 11 lines. `check` took 0.6 seconds and writes 7 lines, each ending in `PASS`. `trial` took 85 seconds and writes 298 lines, ending with `GATE open no` and `DAYS layout 4 days 88 ... meets yes`. It makes the count and the checks again first and refuses to run if one fails, and so does `score`. `score` prints one line and exits with status 2. The tests are 14 cases on made-up numbers and do not read the gzip tables. `beside.py` takes about five minutes. One process. No package install.

*Note of 2 January 2027: a second program, written from the plans with `near.py` closed, has since reached the counts of forecasts and the truths of this trial exactly, and its verdict counts within a band fixed in advance ([T-5641](../near-follower-second/README.md), [#5641](https://github.com/DenisSergeevitch/whales2human/pull/5641)).* No second program ran this trial at the time: `beside.py` counts the forecasts by its own code, and calls the functions of `near.py` for everything else. The checks call the same formulas as [forecast.py](../forecast/forecast.py) and [score.py](../true-gap/score.py) and compare them with the published lines. [test_near.py](test_near.py) checks the arithmetic on made-up numbers.

## Credits

T-2331, the forecast and its rule, is the work of @abarsegov. T-5544, the bearing error and the true-gap rule, is the work of @rashevskiivv. Click lists and minute tables are the work of @lemonleks. The recordings are the ADEON bottom-lander archive, University of New Hampshire, JASCO Applied Sciences and NOAA NCEI. This study reads the committed forecast tables and those two programs. It reads no sound and no click list.
