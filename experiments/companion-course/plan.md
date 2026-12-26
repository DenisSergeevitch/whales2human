# Plan: does a companion's course tell where a whale goes in the next hour?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [Shared course](../../discoveries/shared-course.md) found that whales hunting at the same time keep a common course, and that a forecast of a whale's next two minutes from the others was not confirmed. Here the same question for the next hour, on whales followed for days, in another sea.

**Data.** GPS fixes of 26 whales by Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Six encounters in 2007 and 2008. Times in UTC, a fix every 15 to 60 minutes. No sound. The project has used the depth of eight of these whales and their GPS only to say how far apart they were. Four encounters are new to it. Hash in `tracks.py`.

**Forecast.** At each fix of a whale: its velocity until the fix nearest one hour later (40 minutes to 1.7 hours). Only fixes already made may be used. A companion counts if its last fix is at most 45 minutes old and at most 5 km away; the nearest one is taken. Fixes need five satellites and a speed below 15 km/h. Weights are plain numbers, the same for east and north, fitted on the other five encounters.

**Test.** Base: the whale's own velocity over the last one and three hours. Added: the companion's velocity over its last hour. Score: share of the squared error it removes on encounters not fitted to. Chance: the companion's velocity is turned by a random angle, one for each block of six hours, 1,999 times, weights learned again. **"Helps" if the gain and the weight are above zero and p ≤ .05. Otherwise "not shown".**

**What a yes would mean.** That the companion's course carries news about the next hour. Not that one follows the other: two noisy records of one shared course would do the same.

**Power** (`company.py course --plan`). A weight of .1 is found in 32% of tries, .2 in 85%, .3 in 100%. Strangers from other encounters set down beside each other pass in 5%.

**Also planned** (`extra.py`), deciding nothing. Without any one encounter. Rings from 0–1 to 80–300 km, to see how far it reaches. The same companion's course 3 to 12 hours away, to tell the course of the moment from that of the day. Four or six satellites. The next 40 minutes, two and three hours. Blocks of 3, 12 and 24 hours. A second program.

**Seen before writing this.** Distances between all pairs, speeds and numbers of rows. The paper says that three of the whales of March 2007 travelled together, so a common course there is likely. No forecast with a companion has been scored.
