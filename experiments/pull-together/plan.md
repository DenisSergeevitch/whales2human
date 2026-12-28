# Plan: do two companions close the distance between them within the next hour?

Written on 2026-12-22 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** Two whales of the Gulf of Mexico stayed within 5 km for weeks. Their changes of course agree only in part (+0.71, `research/shared-turn-again`), so without anything that brings them back they would drift apart. If a whale that is a kilometre away swims back within the hour, it must know where the other is, by sound at that distance. In the Gulf of California no such approach was seen within an hour (weight -.008, p .93, `research/towards-companion`).

**Data.** GPS of the pair `2003GoM-Pma-00843` and `2013GoM-Pma-00840` (S-GOM, CC0).

**Forecast.** At each fix of whale B, from fixes already made: its next hour from its own last 1, 3, 6 and 12 hours and the companion's last hour. Then the way to the companion is added, at most 5 km long, companion within 8 km. It is measured from a fix of B that enters none of B's velocities. Otherwise one bad fix would look like an approach. 582 forecasts.

**Score and chance** as in `research/one-ahead`: share of the squared error removed on held-out stretches of time. The way is turned by a random angle for each six hours, 4,999 times.

**Rule.** p ≤ .01 and a positive weight: "they close the distance". Otherwise "not shown". The limit is .01 because a like test on the other sea gave false alarms at .05.

**Power** (`--plan`). Closing a fifth of the distance in an hour is always found, a tenth in 53%. With the companion's track of another day set beside B: p ≤ .01 in none of 120 seas (fewer forecasts there).

**Also planned** (`--extra`), deciding nothing. Each whale alone, by distance, 2 and 3 hours ahead, four satellites, without the companion's last hour. A second program.

**What a yes would not show.** That a call guided it. Two whales that feed on one patch come back to it, and so to each other. A no would mean that the return takes longer than an hour or is weaker than a tenth.

**Seen before writing this.** The distances of the pair, the agreement in the same hour and later, and the forecast from the companion's movement (`research/one-ahead`: error -0.8%). Not the way to the companion against the next hour.
