# T-1284 · Does a companion's sonar change where a descending whale starts clicking?

**No shift was found.** A sperm whale leaves the surface in silence and switches its sonar on
somewhere on the way down. When a tagged companion was already clicking, it did so 11.7 m deeper
than on its other dives nearby in time. Moving the companion's clock gives differences that large in
60% of draws (p = .60). The interval runs from 25 m shallower to 44 m deeper, against a dive-to-dive
spread of 79 m.

**A trap for anyone testing joint starts.** Eight times on the nine dates, two whales diving together
appear to switch on within one second of each other. **In seven of the eight, most of the first minute
is the same clicks, listed on both tags.** One whale's sonar was credited to two. It looks like perfect
coordination.

@tutaf with Claude Opus 5.6 · [#1284](https://github.com/DenisSergeevitch/whales2human/pull/1284) ·
[plan](../../experiments/sonar-on/plan.md) ·
[first commit, before the score](https://github.com/tutaf/whales2human/commit/31c03317006972141e72a5d667a40e206c5a3f94) ·
[replay](../../experiments/README.md#sonar-onset). Exploratory: every date was used here before, for other questions.

## The question

Most tests here ask if A calls and B answers. The Romanian *hai* ("come on, let's") works
differently: both set off together. Starting the sonar is a step every hunting whale takes, so we
asked if a companion's sonar moves it. Three explanations give three signs.

| Explanation | Predicted onset | Seen |
| --- | --- | --- |
| Joining in: A's clicks prompt B | Shallower | A shift of more than 25 m lies outside the interval |
| Borrowed light: A's clicks already tell B enough | Deeper | A shift of more than 44 m lies outside the interval |
| Own habit | No change | Not contradicted |

We used the [click times and depths of tagged whales](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
from Marques et al. and the tag teams. We forecast when B passes 50 m, from whether a companion
clicked in the previous 60 s. Each onset is compared with the same whale's other dives, nearer ones
counting more. The [plan](../../experiments/sonar-on/plan.md) has the exact rules.

**Closest earlier test.** [A5 in T-429](thirty-checks.md#result) asked about time where we ask about
depth: does a silent listener start clicking within 5 minutes of a partner's first clicks of a dive? It
did not do so more often than expected (24 cases on eight dates, p = .95). Seven of those dates are
among our nine, so the two failures are not independent. A5 had already left out starts near shared
clicks. Our plan said no earlier test of the time or depth of sonar onset against a companion had been
found. That was wrong: it missed A5, which the maintainer pointed out in review.

## The score

| Set | Dives (clicking / silent) | Tags, dates | Effect | 95% interval | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| **Nine dates with measured clocks** | 149 (91 / 58) | 22, 9 | **+11.7 m** | −25.1 to +44.1 | **.60** |
| Three nominal clocks added | 214 | 28, 12 | +14.8 m | −14.1 to +41.5 | .34 |
| *Post hoc:* first set without shared clicks | 133 | 22, 9 | −3.4 m | −43.4 to +30.8 | .74 |
| *Post hoc:* second set without shared clicks | 198 | 28, 12 | +4.9 m | −25.8 to +33.0 | .82 |

The 22 tags are at most 20 animals: FORK wore 078a and 090b, and TBB wore 119b and 091a
([S19A](../../SOURCES.md#s19a-retagged-deployment)). The plan called them 22 whales. Intervals are corrected for the small average the moved clocks give (+1 to +3 m), so they are not
centred on the effect. The test finds a planted 50 m shift 80% of the time and a 30 m shift 40% of
the time. **Shifts under about 40 m, roughly 30 s of silence, stay open.**

- **Dates disagree.** Six lean deeper and three shallower, from −108 m to +111 m on 9 to 30 dives
  each. Leaving out any one date keeps the sign and gives +1.1 to +27.9 m. 2002-09-11 holds 29% of the
  information. 2015-03-02 and 2015-03-19 have one dive in the rarer group.
- **Sound or movement?** The residual depth was +1.2 m (SE 8.5) with a clicking companion, −9.7 m
  (SE 14.6) with one silent under water and −3.5 m (SE 12.0) with one near the surface.
- **Other definitions agree.** A sustained train gives +19.1 m (p = .40). Forecasting at 30 or 100 m,
  or a descent of 1.0 or 1.6 m/s, gives +5.3 to +11.7 m (p ≥ .57).
- **No forecast gain.** On held-out dates the mean error was 69.35 m from the whale's earlier dives
  and 70.15 m with the companion added.

## One whale's clicks on two tags

The plan called for a check that A's clicks do not appear on B's list. They did, at 16 of the 149
onsets. All have a clock from matching clicks or codas.

| Date, tags | Start apart | First minute shared |
| --- | ---: | ---: |
| 2014-04-29, 119a / b | 0.00 s | 100% / 100% |
| 2015-03-02, 061b / c | 0.09 s | 56% / 98% |
| 2015-03-31, 090a / b | 0.00 s | 100% / 100% |
| 2015-03-31, 090a / b | 0.14 s | 99% / 97% |
| 2015-04-01, 091a / b | 0.00 s | 97% / 97% |
| 2015-04-01, 091a / b | 0.04 s | 100% / 100% |
| 2018-05-20, 140a / b | 0.00 s | 100% / 100% |
| 2002-09-11, 254b / c | 0.10 s | **0% / 0%** |

In the first seven rows four successive gaps agree to 2 ms, so these are the same sounds and not two
whales in step. On 2015-03-31, 090a usually starts far deeper than 090b. On their two shared starts
090a appears more than 100 m shallower than its average elsewhere, just where 090b starts. **That is
the joining-in effect we were looking for, produced by a list.** Our score largely escapes it because
the cue is read before the onset, when the companion was still silent in 15 of the 16.

The last row shares nothing. Its clock was fitted to depth in 3 s steps
([T-996](gulf-tag-depth-clock.md)), so it cannot resolve 0.10 s and the match may be chance. Our first
audit left out 2002-09-11 and 2003-09-10 and reported seven of seven. @DenisSergeevitch found the
eighth pair in review. 2003-09-10 has no two starts within 10 s.

Three other pairs of starts fall 1 to 10 s apart, and none of those shares most of its first minute.
Onset times and depths are withheld because the click table has no license. The replay lists them locally.
The list alone cannot say which whale made the shared clicks, or if the other was silent or simply
not marked. We draw no conclusion about the second whale's real onset.

## Checks

- A [second script](../../experiments/sonar-on/check.py), written from the plan without shared code
  by the same agent, matches all 149 onsets and cues and gives +11.74 m. It is not an independent analyst.
- A simpler question, clicking minus silent within the 16 tags that had both, gives +10.1 m
  (labels shuffled within tags, p = .57), and −0.3 m (p = .99) without shared clicks.
- On 11 tags with [pressure](../../SOURCES.md#s06-depth-and-posture) from Jacobs et al., the
  measured crossing of 50 m changes one cue in 64. The median descent was 1.36 m/s, against the
  1.3 m/s assumed. On those tags the slope moves from +25.5 to +17.2 m.
- Codas do not pass for sonar: at most 1% of focal coda clicks on 17 tags appear in this list.

## The new clock for 10 September 2003

The offsets for the three Mediterranean tags are ours, so here is [how we found them](../../experiments/sonar-on/clock.txt).
We look for five successive gaps that two tags repeat to 1.5 ms, and take the offset with the most matches.

| Pair | Offset | Matches | Next best offset |
| --- | ---: | ---: | ---: |
| a / b | 582.55 s | 3 | 2 |
| a / c | 2363.91 s | 4 | 1 |
| b / c | 1780.98 s | 5 | 1 |

**Each offset rests on one stretch of clicks under 10 s long**, and its matches overlap, so the counts
are weak alone. The support is that three separate stretches agree: a/b plus b/c misses a/c by 0.38 s.
None of 3,294 trios of tags from other dates closes within 5 s, and none of 108 decoy pairs reaches three
matches. The a/c stretch is nearly even. It disappears if gaps must vary by 50 ms, and so does a/b with
five gaps or more. [T-429](thirty-checks.md) found no clock for these tags with longer patterns.
**Treat this clock as likely, not certain.** Without the date the effect is +10.0 m, so the verdict does
not depend on it.

*Later, 25 December 2026, @vectorvp in [#2862](https://github.com/DenisSergeevitch/whales2human/pull/2862):* [a repeat in seconds from the surface](../current/start-clicking.md), with departures measured by pressure. 70 of its 106 dives are among those here, so it is no independent check. It also finds no clear change, +10% or −9% by two readings of the click list (p .27 and .30). With the owners that [T-1338](../current/click-maker.md) gives to the shared starts it is −5 to +5%.

## What this leaves open

Untagged whales click too, and nobody recorded them, so a "silent" companion does not mean a silent
sea. Distances are unknown. All dates are reused, and the double credits were found after the score.

**Retire** the forecast that a companion's clicking moves the sonar onset by 45 m or more.
**Next.** Take raw audio from two tags on a joint descent, tell the callers apart by level and arrival
time, and ask whether the second whale stays silent. Before testing synchrony on this click table,
drop runs that both tags list.
