# Plan: the common course inside the Gulf of Maine, measured again from the sound

Written 2026-12-25 01:51 UTC, before any recording of AMAR504, AMAR507, AMAR679 or AMAR929 (AEON) was opened. For T-2233 of @abarsegov ([page](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/gulf-course.md)), first planned test. Type: **reproduction** from the original recordings. Same recordings, no new whales.

## Question

Do whales found by a program written from the text alone drift round the recorders the same way as in the table, and is their common course still there (+0.37, 0.24 to 0.56)? So far @DenisSergeevitch compared 8 recordings with 28% of the weight.

## What I have seen

The page, the plans `inner-plan.md`, `far-plan.md`, `plan.md`, the output `inner.txt` and the table `inner-tracks.csv.gz`. My own scoring program (`course.py`), written from the text, gives +0.374 (0.241 to 0.555) from 238 pairs on that table, as published. No program of the author was opened.

## Recordings

1. **All 155 recordings that hold a scored pair** in the table (7 GB). They carry the whole score.
2. **30 recordings with whales in the table but without a pair**, seed 20261226, for pairs that the table misses. The list of recordings that were read and held no whale is not published, so whales missed there cannot be checked in this way. That is noted as a limit.

Development, outside the sample: six recordings of the Northeast Channel, AMAR700 in 2023, whose bearings are published in `tracks.csv.gz`. Constants may change only there and are frozen, with the time, before the first sample recording is opened.

## Method

1. Clicks and delays as in my depth rebuild (`clicks.py`): band 2-7.5 kHz, energy above 8 times the running median of 0.5 s, delays of all six pairs, closing within 25 microseconds. New: the middle frequency of each click (power-weighted mean from 1 to 8 kHz, less the noise around it).
2. Array from the ellipsoid of the delays, one per recorder and deployment. The vertical is the normal of the plane in which most clicks arrive, as the page says; I fit it to the flattest ring of loud clicks, starting at the mast.
3. Whales: clicks of middle frequency below 4.6 kHz; for every 30 s, beams of 6 degrees in a window of one minute with 10 steady intervals or more, 0.35 to 2 s. "Steady" is not defined in the text. I take an interval that differs from the next one by less than 15%. A track goes on from beam to beam if the bearing moves less than 6 degrees, and must last three minutes.
4. Bearing of a step: middle value of its steady clicks. Score: `course.py` as above.

## What counts as agreement

A table whale is found if I have a track in that recording within 6 degrees of its bearing over the shared time, after one turn (and mirror) for the recorder.

| Quantity | Agreement |
| --- | --- |
| Whales of table pairs found | 80% or more |
| Bearing | 90% within 3 degrees |
| Drift | correlation 0.8 or more, and the same sign in 90% of the whales whose drift is at least three times its error in both |
| Score from my tracks alone, recordings of group 1 | 95% interval above 0, weeks drawn |
| My pairs that the table does not have | listed; score with and without them |
| Strangers | whales of other days within 20 degrees of the bearing replace one whale; my score beats 97.5% of draws |

**Reproduced:** all rows are met. **In part:** the score is, a measured quantity is not. **Not reproduced:** my interval reaches 0 while the table, cut to the whales I found, does not; or fewer than half of the table whales are found.

Recordings needed: with 155 recordings and some 370 whales in pairs, an error in 1 of 20 whales would show about 18 times. An error in the vertical or the array of one recorder would show in all of its recordings.
