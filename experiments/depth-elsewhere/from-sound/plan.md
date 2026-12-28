# Plan: whale depths at Savannah Deep and Wilmington, measured again from the sound

Written 2026-12-25 01:42 UTC, before any recording of these eight recorders was opened. For T-2559 of @abarsegov
([page](https://github.com/DenisSergeevitch/whales2human/blob/main/discoveries/shared-depth-elsewhere.md)). Type: **reproduction** from the original recordings. Same recordings, no new whales.

## Question

Does a program written from the text alone find the same whales at the same bearing, distance and depth, and do its own depths give the same answer (+0.43, and +0.37 less strangers)?

## What I have seen

The page, both plans, the outputs and all 667 rows of `elsewhere.csv`. No program of the author was opened (`elsewhere.py`, `lander.py`, `scan.py`, `vertical.py`, `echo_check.py`). From the texts I know: band 1.4-3.7 kHz for the 8 kHz files, four hydrophones about 50 cm apart at right angles, delay of the surface echo, whales within 4 km and below 150 m, depth of the sea floor 790 m (SAV) and 460 m (WIL).

## Recordings

Seed 20261225, numpy default_rng, names sorted before drawing (`draw.py`).
1. **All 70 recordings that hold a scored pair** (two whales 15 degrees or more apart). They carry the whole result.
2. **30 drawn from the other table recordings.**
3. **40 recordings that are not in the table,** drawn among those that start within 3 h of a table recording of the same recorder. For whales the table misses.
4. **20 recordings that are not in the table,** drawn from all others of the eight recorders. To see what the program finds where nothing is expected.

Why this many: if one table whale in ten were wrong, 70 recordings with some 240 whales show about 24 of them; 60 recordings outside the table show at least one missed whale with 95% probability if 5% hold one.

Development, outside the sample: up to eight recordings of Blake Escarpment (AMAR705 at 16 kHz, AMAR508 at 8 kHz), whose published minute depths I may look at. Constants may change only there. They are frozen, with the time, before the first sample recording is opened.

## Method

1. **Clicks.** Band 2-7.5 kHz (16 kHz files) or 1.4-3.7 kHz (8 kHz files). Energy summed over four channels, smoothed over 1 ms, against the running median of 0.5 s. Peaks above 8 times the median, 10 ms apart or more.
2. **Direction.** Delays between all six pairs of hydrophones from the cross-correlation of 8 ms around the peak, sixteen times finer than the samples. A click counts if the six delays close within 25 microseconds.
3. **Array.** Not taken from the author. Delay triplets of loud clicks lie on an ellipsoid; its symmetric root gives directions. Upright: a click and its surface echo lie in one upright plane, so the axis at right angles to all such pairs' cross products is the vertical. The result must agree with the mast axis within 15 degrees. Bearings are then known up to one turn (and a mirror) for each recorder.
4. **Whales.** Clicks are linked in direction and time. Tracks closer than 6 degrees in direction and not overlapping are joined if the direction fits.
5. **Echo.** For each track the delay is searched at which later clicks come from the same bearing (8 degrees) and from the elevation which that delay requires. The delay may drift by up to 3 ms per second. The delay must beat all delays outside its own neighbourhood by half.
6. **Place.** Floor depth H, sound at 1,500 m/s. With delay t and elevation e: R = (4H^2 - (ct)^2) / (2ct + 4H sin e), depth = H - R sin e, distance = R cos e. The elevation of the echo is a check that is not used for the depth.
7. **Whale depth.** Middle value over the clicks with an echo, without an opening stretch in which the whale sinks faster than 0.5 m/s over 60 s. Entry: at least 40 clicks with an echo over 90 s or longer, depth 150 m or more, distance 4 km or less.

## What counts as agreement

A table whale is **found** if I have a whale in that recording within 6 degrees of its bearing, after one turn per recorder. If several fit, the nearest in distance is taken, each of mine once.

| Quantity | Agreement |
| --- | --- |
| Whales of the table found (depth measured) | 75% or more. Whales whose clicks I hear but whose echo I cannot fix are counted apart |
| Bearing | 90% within 3 degrees |
| Distance | middle ratio 0.90 to 1.10, and 75% within 20% |
| Depth | middle difference (absolute) 50 m or less, and 75% within 100 m |
| My whales that are missing in the table | listed one by one. More than 30% of my whales in the 70 recordings is a finding |
| The result | from my whales alone, in the 70 recordings, both correlations above 0 with 95%, days drawn |

**"Usual" is not defined in the text** (recorder, distance, bearing). I take, for each recorder with 15 whales or more, a least-squares fit of depth on 1, log distance, cos and sin of bearing, and only the mean otherwise. Strangers: mean of what is left for whales within 700 m, three days or more away, two or more of them; whales with fewer are left out. I run this rule on the published table first. If it does not give the published numbers within 0.05, I report which open choice matters.

For the usual I need whales of other recordings: my own whales of all sample recordings. As a second reading, usual values fitted on the table.

**Reproduced:** all rows of the table above are met. **Reproduced in part:** the result is, but a measured quantity is not. **Not reproduced:** my correlation has an interval that reaches 0 while the table, cut to the whales that I found, does not; or fewer than half of the table whales are found with a depth within 100 m.
If the disagreement is mine, I say so and repair it, and both runs are kept.
