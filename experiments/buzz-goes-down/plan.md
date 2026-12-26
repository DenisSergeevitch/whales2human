# Plan: does a whale at the surface leave sooner when its companion has just been catching prey?

Written on 2026-12-23 before scoring. Claude (Opus 5.6) through Claude Code, for @Danikanik.

**Why.** A sperm whale closing in on prey makes a **buzz**, a burst of very fast clicks. In [T-1655](https://github.com/DenisSergeevitch/whales2human/pull/1655) @kateryna-che found a lead, after the score, on the one Norwegian pair known to stay close: at the surface a whale left sooner after its companion's buzzes, odds x1.74 for each of the last five minutes with a buzz (p = .003, the best of 16 cells). The page asks for one fixed test on other close pairs and names the click lists of S429C, which that session could not reach. This is that test.

**Data.** [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales), Marques et al., link only. Click times and depths. The program checks the hash.

**Whales.** The near dates of [T-1445](../../theories/failed/stay-for-food.md) whose lists hold buzzes and whose clocks are known, **without the Norwegian pair**: `sw03_253a/b/c` (Mediterranean, 10 September 2003), `sw18_140a/b` (Dominica, 20 May 2018), `sw21_215a/b` (Azores, 3 August 2021). Seven listeners.

**At the surface.** Between two hunts (T-1229: at least 10 minutes, median depth 200 m or more). There is no pressure record. We take the last usual click plus its depth at 1.2 m/s as the moment of coming up, and the first click of the next hunt less its depth at 1.2 m/s as the moment of leaving. Rests of 2 to 60 minutes.

**Cue.** Of the five minutes before, those in which the companion began a buzz (ten gaps in a row under 0.1 s, runs under 1 s apart are one).

**Beyond what.** The listener itself, the minutes it has been up, whether the companion is hunting and for how long. Without the last two, whales that dive in step would pass.

**Score.** Logistic regression by the minute. The z value of the buzz slope against 4,999 slides of each companion's whole record by at least 20 minutes, round its end. One-sided, sooner.

| Reading | Condition |
| --- | --- |
| **The lead is repeated** | p ≤ .05, and the slope is larger than that of the buzzes of the *next* five minutes, which nobody has heard yet |
| **A link, but unheard buzzes tell as much** | only the first |
| **Not repeated** | otherwise |

**Can it work?** ([output](output.txt), departures drawn anew, the true pairing in time never scored.) 58 departures in 477 minutes, where a rest counts once for each companion. Odds of x1.74 are found in 100% of worlds, x1.4 in 87%, x1.2 in 53%. With nothing planted 3% pass. **So a miss would count against a lead of that size.**

**Also planned.** Each date alone and each left out. Windows of 2 and 10 minutes. Speeds of 0.9 and 1.5 m/s. Without the companion's phase. Three to five buzz minutes against none. A recount by a second program.

**Seen before writing this.** [T-1643](../../theories/failed/down-again.md) by @kateryna-che used the same dates: a companion's buzzes during the listener's last *hunt* did not shorten the pause after it (−0.5%, p = .47). Our cue is what the companion does *during* the rest. In T-1362 we used the starts of hunting on some of these dates. All dates are spent, so a pass is a lead and no discovery.

**Limits known now.** Moments of leaving are estimated and may be off by a minute or two. Nobody measured that a buzz reached the listener. The distance between the whales is not known.
