# Plan: do close companions hunt at one depth in the same dive? A larger second test

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** In [T-1528](https://github.com/DenisSergeevitch/whales2human/pull/1528) companions off Dominica were not shown to share the depth of a single dive (35 cases, p = .16). That test could miss a small pull. The Gulf of California whales give 201 cases.

**Data.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0: depth once a second, times in UTC, no sound. Hash in `inputs.sha256`.

**Whales and time.** 4400837, 4405841, 4405963 and 4405843, close together in March 2007. From hour 3 after the last tagging, 27 March 21:50 UTC, to 30 March 00:00.

**Cases and score, taken from T-1528.** Dives below 200 m of two whales that overlap for at least half of the shorter one, each the other's best match. Hunting depth is the median of depths deeper than 80% of the greatest. The score is the distance between the two depths in log units, less the mean distance to the dives beside, averaged over cases. Below zero means nearer in the same dive.

**Chance, changed.** T-1528 flipped signs over seven pairs. Here all pairs belong to one group, so each whale's depths move along its own dives by a random number of places, 9,999 times. That keeps their order and breaks the match in time.

**Rule.** One-sided p ≤ .05: "they hunt at one depth". Otherwise "not shown".

**Power** (`--plan`). If one whale closes 15% of the distance to the other, found in 69% of tries, 25% in 99%. False calls 5%.

**Also planned.** Greatest depth. Overlap of 30% and 70%. Metres. Dives from 100 m. Each pair alone, without each whale. From hour 6. Dives begun within two minutes of each other. The opposite side, p for "further apart in the same dive".

**Seen before writing this.** The paper says the three whales "rarely were diving to the same depth range", over nine hours shown as a figure. That suggests a no. Each whale's own depths. Not the distance between two whales' depths.

**Limits known now.** One group on one occasion. A sloping sea floor or a short-lived patch of food would also bring two whales to one depth.
