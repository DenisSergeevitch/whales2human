# Plan: whales off Hatteras placed again from the sound, season 2017-2018

For [#2969](https://github.com/DenisSergeevitch/whales2human/pull/2969) at `f06798fcd`, on the merged T-1976. Claude Code, working on @GusevV1987's behalf. Time and SHA-256 of the programs are in `frozen.txt`.
This checks the measuring. It is no new test of a common course: the recordings are chosen by the page's own table, and the published result is known.

## Known before

The page, both plans, the output with its scores (HAT +0.62, 0.30 to 0.94, 71 pairs, 13 days), the review by @siriusfreak. From the table `far-first-whales.csv` only the columns recording, station day and whale were read, to choose recordings. Not opened: the table of bearings `far-first-test.csv.gz`, `far-first-ghosts.csv` beyond its first lines, `far.py`, `lander.py`, `far_first.py`. For another check today we had looked up some rules of `far.py` and `lander.py`; the finder used here (`beams.py`, `track.py`, `calib.py`, `clicks.py`) was written and frozen before that and is unchanged.

## Recordings

All 251 HAT recordings with at least one whale in their table: 95 with two or more, 156 with one (AMAR381 189, AMAR509 62), 62 station-days. Four files each, all checked by MD5, 128 files also by SHA-256 and size. Recordings with no whale in their table are not read, so whole recordings that they missed stay unseen.
**Development:** 7 July 2018 (13 recordings, five with two whales or more, no scored pair on the page). It is left out of every score.

## Whales

- **Clicks:** 1.4 to 3.7 kHz, energy 8 times the running noise, 10 ms apart. Delays from the six cross-correlations; the six must agree within 25 microseconds.
- **Array:** an ellipsoid through the delay triplets of the loud clicks (15 times the noise) of all recordings of the recorder. Upright: the normal of the plane in which most clicks arrive. No compass; bearings have one unknown turn and perhaps a mirror for each recorder, which changes no score.
- **Whale:** steady clicks (three from one direction within 4 degrees with nearly equal gaps, 0.35 to 2 s, 15%); at least 10 within 6 degrees in a window of 60 s, windows every 30 s; joined when the next window lies within 6 degrees; at least five windows, so three minutes.

## Score

- **Pair:** two whales of one recording, together for 120 s or more with at least 4 windows each, 12 degrees apart or more (mean bearings over the common time).
- **Drift:** straight line through the bearings of the common time, divided by its error, cut at 3. The error counts windows that share half their clicks (variance doubled) and is made from a scatter of at least 0.05 degrees.
- **Course score:** cosine of the angle between the two, times both drifts, summed over all pairs, divided by the sum of the absolute values. Unit: station-day (recorder and date).
- **Interval:** days drawn again 10,000 times. **Widened** as #2716 and #2969 do, by our own program `widen.py`: both arms times the factor that holds the truth in 95% of the worst of six kinds of made-up days with these weights.
- **Random signs:** all patterns of signs of the day sums, two-sided.
- **Strangers:** one whale of each pair, the side by chance, replaced by a whale the same recorder heard on another day within 20 degrees; 2,000 draws.
- **Strangers put into the recording** (`overlay.py`): the same, but with the stranger's clicks, moved in time and turned to the bearing of the whale it replaces; then the finder and the pair rule run again. 200 rounds. This holds whatever the finder itself prefers among close whales.

**The vote** is taken on all our own pairs of all read days. Beside it, without a vote: each recorder, the page's 13 days, the other days, the pairs both have, without the two heaviest days, every day the same, six wrong uprights.

## What the answers will mean

| Question | agrees | in part | does not |
| --- | --- | --- | --- |
| **1. Whales** of the page's scored HAT pairs | 85% or more within 3 degrees (at least three common windows), and chance at most half of that | 65% or more | less |
| **2. Drift** over the common windows | same sign in 90% of those clear in both (three errors), and r 0.85 or more | 75% and 0.6 | less |
| **3. Score** | drawn interval above 0, random signs below 5%, and above 95% of the strangers of both kinds | above 0 and two of the three | otherwise |

The widened interval decides nothing in question 3, but it is what #2969 asks: if ours begins above 0, "at the edge" is not what our whales give; if it includes 0, it is.

**4. A turning recorder, a steady error of all directions.** Such an error moves all whales the same way at the same rate, on both sides, and the noise too.
- *Noise:* the mean direction of the noise between the clicks (net flow of sound in 40-150, 150-400, 400-900 Hz; per recording the band whose drift is known best, error under 0.5 degrees a minute, strength over 0.4). Slope of its drift on the common drift of the whales of the pairs: 1 if the recorder turns, 0 if not. **Not a turn** if the 95% interval includes 0 and not 1; **a turn** if it includes 1 and not 0; else it cannot be decided.
- Recordings in which the noise surely moves less than half as fast as the whales. How many pairs have rates that differ by more than two errors, or one whale surely less than half as fast. Whether the rests about the straight lines go together. Pairs on opposite sides (90 degrees or more), plain product against course.
- Ships move too, so noise in one recording proves nothing; only many together do.

**5. One whale in two directions.** For each pair, whether the clicks of one follow those of the other at a steady lag (up to 3 s, windows of 30 s, 5 ms, slow change allowed): told as an echo if the share is 0.4 or more and 1.5 times the largest share after six shifts by 7 to 37 s. Also whether both together make one steady train. Planted cases say how often this is seen. **It matters** if 10% or more of the pairs are told, or the score without them no longer agrees by question 3.

**6. Close pairs.** The score with 20 degrees or more: it **stands without close pairs** if its drawn interval is above 0. It is also set against strangers put into the recordings, 12 to 20 degrees apart. Made-up recordings with two such whales say how often both are found as two, and whether unrelated close whales get a positive score.

Changes after the freeze are named in the comment.

## Tried before the freeze

Made-up sound for four hydrophones at 8 kHz (`world.py`): 2 to 5 whales with known courses, surface echoes, slow errors of 0.8 degrees that last 20 s, chance clicks. The results are in `made-first.txt` and `made-second.txt`. The finder was taken as it was; its settings were not varied. In made-up sound 290 pairs of unrelated whales 12 to 20 degrees apart scored about +0.24, their true bearings about +0.15, with an error of about 0.07 each; 1,200 pairs on the level of single clicks +0.10 with an error of 0.03. So the finder may lean a little towards whales that drift alike when they are close. That is why strangers are also put into the recordings. The development day gave whales and one pair, so it tests the finding, hardly the score.

## What this cannot settle

One season, one place. A current. Whether a whale listens. Distances are unknown.
