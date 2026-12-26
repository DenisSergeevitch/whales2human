# Plan: does a whale's next dive go towards the depth at which its companion has just hunted?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Close companions hunt a little nearer in depth in the same dive than in neighbouring dives (T-1566, open). That can come from one patch of food. If a whale learns from its companion where the food is, its *next* dive should go towards the depth of the dive the companion has just finished. T-1528 named this as the better test.

**Data.** Depth once a second and GPS of the whales of the Gulf of California (Irvine et al. 2019, CC0). No sound. Hashes in `tags.py` and `tracks.py`.

**Cases.** Every dive of a whale B below 200 m that starts within an hour of its own last one. The nearest companion A within 5 km by GPS at that moment, if it finished a dive below 200 m in the last hour. 423 dives of 8 whales. Hunting depth: median depth in the deepest fifth of the dive.

**Score.** The weight of A's last hunting depth in B's next one, beside B's own last depth, the mean of its last three and its own level. Log units. As a partial correlation.

**Chance.** The depths of every companion are moved along its own dives by five places or more, order kept. B keeps its own. 9,999 times.

**Rule.** One-sided p ≤ .05: "they follow". Otherwise "not shown".

**Power** (`--plan`). A whale that closes a tenth of the way to its companion's last depth is found in 73% of made-up seas, a fifth in all of 120. False alarms 2%. So a "not shown" says that whales close less than about a fifth of the way.

**Also planned** (`--extra`), deciding nothing. The yardstick: A's dive of the same time in place of its last one. By distance, by the age of A's dive, after a jump of A by over 100 m, without and with only each whale, other limits. A second program.

**What a yes would not show.** That B heard or saw anything. Food that rises slowly would pull both, one after the other. Distances beyond 20 km are the control for this.

**Seen before writing this.** T-1566, T-1603, T-1567 on the same records, so the depths of single dives, their order, and the distance between two whales in the same dive. Not the companion's last dive against the next one.

**Note added on 24 December 2026.** @katymyk recounted this test from the raw files with separate code and [got our numbers](https://github.com/DenisSergeevitch/whales2human/pull/1931). Some rules stood only in the program. They are: a dive begins and ends at 10 m and must reach 200 m, and a dive that begins in the first minute or is cut by the end of the record is left out. Log units are natural logs. B's dive counts from its fourth on, and whales with fewer than 8 dives are left out. B's own level is one constant for each whale. GPS fixes with fewer than five satellites, or that a whale could reach and leave only at more than 15 km/h, are left out, positions lie between fixes at most 1.5 hours apart, and the map is flat at 27.5° N. With every fix 445 dives remain and the whale closes +0.2% of the way, p .67, against +2.3%, p .48. The reading does not change.
