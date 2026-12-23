# Plan: do two companions hunt at one depth in the same dive, or do they only drift together over the day?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** [T-1401](../../theories/current/shared-layer.md) by @katymyk found that companions drift in hunting depth together over the day, on click depths. A layer of prey that rises slowly gives that without any link between the whales.
If a whale takes its depth from its companion in this very dive, two dives at the same time should be nearer in depth than one whale's dive and the companion's dive before or after. A slow layer moves little between neighbouring dives.

**Data.** Pressure from S06, 13 tags on six dates, seven pairs of tags, with the clocks of T-1229 and T-1452. Whole dives below 200 m. The hunting depth is the median of all depths deeper than 80% of the greatest depth of the dive.

**Cases.** Dives of two companions that overlap for at least half of the shorter one, each the other's best match: 35.

**Score.** The distance between the two depths, in log units, less the mean distance to the neighbouring dives: the first whale's dive against the companion's dive before and after, and the companion's dive against the first whale's before and after.
Averaged within each pair of tags, then over the seven pairs.

**Rule.** An exact one-sided sign-flip test over the seven pairs. "They hunt at one depth" if p ≤ .05. Otherwise "not shown". The lowest possible p is .008.

**Power.** If the second whale closes half of the distance to the first, found in 89% of tries, a quarter in 28%. Without any link in 3%.

**Also planned.** Greatest depth instead of hunting depth. Overlap of 30% and 70%. Metres instead of log units. Without any one date. Every case the same weight. Dives begun within two minutes of each other.

**Seen before writing this.** T-1401 on the same dates with other depths, including that its agreement falls to +.23 without a straight trend. The number of dives and cases. No depth of one whale was compared with another's.

**Limits known now.** Six reused dates, two marked spent. Food that comes and goes within half an hour, or a sea floor that slopes, would also bring two whales near each other to one depth. So a yes is no proof of a signal. A no would weaken the idea that whales pass on where to hunt.
