# Plan: is the hunting depth of a sperm whale set by the place, so that a sea floor could explain why companions share it?

Written on 2026-12-23 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Four close companions hunted nearer in depth in the same dive than in neighbouring dives, −.048 log units ([T-1566](../../theories/current/same-depth-again.md)). That page names the sea floor as a rival and asks for it. If the floor, or anything else that stays in its place, sets the depth, then two dives at one place **on different days** should be as near in depth as two companions in one dive. Nobody listens to a whale that left days ago.

**Data.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0: depth once a second and GPS. Hashes in `inputs.sha256`. No map of the sea floor is used.

**Cases.** All dives below 200 m of the nine whales with 20 dives or more. Position in the middle of the dive, between two fixes at most 2 hours apart. Two dives within **1 km** and at least **24 hours** apart, by one whale or by two: 2,725 pairs of dives in 1,260 pairs of visits (a visit is one whale in six hours).

**Score.** The one of T-1566: distance of the two hunting depths in log units, less the mean distance to the dives beside. Below zero: nearer at the same place. Averaged within a pair of visits, then over pairs of visits.

**Chance.** As in T-1566: each whale's depths move along its own dives by a random number of places, 9,999 times.

**What a landscape would do** (`--plan`, [output](output.txt)). We gave whales that ignore each other a random landscape that sets 10 to 50% of the variation of their depth, on a scale of 0.5 to 4 km. We then scored both the 180 cases of T-1566 with known positions and the visits. **The visits come out 0.8 to 1.4 times as strong as the companions.** So a landscape that makes −.048 for companions should make −.038 or stronger for visits. The scores spread by about .010 there. A landscape with 20% of the variation is found in 90% of tries or more, at 4 km in 53%. Without one 5% pass.

| Reading | Condition |
| --- | --- |
| **The place sets part of the depth** | one-sided p ≤ .05 |
| **A lasting place cannot be the whole reason for T-1566** | score above −.022 (that is −.038 and 1.65 times .010) |
| **It could be the whole reason** | score −.038 or below |
| Undecided | between the two |

**Also planned.** Within 0.5 and 2 km. At least 6 and 72 hours apart. One whale alone, two whales alone. Only visits near the companions' tracks of T-1566 (within 5 km of one of its cases). Greatest depth. A recount by a second program.

**Seen before writing this.** Each whale's own depths, the score of T-1566, and that the depths at 3 to 20 km do not agree in the same dive (#1603). For courses, that visits of another day agree at only +.06 (our branch `research/shared-turn`). No depths of two visits were compared.

**Limits known now.** A patch of prey that lasts less than a day is not tested here and stays possible. The floor may be steeper where the four companions were than elsewhere. A position in the middle of a dive can be off by some hundred metres.

**Note added on 24 December 2026.** @katymyk recounted this test from the raw files with separate code and [got our numbers](https://github.com/DenisSergeevitch/whales2human/pull/1931). Some rules stood only in the program. They are: a dive begins and ends at 10 m and must reach 200 m, and a dive that begins in the first minute or is cut by the end of the record is left out. Log units are natural logs. A visit is a six-hour block of the UTC clock. Every GPS fix is used, and the map is flat at 27° N. With the stricter fixes of [catch-up](../catch-up/plan.md) the score is −.0025, p .29 (2,388 pairs of dives), against −.0036, p .20. The reading does not change.
