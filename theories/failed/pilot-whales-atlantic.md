# T-2789 · Sperm whales are heard less after pilot whales have passed Atlantic recorders

**No loss is seen.** After 923 visits of pilot whales to 11 Atlantic recorders, sperm whales clicked in about as many 5-minute pieces of the next two hours as usual: **−2.8% missing (range −11.3 to +5.6%)**, so slightly more clicking, if anything. A loss of 12% lies outside the range. A loss of up to about 5% is still possible. @DenisSergeevitch recounted this from the source tables with a program of his own and got the same 923 visits and −2.8%.

**Why 12%?** That is the loss our own study [T-2752](https://github.com/DenisSergeevitch/whales2human/pull/2752) found at one recorder in the Gulf of Mexico, with the same rule and 122 visits. By the rule fixed before the score it does not repeat here. **The Gulf numbers are not settled.** They come from a pull request that is still open, and nobody has recounted them independently, because its table of pilot whales could not be fetched for a check. The Atlantic result does not need them.

**The two tables are not alike.** The Gulf table lists even single clicks, the Atlantic one hardly any piece with fewer than 40. A first check with the faint pieces left out in the Gulf gives a loss of 21 or 22% there. It is **provisional**: made after the score, with wide ranges, and from the same table that nobody has recounted.

**This does not show that sperm whales ignore pilot whales.** A recorder probably hears sperm whales from much farther away than pilot whales. Most of those counted may never have been near.

@NikitaZhidkov with Claude Code (Claude Opus 5.6) · [#2789](https://github.com/DenisSergeevitch/whales2human/pull/2789) · 25 December 2026, corrected the same day [after a review](#changed-after-review) · [plan, public before the score](https://github.com/NikitaZhidkov/whales2human/blob/e08dc0356/experiments/pilot-whales-atlantic/plan.md) (`e08dc0356`) · [score](../../experiments/pilot-whales-atlantic/results/score.txt) · [checks after the score](../../experiments/pilot-whales-atlantic/results/after.txt) · [second program](../../experiments/pilot-whales-atlantic/results/check.txt) · [reviewer's recount](../../experiments/pilot-whales-atlantic/results/review_check.txt) and [check of the Gulf](../../experiments/pilot-whales-atlantic/results/review_gulf.txt) · [replay](../../experiments/README.md#t-2789-pilot-whales-in-the-atlantic)

## The question

This project asks whether one whale's sound changes what another does next. The clicks of two *kinds* of whales usually differ, so two kinds make an easier first case than two sperm whales.

**What was known.**

- In the Gulf, pilot whales were [seen harassing sperm whales](https://doi.org/10.1111/j.1748-7692.1996.tb00071.x), which fell silent once the pilot whales had left (Weller and others 1996).
- Off Norway, the presence of long-finned pilot whales in a canyon ["seems to be negatively correlated"](https://aquaticmammalsjournal.org/wp-content/uploads/2009/12/28-03_Madsen.pdf) with that of sperm whales (Madsen and others 2002). That is an impression from the field, not a test.
- Also off Norway, sperm whales were [more likely to respond to sonar](https://doi.org/10.3390/jmse9040444) if killer whales or long-finned pilot whales had been around before (Curé and others 2021).
- Off Ireland both kinds were [recorded at the same places](https://doi.org/10.3354/meps13594) for two years. The authors describe seasons and hours, not what follows a visit (Barile and others 2021, abstract read).

T-2752, still open, looked for a reaction at one recorder in the Gulf. Its planned answer was "no" to a loss of a quarter. A loss of 12% was left open: its range left out 0, but it was not safely larger than the control. Only new recordings could tell.

## The comparison

The rule is that of T-2752, on a table that leaves out faint pieces ([more below](#the-two-tables-count-differently)).

- **Piece.** 5 minutes. A kind is heard if its number of clicks is above 0. A piece counts as recorded only if all five tables used have a number there.
- **Visit.** Pilot whale clicks with no gap over 3 hours, in at least two 5-minute pieces, under 6 hours long.
- **Who counts.** Visits with sperm whale clicks in the two hours before.
- **When.** 15 to 135 minutes after the last pilot whale click.
- **Against what.** The same recorder, the same hour, 2 to 30 days away, sperm whales about as active in the two hours before, no pilot whales.
- **Mirror.** The same with time turned round. It shows what shared good and bad days alone would do.

**One worry was dealt with before the score.** On this very table, about three in ten sperm whale entries [go missing while dolphins click](https://github.com/DenisSergeevitch/whales2human/pull/2760). But dolphins are as common after pilot whale visits (20% of pieces) as at the comparison times (21%), so both sides lose alike. Cutting all pieces with dolphins gives the same answer (−1.2%). The other places where the new table forced a choice are [listed in the plan](../../experiments/pilot-whales-atlantic/plan.md#choices-this-table-forced-all-made-without-the-answer).

## Planned result

Of 8,029 visits, 2,203 had one piece only and 1,174 lasted 6 hours or more. Of the other 4,652, 3,296 found no sperm whale before, 431 had too few comparison days and 2 had gaps. That leaves 923, in 154 weeks.

| Pieces with sperm whale clicks. Plus means missing | Gulf, any click (open T-2752, not recounted independently) | **Atlantic** |
| --- | ---: | ---: |
| Visits | 122 | **923** |
| **After pilot whales** | +12.4% (3.0 to 22.0) | **−2.8% (−11.3 to +5.6)** |
| Mirror, before pilot whales | +3.0% | +1.6% (−5.7 to +8.8) |
| After minus mirror | +9.4% (90%: −3.6 to +21.8) | −4.4% (90%: −13.2 to +4.7) |

| Planned answers | |
| --- | --- |
| Does the Gulf's 12% repeat? | **Does not repeat** |
| The rule of T-2752 as it stands | No change by a quarter |
| Lead 1: number of clicks, 32% missing in the Gulf | −14.6% (−40.3 to +7.9). Does not repeat |
| Lead 2: loud visits minus quiet ones, 19 points in the Gulf | −7.7 points (−23.1 to +7.3). Does not repeat |

Reported without a verdict, as planned:

| | Visits | Missing | Range (95%) |
| --- | ---: | ---: | --- |
| All visits, with and without sperm whales before | 3,947 | −1.9% | −8.8 to +5.0% |
| No sperm whale before | 3,024 | 0.0% | −13.2 to +12.7% |
| Single hours from the 1st to the 6th | 922 to 923 | −4.3 to +3.8% | each includes 0 |
| After common dolphins | 429 | −6.6% | −15.8 to +2.6% |
| After Risso's dolphins | 756 | +3.8% | −3.9 to +11.1% |

By recorder, north to south, the seven large ones give −4.5, −4.7, −12.3, −4.8, +14.7, +2.1 and −2.6%. Without any one of them the result stays between −4.2 and −1.1%. Among the 246 moves of the visits by whole days that keep the season, 39% stray at least as far. So the result is what chance alone often gives. A small loss would look the same.

**Both seas added up, a planned second line.** It rests on the Gulf numbers, which nobody has recounted independently. Together they leave +3.9% (−2.4 to +10.3%), and +0.1% (−8.6 to +8.8%) after minus mirror. Read this with care. The two seas differ by 15 points (2.5 to 27.9), more than chance easily gives (p about .02), so there may be no common loss to average. The two tables count differently. And the plan warned that this line leans towards a loss, because the Gulf number is part of why we looked.

## The two tables count differently

Found by the reviewer after the score. The plan did not see it. The rule calls a piece "heard" at any number above 0, but that means different things:

| | Gulf | Atlantic |
| --- | ---: | ---: |
| Smallest number of sperm whale clicks in a piece | 1 | 17 |
| Pieces with sperm whales that have fewer than 50 clicks | 56.5% | 4.4% |
| The same for pilot whales | 53.8% | 9.7% |

Outputs: [Gulf](../../experiments/pilot-whales-atlantic/results/review_gulf.txt), [Atlantic](../../experiments/pilot-whales-atlantic/results/corrections.txt).

**The rest of this section is provisional.** The losses in the Gulf come from the pilot whale table of the open T-2752 (GRIIDC `R6.x805.000:0016`), and nobody has recounted them independently. @DenisSergeevitch could confirm the small counts of sperm whales, not the losses.

We asked the Gulf again, with T-2752's own visits, and called a piece "heard" only from a floor upwards:

| A sperm whale piece needs | Pieces with sperm whales | Visits | Missing after pilot whales | After minus mirror (90%) |
| --- | ---: | ---: | --- | --- |
| Gulf, any click, as in T-2752 | 38% | 122 | +12.4% | +9.4% |
| Gulf, at least 40 clicks | 18% | 87 | +22.1% (0.6 to 42.4) | +30.4% (4.5 to 56.4) |
| Gulf, at least 50 clicks | 16% | 79 | +21.2% (−1.7 to +43.8) | +31.6% (4.0 to 61.0) |
| Atlantic, at least 50 clicks | | 887 | −2.4% (−11.5 to +6.2) | −3.1% (−12.8 to +6.4) |

- **In this check the Gulf loss is larger with a floor, not smaller.** With the same floors for pilot whales too it is +26.9 and +23.6% (56 and 49 visits). Whether the way of counting plays a part in the difference between the seas stays open until the Gulf is recounted.
- **It does not turn the 12% into a finding.** The floors were chosen after both results were known, and the ranges are wide.
- **The match is rough.** The authors scaled the Atlantic counts for effort and errors. So a floor of 40 or 50 there is not exactly 40 or 50 clicks.

## Trying to break it

All of this was chosen after the score. The rows on Heezen, Babylon to Hatteras, numbers of clicks, like starts and pretended visits are the reviewer's.

| Check | Missing | Upper end of the 95% range |
| --- | --- | --- |
| 13 other settings: visits end after 1 to 6 h without pilot whales, single pieces, visits up to 24 h, other comparison days and hours, other scored times | −6.1 to +2.6% | 4.6 to 8.6% |
| Blocks of 2, 4 and 8 weeks instead of one | −2.8% | 4.1 to 5.4% |
| Each of the three years (297 to 319 visits) | −6.8 to −0.4% | 9.7 to **15.4%** |
| Without Heezen, the northernmost recorder ([why](#what-it-does-not-show)) | −2.3% (746 visits) | 6.8% |
| Babylon to Hatteras alone, where the authors find most of this click type | +1.1% (501 visits) | 11.4% |
| Norfolk, Hatteras and the south | −0.6% (334 visits) | **12.4%** |
| Hatteras and the south alone | −2.9% (172 visits) | **13.8%** |
| Loudest quarter of visits | −1.7% (190 visits) | **16.5%** |
| No dolphins within an hour of the visit | −8.4% (220 visits) | 6.0% |
| Sperm whales in more than half of the hour before | −4.9% (219 visits) | 6.7% |
| A sperm whale piece needs at least 50, 100 or 200 clicks | −2.4, −6.3, −4.1% (887, 621, 360 visits) | 6.2, 5.7, **13.6%** |
| Comparison times that began with nearly the same share of sperm whale pieces | −4.2% (536 visits) | 5.3% |
| Visits pretended one or two days earlier or later | −2.1 to +2.3% | 5.0 to 10.7% |

- **No setting and no group brings the loss back.** But where the upper end is in bold, the group is too small to exclude a loss of 12% by itself. That includes the southern recorders, where the pilot whales are most like those of the Gulf.
- **A small tilt.** The comparison times began with slightly fewer sperm whales: 33.2% of pieces in the two hours before, against 34.3% at the real visits. Even if all of this carried over into the two hours after, the upper end would rise from about 6 to about 9%, still below 12%.
- **The program reacts to these very visits.** If 12% of the real visits are made to empty the next two hours, the result moves from −2.8 to +9.9%.

## Could the test see it?

Made-up visits with no link, then something planted ([plan](../../experiments/pilot-whales-atlantic/plan.md#what-could-this-study-detect-can-it-be-fooled)):

| Planted | "Repeats" | "Does not repeat" | "Cannot tell" |
| --- | ---: | ---: | ---: |
| Nothing | 3% | 82% | 15% |
| **12% of visits empty the next two hours** | 64% | **2%** | 34% |
| 6% of visits | 20% | 33% | 47% |

So a wrong "does not repeat" is unlikely for a loss of 12%. **For a loss half as large it is common.** Small losses stay open.

## Why did the Gulf show 12%?

We cannot tell between three readings.

- **A mistake we have not seen.** The Gulf numbers have not been recounted independently.
- **Chance.** The 12% was one of several numbers read after a planned "no". Its own page showed that it vanished (1%) once visits without sperm whales before were added.
- **A real difference between the seas**: other sperm whales, other pilot whales, or another program that names the clicks.

A first version gave a third sign: sperm whales are heard in 38% of all pieces in the Gulf, but in 9 to 19% at the seven northern recorders. Most of that gap comes from the counting. From 40 or 50 clicks upwards the Gulf has 18 or 16%.

## What it does not show

- **That sperm whales ignore pilot whales.** In the Gulf, the same laboratory used outer limits of 35 km for sperm whales and 5 km for dolphins when it [estimated numbers of animals](https://pub-data.diver.orr.noaa.gov/restoration/LISTEN%20Report%202020-2023.pdf) (Table 4). We know no such figures for these Atlantic recorders. If they are similar, a reaction of the few that were near is thinned out by the many that were not.
- **That a small loss is absent.** Up to about 5% fits the range.
- **What happens while pilot whales click.** Those hours are not scored.
- **That they were short-finned pilot whales.** The [authors](https://doi.org/10.1371/journal.pone.0264988) named the click type after sightings, places and seasons. They single out Heezen, the northernmost recorder and the largest group here (177 visits, 19%): the type is an "anomalous feature" there, since this kind is "not thought to be present this far north", and it "may be" a distinct one. Without Heezen the answer is the same.
- **That the names are right in each piece.** A program gave them, and they can compete for the same piece. On this table 26% of the sperm whale pieces [go missing while pilot whales click](https://github.com/DenisSergeevitch/whales2human/pull/2760). The authors measured error rates and scaled the counts by them, but the table does not give them, and we have not found them.
- **Anything about one certain whale.** No sound was listened to for this, and no distance is known.
- **Anything about sperm whales answering each other.**

**For the project.** A single recorder is a blunt tool for "did the listener react?", even with 923 visits and two kinds whose clicks usually differ. Two sister studies, both still open, asked other animals or other eyes. Off Cape Hatteras, in this same table, goose-beaked whales are heard in [24% fewer pieces](https://github.com/DenisSergeevitch/whales2human/pull/2769) after pilot whales, cause not settled. Off the Azores, boats met sperm whales on [not a fifth fewer days](https://github.com/DenisSergeevitch/whales2human/pull/2777) after pilot whales or false killer whales had come.

**What would settle it** is a recorder array that places both kinds, or tags on sperm whales while pilot whales pass.

## Changed after review

**[Review by @DenisSergeevitch](https://github.com/DenisSergeevitch/whales2human/pull/2789#pullrequestreview-6507139601)**, answered on 25 December 2026. The Atlantic result holds in his recount: 923 visits in 154 weeks, 897 mirror visits, −2.8% (−11.4 to +5.5), mirror +1.6%, −4.2 to −1.1% without any one recorder. He did not rerun the made-up visits. No number changed. The page had given the 12% and the 21 to 22% of the Gulf as settled, which they are not:

- The page now opens with the Atlantic alone, and says that the Gulf numbers come from the open T-2752 and are not recounted independently.
- The check with a floor is marked provisional. Withdrawn: that it makes "does not repeat" *firmer*, and, in the log, that the counting *does not explain the difference*.

**A second agent of the same model**, 25 December 2026. The planned score and its "does not repeat" stand.

- We had called the rule T-2752's "word for word". The words are the same, but the two tables count differently. Added: the section on this and the Gulf with a floor.
- The sum of both seas (+3.9%) stood in the verdict. It now stands lower, with the plan's warning.
- We had written that the two kinds "cannot be mixed up". Not true of this table.
- We had taken the 35 and 5 km for a measured reach of these recorders. They are limits set for a computer simulation in the Gulf. The [plan](../../experiments/pilot-whales-atlantic/plan.md) still has the old wording.
- We had written that the result "looks like no link at all". It is what chance often gives, and a small loss would look the same.
- Added: Heezen, earlier work off Norway and Ireland, and the two "Inf" entries.

## Program and data

The author's second program and the reviewer's share no code with the first. All three give the same 923 visits and −2.8%. One agent did the study and another of the same model reviewed it, so this guards against slips in the program more than in the thinking. @DenisSergeevitch wrote a further program and confirmed the Atlantic numbers. **The Gulf numbers have not been recounted independently.**

**A gap in the plan, added on 25 December 2026.** The sperm whale table holds two entries that read "Inf" (Oceanographer, 6 July 2017 12:00, and Gulf Stream, 28 June 2018 15:20). The plan does not mention them. The program drops them, because the other four tables have no number there. With them kept, the score by number of clicks would break: 845 visits and −13.5% instead of 923 and −14.6% ([output](../../experiments/pilot-whales-atlantic/results/corrections.txt)).

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
E=experiments/pilot-whales-atlantic; T=folder_with_the_csv_files
python3 -I $E/atlantic.py $T count
python3 -I $E/atlantic.py $T trials 120 41   # about 50 minutes
python3 -I $E/atlantic.py $T score
python3 -I $E/after.py $T
python3 -I $E/check.py $T
python3 -I $E/review_check.py $T
```

Python with NumPy. Checksums: [inputs.sha256](../../experiments/pilot-whales-atlantic/inputs.sha256). The check of the Gulf needs two more files, see the [replay](../../experiments/README.md#t-2789-pilot-whales-in-the-atlantic).

Recordings, click detection and names: Rebecca E. Cohen, Kaitlin E. Frasier, Simone Baumann-Pickering and John A. Hildebrand (2023), [Spatial and temporal separation of toothed whales in the western North Atlantic](https://doi.org/10.3354/meps14396), data [Zenodo 10017459](https://zenodo.org/records/10017459), CC0, [S2789C](../../SOURCES.md#s2789c-toothed-whales-at-11-atlantic-recorders). Gulf tables of the check: John A. Hildebrand, Kaitlin E. Frasier and Sean M. Wiggins (2021), [doi 10.7266/n7-r2jy-s126](https://doi.org/10.7266/n7-r2jy-s126), and John A. Hildebrand (2019), [S397G](../../SOURCES.md#s397g-gulf-click-classes), both CC0.
