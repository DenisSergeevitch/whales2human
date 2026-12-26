# T-1976 off Hatteras, again from the sound: what failed, and what came after the first score

Frozen 19:33:17 UTC, first score about 19:34, the page's table of bearings opened 19:34:49 (25 December 2026). No frozen program was changed after the score. For publishing, `$ROOT` was put in the place of our folder's path in `all.sh`, `all2.sh` and `critic_*`. So the published `all.sh` does not give the SHA-256 in `frozen.txt` (`7300f443…`), all other frozen files do.

## Failed or misleading in our own plan

1. **Question 3 missed two of its three limits.** All our pairs give +0.373 (-0.052 to +0.698), random signs p 0.15. Only the strangers were beaten. By the plan: does not agree. This stays the vote.
2. **The rule for steady clicks was too loose** (`beams.steady`): it counts a click if any earlier and any later one from the same direction are at nearly equal distances, not consecutive ones. Among 60 random arrivals a minute it finds ten steady ones in 90% of minutes, the rule of consecutive intervals in 2% (`outputs/later/loose.txt`). The rule was written before we read `far.py` and passed our made-up recordings, because their chance clicks are few. Of our 259 tracks without a partner in the page's table, 60 have no window with ten consecutive steady intervals, of 349 in the table one. (These counts leave no day out; the development day is in them.)
3. **The noise test for a turning recorder was a poor one.** By its frozen rule it said "a turn": slope +0.65 (0.05 to 1.30). But the direction of the noise is often that of the whale: 119 of 524 tracks lie within 15 degrees of low noise, 8% would be chance. Taken only where the noise lies 30 degrees or more from the whales of the pairs it cannot decide: +0.60 (-0.60 to 1.85), 21 recordings (`outputs/later/first-apart.txt`).
4. **Question 6:** from 20 degrees up the drawn interval includes 0, so by the plan the score does not stand without close pairs.
5. The planted cases for question 5 were counted before the freeze only as told pairs of all pairs. The share of the planted ones that is told (52 of 54; 12 others told besides, of 247) came after (`outputs/made/twice-seen.txt`).

## Written after the first score

| Program | What it asks | Output |
| --- | --- | --- |
| `extra.py` | which days and tracks our further pairs come from | `outputs/later/*-extra.txt` |
| `rhythm.py` | whether a track has a whale's rhythm | `outputs/later/*-rhythm.txt` |
| `loose.py` | how often random arrivals pass | `outputs/later/loose.txt` |
| `second.py` with `tracks2.py` | the stricter reading. `tracks2.py` was written for the check of #2388 after looking up `far.py`, unchanged here | `outputs/second/` |
| `grid.py` | six settings of it: consecutive or not, link of 3 or 6 degrees, clicks 11.8, 15.1 or 20 times the noise | `outputs/later/grid.txt` |
| `noise_all.py`, `noise_sum.py`, `turn2.py`, `apart.py`, `heading.py`, `still.py`, `ship.py` | the noise against the whales, by distance between the two; whether its direction stays | in `outputs/later/`: `*-turn2.txt`, `*-apart.txt`, `first-noise-all.txt`, `first-heading.txt`, `still.txt`, `*-ship.txt` |
| `shiplike.py` | whether tracks on a noise source keep their interval like a machine | `outputs/later/*-shiplike.txt` |
| `diff.py`, `look.py` | single whales that differ, window by window in the raw clicks | in `outputs/later/`: `*-diff.txt`, `look.txt` |
| `stable.py` | whether the printed digits hold with other seeds | `outputs/later/stable.txt` |
| `twice_seen.py` | how many planted whales in two directions are told | `outputs/made/twice-seen.txt` |

**Planned, and not in the README:** the six wrong verticals, 10 degrees off, give +0.35 to +0.44, five of the six intervals above 0, the sixth -0.003 to +0.687 (`outputs/first/h-tilt-*.txt`).

**All readings of the score that were run after it:** the planned tracks with a rhythm in 30, 50 or 70% of windows (+0.47 to +0.50, all intervals above 0, all widened ones including 0), with longer tracks, without tracks on a noise source (+0.16, -0.19 to 0.62); the stricter reading, its six settings, six wrong verticals of it (+0.50 to +0.66), without tracks on a noise source (+0.35, -0.04 to 0.74). The page's own table without such tracks +0.55 (0.06 to 0.93). None of them votes.

## Differences by example

- **Whose bearing?** At AMAR509 `20180412T104456Z` whales 0 and 2 of the page lie 4 to 5 degrees from ours. In our geometry the raw clicks peak at our bearing (50 to 80 clicks within 1.5 degrees, 0 to 14 at theirs). Both whales are 27 degrees above the plane; whale 1, at 3 degrees below it, agrees. So the two verticals differ a little; which one is right we cannot tell. Turned by one angle for each recorder, 401 of all their 410 whales lie within 3 degrees.
- **Theirs, not ours:** four of the page's 71 pairs are missing in ours. Two are 12.7 and 12.9 degrees apart in theirs and under 12 in ours. In the two others (16 degrees apart) one whale is split in ours, and the matched piece covers another time.
- **Ours, not theirs:** dense streams of 80 to 190 clicks a minute from one direction with hardly any consecutive steady intervals, for example AMAR381 `20180630T230050Z` track 6 and `20180622T104050Z` track 3. They may be several whales or none; our loose rule lets them in. Others, such as `20181003T012050Z` track 4, have a clear rhythm and are likely whales that the page's rules did not follow.

## Not done

JAX (six pairs on two days of the page's test), VAC and CHB (no pair). HAT recordings without a listed whale: whole recordings that the page missed stay unseen. Nobody listened to the sound.

## Found by the checking agent, before we posted

The numbers stood. Three things that we had not done were run by the checking agent: only the rule for steady clicks changed (`outputs/critic/loose_swap_*.txt`), the slope of the noise for recordings with and without a pair (`outputs/critic/last.txt`), and tracks from whole windows only (`outputs/critic/edge.txt`).

**Where the plan's words and the program differ.** Scored again, two of them change nothing:

- Random signs are all patterns up to 20 days, 400,000 at random above. With all patterns for our 22 days p is 0.151 too.
- Half-empty windows at both ends of a recording count, so 34 of 573 tracks cover less than the stated three minutes, 21 of them about 150 s (`outputs/later/cover.txt`). With whole windows only: +0.37 (-0.07 to 0.72). `outputs/critic/edge.txt` says 21 because its limit was 179 s.

Not scored again:

- The limits 0.35 to 2 s hold for the gap before a click. The gap after it may be 0.30 to 2.3 s.
- The plan does not say that clicks must fit the shape of the array within 15%, that a second whale within 4 degrees of the first is not taken, and that a stranger put into a recording must last 80% of the common time.

**Two sums in the plan were made by hand and not saved:** unrelated made-up whales 12 to 20 degrees apart, about +0.24 over 290 pairs, and +0.10 (error 0.03) over 1,200 pairs of single clicks. The saved tables (`outputs/made/bias-*.txt`) give +0.26 over 250 pairs (`outputs/critic/second_check.txt`). Four new runs of single clicks after the score give 0.00 to +0.07 (`outputs/made/close-world-*.txt`).
