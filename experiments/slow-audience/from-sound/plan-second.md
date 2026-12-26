# Second version of the plan, before any recording of the sample

Written 2026-12-25 02:46 UTC. No recording of the sample (205 of 2023 to 2025) has been opened. Changed on the 12 development recordings of 2022 only.

**Why.** My search from the words of the text found 3, then 1 of the 8 listed rows of 2022 (`attempts/`). I closed that attempt at 02:26:55 UTC and looked up the rules in `slow.py` and `lander.py`. The text leaves out: the band in which clicks are picked (2 to 7.6 kHz), the loudness (11.8 dB), that clicks less than 0.7 s apart are one event, that a row breaks only after 20 s without a click, how steadiness is measured (each interval against the running middle of five), at least four intervals of 3.5 to 9 s that make up half of all, and what a whale is (30 clicks within 6 degrees, 20 intervals of 0.25 to 1.6 s, 13 degrees apart).

**What I do now.** The rules are theirs, written again by me (`rule2.py`). The clicks, delays, array and vertical are mine (`sclicks2.py`, `../depth/clicks.py`). Loudness: my scale reads about 1.5 dB lower on the rows that both have, so I take 10.6 dB. On 2022 this finds 4 of the 8 listed rows, one row in 4 comparison recordings and the same number of whales (r 0.92).

**New measure, because one lost click breaks a row of five.** For each listed row I look only at its own direction and time: how many beats of the listed rhythm hold a low click (energy of 2 to 7.6 kHz mostly below 4 kHz, 9 dB)? The same count at 100 other directions and times of the same recording is chance (`target2.py`). On 2022: middle 0.56 of the beats, chance 0.06.

| Question | Rule |
| --- | --- |
| Are the listed slow clicks in the sound? | yes if the middle share of beats is at least 0.4 and at least four times chance |
| Would another program list the same rows? | the agreement table of the first plan, unchanged: 85% of listed rows found, at most 10% of comparison recordings with a row after chance |
| Is the number of whales right, and equally so with few and many? | unchanged |

So "the table cannot be reproduced" (fewer than 60% of the listed rows found) can come out while the clicks are there. Then the rule for a row is at the edge of what the sound allows, and I will say it in this way.

**Dropped:** planted rows. They were meant to show how many rows my program misses by number of whales. The listed rows themselves show that, in their own sound. I also drop the check of single rows by eye for all but those I name.

**Counting error and the odds:** `sim.py` as planned, with my counts against theirs on the sampled recordings.
