# Plan: El Niño and the days nobody labelled

28 December 2026, @lemonleks with Claude Code. Each question was public before its count: 17:07:15 UTC ([e5ac828468](https://github.com/lemonleks/whales2human/commit/e5ac828468)), 17:17:02 ([5573bbb104](https://github.com/lemonleks/whales2human/commit/5573bbb104)), 17:24:34 ([c62cc8d50d](https://github.com/lemonleks/whales2human/commit/c62cc8d50d)) and 17:46:23 ([43cb6b0ed1](https://github.com/lemonleks/whales2human/commit/43cb6b0ed1)). The counts began at 17:07:20, 17:17:07, 17:24:38 and 17:46:33. Later corrections are marked.

## The question

[Ziegenhorn and others 2023](https://doi.org/10.1038/s43247-023-01088-7) asked what toothed whales off Hawaii have to do with the climate. They counted clicks by day, 2009 to 2019, and fitted them against five variables. El Niño (the ENSO index) "was the most included variable" off Hawaii Island, in the final models of five of seven classes: rough-toothed dolphin, short-finned pilot whale, Blainville's and Cuvier's beaked whale, *Kogia*.

Their [data](https://doi.org/10.5061/dryad.3n5tb2rq4) (CC0) and [program](https://doi.org/10.5281/zenodo.10011944) (MIT) are open, so this can be checked. The file for Hawaii Island has 2,017 days. On 148 of them no class at all has a label, not even the class of noise, in the [labels of the same author](https://doi.org/10.5061/dryad.8pk0p2npb). They are the last weeks of four recorders ([days.csv](days.csv), [days.txt](days.txt)):

| Recorder | Days | ENSO index |
| --- | --- | ---: |
| Hawaii 18 | 9 September to 12 October 2014, 34 | −0.15 to 0.07 |
| Hawaii 20 | 6 July to 17 August 2015, 43 | 1.73 to 2.21 |
| Hawaii 22 | 24 February to 18 March 2016, 24 | 1.31 to 1.33 |
| Hawaii 28 | 4 October to 19 November 2018, 47 | 0.13 to 0.41 |

[Another paper of the same author](https://doi.org/10.1002/ece3.9688) shades these weeks as "No effort" (Figures S3.1 and S3.7). NOAA's archive says that Hawaii 22 surfaced on 26 February 2016 and was picked up by a fishing boat. In the file for the climate they are days with zero detections. Of the 148 days 141 have an ENSO index above 0. There they are 15% of all days, and 27% above 1.

**Do the relations with El Niño stand without these days?**

## The count

1. **Control, already done.** [models.R](models.R) goes through the steps of the published program, without NPGO, as the paper says. From the file as it is, all 14 published models come out ([control.txt](control.txt)): the same variables, the same days with presence, the deviance to 0.1 percentage points. So the 148 days are in the published models
2. **Without the 148 days.** The same steps for the seven classes of Hawaii Island, everything else untouched
3. **Is it these days?** 200 times four other stretches of 34, 43, 24 and 47 days are left out, each within one recorder, and the 148 stay in

## The rule

We count in how many of the five classes the ENSO index stays in the final model.

- **Four or five: the published result stands**
- Three: it stands in part
- **Two or fewer: it hangs on days that nobody labelled**, if fewer than 5% of the 200 draws lose as many. Otherwise it only shows that the choice of variables is not steady

Told beside it, without a verdict: the variables of all seven models, and the detections at an ENSO index of −2 over those at +2, the two ends of what the recorders met.

**What we expect:** the zeros lie on the warm side, so without them the relation becomes weaker.

## What we knew when we wrote this

The control, the shape of the published curves, and on which days the 148 lie. No model had been fitted without them.

## What this cannot tell

Whether whales clicked on these days. We only know that nobody labelled anything. Nor why: no usable sound, no search, or labels that were taken out. Manawai has no such days, so its seven models are not in question. *(Put right with the fourth question: Manawai has 23 single days without any label, and Hawaii four more than the 148. Labels are sparser at Manawai, and single days say little. We left them in. An agent that recomputed all this from the raw labels left them out as well and got the same counts of models.)*

## Second question, added after the first count and before its own

First count, 17:07 UTC: ENSO stays in five of five models, so by the rule the published result stands ([without.txt](without.txt), [draws.txt](draws.txt)).

The index was below −1.5 on 150 days of the file, and 149 of them belong to one recorder, Hawaii 10, in the winter of 2010 to 2011. *(With the right index, see the third question, 165 of 166.)* The paper says that all classes with a relation to ENSO peaked then. Recorders differ in place, depth and hearing. **Does the relation hang on one recorder?**

The 148 days stay out. Each of the 18 recorders is left out in turn, with the same steps for the same five classes.

- **It does not hang on one recorder** if at least four of the five classes keep ENSO, whichever is left out
- **It does** if there is a recorder without which two or fewer keep it. We name it
- Otherwise: in part

If it hangs on Hawaii 10, this does not say that La Niña did nothing. It says that one winter at one recorder is all we have of a strong one.

## Third question, added after the second count and before its own

Second count, 17:17 UTC: whichever recorder is left out, ENSO stays in four or five of the five models ([recorders.txt](recorders.txt)). So it does not hang on one recorder.

We then looked at the direction, which was not planned. The paper says that off Hawaii rough-toothed dolphins, pilot whales, Blainville's and Cuvier's beaked whales are heard more when the index is negative. Without Hawaii 10 this held for Blainville's beaked whale and turned round for rough-toothed dolphin and Cuvier's beaked whale. On the way we saw that Hawaii 10 has 16 days with a positive index in the middle of La Niña.

**The index of 16 to 31 December is of another year** ([mend.py](mend.py), [mend.txt](mend.txt)). An ENSO value stands for December and January together, and both files hold it from 16 December to 15 January. In the file for Hawaii these December days have the value of the January before: on 16 December 2010 it is +0.93 instead of −1.83. That is so in all seven Decembers, 105 days. At Manawai ENSO is right, and PDO is that of the December after, in all five Decembers, 80 days. On all other days the files agree with the series of NOAA to 0.12. [days-mended.csv](days-mended.csv) has the right values, taken from the same files.

**What do the 14 models say with the index of the right year, and without the 148 days?** The same steps, nothing else changed.

- **Hawaii:** the rule of the first question. Four or five of the five classes keep ENSO: it stands. Three: in part. Two or fewer: it does not
- **Manawai:** the paper has PDO in all seven models. Six or seven keep it: it stands. Four or five: in part. Fewer: it does not
- **The direction off Hawaii** for the four classes, between an index of −1 and +1, once with all recorders and once without Hawaii 10. "More when negative" is shown if the 95% interval of the ratio lies above 1, the opposite if it lies below 1, otherwise it is open. We have seen this with the wrong index, so it is no blind test

## Fourth question, added after the third count and before its own

Third count, 17:24 UTC ([mended.txt](mended.txt)): with the index of the right year and without the 148 days ENSO stays in four of the five models off Hawaii, and PDO in seven of seven at Manawai. By the rule the published result stands. Blainville's beaked whale lost ENSO before any comparison, at the screen for variables that others can tell: 0.611, and 0.6 is allowed. With 0.62, tried afterwards, it keeps it.

The rule for the direction gave this. For the four classes together with Hawaii 10 nothing is shown. Without it rough-toothed dolphins and Cuvier's beaked whales are heard more at +1 than at −1, Blainville's beaked whales less, and pilot whales have no ENSO left. Two agents then tried to break it. The published models lean the same way between −1 and +1, so nothing has turned round. And with a level of its own for each recorder, not planned, no direction is left.

That leads to the real question. The index moves slowly, and no recorder heard both an El Niño and a La Niña. *(Put right on the same evening: two recorders went a little beyond −0.5 and +0.5. None of the 18 spans both −1 and +1.)* 18 recorders, each with its own hearing, against an index that goes up and down a few times in ten years: **would an index of other years do as well?**

We give the days the index of the same dates k years earlier or later, from the series of NOAA ([MEI.v2](https://psl.noaa.gov/enso/mei/data/meiv2.data) from 1979, [PDO](https://www.ncei.noaa.gov/pub/data/cmb/ersst/v5/index/ersst.v5.pdo.dat)), and change nothing else. It is as slow and as seasonal as the right one, and has nothing to do with these whales, unless they answer years later.

- **Hawaii, ENSO:** k from −30 to −2 and from 2 to 7, 35 wrong series
- **Manawai, PDO:** k from −60 to −2 and from 2 to 9, 67 wrong series

For each we count in how many of the seven models it stays. The right index has seven of seven at Manawai. Off Hawaii it has five of seven with the values of the release, where bottlenose dolphin has come in for Blainville's beaked whale, and four with NOAA's series of today, which differs by up to 0.12. We take the five as the number to reach, which favours the paper.

- **The number of models speaks for the climate** if at most 5% of the wrong series reach the right one's number
- **It does not** if 20% or more reach it: then any slow index gives as many *(put right on the same evening: many of those that we try. It says nothing on all slow curves)*
- Between them: open

Told beside it: the same comparison for the units of AICc that the index saves in all seven models together. No wrong series has been tried yet.

## Outcome of the fourth count, 17:46 to 17:50 UTC

[other-years.txt](other-years.txt), rows "as planned". **Off Hawaii Island 21 of 35 wrong series reach five models (60%), so by the rule the number of models does not speak for the climate.** With NOAA's series of today the right index has four, and 30 of 35 reach that. **At Manawai 7 of 67 reach seven (10%): open.** By AICc 12 of 35 and 3 of 67 save as much as the right index.

**Not planned, looked at afterwards:**

- The right ENSO goes along with PDO (0.58), the wrong ones less (−0.51 to 0.45), so it has to share. Without PDO it stays in six models, and 4 of 35 wrong series do as well
- The averaging of the paper joins some days of two recorders. With blocks that do not, of the lengths in the paper, counts summed and no variable screened out: 7 of 35 save as much AICc off Hawaii Island and none of 67 at Manawai
- Manawai is two places. With a level of its own for each, 13 of 67
- The boats of Barrios and others 2024 ([boats.txt](boats.txt))
- Whole local days instead of the days of the file ([local.txt](local.txt))

An agent with a program of its own, written from the authors' script, refitted all 102 series before this was published and found every number. It also told us what would be unfair to say: that El Niño has no influence, that any slow index works as well, or that this disproves the paper for both places.
