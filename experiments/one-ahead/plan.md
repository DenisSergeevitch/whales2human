# Plan: does what one whale has just done foretell its companion's next hour?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** The project asks whether one whale predicts another's next move beyond that whale's own past. In the Gulf of California the companion's last course did not help (-1.1%, p .90, `research/companion-course`). In the Gulf of Mexico one pair stayed together for weeks. Its two whales changed their movement in the same hour (+0.71), and one hour apart they still agreed at +0.36. That second number is not a forecast: positions there are straight lines between fixes, and a line is drawn with a fix from the future. This plan tests it with fixes already made only.

**Data.** GPS of the pair `2003GoM-Pma-00843` and `2013GoM-Pma-00840` (S-GOM, Irvine et al. 2020, CC0).

**Forecast.** At each fix of whale B: its mean velocity to its fix about one hour later (0.65 to 1.7 hours). Known: its own movement over the last 1, 3, 6 and 12 hours. Then the last hour of the companion, if its last fix is at most 45 minutes old and within 5 km. Only the part of it that B's own past does not hold counts as new. 945 forecasts, both whales.

**Score.** The share of the squared error that the companion's news removes. Five stretches of time, each forecast with weights from the other four.

**Chance.** The companion's news is turned by one random angle for each six hours, 4,999 times.

**Rule.** p ≤ .05 and a positive weight: "helps". Otherwise "not shown".

**Power** (`--plan`). A weight of 0.2 is found in 93% of made-up seas, 0.1 in 44%. False alarms 3%.

**Also planned** (`--extra`), deciding nothing. Each whale from the other. Half an hour, 2 and 3 hours ahead. Fresher fixes of the companion. Other numbers of satellites. A second program.

**What a yes would not show.** That one whale answers the other. If both swim one common course, each measured with errors, the companion is a second measurement of that course and helps without any answer. A yes for one whale and not for the other would speak for a leader. One pair cannot speak for the species.

**Seen before writing this.** The agreement at 0 to 4 hours apart from `pair.py`: +0.43 when 00840 is taken an hour later, +0.29 when 00843 is. Not any forecast.
