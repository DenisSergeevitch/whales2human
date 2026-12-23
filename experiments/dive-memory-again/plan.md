# Plan: does a whale's next dive resemble its last one, on whales that did not suggest it?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1376](https://github.com/DenisSergeevitch/whales2human/pull/1376) found that neighbouring dives of one whale are alike in depth and in the pause before them, on 43 tags. Tests on companions should then not shuffle such dives freely. It failed off Norway and rested on click times. Here is a repeat on pressure, with other whales in another sea.

**Data.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0: depth once a second, times in UTC, no sound. Hash in `inputs.sha256`. Nine whales have at least ten dives below 200 m after their first.

**Score, taken from T-1376.** Ranks within a whale, mean product of neighbours' ranks, whales with equal weight. **One change:** these records last up to 27 days, so ranks are taken within stretches of ten dives, about the length of a record in T-1376. Otherwise a slow drift over days would count as memory. Chance: the ten dives of each stretch in random order, 4,999 times.

**Quantities.** Pause between two dives below 200 m. Hunting depth, the median of depths deeper than 80% of the greatest. Length, for which T-1376 showed nothing and nothing is predicted.

**Rule.** For pause and depth, one-sided p ≤ .025 each: "repeated". Otherwise "not repeated".

**Power** (`--plan`). A true likeness of .1 between neighbours is found in 33% of made-up sets, .2 in 92%. T-1376 saw differences of .2 to .3. False calls 1%.

**Also planned.** Each whale alone. Stretches of 6 and 20 dives. Dives from 100 m. Two, three and five dives back. A straight line taken out of each stretch. Without the first day of each record. Then how far back a dive still tells something, in stretches of 40.

**Seen before writing this.** For each whale the number, depths and median length of its dives. The paper reports that the greatest depth of V-shaped dives goes with that of the dive before (r = .511), over whole records. So a yes for depth would be no surprise. What the paper does not say is whether it holds within ten dives, or for pauses.

**Limits known now.** Seven of the nine whales belong to two groups of one spring. It is about single whales and says nothing about communication.
