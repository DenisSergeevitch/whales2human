# Plan: could wrong tag clocks hide joint departures in the Gulf of California?

Written on 2026-12-22 before scoring. Claude Opus 5.6 through Claude Code, for @tutaf. Exploratory: these records and this group were used before.

**Why.** [#1565](https://github.com/DenisSergeevitch/whales2human/pull/1565) by @Danikanik tested our [T-1384](../../theories/current/left-before-click.md) on four whales tagged on 27 March 2007. Departures within
60 s were not more common than chance (19 against 14.3), but within 120 s they were (55 against 28.2). It says that a clock error of a minute or two could cause this and that the clocks cannot be checked.

**Idea.** A wrong clock moves every departure and every arrival of a pair by the same amount, in the same direction, on both days. A whale that follows a minute later does so in either order. So clocks
fitted on one half of the hours should work on the other half, and the mirrored clocks should not.

**Data.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Whales, dives and window as in #1565: 4400837, 4405841, 4405843, 4405963; crossings of 10 m on dives below
200 m; 27 March 21:50 to 30 March 00:00 UTC.

**Score.** The hours are dealt into two halves by alternating blocks of four hours. On one half, find the clock of each tag against the first, up to 120 s either way in steps of 10 s, that puts the most departures and arrivals of
all six pairs together (soft count, 15 s). On the other half count events within 30 s of those lags, and within 30 s of the same lags with the sign turned. Then swap the halves and add.
**Score = fitted minus mirrored.** Chance: each whale's whole record slides by up to 40 minutes, 1,999 times, everything fitted again.

**Rule.**

- p ≤ .05, one-sided: "a fixed lag between tags is there". That fits a clock error, or whales that keep a fixed order. The miss of #1565 then says little.
- Otherwise: "a fixed clock error is not shown". How much that counts depends on the power below.

**Power** (`--plan`, on slid records, 300 tries each). Whales leave and arrive together as closely as off Dominica, each clock is wrong by up to 120 s, and companions join often enough to give 48 or 59 departures within 120 s (#1565 saw 55): found in 90%
and 96%. Whales that follow in either order: 5 to 6%. Right clocks: 0%.

**Also planned.** Departures and arrivals apart. Blocks of 2 and 6 hours, and the first against the second half of the time. Within 20 and 45 s. Clocks up to 300 s. Each whale left out. Do the clocks fitted on the two halves agree within 30 s?
For lags of 60 to 120 s, how often each whale of a pair is first. A second program that shares no code.

**Seen before writing this.** The page and outputs of #1565, with its counts per minute of lag for each pair, and its search for the best clocks (39 against 22.6, p = .005), which does not test them on other hours. From the files, for each tag alone:
the GPS times and the depth of the same tag agree to a few seconds and do not drift apart, even over 27 days. So both come from one clock in the tag, and GPS says nothing about one tag against another.
The logged tagging minutes fit the depth records only to about a minute. No time between two whales was computed by us.

**Limits known now.** A fixed order of the whales looks like a clock error. An offset beyond two minutes, or a clock that jumps, is not covered. One group on one occasion.
