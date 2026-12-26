# Plan: does a whale head towards its companion in the next hour?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Companions stay within a few kilometres of each other for days while each swims about 3.5 km an hour. If they correct their distance, the place of one whale forecasts the next move of the other, beyond the common course.

**Data.** GPS fixes of 26 whales by Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Six encounters in 2007 and 2008. Times in UTC, a fix every 15 to 60 minutes. No sound. The project has used the depth of eight of these whales and their GPS only to say how far apart they were. Four encounters are new to it. Hash in `tracks.py`.

**Forecast.** At each fix of a whale: its velocity until the fix nearest one hour later (40 minutes to 1.7 hours). Only fixes already made may be used. A companion counts if its last fix is at most 45 minutes old and at most 5 km away; the nearest one is taken. Fixes need five satellites and a speed below 15 km/h. Weights are plain numbers, the same for east and north, fitted on the other five encounters.

**Test.** Base: the whale's own velocity over the last 1, 3, 6 and 12 hours and the companion's over its last hour. Added: the way to the companion in km, cut at 5 km. The way starts from a fix of the whale that is in neither its one-hour nor three-hour velocity, so that one bad fix cannot look like an approach. Score: share of the squared error it removes on encounters not fitted to. Chance: the way is reversed or not at random for each block of six hours, 1,999 times. **"Heads towards" if the gain and the weight are above zero and p ≤ .01. Otherwise "not shown".**

**Why .01.** Strangers from other encounters, set down beside each other at the start of each block, passed p ≤ .05 in 18% of tries at first, because the way to a companion also tells where the whale itself has been. With the 6- and 12-hour past in the base it was 12 to 14%. At .01 it is 4 to 5%. We chose this before scoring.

**Power** (`company.py way --plan`). A weight of .1 (100 m an hour closer for each km apart) is found in 45% of tries, .2 in 100%.

**What a yes would mean.** That distance is corrected. Whether by hearing, or because both return to the same food, stays open.

**Also planned** (`extra.py`), deciding nothing. Without any one encounter. Four or six satellites. The next 40 minutes, two and three hours. Blocks of 3, 12 and 24 hours. The real gain against the gains of strangers. A second program.

**Seen before writing this.** Distances between all pairs, speeds and numbers of rows. That some pairs stay within 2 km for 60 hours makes a yes likely. No forecast with a companion has been scored.
