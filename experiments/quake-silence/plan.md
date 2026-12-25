# Plan: do sperm whales click less after an earthquake is heard under water?

Written on 24 December 2026, before any click after an earthquake was counted. Owner @NikitaZhidkov, with Claude Code (Opus 5.6). No person has listened to the sound.

## Why

Nearly all evidence here is about things that happen together. A whale calls, another dives, and the reason may be something in the whale that we cannot see. **An earthquake has nothing to do with whales.** What changes after one, and not at other times, was caused by it. So earthquakes can show whether a single recorder on the sea floor would notice whales reacting to a sudden sound at all.

## Would they even hear it? Read this first

- An earthquake is a low rumble. On these recorders it stands out below 100 Hz and much less above.
- The one sperm whale whose hearing was tested, a calf, [heard best at 5 to 20 kHz](https://doi.org/10.1007/s00265-002-0548-1) (Ridgway and Carder 2001, as cited there). Nobody measured it below 1 kHz in the sources we found. Three other toothed whales needed [mostly over 125 dB between 75 and 1,600 Hz](https://doi.org/10.1121/1.417650), and two of them [over 140 dB at 75 Hz](https://doi.org/10.1007/978-3-031-77022-7_8).
- Sperm whales were [silent while a 57 Hz hum](https://pubmed.ncbi.nlm.nih.gov/7963037) of 209 to 220 dB was sent into the sea near Heard Island, or had left. So such a low sound may matter to them.
- **Our estimate for the stronger half of our earthquakes is about 115 to 125 dB or more in 50 to 500 Hz.** That is near the limit of hearing of other toothed whales. (The files carry no calibration. 36 dB in the recorder's units is about 125 if our earthquakes are as loud at their distance as those off Monterey, whose recorder is calibrated, and about 115 if the quiet sea off Kona is as loud as usual for deep water. So the figure is rough.) A "no" may simply mean that the whales did not hear much. It would say nothing about calls.

## What is known

| Source | Finding |
| --- | --- |
| [Guerra et al. 2020](https://doi.org/10.1016/j.dsr.2020.103226) | After the magnitude 7.8 earthquake at Kaikōura, sperm whales stayed 25% longer at the surface for about a year. The likely reason is lost food, not sound |
| [Barlow et al. 2022](https://doi.org/10.1098/rsos.220242) | Blue whales called as before after 32 earthquakes |
| [Madsen and Møhl 2000](https://pubmed.ncbi.nlm.nih.gov/10641677), [Madsen et al. 2002](https://aquaticmammalsjournal.org/wp-content/uploads/2009/12/28-03_Madsen.pdf) | Hunting males off Norway clicked on through detonators (about 180 dB) and distant air guns (up to 146 dB) |
| [Miller et al. 2022](https://doi.org/10.1073/pnas.2114932119) | Under sonar and killer whale sounds sperm whales cut intense hunting by **about half** |
| [Azzara et al. 2013](https://doi.org/10.1121/1.4828819) | **32% fewer** clicks on moored recorders as a ship came near |

We found no count of sperm whale clicks around earthquakes. In this project the closest are codas and dolphin calls after sonar pings ([#2507](https://github.com/DenisSergeevitch/whales2human/pull/2507), [#2652](https://github.com/DenisSergeevitch/whales2human/pull/2652)) and codas under ship noise ([#2495](https://github.com/DenisSergeevitch/whales2human/pull/2495)). Those sounds came from people who may have chosen the moment. [T-2636](https://github.com/DenisSergeevitch/whales2human/pull/2636) uses the same Saipan recorder for the pace of clicks by the hour, and we copy its reader and click finder.

| If | Clicks in the 5 minutes after, against made-up times |
| --- | --- |
| whales stop or slow down for the sound | fewer |
| they do not hear it or do not care | the same |
| the rumble hides clicks | fewer. Tested below: it does not |
| dives simply end | fewer after made-up times as well, so no difference |

## Data

- **Sound:** NOAA Pacific Islands Fisheries Science Center (2021), *Pacific Islands Passive Acoustic Network (PIPAN) 10kHz Data*, [doi:10.25921/Z787-9Y54](https://doi.org/10.25921/Z787-9Y54), public bucket `noaa-passive-bioacoustic`, folder `pifsc/audio/pipan_10/`. Hawaii Island (off Kona), Saipan, Tinian. We use the 29 deployments that record at least 60% of the time, 2008 to 2019. Times are UTC. Pieces are streamed and not kept.
- **Earthquakes:** U.S. Geological Survey, [ANSS Comprehensive Catalog](https://earthquake.usgs.gov/fdsnws/event/1/), public domain, read on 24 December 2026. The queries and SHA-256 values are in [inputs.md](inputs.md). The live catalogue can change, [times.csv](times.csv) is what we use.

## Every rule

1. **Candidates.** Estimated level L = 130.2 + 15.9 · magnitude − 26 · log10(distance in km, depth included) of 135 or more. The formula was fitted to 81 earthquakes on the Monterey hydrophone and only makes the list. The sound decides. No other earthquake with L ≥ 130 in the 2 hours before, so a series counts once.
2. **Made-up times.** The same clock time on another day, 1 to 20 days away, in the same deployment, with no earthquake of L ≥ 130 from 2 h before to 10 min after. Three per earthquake for Hawaii, one for the Marianas. They go through every step below.
3. **First look.** Pieces of 10 s that begin about 90, 180, 270 and 360 s before the origin time (up to 25 s later if the recorder sleeps). A time passes if one piece has a steady row of clicks or five short sounds. The finder: energy at 2 to 4.7 kHz, 9 dB over the usual noise, short, and at least 0.12 s from a louder one. A row is five or more sounds with even gaps of 0.35 to 1.6 s that make up 70% of the sounds as loud.
4. **Heard?** Low bands only, one level a second, from 2 minutes before the origin time to distance / 1.4 km/s (at most 300 s) plus 60 s. Heard means a peak at 10 to 100 Hz of 20 dB or more over the median before. **Moment 0** is the first second 10 dB over that median and 3 dB over anything before. A made-up time uses distance / 6 km/s, and is dropped if it has such a jump. **Strong** means a peak of 36 or more at 50 to 500 Hz, in dB of the recorder's own units.
5. **Whales before.** In the 300 s before moment 0: at least 100 s of sound, 0.3 short sounds a second, and a steady row in three pieces of 10 s.
6. **Change** = ln((rate after + 0.05) / (rate before + 0.05)). Rate is short sounds per recorded second, after is the 300 s from moment 0, at least 100 s recorded. **Second measure:** the same with the first 60 s after, at least 30 s recorded.
7. **Unit:** the UTC day of a region (Hawaii, Marianas), earthquakes and made-up times apart. Difference = mean change of earthquake days less mean of made-up days inside each region, regions joined with weights n1·n0/(n1+n0).
8. **Interval** from drawing days again, **p** (two-sided) from dealing out the word "earthquake" anew inside each region. 4,000 draws each.

## Verdict, from all heard earthquakes and 5 minutes

- **Fall:** the whole 95% interval is below 1, p ≤ .05, and the rate is 0.85 or less of what made-up times give.
- **Halving excluded:** no fall, and the interval lies above 0.5, the size seen under sonar.
- **Undecided:** neither.

The strong earthquakes alone and the first minute get the same three words but do not decide. A "halving excluded" can be read as "whales that heard it went on" only if the strong ones say it too.

## Counts ([output](counts.txt))

| | Earthquakes | Made-up times |
| --- | ---: | ---: |
| On the list | 1,517 | 1,943 |
| Something like clicks in the first look | 203 | 290 |
| Enough sound around moment 0 | 152 | 238 |
| Heard (made-up: no jump) | **59** | 231 |
| Whales clicking in the 5 minutes before | **18** on 18 days, 13 Hawaii, 5 Marianas | 71 |
| of these strong | 10 | |

- The first look passes as often before earthquakes as before made-up times: Hawaii 23% and 23%, Saipan 16% and 14%, Tinian 6% and 6%.
- 7 of 238 made-up times have a jump of 20 dB too. So a few of the "heard" earthquakes, mostly at Saipan, may be another sound.
- Before moment 0 whales click about equally often in both groups (Hawaii 1.0 and 1.0 a second, Marianas 1.5 and 1.4).

## Can the test see it? ([output](trial.txt), made-up times only)

Made-up times were given the word "earthquake", as many as there are real ones, with a planted effect. 400 trials each. The change after made-up times varies by 0.57 (SD).

| Planted | All 18: "fall" | Strong 10: "fall" |
| --- | ---: | ---: |
| nothing (false yes) | 2.8% | 3.5% |
| 20% fewer clicks | 21% | 14% |
| 32% fewer, as with ships | 55% | 29% |
| **half, as with sonar** | **98%** | **81%** |
| silence after 4 in 10 earthquakes | 94% | 68% |

With no effect the answer is "halving excluded" in 96% (all) and 86% (strong). **A fall of a third would be missed about half the time.** We count that as a limit, not as a no.

**Planted fault: the rumble** ([output](plant.txt), [program](plant.py)). The same real clicks were put into 22 heard earthquakes without whales, before and during the loudest part. In the 15 strong ones the finder counted 1.03 times as many in the rumble as before, in the 7 weaker ones 1.04 times. So the rumble does not hide clicks. It adds about 0.3 false short sounds a second at its peak, which would make a real silence look a little smaller, above all in the first minute.

**Other places looked at first.** Off Monterey only 5 earthquakes of magnitude 3 or more within 100 km had 20 clicks in the published table in the 10 minutes before (2015 to 2022), and nothing of them was heard above 100 Hz. The recorders of [Cook Strait and Kaikōura in 2016](https://dc.niwa.co.nz/niwa_dc/srv/api/records/2027232a-befc-1846-836d-a1c46f4fd8ea), with 12,122 earthquakes in half a year and sperm whales all year, would be far better. We found only their description in public.

**Seen so far:** levels below 1 kHz around the earthquakes, clicks before them, and clicks before and after made-up times. Nothing above 1 kHz after an earthquake with whales. The limits in rules 3 to 6 were set with these counts in view, the border of a half after the trials had shown that a third is out of reach.

## What it cannot show

- What a whale far from the recorder heard, or whether it heard anything.
- Who clicks, how many, or whether a whale turned away and is only harder to hear.
- Anything about calls. The finder does not tell codas from hunting clicks.
- Other species: dolphins may make some of the short sounds. The rule of three steady rows is our only guard.

## Commands

```sh
python3 -I quake.py index CAT WORK      # then times, peek, low, before, aftermade
python3 -I score.py counts WORK
python3 -I score.py trial WORK
python3 -I plant.py CAT WORK
python3 -I quake.py after CAT WORK      # only after this plan is public
python3 -I score.py score WORK
```

About 3.3 GB was streamed for this plan, screening of other places included. The score reads about 40 MB more.

## Added after the score, 24 December 2026

Scored once, at the commit that follows this plan. Result: [T-2694](../../theories/failed/quake-silence.md). Nothing above was changed. `score.py` and `quake.py` are as they were in the plan's commit. `check.py` and `recount.py` were written afterwards.

**Constants that the rules above leave out.** Added after the review, copied from `quake.py` and `reader.py`, which are unchanged since the plan's commit.

- **Places** for distances: Hawaii 19.58 N, 156.02 W. Saipan 15.32 N, 145.46 E. Tinian 15.04 N, 145.75 E.
- **Deployments** (`pipan_<place>_<number>`): Hawaii 02 07 09 10 11 17 18 19 20 22 23 26 27 28 29 30, Saipan 03 to 09, Tinian 03 04 05 06 07 09. An earthquake must fall between one hour after the first file begins and the start of the last file.
- **Enough sound** (rule 4): at least 30 one-second levels before the origin time, and levels for at least half of the seconds after it. The first second of each recorded block is left out.
- **Low bands:** Butterworth filters of order 4, one way, the mean taken off. Level = 10 · log10 of the mean square of the raw samples in a second.
- **Click band:** Butterworth, order 4, both ways. Energy in steps of 1 ms, smoothed over 3 ms. The usual noise is the middle value of each 2 s, joined by straight lines.
- **A short sound** is the highest point within 30 ms on each side, over 9 dB, with at most 25 ms of the 61 ms around it within 6 dB of the top.
- **A steady row** may skip one click (a gap twice as long), never two in a row. Each gap is within 15% of the one before. The spread (SD) of the logs of the gaps is at most 0.15.
- **First look:** the piece must hold at least 8 s. **Pieces** of 10 s are cut from the start of each recorded block inside the five minutes, and a shorter rest is dropped.
- **Moment 0 of a made-up time** is the distance / 6 km/s after its clock time. Days for made-up times are drawn with seed 20261224.

**Correction.** The hearing abstract at doi 10.1121/1.417650 is by Nachtigall, Au and Pawloski (1996). The planted halving above halves every counted sound, whales or not, so the 98% and 81% are too high. `verify.py` is the second agent's check, `later.py` our check of its points.
