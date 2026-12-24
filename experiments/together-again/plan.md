# Plan: do companions leave the surface together in a second place?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1384](https://github.com/DenisSergeevitch/whales2human/pull/1384) by @tutaf found that companions off Dominica often leave the surface within a minute of each other. Our T-1405, T-1428, T-1526 and T-1546 build on it. All of them use the same six dates. This is the first look at other whales.

**Data.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0: depth once a second, times in UTC, no sound. Hash in `inputs.sha256`.

**Whales.** 4400837, 4405841 and 4405963, which travelled within about 1 km of each other for two days in March 2007, and 4405843, near them for 14 hours.

**Rule, taken from T-1546 without change.** A departure is the start, at 10 m, of a dive below 200 m. Joint means within 60 seconds. Counted from hour 3 after the last tagging, here 27 March 21:50 UTC, to 30 March 00:00. For chance each whale's whole record slides by up to 40 minutes, 9,999 times. **"Repeated" if p ≤ .05, one-sided. Otherwise "not repeated".**

**Power** (`--plan`). If a companion due within 15 minutes joins in 10% of cases, the test finds it in 99% of tries. False calls 3%. In Dominica 6 of 37 late departures were joint. So a miss here would count against the claim as a general rule.

**Also planned.** From hour 6 and hour 12. Within 10, 30 and 120 seconds. Dives from 100 m. Surface at 5 and 20 m. Slides of 20 and 60 minutes. Each pair alone. Without each whale. Arrivals at the surface instead of departures. Control: 4405963 against the whales tagged on 2 April, over 20 km away.

**Seen before writing this.** [T-1540](https://github.com/DenisSergeevitch/whales2human/pull/1540) on the same whales: they were up at the same time more than by chance, mostly in the first six hours (p = .14 after them). Joint departures would add to that, so this is not a blind test. No time between two departures was looked at.

**Limits known now.** One group on one occasion. No sound.
