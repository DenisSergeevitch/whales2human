# Plan: do two companions at depth go up and down together, minute by minute, and does one go before the other?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Close companions hunt at a little more alike depth in the same dive than in neighbouring dives ([T-1566](https://github.com/DenisSergeevitch/whales2human/pull/1566), open), but the next dive does not go to where the companion has just hunted (`research/catch-up`). So what makes the depths alike acts within the dive. If it acts minute by minute, their small climbs and drops at the bottom should agree. If one follows the other, its changes should come later. That would be a next move within minutes, on records with a sample every second.

**Data.** Depth and GPS of the Gulf of California whales of 2007 (S-GOC, Irvine et al. 2019, CC0). 139 meetings: two dives below 200 m, whales within 5 km, both at the bottom together for five minutes or more. 877 minutes.

**News.** The change of depth over the next two minutes, once a minute, at the bottom of a dive (between the first and last second deeper than 80% of its greatest depth). Taken away: what the whale's own last two minutes and last minute, its depth within this dive, and the time in the dive foretell, each whale by its own habits. Its size is 23 m.

**Two scores.** The correlation of the news of both whales (1) in the same two minutes, (2) with either whale two minutes before the other, so that the two stretches do not overlap.

**Chance.** The companion's dive is exchanged for one of its up to twelve neighbouring dives, laid at the same time since its start, 9,999 times. So the common shape of dives that began together cannot count.

**Rule.** p ≤ .025 for each score: "together", "one after the other". Otherwise "not shown".

**Power** (`--plan`). A correlation of 0.1 is found in 92% (same time) and 88% (one before) of seas, 0.05 in 32% and 40%. False alarms 2% and 4%.

**Also planned** (`--extra`), deciding nothing. 1, 3, 4 and 5 minutes before. Whales 0-1, 1-5, 5-20 and 20-300 km apart. Without each whale. Changes over one and five minutes. A second program.

**What a yes would not show.** That the other was heard. Prey that sinks or rises under both would do it. Whales over 5 km apart are the check for a wide layer.

**Seen before writing this.** The depths of whole dives of these whales (T-1566, T-1603, `research/catch-up`). A first version with five-minute changes had too few meetings (62) and too many false alarms, because the true dive was not among those drawn by chance. Both were mended on made-up seas. The true agreement was not looked at.
