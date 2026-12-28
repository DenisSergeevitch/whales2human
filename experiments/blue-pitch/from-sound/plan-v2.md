# Plan v2: the method frozen after the pilot

Written 2026-12-25T02:29:08Z. The sampled September and October hours were being downloaded and cut to 250 Hz while this was written; none was opened, drawn or measured.
Still closed: the author's score.py and calls.parquet, and the values in daily.csv and sample_calls.csv.
Plan v1 stands where this page is silent. Two critics who did not do the work attacked v1; most of the changes are theirs.
Seen before this freeze: the pilot (56 hours of August and November). Its pitch by year was seen too, and it falls (about 45.2 Hz in 2015 to 42.2 Hz in 2026, one second after the start). So the direction is no surprise to me.

## The finder, frozen (finder.py, SHA-256 8a86df816c5036d4f2781e6a6d74db9d2b4f4123003927586b2a79addbe8cbc5)
1. Sound at 250 Hz. Hann windows of 512 samples (2.05 s) every 64 samples (0.256 s), 2,048-point transform.
2. Each frequency in dB above its own noise: the 20th percentile of 10 min blocks, half overlapping, divided by 0.223 (that percentile of pure noise). The median over 34 to 54 Hz of the moment is taken off when it is above -1.6 dB (broadband sound).
3. Free ridge of 30 windows (7.7 s) in 34 to 54 Hz, the same in all years: from one window to the next it may rise 0.12 Hz or fall 0.37 Hz. Level per window 25 tanh(dB/25), at least -3. Score = mean level.
4. A start is where score minus half the level of the best lead-in (8 windows, up to 0.5 s before) is greatest within 1.5 s, and the score is at least 5 dB above that lead-in.
5. Kept when: at least 75% of windows are 3 dB or more above noise; the first 2 s average at least 5 dB and at least score-6; the last 2 s at least 3 dB; a curve c + A exp(-t/tau) fitted to the ridge (weights by level) falls 1.5 to 6 Hz in 7.4 s with a scatter of at most 0.45 Hz.
   Not kept: the second, lower part of a B call (a ridge began 9 to 16 s earlier and 1.5 to 6 Hz higher). Of two starts within 4 s the clearer one stays.
6. Start time: the sound is turned by the fitted curve so that the call stands still; the start is where its strength, followed at 1 Hz, first stays above half of its usual value.
7. **Start pitch**: chirp fit (free pitch within 1.5 Hz of the ridge, free rate, continuous values) to the first 2 s, read in the middle, 1 s after the start. **Middle pitch**: the same for 3 to 8 s after the start, read at 5.5 s.
8. **Cutoff: score 12.** In the pilot 1,161 finds, and 54 (4.7%) in the same sound backwards. Finds from 9 up are kept as a second, looser list (2,513, 9.2% backwards).

Why a middle pitch: a late start reads too low, by up to 0.8 Hz a second. The middle does not care.

## Planted calls in the pilot (1,505 planted, 800 found at 12; half free shapes, half loud pilot calls transposed with their own echoes)
Middle pitch: typical error 0.06 Hz; error per Hz of true pitch +0.001 +-0.001, per dB -0.001 +-0.001, per year +0.001 +-0.002.
Start pitch: typical error 0.25 Hz (low by 0.38 Hz when a call swells slowly); per Hz +0.005 +-0.006, per dB -0.005 +-0.006, per year +0.001 +-0.006.
Share found: 12% at 11 to 14 dB, 49% at 14 to 17, 79% at 17 to 20, 90% above. No strong dependence on pitch (45 to 54% between 39 and 47 Hz). So faint calls are lost, but pitch does not decide which.

## Numbers that decide
- My yearly value: mean of the hour means, hours with 3 or more calls. Second: all calls pooled. If a year has fewer than 15 such hours, the looser list (score 9) is used for all years.
- The author's calls: all with score 2.0 and more that start in the sampled hours. Second: 3.0 and more. An hour is compared when both lists have 3 or more calls in it.
- Paired slope: line through the 11 yearly means of (mine minus the author's) in the same hours, t interval with 9 degrees of freedom. Done for start pitch and for middle pitch.
- Uncertainty inside a year: resampling of blocks of 7 days.

## One verdict, in this order
1. **Undecided** if my method fails on the sampled hours: planted calls (100 a year, made once, after my table is hashed) whose slope of error by year has an interval not inside +-0.02 Hz a year, for the pitch used; or readers confirm fewer than 85% of my own calls.
2. **Cannot be reproduced** if the interval of my own slope, for start and for middle pitch, does not lie below zero; or if the paired slope lies wholly outside +-0.05 for both.
3. **The fall is there, its rate is not settled** if neither paired slope lies wholly inside +-0.05, or my slope is more than 0.05 from -0.240, or the author's own calls in the sampled hours give a slope more than 0.05 from -0.240.
4. **Reproduced** otherwise. Each of these turns it into *reproduced with a reservation*, named: (a) slope with equal weight to each class of level more than 0.05 from the plain one; (b) 2017 to 2023 alone, one hydrophone: slope not below zero or more than 0.05 away;
   (c) hump of the average spectrum, no finder: slope not negative, or more than 0.08 from my middle pitch; (d) with day of year held constant: more than 0.05 away; (e) gaps or jumps in the files that could hide a wrong clock; (f) yearly differences, after one constant, with a root mean square over 0.15 Hz.
Everything else is described and has no vote.

Labels of their own, whatever the slope says:
- **Single calls**: matched within 4 s after one constant offset in time (the peak of the differences). Share of the author's calls I have and the reverse, by year. Pitch agrees when at least 90% of matched calls are within 0.5 Hz after one constant, and more often than calls paired at random within the same hour. If random pairs do as well, single calls cannot be tested and I say so.
- **Absolute pitch**: the constant itself. Over 0.5 Hz is reported as a difference in what "start" means.
- **What the author's detections are**: pictures, 20 a year of the author's (10 with score 2 to 3, 10 with 3 and more, weighted back to the real mix), 10 a year of mine, 22 with a planted call and 22 empty moments, shuffled, no year, no score, pitch axis shifted by a hidden amount. Three readers each. Choices: B call here, B call but starting elsewhere, other whale sound, ship or other, nothing, cannot tell. Majority counts; "cannot tell" shown both ways.
- **Spring null**: 55 random hours of April to June 2016 to 2026 (seed 1576): how many finds a hour when song is nearly absent, and what they are.
- **The 33 sample calls**: picture, blind reading and my measurement for each.
- **Clock**: three days for each hydrophone, sound across every 600 s mark (the originals are 10 min files) and midnight: runs of zeros, repeats, jumps. A steady electronic line in the spectrum, if there is one, followed over the years.
- **Other harmonics**: only show that a ridge belongs to a harmonic call; no vote on the slope.
