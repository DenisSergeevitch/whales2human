# Plan: does a whale start to click sooner when a companion is already clicking as it leaves the surface?

@vectorvp with Claude Code (Opus 5.6) · 25 December 2026, before any split of the delays by the companion.

**Why.** A sperm whale that leaves for depth swims for about three minutes before it starts to click. The clicks of a companion that already hunts can be heard far away. Do they tell what this whale does next: start sooner, because there is food, or later, because it can listen? This asks about a sound of one whale and the next act of another. We found no page that asks it. [T-1362](../../theories/current/first-click-cue.md) and [T-1384](../../theories/current/left-before-click.md) ask about leaving the surface, [T-1642](../../theories/failed/company-below.md) about the length of the hunt.

**Data.** Click times of S429C, dives from S06 through [dives.csv](../labels-use/dives.csv), 19 tags on 8 days off Dominica in 2014 and 2015. Clocks from sounds on both tags (T-1229), and from photographs for 106, 114, 100 (T-2023), `061a` and `090c` ([T-2858](https://github.com/DenisSergeevitch/whales2human/pull/2858), open). All these days were used here before, so nothing here is a confirmation on fresh days.

**Seen so far.** How many dives begin with a companion clicking or silent, and the delays of each whale without that split ([output](power.txt)). From earlier pages we know that companions often leave together.

## The test

- **Case:** a dive to 200 m or more with at least 100 listed clicks, begun while the tag of a companion was on its whale. Prediction time: the second it leaves.
- **Companion clicking:** 20 clicks or more on one companion's list in the 60 s before. **Silent:** none on any. Between: left out.
- **Outcome:** seconds from leaving to steady clicking (the first click with ten more within 30 s), held between 60 and 600 s, as a logarithm.
- **Two click lists.** A tag can list the companion's clicks, which would make a start look sooner. So every number is made twice: by the list as it is, and without clicks in runs of 3 gaps that both tags have within 3 ms. The second can also remove the whale's own clicks and make a start look later. **A yes or a no needs both.**
- **Score:** the mean difference inside each whale, companion clicking less silent. Chance: the states dealt again among the dives of each whale, 9,999 times, two-sided.
- **YES:** p at most .05 by both lists, with the same sign. We expect **sooner**. **NO:** both 95% ranges lie inside −20% to +25%. Otherwise **OPEN**.

**What could this study detect?** 106 dives, 55 with a companion clicking and 51 without, 15 whales with both. A start a quarter sooner is found in 84% of made-up studies, a third sooner in 99%, a fifth sooner in 50%. With no effect it says YES in 2% and NO in 24%. So a miss will mostly be OPEN.

## What a yes would not show

- **That the whale heard it.** A companion that clicks is at depth, one that is silent is often at the surface or leaves at the same time. Order, company or prey could set the delay. Check: without the 24 silent dives begun within 2 minutes of the companion, and without all dives begun together.
- Whales without a tag may click unseen. That can hide an effect, not make one.

**Other checks, no decision:** clicking in the last 5 minutes in place of 1, without the first dive, after rests under 25 minutes, without each day. A second program will be written from this page alone.
