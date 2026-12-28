# Are sperm whales rarer after pilot whales have passed, in the Atlantic too?

Plan of 25 December 2026, @NikitaZhidkov with Claude Code (Claude Opus 5.6). Pushed before the score.

## Question

This project asks whether one whale's sound changes what another does next. Two *kinds* of whales are easy to tell apart by their clicks, so they make a clean first case. Pilot whales are said to harass sperm whales. [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) asked whether sperm whales click less in the two hours after pilot whales have passed a recorder in the Gulf of Mexico. Its planned answer was "no" to a loss of a quarter. But 12% was missing (3 to 22%), and it could not say whether that was real.

**Test.** The same rule, unchanged, on recorders in another sea: does a loss of about 12% show up again?

## Closest results

- **T-2752** (Gulf, one recorder, 122 visits): loss 12.4% (3.0 to 22.0). Not safely larger than its control with time turned round (difference 9.4%, 90% range −3.6 to 21.8). A reviewer's check there raised a doubt: after visits that found *no* sperm whale before, there were more than usual, and with all visits together the loss is 1% (−11 to 13).
- **[T-2760](https://github.com/DenisSergeevitch/whales2human/pull/2760)** used the table we use now. While dolphins or pilot whales click, about three in ten sperm whale entries go missing, probably by a fault of the program. Minutes later they are back.
- A sister study asks about goose-beaked whales after pilot whales at one of these recorders. It is running and is not scored here.
- In print: [Weller and others 1996](https://doi.org/10.1111/j.1748-7692.1996.tb00071.x) watched pilot whales harass sperm whales in the Gulf, which fell silent after the pilot whales had left. [Fernández and others 2022](https://aquaticmammalsjournal.org/wp-content/uploads/2022/11/48-6-fernandez.pdf) saw another case, off Mexico. The makers of our table [describe](https://doi.org/10.3354/meps14396) how kinds part by season, hour and place. A search with two engines found no test of the hours around a visit.

## Data

Cohen, Frasier, Baumann-Pickering and Hildebrand 2023, [Zenodo 10017459](https://zenodo.org/records/10017459), CC0, a copy of [Dryad D1WS32](https://doi.org/10.6076/D1WS32). Clicks of each kind in every 5 minutes at 11 recorders along the United States east coast, 1 May 2016 to 30 April 2019. Checksums: [inputs.sha256](inputs.sha256). T-2752 used none of it: other sea, other recorders, other sorting program.

**The name "pilot whale" is probable, not proven.** The [authors](https://doi.org/10.1371/journal.pone.0264988) gave it to one click type after sightings, places and seasons. It means the short-finned pilot whale. In the north the long-finned kind is common, and its clicks may be in this type or in another one.

## What was already seen

- Counts of structure, and how often each kind is heard at each recorder.
- **From T-2760, on this table:** all dolphins and pilot whales pooled, sperm whales are 1.5% *more* common 10 to 60 minutes after a visit than before it (range 4% more to 1% less). Pilot whales alone were not shown to us. Its visits and comparison differ from ours, but this makes a large loss less likely.
- How the rule behaves when the visitors' tables are moved by many days (below).
- **Nothing about sperm whales after or before real pilot whale visits.**

## Counts before the score

[results/count.txt](results/count.txt). A scout had counted 1,745 arrivals of pilot whales with sperm whales in at least 3 of the 12 pieces before, by a simpler rule. We count 1,744.

| | Pilot whales |
| --- | ---: |
| Visits at 11 recorders | 8,029 |
| One piece only | 2,203 |
| 6 hours or longer | 1,174 |
| **Visits left** | **4,652** |
| Before or after not recorded | 2 |
| No sperm whale in the 2 hours before | 3,296 |
| Too few comparison days | 431 |
| **Scored** | **923**, on 583 days in 154 weeks |

Mirror: 897. By recorder, north to south: 177, 99, 116, 99, 98, 162, 142, then 17, 2, 4, 7. The seven northern ones carry the result. The claim is about visits that find sperm whales clicking: 1,354 of 4,650 (29%).

## The rule of T-2752, copied

- **Piece.** 5 minutes. A kind is heard if its count is above 0.
- **Visit.** Pieces with pilot whale clicks, with no gap of more than 36 pieces (3 h) between neighbours. At least 2 such pieces, fewer than 72 from first to last.
- **Before.** For each of the two hours before the first pilot whale click: no piece with sperm whale clicks, up to half, or more than half. Visits with none in both hours are not in the main score.
- **After.** Share of pieces with sperm whale clicks among the 24 pieces from the 4th to the 27th after the last pilot whale piece (15 to 135 minutes). Before and after, at least three quarters must be recorded.
- **Comparison.** Times in the same deployment of the recorder, 2 to 30 days away, within an hour of the same time of day in steps of 10 minutes, no pilot whale from 3 h before to 3 h after, the same class in both hours before. The time after starts as late as after the real visit. Every such time counts the same. If they fall on fewer than 5 days, the class of the last hour alone is used, still with a sperm whale in the two hours. If still fewer, the visit is left out.
- **Missing share.** 1 − (sum of the shares after visits) / (sum expected).
- **Mirror.** The same with time turned round: visits with sperm whales in the two hours after, looking back 15 to 135 minutes before the first pilot whale click.
- **Range.** Whole calendar weeks drawn again 4,000 times, all recorders of a week together. So one group passing several recorders does not count as several weeks.

## Choices this table forced, all made without the answer

| T-2752 | Here | Why |
| --- | --- | --- |
| One recorder | All 11, visits added up | No choosing of recorders. One more condition: no single recorder may carry the result |
| At least 299 of 300 seconds kept | The piece has a number | The table gives no seconds |
| Deployments named in the files | A new one after a hole of 20 minutes or more, and at Norfolk 2 June 2018 16:15, Hatteras 14 December 2018 14:40, Blake Plateau 28 June 2018 13:10, Jacksonville 25 June 2017 19:25 | [Table 1](https://doi.org/10.1371/journal.pone.0264988) lists these four changes without a hole in our table |
| Dolphin clicks taken out before | **Left in**, with a check that cuts them | See below |
| "Many clicks": above the median visit | Above the median visit *of the same recorder* | Else it would compare recorders |
| Small dolphins as other visitors | Common dolphins and Risso's dolphins, only visits without pilot whales within 3 h | The kinds listed here. In T-2752 pilot whales were not excluded |

**Dolphins that hide sperm whales.** Dolphins are heard in 20% of the pieces we score after pilot whales and in 21% at the comparison times. So both sides lose alike. In made-up sets where every visitor hides 31% or even 60% of the sperm whale pieces, the mean result moves by less than one point. Leaving pieces with visitors out (at least half must remain) keeps 668 visits and gives a wider scatter. That is why the rule stays as it was and the cut is a check.

## Answers

**First word: the rule of T-2752 as it stands.** "Fewer" if the 95% range is above 0, the share is at least .10, the 5% point of loss minus mirror is above 0 and the loss stays at .05 or more without any one deployment. "More" is the same on the other side. "No change by a quarter" if the range lies between −.25 and +.25. Else "undecided".

**Second word, the main answer: does the Gulf's 12% repeat?** Checked in this order.

| Answer | Condition |
| --- | --- |
| **Repeats** | the 95% range is above 0, the 5% point of loss minus mirror is above 0, at least .05 is left without any one deployment and without any one recorder, the loss is above 0 when visits without sperm whales before are added, and with visitor pieces cut at least half of it is left |
| **Does not repeat** | the 95% range ends below .124, the Gulf's loss, and the 95% range of the mirror does not lie wholly below 0. Else shared good days could hide a loss |
| **Cannot tell** | otherwise |

"Does not repeat" speaks against a loss as large as the Gulf's best estimate, not against every small loss. If the result "repeats" with a range that ends below .124, we say "repeats, but smaller".

The planned answer in the Gulf was "no". So a "repeats" here would be a first clear sign from a larger second try, not a confirmation. The hint that we test was found *after* the Gulf score.

**Second line: both seas together.** Each loss weighted by 1 / squared error, taken from the ranges. The same for loss minus mirror, and the difference between the seas. The Gulf number is part of why we look at all, so this line leans towards a loss. It does not change the answer.

**Two leads from T-2752's later checks**, each with its own word ("repeats" if its 95% range is above 0, "does not repeat" if the range ends below the Gulf's value, else "cannot tell"). They do not change the answer.

1. Loss in *number of clicks*: 32% in the Gulf.
2. Loss after visits with many pilot whale clicks minus loss after those with few: 19 points.

And as numbers: single hours up to 6 h, visits without sperm whales before, each recorder and deployment, common dolphins and Risso's dolphins, the place of the result among all shifted tables. **If the answer is "repeats"**, the difference to common dolphins tells how to read it: only a loss clearly larger than after common dolphins (5% point above 0) speaks for the pilot whales as such. And it is not called a reaction if the loss is gone from 60 to 120 minutes after (then hidden clicks could make it), or if the mirror lies clearly below 0 (then pilot whales may simply come as sperm whales fade).

## Rivals

| | What it predicts | What tells it apart |
| --- | --- | --- |
| Sperm whales fall silent or leave because of pilot whales | loss after, not before | |
| Visitors' clicks hide sperm whales | loss during, none 15 minutes later | scored only after the last pilot whale click; check with pieces cut |
| Shared season, hour or food, slowly changing | loss before and after alike | mirror |
| The two hours before say less at real visits than at comparison times | loss with sperm whales before, gain without | all visits together |
| One place or one recorder | loss gone without it | leave-one-out |
| Pilot whales come just as sperm whales fade | loss after, the opposite before | **not told apart by the rule**. A clearly negative mirror would show it |
| Pilot whales' clicks hide sperm whales for longer than we think | loss in the first hour only | **not told apart by the rule**. The second hour would show it |

## What could this study detect? Can it be fooled?

[results/trials.txt](results/trials.txt), seed 41. In each made-up set the visitors' tables of all recorders are moved together by 14 to 1,081 whole days, with the season kept to 45 days. Visits keep their clusters, lengths, hours, company and neighbours, but have no link with the sperm whales. The first row holds all 246 such shifts, the others 120. Then something is planted.

| Planted | Repeats | Does not repeat | Cannot tell | T-2752: fewer | more | no | undecided | Loss found | Mirror | Visits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **Nothing** | 0.03 | 0.82 | 0.15 | 0.01 | 0.00 | 0.99 | 0.00 | +0.009 | +0.006 | 836 |
| **12% of visits silence all** | 0.64 | 0.02 | 0.34 | 0.58 | 0.00 | 0.42 | 0.00 | +0.125 | +0.013 | 830 |
| 6% of visits silence all | 0.20 | 0.33 | 0.47 | 0.12 | 0.00 | 0.88 | 0.00 | +0.066 | +0.011 | 832 |
| 18% of visits silence all | 0.90 | 0.00 | 0.10 | 0.90 | 0.00 | 0.10 | 0.00 | +0.185 | +0.015 | 829 |
| 25% of visits silence all | 0.98 | 0.00 | 0.02 | 0.98 | 0.00 | 0.01 | 0.01 | +0.256 | +0.017 | 828 |
| 30% of visits silence all, back after 1 h | 0.87 | 0.01 | 0.12 | 0.76 | 0.00 | 0.24 | 0.00 | +0.125 | -0.153 | 833 |
| 12% of visits bring sperm whales that click on | 0.00 | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | -0.322 | +0.151 | 876 |
| Any visitor hides 31% of the pieces it clicks in | 0.03 | 0.83 | 0.14 | 0.01 | 0.00 | 0.99 | 0.00 | +0.003 | +0.007 | 819 |
| Any visitor hides 60% of them | 0.03 | 0.82 | 0.16 | 0.03 | 0.02 | 0.96 | 0.00 | +0.000 | +0.006 | 799 |
| Pilot whales hide all, until 30 min after | 0.97 | 0.00 | 0.03 | 0.88 | 0.00 | 0.12 | 0.00 | +0.140 | -0.374 | 833 |
| Pilot whales come on days with few sperm whales | 0.06 | 0.00 | 0.94 | 0.06 | 0.00 | 0.00 | 0.94 | +0.409 | +0.403 | 366 |
| Pilot whales come on days with many | 0.00 | 0.07 | 0.93 | 0.00 | 0.11 | 0.47 | 0.42 | -0.164 | -0.152 | 793 |
| Pilot whales come as sperm whales fade over 6 h | 1.00 | 0.00 | 0.00 | 1.00 | 0.00 | 0.00 | 0.00 | +0.377 | -0.487 | 673 |
| Sperm whale clicks taken for pilot whales | 0.00 | 0.07 | 0.93 | 0.00 | 0.07 | 0.48 | 0.44 | -0.160 | -0.156 | 735 |
| 20% of visits: hidden before and after alike | 0.02 | 0.68 | 0.31 | 0.02 | 0.02 | 0.97 | 0.00 | +0.012 | +0.015 | 664 |
| 30% of visits: the 2 h before belong to another day | 0.11 | 0.05 | 0.84 | 0.12 | 0.00 | 0.86 | 0.02 | +0.104 | +0.091 | 837 |
| Hatteras alone: 60% of visits silence all | 0.15 | 0.06 | 0.79 | 0.38 | 0.00 | 0.62 | 0.00 | +0.113 | +0.010 | 830 |

- **Nothing planted:** a false "repeats" in 3 of 100 sets, "does not repeat" in 82.
- **A loss of 12%**, the Gulf's size: "repeats" in 64 of 100 sets, a wrong "does not repeat" in 2, "cannot tell" in 34. Of a loss half as large, 20 of 100 read "repeats" and 33 "does not repeat".
- **Two weak spots.** If pilot whales come just as sperm whales fade over six hours, or if hidden clicks go on for 30 minutes after the last pilot whale click, the rule says "repeats" nearly every time. In both cases the mirror is far below 0. That is why a "repeats" with such a mirror will not be called a reaction.
- **Drawn weeks give the right width.** With nothing planted the result scatters by .041 from shift to shift, and drawn weeks give .040. For loss minus mirror it is .059 against .055, so that condition is a little too easy.

**One change after a first round of trials.** The condition on the mirror in "does not repeat" was missing there. Pilot whales that come on days with many sperm whales then gave "does not repeat" in all of 150 sets, whatever else happened. The table is from the final program.

## What it cannot show

- That a certain sperm whale heard or met the pilot whales. Nobody listened to the sound for this. The same team counts sperm whales out to about 35 km and dolphins, pilot whales among them, out to about 5 km ([T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752)). So most sperm whales we count may never have been near, and a reaction of those that were is thinned out.
- Whether sperm whales fell silent or swam away, or what happens while the pilot whales click.
- Which pilot whale it was.
- Anything about sperm whales reacting to each other.

No part of the table is held back: with half of the visits the test could not find 12%.

## Commands

Python with NumPy, one processor.

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
T=folder_with_the_csv_files
python3 -I atlantic.py $T count
python3 -I atlantic.py $T trials 120 41
python3 -I atlantic.py $T score
```
