# Plan: are listed codas tied to leaving the surface, or only to the tag being under water?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1405](https://github.com/DenisSergeevitch/whales2human/pull/1405) and [T-1442](https://github.com/DenisSergeevitch/whales2human/pull/1442) found listed codas just after a whale leaves the surface and almost none just before.
[T-1487](https://github.com/DenisSergeevitch/whales2human/pull/1487) by @boris-timofeenko then showed that a tag at the surface lists about 7% of the calls that a second tag lists, against 92 to 96% under water. That alone can make a contrast between before and after.
A fair comparison needs two moments when the tag can hear. The way up offers one: the last two minutes under water, at much the same depth.

**Data.** Pressure from S06 and codas from S19A, on 12 tags that have both. Everything on one tag, so no clock between tags is needed.

**Cases.** Dives below 200 m, ten minutes or longer, whose start and end both lie within ten minutes of the hours with listed codas: 38 dives, 9 tags, 5 dates.

**Windows.** The first two minutes below 5 m on the way down, and the last two minutes below 5 m on the way up. Codas of any whale count.

**Score.** Dives with a coda only in the first window against dives with a coda only in the last. Two-sided sign test.
- "Tied to leaving" if p ≤ .05 and there are more on the way down.
- "Tied to coming up" if p ≤ .05 and there are more on the way up.
- Otherwise "no difference shown".

**Power.** With a coda in 60% of descents and 20% of ascents the test says "tied to leaving" in 92% of tries, with 30% of ascents in 67%.

**Also planned.** Codas of the wearer and of others. Windows of one and three minutes. The line at 2 and 10 m. Without any one date. Dates as units. Dives of the pairs that left together against the rest is not tested, too few.

**Seen before writing this.** The numbers of dives and codas. T-1405 on five of the dates: a coda within two minutes after 21 of 36 departures. No coda was compared with an ascent. @siriusfreak ([#155](https://github.com/DenisSergeevitch/whales2human/pull/155)), T-362 and Tyack (2005) say that codas are made at the start of descents and the end of ascents, without a count that compares the two.

**Limits known now.** All dates have been used here before, so this is a retrospective check. Tags on one date hear the same codas. A whale coming up has not been silent for the same reason as one going down: the comparison removes the deaf tag, not the state of the animal.
The two windows may differ in noise, since whales swim in both.
