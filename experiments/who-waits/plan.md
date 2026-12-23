# Plan: when two companions come up minutes apart, does the first wait or the second hurry?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf found with pressure that companions often leave the surface within a minute of each other, far more than by luck. Many of them had come up minutes apart. So somebody changed the length of a rest: the first by waiting, the second by cutting it short, or both.
Who does it says which whale responds to which. [T-1326](https://github.com/DenisSergeevitch/whales2human/pull/1326) by @gulldan, on clicks, found no longer stay while a companion still clicked below.

**Data.** Pressure from S06, 13 tags on six dates, with the pair clocks of T-1229 and T-1452. A stay lasts from the end of one dive below 200 m to the start of the next, surface at 10 m.

**Cases.** Two arrivals of companions 1 to 15 minutes apart, each the other's nearest: 19, on six dates. They are chosen by the arrivals alone. Asking that the first is still up when the second comes would pick long stays and fake a wait.

**Score.** The place of the first whale's rest among all its own rests, 0 shortest to 1 longest, averaged over the cases. The same for the second whale. Tags with fewer than four rests do not count, which leaves 19 and 17 rests.

**Chance.** Each whale keeps its arrivals and gets its own rests in another order, 4,999 times.

**Rule.** Two one-sided tests at p ≤ .025 each.
- "The first waits" if its rests are longer than by chance.
- "The second hurries" if its rests are shorter than by chance.
- Otherwise "not shown" for that whale.

**Power.** If one whale adjusts so that both leave at once in 70% of cases, a waiting first whale is found in 87% of tries and a hurrying second in 46%. At 50% it is 57% and 30%. A miss for the second whale will mean little.

**Also planned.** Surface at 5 and 25 m. Gaps up to 10 and 20 minutes. Without any one date. Rests corrected for the length of the dive before.

**Seen before writing this.** The counts of T-1384 and T-1405. The gaps between arrivals of all shared stays and whether each ended together (9 of 27), without any length of a rest. In 5 of the cases with a gap over a minute the two left together.

**Limits known now.** All dates have been used here before, and two are marked spent. Few cases, and one whale can appear in many of them. An adjustment shows a link between two whales, not a sound.
