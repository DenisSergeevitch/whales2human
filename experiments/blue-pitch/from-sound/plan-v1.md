# Plan v1: is the blue whale pitch result of #1574 in the sound?

Written 2026-12-25T02:01:15Z, before any sound was opened and before the author's score.py, calls.parquet and the
values in daily.csv and sample_calls.csv were read (only the first two data rows of daily.csv and the
column names of both tables were seen). The published result is known to me (45.57 Hz in 2015,
43.10 Hz in 2026, -0.240 Hz a year, -0.262 to -0.218), so this is a **reproduction**, not a confirmation.
The recordings are the same as the author's: this is a recalculation of old recordings, not new evidence.

## Question
Does the third-harmonic (about 40 to 47 Hz) part of blue whale B calls at MBARI's MARS hydrophone start
lower every autumn, by about 0.24 Hz a year, when the calls are found and measured by another method?

## Sound
MBARI Pacific Ocean Sound Recordings, bucket pacific-sound-2khz, 24-bit, 2,000 Hz, one file a UTC day.
Listing taken today: 3,818 whole files (518,400,332 bytes = 332 + 86,400 s x 2,000 x 3 bytes). September and
October: 60, 55, 61, 61, 61, 61, 60, 57, 54, 0, 61, 61 files for 2015 to 2026 = 652 days in 11 years.
Three hydrophones: SN 1331 to 13 June 2017, SN 1689 to 7 August 2024, SN 6299 from 10 April 2025.

## Sample
Every September and October day with a whole file, one hour a day. The hour (0 to 23 UTC) comes from
numpy.random.default_rng(1574).integers(0,24,size=652) over the days in date order. The author's tables play no part.
60 s are read before and after the hour for context (cut at the file's ends); a call counts when it starts inside the hour.
Hours that are more than 10% zeros or missing are dropped and listed, not replaced.

**Size.** A slope wrong by 0.05 Hz a year matters: 0.55 Hz over the 11 years, about one step of the author's grid,
a fifth of the claim. The 11 years give sqrt(Sxx) = 11.4 years, so an error of 0.05 is seen with 95% power
if the yearly means are good to 0.05/3.6 x 11.4 = 0.16 Hz. If daily means scatter by 0.4 Hz within an autumn,
55 days give 0.054 Hz: three times better than needed. A pilot checks the 0.4 Hz.

## My way of finding and measuring calls (constants fixed in plan v2 after a pilot)
1. Cut to 250 Hz with a linear-phase filter. Spectrogram with windows of about 4 s.
2. Every frequency is divided by its own background over several minutes, then compared with its neighbours 1.5 to 4 Hz away.
3. A free ridge (best path) is followed through 34 to 54 Hz, the same band in every year. Its speed is limited, its shape is not
   given, and no list of start pitches is used. It must last long enough and end lower than it began.
4. The cutoff comes from the same sound played backwards: a downsweep in reversed sound is an upsweep, so what the finder reports there is
   false alarms from steady tones and noise. Cutoff: at most 5% false alarms by that count over the pilot.
5. Start pitch: a chirp (free start frequency and free rate, continuous values) fitted to the waveform of the first seconds after the onset.
   Also kept: pitch in the middle, pitch at the end, level above the background.
Pilot sound: August and November only, all years, seed 1575. No September or October sound is opened before v2 is frozen.

## Checks on my own method
- **Planted calls**: a made-up B call with a start pitch drawn evenly from 38 to 50 Hz, at several levels, added to sampled hours of every
  year. Reported: share found and error in pitch, against true pitch and level. If my finder's error depends on pitch by more than 0.02 Hz
  per Hz or its yearly error moves the slope by more than 0.02 Hz a year, my slope is not used until that is repaired.
- **Without any finder**: the average spectrum of all sampled hours of a year has a blue whale hump. Its place is measured per year.
- **Other harmonics of the same calls** (about 15 Hz, and higher ones if visible): their pitch must fall in proportion.

## Comparison with the author's calls (opened only after my table for all 652 hours is written and hashed)
- **Time**: one constant offset between the two definitions of a call's time, taken from the peak of the differences; a match is within 4 s of it.
- **Single calls agree** if, after removing one constant offset in pitch for all years, at least 90% of matched calls are within 0.5 Hz (one grid step).
- **A year agrees** if its mean, after that one constant, is within 0.25 Hz (half a step). All 11 must.
- **The slope agrees** if mine is below zero with its 95% interval (t, 11 yearly means), and the paired slope of (mine minus the author's) in the
  same hours has a 95% interval inside -0.05 to +0.05 Hz a year.
Primary yearly mean: all calls of the year pooled. Second: mean of daily means. Third: median. If score.py turns out to use another mean, I add that and say so.

## Causes of error looked for on purpose
1. **Grid of 0.5 Hz**: the author's pitch minus mine against my pitch: a sawtooth is rounding. Effect of rounding my own pitches to the grid on the slope.
2. **Edges of the grid**: my calls below 39.75 or above 47.25 Hz, by year.
3. **Other sounds taken for B calls**: a random 10 detections a year of the author's (score 2.0 and more) from the sampled hours, mixed with moments
   without a detection and with my own calls, as pictures without year or score and with a hidden shift of the pitch axis, judged by readers who did not do this work.
   Share that is a B call, by year; slope with only confirmed calls.
4. **Louder or nearer calls**: slope inside fixed classes of level above background and with equal weight to each class in every year.
5. **Recorder and sample rate**: headers; length of the files; whether one day's sound runs on into the next without a jump (three pairs a year). A clock wrong by 0.5% a year would leave
   minutes of gap or overlap every day. Slope within the second hydrophone alone (2017 to 2023) and with a step allowed at each change.
6. **Missed calls**: my calls that the author's finder does not have, by year and level, and their pitch.
7. **Season**: slope with day of year held constant.
8. **The 33 sample calls**, one by one: picture, blind reading, my measurement.

## Verdicts
- **Reproduced**: single calls, years and slope all agree as defined.
- **Trend reproduced, details not**: the slope agrees, but single calls or years do not. Say which.
- **Cannot be reproduced**: my interval includes zero, or the paired slope difference is beyond 0.05 with an interval that excludes zero, or fewer than 80% of the author's
  sampled detections are B calls, or the slope over confirmed calls differs by more than 0.05.
- **Undecided**: my own method fails its planted-call check, or an interval is wider than 0.05 either way.

## What this can never show
Why the pitch falls, whether whales listen to it, how many whales called, or that it holds at another place.
