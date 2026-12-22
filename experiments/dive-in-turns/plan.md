# Plan: do companions take turns at the surface?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Irvine et al. (2017) tagged sperm whales in the Gulf of California. Three of them travelled within about 1 km of each other for two days in March 2007. The authors write that these whales "generally dived at staggered intervals" and that no more than two were at the surface at once. They show nine hours as a figure. In the parts of the paper I read there is no comparison with chance. Whales that each keep their own rhythm would also look staggered much of the time.
If they truly take turns, one whale's stay at the surface predicts when the other comes up or leaves.

**Data.** Irvine, Mate, Palacios and Follett (2019), [Movebank](https://doi.org/10.5441/001/1.rj857167), CC0. Depth once a second, times in UTC. No sound. Hashes in `inputs.sha256`. This project had listed the archive and not used it.

**Whales.** 4405963, 4405841 and 4400837, the three of the paper, and 4405843, tagged the same day and by GPS mostly within 2 km of them for its 14 hours. Window: 27 March 19:00 to 30 March 00:00 UTC, before 4400837 moved off.

**Words.** A deep dive goes below 100 m and is cut at 10 m. A hunting bout is at least three deep dives with rests of at most 20 minutes. "Up" is the time between two deep dives of a bout.

**Score.** For each pair, over the time both are in a bout: minutes both are up, less what the two shares of time up predict, per joint hour. Pairs are pooled. Below zero means turns, above zero means together.

**Chance.** Every bout of every whale is moved as a whole by its own random amount within 40 minutes either way, 9,999 times. That keeps each whale's rhythm and the rough timing of bouts, and breaks only the fit between whales.

**Rule.** Two-sided p ≤ .05. "Turns" if low, "together" if high, else "not shown".

**Power** (`--plan`, whales that redraw their own dives and rests). If a whale due up waits below for a companion to leave in 30% of cases, turns are found in 87% of tries, at 50% in 99%. False calls 3% on each side. Leaving together is found in only 10% and 23% of tries, so a miss there means little.

**Also planned.**
- Without 09:00–18:00 UTC on 28 March, then on 29 March. The figure in the paper shows one of these windows, and it suggested the question.
- Without each whale, each pair alone, without the first six hours.
- Deep dives from 200 m, surface at 5 and 20 m, rests up to 15 and 30 minutes, shifts of 20 and 60 minutes.
- Time with three or more up at once, and with nobody up, against the same chance.
- Control: 4405963 against the whales tagged on 2 April, over 20 km away. No link is expected.

**Seen before writing this.** The paper's text. For each whale the number of dives, depths, bouts and rests. GPS distances by six hours. Hours that each pair hunted at once. Not how the surface times of two whales fit together.

**Limits known now.** One group on one occasion, so the result is about these whales. The tags carry no sound, so nothing here can show a signal. The data table gives no clock error, which matters little for stays of minutes.
