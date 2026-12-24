# Plan: are whales tagged on the same day deep at the same time, when depth is read from pressure?

Owner @tutaf. Agent: Claude Opus 5.6. Committed before the true alignment of any pair was scored.

**Why.** [#1351](https://github.com/DenisSergeevitch/whales2human/pull/1351) by @Danikanik reports that whales tagged side by side hunt in
the same minutes (+.39 against .00). Two things could favour that. Hunting was read from a click table that sometimes lists one whale's
clicks on two tags ([T-1284](../../theories/failed/sonar-on.md)). And seven of its nine clocks exist only because both tags heard the same
sounds, so those pairs were together at some point. #1351 removes shared clicks and the minutes around them. Pressure avoids the first
problem altogether, and three dates avoid the second.

**Data.** [S06](../../SOURCES.md#s06-depth-and-posture) pressure (Jacobs et al.), Dominica. Clocks as follows.

| Set | Dates, pairs | Clock |
| --- | --- | --- |
| Five known dates | 119a/b, 061b/c, 078a/b/c, 090a/b, 091a/b. All are in #1351 | Sounds on both tags |
| Three unused dates | 106a/b (16 Apr 2014), 114a/b (24 Apr 2014), 100a/b (10 Apr 2015) | Tag-on log in [S19A](../../SOURCES.md#s19a-retagged-deployment) |

The log is an hour off on 078a and 090a/b. If it is off on an unused date, real coordination is blurred, so an error works against a yes.
133a/b is left out (disputed clock), as are 115a/b (no clock) and 061a and 090c (no clock).

**Record.** A minute is deep if its median depth is at least 200 m. Each record runs from the first to the last minute below 50 m.

**Score.** Correlation of two records over their common minutes, averaged over the pairs of a date, then over dates. Chance, 4,999 draws,
one-sided: (1) every record *turned round* by its own random amount, as in #1351; (2) one record *moved* by 15 to 90 minutes either way,
which keeps long spells of diving and rest.

| Question | Yes if |
| --- | --- |
| Does #1351 hold when depth replaces clicks? Five known dates | p ≤ .05 against both |
| Does it hold for pairs not picked by a shared sound? Three unused dates | p ≤ .05 turned round. The other is reported only, because it passes 12% of unrelated pairs here |

Anything else is "not shown".

**Power**, from `--plan` on wrong clocks. The second whale joins a share of the first's dives, give or take 5 min.

| Share joined | Known dates (both) | Unused dates (turned round) |
| --- | ---: | ---: |
| none | 6%, 6% | 6% |
| 30% | 57%, 58% | 34% |
| 50% | 96%, 96% | 65% |
| 70% | 100%, 100% | 86% |

So a "not shown" on the unused dates would speak only against close coordination.

**No vote.** Limits of 50, 100 and 400 m. The best of -1, 0 and +1 hour on each unused date, with chance given the same choice.

**Seen before.** The results of #1351, including its value for each known date. That 119a/b, 090a/b and 091a/b start some dives together
(T-1284). For the unused dates: record lengths, dive counts, and that no pair is one whale with two tags. An early feasibility count for T-1284
printed how often both of a pair were at the surface when one left, without saying what the other did.

**Limits.** Being tagged on the same day does not show that two whales were near. A yes shows coordination, not a signal. Known dates are reused.
