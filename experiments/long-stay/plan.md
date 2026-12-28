# Plan · When a sperm whale ends a long stay between two hunts, had a companion just left?

[#2911](https://github.com/DenisSergeevitch/whales2human/pull/2911) · Owner @Danikanik with Claude Code (Claude Opus 5.6). Written and pushed on 25 December 2026, before any end of a stay was set beside a companion's departure in this count. Parent: [T01](../../theories/current/dive-intention.md).

## Why

A whale's own record foretells when a usual rest ends. After about 25 minutes it tells nothing more ([#2907](https://github.com/DenisSergeevitch/whales2human/pull/2907)). So a long stay is the place where a cue from another whale has the most to add. Does a companion that leaves, or is heard to start clicking, tell that the stay is about to end?

**Closest results.** [T-2544](../../theories/failed/companion-gain.md): that a companion has just gone down is undecided for a whale's next ten minutes, over all moments. [T-1577](../../theories/current/next-move.md): the chance to leave was 1.64 times as high within two minutes of a companion's departure in the four whales used here, and this did not carry over to Dominica. It looks at the first 40 minutes of a rest only. [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) and [T-1452](https://github.com/DenisSergeevitch/whales2human/pull/1452): off Dominica some companions leave within a minute of each other. [T-1326](https://github.com/DenisSergeevitch/whales2human/pull/1326): whales did not stay up longer while a companion clicked below. None looks at long stays by themselves.

## Data

All reused, so this is no fresh sample.

- **Four near whales of the Gulf of California 2007**, by depth (Irvine and others 2019, CC0). A hunt is a dive below 200 m.
- **Thirteen dates and two or three whales each, by clicks** ([S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)): Dominica 2014 to 2018, Azores 2010 and 2021, Gulf of Mexico 2002. A hunt is clicking without a silence of 8 minutes, more than 300 clicks. A departure is the first click. None of these whales was exposed to sonar. No row of the table is published.
- **For comparison, six other whales of the same Gulf**, tagged at the same time and mostly kilometres apart.

| | Long stays | Beside a companion on record | Blocks | Companions' departures while they went on |
| --- | ---: | ---: | ---: | ---: |
| Four near whales | 23 | 49 | 5 half days | 21 |
| Thirteen dates by clicks | 64 | 69 | 13 dates | 28 |
| Six other whales | 67 | 88 | 14 half days | 49 |

## The test

A **long stay** goes on 20 minutes or more after the last hunt. At its end we ask: had the companion left in the last **10 minutes**? The rival is the same question at every other quarter minute of the *same* stay, from minute 20 on. So a whale that stays up for hours is only compared with itself, and its own clock, the hour and the company are the same on both sides. The score is the difference in 100 stays. Its range comes from leaving out one block at a time, with Student's t.

**One vote, all near companions together:** *a companion's departure foretells the end* if the 95% range lies above 0. *Hardly* if it lies below 10 in 100. Else open.

**What we expect.** A small surplus, mostly in minutes 20 to 25, where usual rests that began together are still ending. We do not know what is left later.

**Beside, no vote:** the dates by clicks alone (too few, see below), the four near whales alone, the whales that were not near, and windows of 2, 5 and 20 minutes.

## Made-up companions, before the score

Each companion's departures slide by a random time inside its own record, so nobody follows. Then a share of the stays is cut to end within 10 minutes of a companion's departure. 300 worlds each ([output](planted.txt)).

| Stays that follow | All: in 100 stays | Range above 0 | Range below 10 | By clicks only: range above 0 |
| --- | ---: | ---: | ---: | ---: |
| None | +0.4 | 3% | 86% | 2% |
| 10% | +4.8 | 25% | 34% | 11% |
| 20% | +8.3 | 56% | 5% | 18% |
| 30% | +11.2 | 78% | 0% | 33% |
| 50% | +15.8 | 97% | 0% | 58% |

So the test finds a strong habit (one in three or more) and may miss a weak one.

## Trying to break it

Stays from 25 and 30 minutes. The first three hours after tagging left out ([T-1540](https://github.com/DenisSergeevitch/whales2human/pull/1540)). Without each block. The cue tried backwards: is a companion's departure as frequent in the ten minutes *after* the end? The companion's return in place of its departure. A second program with no shared code.

**Limits known now.** Leaving together after a shared cause looks the same as following. By clicks the departure is known only from the first click, minutes later. Stays cut by the end of a record are missing.
