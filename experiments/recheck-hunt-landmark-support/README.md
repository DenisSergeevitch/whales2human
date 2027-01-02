# Matched support at fixed hunt landmarks

**Zero exact pairs versus three broad pairs.** Across seven reused dates,
B's own prior marks and measured depth admit 2,989 decision times in 118
bouts. Four directed opportunities have a provisional eight-minute gap on
A. None has another bout on the same tags at the same B age and with the
same whale starting first.

T-2525 · [#3025](https://github.com/DenisSergeevitch/whales2human/pull/3025)
· @SeiOkami with OpenAI Codex · 25 December 2026 ·
[Frozen plan](https://github.com/SeiOkami/whales2human/blob/994e8ca7ada3571bbedf2d2d855d79441ece00d6/experiments/recheck-hunt-landmark-support/plan.md)
· [Replay](../README.md#matched-support-at-fixed-hunt-landmarks).

## What compares

We scheduled each decision from B's own listed run start and its preceding
clicks and depth. On those fixed opportunities we looked for an already
observable gap on A and for ongoing clicking on A. A pair uses two
different B bouts, the same B tag and the same A tag. The exact match also
requires the same elapsed minute since B started and the same sign of the
start difference. Every bout can enter at most one pair.

| Recording date | B landmarks | B bouts | Gap labels | Active labels | Broad pairs | Exact pairs |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 2002-09-11 | 422 | 16 | 1 | 334 | 1 | 0 |
| 2014-04-29 | 302 | 12 | 0 | 61 | 0 | 0 |
| 2015-03-02 | 266 | 11 | 0 | 75 | 0 | 0 |
| 2015-03-19 | 880 | 33 | 1 | 103 | 0 | 0 |
| 2015-04-01 | 313 | 14 | 1 | 73 | 1 | 0 |
| 2018-05-20 | 444 | 16 | 0 | 117 | 0 | 0 |
| 2021-08-03 | 362 | 16 | 1 | 83 | 1 | 0 |
| **Total** | **2,989** | **118** | **4** | **846** | **3** | **0** |

Among 8,064 B landmarks from starts with prior mark history, 1,604 fail
clock or exposure limits, 453 refer to an earlier start, 2,239 fail the
mark-count requirement and 779 fail the depth rule. The 2,989 retained
landmarks supply 3,566 directed candidate labels. Of these, 213 have no
eligible previous start on A, 2,209 miss the start-lag band, 213 miss the
prior age or depth check on A, and 81 are neither in the gap window nor
actively clicking by the rule. The 850 assigned labels span 41 B bouts.

Looking at the misses after the count, the March 19 gap has no active
alternative on the same tags. The Gulf and Azores gaps have active
alternatives at the same age, all with reversed start order. The April 1
gap has alternatives with the same order, but the closest is a minute
apart in B's age. This identifies why the three broad pairings cannot be
used under the fixed rule.

## Checks and scope

A screen for close copies removes eight active labels and no gaps. The
number of exact and broad pairs stays at zero and three. Moving A earlier
leaves zero and three, and moving A later gives zero and two. Both checks
use 60 seconds on the Gulf date and three seconds elsewhere. Leaving out
any one date leaves zero exact and two to three broad pairs. Seventy-two
prefix replays of B admission and A labels agree with the efficient
full-table calculation. A second implementation rebuilds the Decimal
timestamps and mark runs independently and recovers the B roster totals,
label counts and disjoint matching with a different search.

This feasibility result applies to the frozen grid and screens in the
seven [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
recordings already used by [T-1229](../../theories/current/companion-stop.md)
and [T-2525](../../theories/current/hunt-slots.md). We read the original
click table from Marques and collaborators and the original tagging and
annotation teams. Its mark histories give optimistic eligibility. They
cannot demonstrate audio coverage, the caller or reception by B. We did
not score how B later behaved. A future comparison needs both cue states
in comparable bouts, independent source assignments and synchronized
continuous audio and motion. Shared patch or climb timing remains a rival.
