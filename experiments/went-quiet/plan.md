# Would our recorder rules notice sperm whales that are known to have gone quiet?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before any sound of September 2015 or September 2016 was run through the program.

**One exercise cannot prove a rule good. It can only show whether a rule is blind.**

## Question

Several pages here say that sperm whales did not go quiet after a ship, after pilot whales or after a gale. Are the whales calm, or is the rule blind? So far nobody here has run these rules on *sperm whales* that are *known* to have fallen quiet. There is such a case.

In September 2016 a naval exercise used sonar off Nova Scotia for eight days. [Stanistreet and others 2022](https://doi.org/10.1038/s41598-022-05930-4) heard sperm whales in far fewer hours a day on a sea floor recorder during those days. **That loss is their finding, not ours.** We ask: do four rules of this project, run on the sound of the same recorder, see it? And does a sharper rule?

## Closest results

- **The paper itself.** Its test compares the eight days with the eight before and with the same dates of 2015. We share the recorder and the dates. We use other recordings (the long ones at 8 kHz, the paper the short ones at 250 kHz) and another finder.
- [T-2797](https://github.com/DenisSergeevitch/whales2human/pull/2797): narwhals near a ship. One of four rules saw the loss. The rules ask for a whale that is active just before, and there were few. [T-2822](https://github.com/DenisSergeevitch/whales2human/pull/2822): porpoises and dolphins. Three of four saw it, with 89 to 252 visits. [T-2794](https://github.com/DenisSergeevitch/whales2human/pull/2794): porpoises and ships. The yardstick failed, because the plan misread how large the published loss was for one event. All three are open pull requests.
- [T-2798](https://github.com/DenisSergeevitch/whales2human/pull/2798) (open) moved the arrivals to dates when nobody came. We do the same.
- With tagged sperm whales and sonar no rule here has passed: [T-89](../../theories/failed/positive-control.md), [T-478](../../theories/failed/sonar-rate.md), [T-1417](../../theories/failed/continuous-pos-control.md).
- [T-2184](../../theories/current/air-gun-beat.md) and [T-2565](../../discoveries/air-guns.md) used other stations of the same network for air guns, not this one.
- A [US Navy report](https://lenthomas.org/papers/CharifHDR2015.pdf) of 2015 models sperm whale clicks before, during and after exercises off Florida and North Carolina (we read extracts only). A search with two engines found no second study of this station and no test of methods on it.

## How large should the loss be? Read from the paper before the score

| Per | Published | So we expect |
| --- | --- | --- |
| **Eight days** | whales in 83% of the hours on 5 to 12 September, 9% on 13 to 20, 26% on 21 to 28 (read from figure 6). In 2015: 62, 64 and 38% | about 85 to 90% missing against either comparison |
| **Hour** | no whale for 148 hours in a row, "Sep 14 to 20". The next longest gap was 41 h shorter by the text | all or nothing: whales on the 13th and for some hours of the 20th, none between |
| **Bout of sonar** | 11 bouts by our count below. The silence begins on the 14th between 0:00 and 20:00, since it ends on the 20th | **only the 2 to 4 bouts before the silence, and perhaps the last one, can find a whale that was clicking before.** The other 6 to 8 begin in silence |

The last line is the heart of the matter. Three of our rules score a bout only if whales clicked just before it. After the first day there is nobody left to fall silent.

## Data

- **Sound:** [ESRF recordings](../../SOURCES.md#s2184e-esrf-recordings-off-eastern-canada), JASCO Applied Sciences, [doi 10.25921/sbnr-8505](https://doi.org/10.25921/sbnr-8505), station 5 (42.548 N, 62.176 W, about 2,000 m), 19 August 2015 to 8 July 2017. Every 20 minutes 11 min 18 s at 8 kHz, then 64 s at 250 kHz, universal time. We read the first 360,000 bytes (23 to 30 s) of each of the long recordings, 49,600 in all, about 18 GB, and keep no sound. The archive asks for a citation and names no licence. So we link it and publish counts only.
- **Sound levels:** [doi 10.25921/hkvj-6k95](https://doi.org/10.25921/hkvj-6k95), the two files of station 5 at 250 kHz. SHA-256 `786d80c1…ba8ddc` (first year) and `9adf2b6e…a88c25`.
- **The owners' daily list of sperm whales:** [doi 10.25921/34f1-fh74](https://doi.org/10.25921/34f1-fh74), SHA-256 `7a467338…b103d`. It says 1 or NA, never 0. NA can mean "none" or "not looked at".
- Full checksums: [inputs.sha256](inputs.sha256).

## What was already seen

- **The published outcome,** with its figures 2, 6 and 7. So we know that hours with whales fall. We do not know what our rules print.
- When the sonar was heard, from the sound levels.
- Our finder's result on all months but the two Septembers, and the trials below, which use them.
- **Not looked at:** any sound of the two Septembers. The owners' list for them was kept out of the program's output.

## The finder

[finder.py](finder.py). Is a sperm whale clicking in the first 22 seconds of a recording?

- **Click.** Band above 2 kHz, loudness every 2 ms. Background: median of 0.2 s, then the median over 2.2 s. A click is a peak 8 dB or more over it, with none louder within 50 ms. Seconds 0.5 to 22.5 are used.
- **Steady row.** Clicks 0.4 to 1.6 s apart, each interval within a tenth of the one before, neighbours within 8 dB of each other. The longest such row counts.
- **Whale heard.** The row has at least 5 clicks, and more than clicks strewn at random in the same number reach in 1 of 100 tries. With more than 280 clicks the loudest 280 are used.
- These numbers were set on 56 whole recordings and 8 days outside August to October, but for the length. 22 s is a matter of traffic: reading more would have meant fewer dates. On those 8 days 22 s find 54% of the recordings in which 60 s find a whale. With the click times shaken by up to 0.4 s, 1.4% of the recordings still "held a whale".

**Against the owners' daily list** ([results/finder.txt](results/finder.txt), both Septembers left out):

| Recordings with a whale on a day, of 72 | Days with 1 in the list (470) | Days with NA (159) |
| --- | ---: | ---: |
| 1 or more | 81% | 13% |
| 2 or more | 71% | 5% |
| 4 or more | 62% | 1% |

A day with 1 has more such recordings than a day with NA in 88% of all pairs. The missed days lie mostly in winter, when whales are heard in about one hour a day. In August 2016 we find whales in 13.5 hours a day. The paper's figure shows about 20. So the finder misses faint and passing whales and seldom invents one. We had set no number in advance for "good enough". We go on because few whales are invented and the months of the exercise are rich in whales.

**Planted whales** ([results/plant.txt](results/plant.txt)): real clicks of one loud whale, laid as a steady row over 150 recordings without whales. Share found:

| Clicks over the background | 6 dB | 8 dB | 10 dB | 12 dB | 15 dB | 20 dB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| as recorded, noisy or quiet | .07 | .17 | .38 | .78 | .99 | .99 |
| the noisier half | .12 | .19 | .37 | .76 | .99 | .99 |
| with made-up sonar over it, 10 to 40 dB loud | .04 | .12 | .41 | .73 | .98 | .93 |
| nothing planted, with or without sonar | .00 | | | | | |

So clicks of 12 dB and more are found even between pings. The made-up sonar follows the paper's table 2. Real sonar is tried after the plan. Ships were not told apart from other noise: the noisier half stands for them.

## The table

A recording stands for its 20 minutes. So every 5-minute bin, the unit of three of the rules, holds the clicks of its recording, or 0 if no whale was heard. All constants of the rules stay as they are.

**Sonar.** A 20-minute piece has sonar if, in the 64 s at 250 kHz, a third-octave band from 2.5 to 8 kHz stands 6 dB over both bands two steps away, on the eight days of the paper. That gives 104 pieces in 11 bouts (3 hours without sonar part two bouts). By the same measure 8 pieces on other days of the two years stand out and are ignored.

| Bout, September 2016 | Hours | Pieces with sonar | Hours of quiet before |
| --- | ---: | ---: | ---: |
| 13th 05:55 | 0.7 | 2 | |
| 13th 14:15 | 7.7 | 13 | 7.7 |
| 14th 02:15 | 0.3 | 1 | 4.3 |
| 14th 11:55 | 7.0 | 20 | 9.3 |
| 15th 16:35 | 1.0 | 3 | 21.7 |
| 16th 12:35 | 2.3 | 7 | 19.0 |
| 17th 06:15 | 0.3 | 1 | 15.3 |
| 17th 12:55 | 8.0 | 14 | 6.3 |
| 18th 03:55 | 10.3 | 18 | 7.0 |
| 19th 12:55 | 10.0 | 23 | 22.7 |
| 20th 19:15 | 3.3 | 2 | 20.3 |

**Weak point:** this finds loud sonar only, in 49 clock hours. The authors listened and found 70. They have most sonar on 20 September (16 h by their figure 2), we have 2 h. A second reading from 3 dB on (123 pieces) is reported.

## The rules

Programs as committed: `ships.py` 5309d7d58, `arrivals.py` 0cbf79c8c, `boats.py` 66bf77928, `gale.py` 90c942839. [quiet.py](quiet.py) checks their SHA-256.

| Rule | Sonar plays | Scored | Its word for a loss |
| --- | --- | --- | --- |
| [T-2706](https://github.com/DenisSergeevitch/whales2human/pull/2706) | the ship. Loudest piece of a bout = closest approach | clicks 45 to 105 min after | yes |
| [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) | the pilot whales. A bout of at most 6 h = a visit | bins with whales 15 to 135 min after the bout | fewer |
| [T-2757](https://github.com/DenisSergeevitch/whales2human/pull/2757) | the boat. First hour with sonar after 4 without | minutes with whales in the next 4 hours | yes; fewer, perhaps hidden |
| [T-2774](https://github.com/DenisSergeevitch/whales2human/pull/2774) | the gale. Hours of sonar up to 24 h apart = one gale | bins with whales in the 72 h after the whole exercise | the four kinds of "fewer" |
| **Block, the sharper one** | the whole exercise is one event | bins with whales from the first to the last sonar, pieces with sonar left out | loss |

**What had to change, because there is one exercise at one recorder:**

- The first three draw weeks again and ask that the loss stays without any one recorder, deployment or month. With one exercise that can never be met, so as written they **could not say yes to any single exercise.** Here the day takes the place of the week, the recorder, the deployment and the month.
- In T-2774 the same condition is empty with one recorder, and its range comes from moving the whale record against the calendar, as it already does.
- Nothing else.

**The block rule** follows what T-2797 and T-2794 advise after their scores: do not ask for a whale just before, score the hours *with* the source, compare with days without it. On T-2797's narwhals such a count found 93% missing, and none of 1,000 moved records as much. It was fixed before any sperm whale of this station was scored, apart from the finder's tests.

- Expected: share of bins with whales at the same time of day (1 hour either way), 2 to 30 days before the first or after the last sonar, outside the exercise and the 72 hours after it.
- *Loss*: at least a quarter missing, and at most 1 in 20 moved blocks misses as much. *No loss of a quarter*: less is missing, and 95% of moved blocks stay under a quarter. Else, or with a usual share under 10%, *undecided*.

**Moved dates.** The whole pattern of eight days is moved by whole days, at least 16 days off, to every date with three recorded days on either side. 589 dates allow it. On **122** of them whales are common enough to be missed (usual share of 20% or more of the bins). They lie in June to August 2016, October to November 2016 and June 2017, and share few days: about 15 separate spans of eight days. The figures below are for these 122. The real exercise stays in the calendar and never serves as a usual day.

## Would they see it? Trials before the score

[results/trials.txt](results/trials.txt). The sonar pattern on every moved date, the whales as recorded, September of both years blanked. Then clicks are taken away as in the table. "148 h": nothing for 148 hours from a random moment 18 to 38 hours after the first sonar, as published.

Share of the 122 dates on which a rule prints a loss:

| Planted | T-2706 ship | T-2752 visitor | T-2757 boat | T-2774 gale | Block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nothing | .07 | .06 | .03 | .00 | .05 |
| Sonar only hides clicks while it lasts | .07 | .06 | .19 | .00 | .05 |
| **148 h of silence, as published** | **.11** | **.07** | **.07** | **.00** | **.97** |
| the same, then 6 in 10 pieces gone until 28 September | .10 | .10 | .10 | .00 | .95 |
| 148 h from the first sonar on | .10 | .09 | .07 | .00 | .98 |
| 148 h from 24 h *before* the first sonar on | .10 | .00 | .03 | .00 | .69 |
| Silent in each bout and 6 h after it, else as usual | .00 | .00 | .00 | .00 | .43 |
| Half of all pieces gone, first to last sonar | .04 | .06 | .14 | .00 | .39 |
| Bouts scored of 11, nothing planted / 148 h of silence | 5.9 / 2.3 | 3.7 / 1.7 | 5.9 / 2.3 | | |
| A "no" with 148 h of silence | .11 | .08 | .21 | .01 | .00 |

**By this, all four rules are blind to the published loss.** They print a loss hardly more often than with nothing planted. So the trials already answer most of the question. The real exercise can only agree or surprise. Why they are blind:

1. **Few bouts count.** With whales gone for days, 2 of 11 bouts find one just before.
2. **Total silence never counts as a loss.** T-2706, T-2752 and T-2757 ask that more is missing after the source than before it (the "mirror"). The mirror needs events *with* whales afterwards. If every whale falls silent every time, there are none, the comparison is empty, and the answer is "undecided" with 100% missing.
3. **T-2774 takes one exercise for one gale,** and the scatter of one gale is 81 points. Even a complete loss lies within it. It also looks only at the time *after*.

**Is it only that there is one exercise?** [results/more.txt](results/more.txt): 4 or 8 exercises in one table, 60 sets a row, same rich months, so the sets overlap much.

| Loss printed with 8 exercises (88 bouts) | T-2706 | T-2752 | T-2757 | T-2774 | Block |
| --- | ---: | ---: | ---: | ---: | ---: |
| Nothing planted | .08 | .03 | .00 | .00 | .02 |
| 148 h of silence each | .05 | .07 | .02 | .00 | 1.00 |
| Silent in each bout and 6 h after it | .00 | .00 | .00 | .00 | 1.00 |
| Half of all pieces gone | .12 | .02 | .15 | .00 | 1.00 |

No. More exercises do not help the four rules.

## What the answers mean

**Step 1. Is the loss in our table?** At least half must be missing from the first to the last sonar by the block rule's count. If not, our finder does not repeat the published loss, and nothing is said about the rules.

**Step 2. For each rule,** first match counts:

| Reading | Condition |
| --- | --- |
| **sees it** | it prints its word for a loss for September 2016, and prints one on at most 5% of moved dates |
| **misses it** | it prints a "no" |
| **cannot tell** | anything else: undecided, nothing scored, or a word that it often prints without sonar |
| **blind by design** (beside the reading) | with the published silence planted on moved dates it prints a loss on fewer than one date in five |

**In one word:** "all see it", "some do", or "none of the four" sees it. The block rule stands apart and does not count among the four.

**My forecast,** from the trials: the block rule prints *loss*, with 80 to 95% missing. The four others print "undecided" or score nothing: "none of the four".

**Also reported, without a verdict:** the same eight days of 2015; the pieces with sonar taken as not recorded; sonar from 3 dB on; hours a day with whales beside the published ones; real clicks planted into the recordings with sonar, by loudness.

## Rivals

| Rival | What separates it |
| --- | --- |
| Sonar hides clicks or fools the finder | the block rule leaves pieces with sonar out. Clicks are planted into sonar pieces. World "sonar only hides" in the trials |
| Whales come and go for days anyway | moved dates |
| September is a poor month | the same dates of 2015 |
| The whales left before the sonar | world "from 24 h before" in the trials. The rules cannot tell it apart, only the days show it |

## What it cannot show

- That a rule is good. One exercise, one recorder.
- Why the whales were not heard: silent or gone. Nor that the sonar did it. The authors say so too.
- How the rules do on a short or weak reaction. The trials say something about that, the exercise does not.
- Anything about ships or pilot whales.

## Commands

Python 3 with NumPy and SciPy, and ffmpeg. One processor. Reading the sound takes about an hour and a half, the trials about ten minutes each.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
mkdir rules
git show 5309d7d58:experiments/ship-passes/ships.py > rules/ships.py
git show 0cbf79c8c:experiments/pilot-whale-visits/arrivals.py > rules/arrivals.py
git show 66bf77928:experiments/boat-starts/boats.py > rules/boats.py
git show 90c942839:experiments/gale-leave/gale.py > rules/gale.py
python3 -I finder.py list names.json
python3 -I finder.py fetch names.json days.txt out.npz 12      # days.txt: 201606 or 20160615, a line each
python3 -I finder.py table heard.csv *.npz
python3 -I quiet.py heard.csv LEVELS rules count
python3 -I finder.py days heard.csv ESRF_stn5_SpermWhale_Presence.csv
python3 -I finder.py plant names.json stamps.txt 20161122T071509 5          # and once more with: sonar
python3 -I quiet.py heard.csv LEVELS rules trials 1
python3 -I quiet.py heard.csv LEVELS rules more 60 2
python3 -I quiet.py heard.csv LEVELS rules score               # after the plan, with the two Septembers
```

## Notes after the score, 25 December 2026

The text above was not changed. The two Septembers were read after the plan was public (a192d9dbd), the score was run once with the programs of that commit. Answer: none of the four, the block rule prints *loss*. [Result page](../../theories/current/went-quiet.md).

- `heard.csv` with both Septembers: 49,650 recordings, SHA-256 `59ece712bd88edb67a5e333f572c84eb97a1cdd9f204f1356b60327279909bc3`. One of the 49,651 recordings, the test of 29 July 2015, was not read.
- With both Septembers in the table 167 moved dates are rich in whales, not 122. The score uses those.
- Real clicks in the 104 recordings with sonar: [results/plant_real.txt](results/plant_real.txt), from [results/stamps_sonar.txt](results/stamps_sonar.txt).
- **Chosen after the score:** everything in [after.py](after.py), and [check.py](check.py), the second count.

```sh
python3 -I finder.py plant names.json results/stamps_sonar.txt 20161122T071509 5
python3 -I after.py heard.csv LEVELS rules
python3 -I check.py CLICKS heard.csv LEVELS          # CLICKS: folder with 201609.npz and 201610.npz, one month a file
```

**After the review, 25 December 2026.** A second agent rebuilt the finder from the text above and got other counts. Two steps of `finder.py` were missing in "Whale heard":

- The number of clicks is rounded *up* to the next of 4, 6, 8, 10, 13, 16, 20, 25, 30, 40, 50, 65, 80, 100, 130, 170, 220 and 280 before the row is compared with random clicks.
- The row must be a *whole* click longer than the 99% point of 300 random tries at that number. Who draws a line between the points and asks only for "more", as the reviewer did, is less strict.

| | With both steps, as scored | By the plan's words |
| --- | ---: | ---: |
| Recordings with a whale, of 49,650 | 6,367 | 8,247 |
| Moved dates rich in whales | 167 | 220 |
| Missing from the first to the last sonar | 90.1% | 89.7% |

The bullet "the owners' list" under Data needs a warning: for 13 to 20 September 2016 it says 1 on every day, against the paper and the sound. And reason 1 under "Why they are blind" is only half of it: with nothing planted 5.9, 3.7 and 5.9 of 11 bouts count, as the table above shows.

The first upload of `results/review_trial.txt` stopped after eight lines. A new run gave the same eight lines and the nine that were missing.

```sh
python3 -I review_check.py CLICKS LEVELS ESRF_stn5_SpermWhale_Presence.csv
python3 -I review_trial.py heard.csv LEVELS rules
python3 -I review_listen.py finder.py names.json heard.csv 6 ESRF_stn5_SpermWhale_Presence.csv go     # streams 1.1 GB of sound
python3 -I review_day13.py finder.py names.json                                                       # streams about 0.7 GB
```

**The scored table, added on 25 December 2026** at the request of @DenisSergeevitch: [heard.csv.gz](heard.csv.gz), 49,650 rows, one for each recording: start, whale heard (0 or 1), clicks in the 22 seconds, background in dB. These are our own measurements, no sound. Unpacked it has the SHA-256 given above, now also pinned in [inputs.sha256](inputs.sha256). Without the rows of September 2015 and September 2016 it is the table that was used before the plan, also pinned there.
