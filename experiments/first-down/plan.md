# Plan: a whale goes down while its companion is already hunting. Does it choose the companion's depth?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** This is the question of the project in its plainest form: what one whale is doing now, and what the other does next. Close companions hunt at a little more alike depth in the same dive than in neighbouring dives ([T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566), open). Those dives mostly overlap, but nobody asked who was there first. The depth of a finished dive does not guide the next one of the companion (`research/catch-up`), and at the bottom the two do not follow each other (`research/depth-minutes`). Left is the moment in which one whale already hunts and clicks at some depth while the other leaves the surface.

**Data.** Depth and GPS of the Gulf of California whales of 2007 (S-GOC, Irvine et al. 2019, CC0). 247 dives of 8 whales below 200 m that start while a companion within 5 km has been at the bottom of its dive for a minute or more. It had gone down 17 minutes before (middle value).

**Forecast.** The hunting depth of whale B in the dive that starts now (middle depth at the bottom, log). Known: B's last depth, the mean of its last three and of its last twelve, B's level. Then the depth of A over its last five minutes at the bottom.

**Score.** The partial correlation, and the share of the way to A's depth that B goes.

**Chance.** A's dive is exchanged for one of its up to twelve neighbouring dives, taken at the same time since their start, 9,999 times. So a likeness that lasts for hours does not count.

**Rule.** One-sided p ≤ .05: "B goes to where A is". Otherwise "not shown".

**Power** (`--plan`). Going a fifth of the way is found in 96% of seas, a tenth in 38%. False alarms 2%.

**Also planned** (`--extra`), deciding nothing. A at the bottom for 1-5, 5-15 and more than 15 minutes. A 0-1, 1-5, 5-20 and 20-300 km away. Without each whale. Other limits of depth and bottom. A second program.

**What a yes would not show.** That B listened. A patch of prey under both at that hour would do the same. Whales 5 to 20 km apart are the check for a wide layer only. A no would say that the likeness of T-1566 needs a common start, or comes from the dives in which B was first.

**Seen before writing this.** T-1566 on the same whales: the likeness in the same dive over all overlapping dives, -0.048. Some of the 247 dives are among those. That count did not separate who was first, and neither did we, until now.
