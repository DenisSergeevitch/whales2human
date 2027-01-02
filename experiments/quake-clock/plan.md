# Plan: do earthquakes confirm the clock of station 16?

Owner @chiliec. Public before the sound levels of stations 13, 16 and 17 were put beside any earthquake. It is the check that [T-4060](../../theories/failed/day-pace-canada.md) by @codeproger asks for.

**Why.** At station 16 hunting whales click 10% faster by day than in the evening, in both years. If its file names were local time, 1 to 4% would be left. T-4060 confirmed UTC for stations 14, 15 and 19 only. For 16 and 17, and nearly so for 13, it rests on the authors' own reading. Their archive does say "Times are UTC" in the notes to the sound levels, but that is the same source.

**Idea.** Earthquakes of the Mid-Atlantic Ridge send a low rumble through the sea (T waves) and their times are known in UTC from seismometers. If the files are in UTC, the sound gets louder when the wave should arrive. If they are in local time, it does so 2.5 to 4 hours off.

**Closest results.** T-4060 tried drawn pulses, plots of whales and dolphins, and shared air-gun shots. [T-2694](../../theories/failed/quake-silence.md) used earthquakes to ask whether whales fall silent, not for clocks. Same recordings as T-4060, no whale is counted here.

## Method

[clock.py](clock.py) is committed with this plan and holds every constant.

- **Earthquakes:** [394](quakes.csv) of magnitude 4.3 or more from the USGS catalogue, 10 to 75° N, 70 to 5° W, 10 August 2015 to 24 July 2017.
- **Sound:** published levels for each minute, bands of 10 and 13 Hz added ([checksums](inputs.sha256)). 10 to 11 minutes of every 20 are there.
- **Arrival:** distance over the globe at 1.48 km/s.
- **Score of a minute:** the loudest of five minutes (1 before to 3 after) less the median of the 121 around it, over their robust spread plus 0.5 dB, cut to -3 to 6.
- **Curve:** mean score over all earthquakes with the clock moved by -720 to +720 minutes, then less its median and over its robust spread.
- **Clear:** the peak is 4.5 or higher and at least 1.0 above everything more than 10 minutes away.

## Decision, for each deployment

- **UTC:** clear, within 5 minutes of 0.
- **Another clock:** clear, anywhere else. The lag is reported.
- **Not clear:** anything else.

A station is **confirmed** if both its deployments say UTC, **half confirmed** if one does and the other is not clear, **not UTC** if one is clearly elsewhere. Scored once. Station 16 is the main question, 13 and 17 come with it.

**Without a vote:** the first and second half of the earthquakes of each deployment, to see a clock that was changed on the way. And what the answer of T-4060 then rests on.

## What was seen before

The rule was made on stations 14, 15 and 19, whose clocks are known. We looked there at three sets of bands (10 Hz, 10 and 13, 31 and 40) and three magnitudes (4.3, 4.7, 5.0). Magnitude 4.3 was best, the higher ones leave too few. The limits 4.5 and 1.0 were set after seeing those curves. So [the known stations](known.txt) show that it works and are no test: all six deployments say UTC, at -2 to +1 minutes, heights 4.6 to 12.3. The lowest, station 19 in the second year, passes only just, so "not clear" is possible elsewhere with a good clock.

**False answers.** With the earthquakes moved to wrong days, 3 to 40 days off, something comes out clear in 5 to 9 of 200 tries, and never near 0. So "UTC" by chance is very unlikely, and "another clock" by chance some 3 to 4%.

Of stations 13, 16 and 17 we have seen the first and last lines of the level files of station 16, and nothing beside an earthquake.

## What it cannot show

- A clock off by a few minutes: depth, path and the minute grid blur it. That does not matter for day against evening.
- Why whales click faster by day at station 16, or whether the same whales are there by day and in the evening.
- It is no new evidence about listeners, and moves no check of the progress bar.
