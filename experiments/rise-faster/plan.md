# Plan: does a whale come up faster when its companion is ahead of it?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Four close whales of the Gulf of California came up within a minute of each other more often than chance (27 against 14.6, [T-1669](https://github.com/DenisSergeevitch/whales2human/pull/1669) by @tutaf; [T-1565](../../theories/failed/together-again.md)). They left the surface together less clearly. When a companion went under, that did not tell when a whale would leave the bottom (T-1577). So how do they arrive together? One way: on the way up, the later one hurries. Then its ascent should be shorter when a companion has just started up or arrived.

**Data.** Depth once a second and GPS of the Gulf of California whales of 2007 (S-GOC, Irvine et al. 2019, CC0). 423 ascents of 8 whales with a companion within 5 km.

**Ascent.** From the last second deeper than 80% of the greatest depth of a dive below 200 m to 10 m. Median 5.3 minutes.

**Known when the ascent starts:** its depth, the length of the dive so far, the whale's own level, its last ascent and the mean of its last three. **Cue:** a companion within 5 km left the bottom or arrived at the surface in the last ten minutes (232 of the 423).

**Score.** How much shorter the ascent is with the cue, beyond the own forecast. Chance: every whale's record moves against its companions' by half an hour to three hours, 4,999 times.

**Rule.** One-sided p ≤ .05 for shorter: "faster with a companion ahead". Otherwise "not shown".

**Power** (`--plan`). An ascent shorter by 10% (half a minute) is found in 78% of seas, by 5% in 32%. False alarms 6%.

**Also planned** (`--extra`), deciding nothing. The two halves of the cue. 3, 5 and 20 minutes. Companions at 0-1, 1-5 and 5-20 km. Without each whale. Other limits of depth and bottom. A second program, and the same question on the Dominica tags (S06), where the clocks are better.

**What a yes would not show.** That the whale heard the other. A no would mean that arriving together is decided before the way up, or by a slowing of the first, which this test does not ask.

**Seen before writing this.** The counts of arrivals and departures of these whales, and the numbers above. Not the length of any ascent against a companion.
