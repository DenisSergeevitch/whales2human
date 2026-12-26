# Plan: does a whale go to the depth of a companion that already hunts, on other whales?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik. Follows `research/first-down`.

**Why.** In the Gulf of California a whale that dived while a companion was hunting went 14% of the way to the companion's depth (247 dives, p = .012). That was one of about eight depth questions to the same whales. It needs other whales.

**Data.** Click times with depths, S429C, link only: aggregates are given here, no rows. All tags on one clock known to the project from `experiments/companion-stop`: seven dates by shared clicks, one by depth (2002), two with nominal clocks (2010). The project has used all of them before, for other questions. 67 hunts, 23 directed pairs, 10 dates, no whale of the Gulf of California 2007.

**Test.** As before, with what clicks allow. A hunt is a dive's run of usual clicks. B begins a hunt while A has been hunting for six minutes or more, about the time to reach the bottom. B's hunting depth (log, middle of the clicks deeper than 80% of the deepest) is foretold from its last hunt, the mean of its last three, and a level for each pair in each direction. Then the middle depth of A's clicks over its last five minutes.

**Chance.** A's up to twelve neighbouring hunts at the same time since their start, 9,999 draws.

**Rule.** One-sided p ≤ .05: "repeated". Otherwise "not repeated".

**Power** (`--plan`). A pull of 14%, as found, is seen in only 19% of seas. 30% in 93%, 54% in all. False alarms 1%. So **a no would not refute the 14%**. It would only exclude a pull of a third or more. A yes would count for more.

**Also planned** (`--extra`), deciding nothing. A hunting for 6-15 minutes and for longer. Only measured clocks. Without each date. A second program.

**Differences from the first test.** Distances are unknown here, so the 5 km rule cannot be applied. These pairs were tagged on one day and mostly heard the same clicks.

**Seen before writing this.** On some of these dates: hunting at the same time (T-1351), shared drift of depth (T-1401, by @katymyk), and depth in overlapping dives on S06 (T-1528, p = .16). The depths compared here were not looked at in this form.
