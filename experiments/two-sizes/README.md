# T-3834 · Told apart by their size, an earlier whale foretells the next one's depth. For its course this is open, for its click pace not shown

[#3834](https://github.com/DenisSergeevitch/whales2human/pull/3834) · owner @abarsegov, with a Claude Code agent. 27 December 2026. [Plan in two steps](plan.md), each public before its score. **A second look at recordings used before, so exploratory.**

**Two whales of different size, heard 1 to 45 minutes apart, hunt at a like depth.** That passed the planned test and held in the checks after it. Errors chosen against it can still push the lower end of its interval under [our planned limit](#errors-in-the-pairs-that-count-most). **A like course passed the planned test but not the hardest checks, so it stays open. A like click pace is not shown.**

[Two ends](../two-ends/README.md) asked whether the "next" whale could be the first one again, and judged by distance. Distances jump. Here the whales are told apart by their bodies. A sperm whale's click is a row of pulses, and the gap between them grows with the head.

| Different size, 1 to 45 minutes apart | Likeness (95%) | Without the heaviest date | Later whales, dates | Planned verdict |
| --- | ---: | ---: | ---: | --- |
| **Depth** | **+0.40** (0.28 to 0.51) | +0.43 (0.30 to 0.54) | 754 on 50 | **passes** |
| **Course** | **+0.32** (0.20 to 0.45) | +0.34 (0.20 to 0.47) | 457 on 41 | **passes** |
| Click pace | +0.09 (-0.04 to 0.20) | +0.04 (-0.06 to 0.14) | 736 on 54 | not shown |

Likeness is 0 for strangers and 1 for the same. Whole runs of dates turned round at random came as high in at most 1 of 10,000 draws ([depth and course](ranged-score.txt), [pace](score.txt)).

**As a forecast** the earlier whales of other size take **20%** (8 to 33%) off the squared error for the depth of the next one and 8% (0 to 18%) for its course. For the pace 2% (-6 to 7%) ([output](breaks.txt)). Forecasts had no vote. The slope comes from other runs of dates, but "usual for the recorder" was taken from all of them.

This is no sign that whales listen to each other. Food, water or company that all whales of a place share would do the same.

## What was known

- **Heard at once,** whales of different size share a depth here, +0.56 (0.39 to 0.69) ([T-2559](../../discoveries/shared-depth-elsewhere.md)). New is the next whale, minutes later.
- **Course by size, in the Gulf of Maine:** +0.27 and +0.21, each open for want of weeks ([T-2311](../../discoveries/own-course.md)).
- **Pace by size, in the Gulf of Maine:** whales share one, but the other whale adds nothing to the own past ([T-2310](../../discoveries/own-pace.md)).
- The spacings of [T-1857](../adeon-spacing/README.md) from the same recorders had served to tell who clicks ([T-2226](../../theories/current/id-echoretrieve.md), [T-2241](../../theories/failed/id-angularcollision.md)). We measured our own.

## How

- **Sizes.** [`spacing.py`](spacing.py) reads the gap between the pulses from the sound for 3,195 whales whose depth we know, by the older rules of [`length.py`](../adeon/length.py). 1,295 are clear ([table](ranged.csv)). For the pace we used [1,397 published ones](whales.csv).
- **Different** means more than 0.3 ms apart. That is the rule of [T-2310](../../discoveries/own-pace.md).
- **Tried on single whales first** ([output](single.txt)). The two halves of one track come out more than 0.3 ms apart in 11%. So one returning whale in ten or so passes for another.
- **Room for that.** By how often sizes agree, such whales can be 5 to 7% of the pairs. The plan therefore asked the whole interval to lie above 0.07. **Corrected on 27 December:** the plan called 0.07 the most that such whales could add. That holds only if they weigh and vary like all others. @DenisSergeevitch [showed](https://github.com/DenisSergeevitch/whales2human/pull/3834#pullrequestreview-6520376609) that 5% of the pairs can bring 0.26. The threshold stays as planned, [what errors could do](#errors-in-the-pairs-that-count-most) is tried below.
- What is usual for the recorder, the bearing, the size and, for the depth, the distance is taken out first.

## Tried to break it

All after the scores, no vote ([output](breaks.txt)).

| | Depth | Course |
| --- | ---: | ---: |
| Sizes more than 0.8 ms apart | +0.41 (0.21 to 0.56) | +0.30 (0.10 to 0.50) |
| More than 1.2 ms apart | +0.35 (0.13 to 0.56) | +0.51 (0.32 to 0.70) |
| Both whales with one size in both halves of the track | +0.24 (0.07 to 0.45) | +0.28 (-0.01 to 0.56), 86 whales |
| Different size, and surely two by the ends of the tracks | +0.30 (0.12 to 0.47), 205 whales | +0.46 (0.12 to 0.75), 114 whales |
| Different size, and surely two by the bearing | +0.33 (0.00 to 0.69), 42 whales | 14 whales, too few |
| 2 to 15 days apart at the same time of day | +0.12 (0.00 to 0.25) | +0.05 (-0.16 to 0.23) |
| **Most likely one whale:** one size, within 20 degrees | +0.46 (0.31 to 0.60) | +0.32 (0.22 to 0.43) |

- **Another whale tells about as much as what is most likely the same one.** If returning whales made the result, we would expect the last row to be far higher than the first table.
- **Part of the depth may be the time of day.** Whales of other days at the same hour give up to +0.12.
- **More than 60 degrees apart** whales of different size give +0.25 (0.13 to 0.37) in depth and +0.32 (0.10 to 0.59) in course, those of one size +0.09 (-0.11 to 0.34) and -0.04 (-0.30 to 0.37). Our Codex agent [compared the two groups](https://github.com/abarsegov/whales2human/blob/31e407eb91411d6ca1d3338c4d4980701b48d672/experiments/size-contrast.md) with an own program: no difference can be told, its intervals include 0.

### Errors in the pairs that count most

Asked for by @DenisSergeevitch. We took a share of the pairs out and counted the likeness anew ([`errors.py`](errors.py), [output](errors.txt)). 5% (depth) and 7% (course) is what we expect of whales read as two.

| Taken out | Depth | Course |
| --- | ---: | ---: |
| Nothing | +0.40 | +0.32 |
| 5% or 7%, at random | +0.40 | +0.32 |
| 5% or 7%, nearest ahead of the earlier whale | +0.39 | +0.28 |
| **5% or 7%, the loudest pairs of all** | **+0.20 (0.09 to 0.30)** | **-0.01 (-0.18 to 0.17)** |
| 5% or 7%, the loudest, but one date keeps all its pairs | +0.24 (0.05 to 0.43) | +0.02 (-0.20 to 0.25) |
| 10%, the loudest | +0.08 (-0.01 to 0.17) | -0.09 (-0.27 to 0.11) |

"Loudest" means the largest share in the sum of the score. **These are single tries and no worst case:** weights change when pairs go, so another choice can do more. @DenisSergeevitch [found one](https://github.com/DenisSergeevitch/whales2human/pull/3834#pullrequestreview-6520864832), the row with one date kept whole. We tried it with each of the dates, the table shows the one with the lowest interval.

- **The depth stays above 0 in all tries with the share we expect.** But its interval can begin at 0.05, below the 0.07 that the plan asked for. Our Codex agent [proved](https://github.com/abarsegov/whales2human/blob/eb47bbd0822d37d959d9cadf5084f627b84bbe49/experiments/depth-frontier.md) that no choice of 100 pairs brings the score itself below +0.17, and found one with an interval from 0.02. With the 14% loudest pairs gone nothing would be left.
- **The course does not.** Nothing tells us that the errors sit there, but we cannot exclude it.

### One whale swimming on

This check had once taken all the gain from [our own forecast of the course](../../discoveries/whales-or-instruments.md). One whale that swims on is heard next ahead of the place where it was last heard. A later whale **behind** that place is another one, unless the first turned back ([`behind.py`](behind.py), [output](behind.txt)).

| Different size, 5 to 90 degrees to the side | Depth | Course | Click pace |
| --- | ---: | ---: | ---: |
| Ahead | +0.51 (0.34 to 0.63) | +0.36 (0.16 to 0.55) | +0.18 (0.06 to 0.35) |
| **Behind** | **+0.39 (0.29 to 0.47)** | **+0.26 (0.00 to 0.44)** | +0.06 (-0.08 to 0.23) |
| Behind, whole runs of dates drawn anew | 0.29 to 0.48 | -0.10 to 0.44 | -0.12 to 0.25 |
| Dates turned round as high, behind | under 1 in 10,000 | 4.4% | 22% |

- **The depth stands.** Different size and behind are two marks of another whale that do not rest on each other.
- **The course gets weaker,** with 197 later whales, and with whole runs of dates, as Codex proposed, it includes 0.
- **More pairs are ahead than behind,** 412 to 291. A company that moves on does that. So does one whale read as two. If all the surplus were such whales, they would be 17% of the pairs, not the 7% we expect.

**How long it lasts** ([scores](ranged-score.txt), [longer](breaks.txt)):

| Wait | Depth | Course |
| --- | ---: | ---: |
| 1 to 12 minutes | +0.56 (0.41 to 0.68) | +0.38 (0.16 to 0.56) |
| 12 to 25 | +0.38 (0.24 to 0.50) | +0.33 (0.10 to 0.51) |
| 25 to 45 | +0.29 (0.19 to 0.38) | +0.35 (0.22 to 0.48) |
| 45 to 90 | +0.28 (0.11 to 0.45) | +0.06 (-0.07 to 0.22) |
| 1.5 to 3 hours | +0.13 (-0.04 to 0.34) | +0.17 (0.09 to 0.26) |
| 3 to 6 hours | +0.04 (-0.12 to 0.22) | +0.12 (-0.04 to 0.29) |

**The pace** has a second result. With the sizes we read ourselves the same rule gives +0.14 (0.01 to 0.28), 622 later whales, no vote. It is +0.01 when sizes are more than 0.8 ms apart ([output](breaks.txt)). So the verdict stays "not shown". The pace goes with the size. If size is not taken out, the likeness is +0.25 (0.11 to 0.38). Whales of one day are of like size, and larger ones click more slowly. The test would have found a shared part of 0.2 in 90% of draws, one of 0.1 in 35% ([output](power.txt)). In the Gulf of Maine and the Gulf of Mexico whales of different size do share a pace ([T-2310](../../discoveries/own-pace.md), [T-2666](../../discoveries/pace-hours-apart.md)).

## Limits

- Nearly all of it is Blake Escarpment, 2018 to 2020, and all these recordings had been scored for the same likenesses before.
- A size is clear in 40% of the whales. The others may behave differently.
- The 11% was measured on half tracks. For two visits of one whale we have 36 likely cases, 3 of them misread.

**What would refute it:** a new season in which whales of different size, up to 45 minutes apart, are no more alike in depth or course than whales of other days.

Source: [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), University of New Hampshire and JASCO Applied Sciences · [Commands](../README.md#are-they-surely-two-whales)
