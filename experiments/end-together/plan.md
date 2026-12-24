# Plan: do two dives that began together also end together?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Companions often leave the surface within seconds of each other ([T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf). Up there they can see or touch each other. At several hundred metres in the dark they cannot, but they can hear each other's clicks.
If dives that began together also end together, more than the whales' own dive times give, something kept them in step down there. Sound is then the first candidate.
[T-1229](../../theories/current/companion-stop.md) and [T-1328](../../theories/current/silence-or-schedule.md) looked for this in clicks, for dives begun some minutes apart, and stayed unclear.

**Data.** Pressure from S06, 11 tags on five dates, 73 whole dives below 200 m. Pair clocks from clicks that both tags list. `078c` only until its clock skips.

**Cases.** Dives of two whales that were last above 10 m within 60 s of each other: 12 pairs on four dates.

**Score.** Median distance between the two ends, in minutes. End is the first moment above 10 m again.

**Chance.** Every whale keeps its starts, and its dive times of the day are dealt out again among its dives, 4,999 times. This keeps the common starts and how regular each whale is.

**Rule.** "They end together" if p ≤ .05. Otherwise "not shown".

**Second score, no verdict.** The same for the turn: the last moment below 80% of the greatest depth.

**Also planned.** The turn at 70 and 90%. The 16 pairs begun within five minutes. Without any one date. A straight line over the day taken out of each whale's dive times, since both may dive longer as the day goes on. The correlation between the two dive times.

**Power.** If the ends lie half as far apart as by chance, the test finds it in 75% of tries. If a quarter nearer, in 22%.

**Seen before writing this.** The number of dives and the median and spread of dive times for each tag. No two ends were compared.

**Limits known now.** Twelve pairs on four reused dates. Ending together would not show a signal: the same prey, depth or habit of diving side by side could do it. Not ending together would not show that they cannot hear.
