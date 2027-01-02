# Do two earlier solo calls predict the next overlap?

T-4037 · [Shared rhythm](../current/shared-rhythm.md) · [#4037](https://github.com/DenisSergeevitch/whales2human/pull/4037)

27 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Both predictions failed.** Moving the previous durations halfway
toward equality hurt during overlap. Real onsets also made a common
change of speed harder to fit than uniformly placed onsets. Much of
that difference goes away when the comparison keeps the tendency for
second calls to start early.

Knowing both current forms seems to rescue 57 failures, from 67 to
10. **On the same 187 overlaps it rescues only three on balance,
from 13 to 10.** Restricting the comparison to cases with a matching
history drops 96 pairs and 54 failures before the forecast changes.

## What could have been predicted?

In [#4016](https://github.com/DenisSergeevitch/whales2human/pull/4016),
some fixed click patterns could not fit one changing speed.
[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4016#issuecomment-8123322757)
showed that refreshing the patterns freely after any solo left only
two failing blocks on one date. Here we fix a numerical duration for
each role before either call starts. We know the marked roles and
evaluate the forecast when they later overlap. We use the last
completed solo in each role, measuring time from first to last click.
Changing click count can change this duration even at the same tempo.

The [original plan](../../experiments/past-pace/plan.md) and
[replay](../../experiments/past-pace/) reuse [S19A](../../SOURCES.md#s19a-retagged-deployment)
on 14 Dominica dates in 13 groups. Both forecasts exist for 283 of
454 pairs. With date groups equally weighted, mean absolute log
error is 0.105 for A and 0.165 for B. For the ratio it is 0.193
using each role's own history, 0.205 halfway to equality, 0.273
predicting equality and 0.495 swapping histories.

### Does a smaller predicted difference help specifically in overlap?

Compare each overlap with the two predicting solos if those solos
are at most three seconds apart and have their own forecasts from
before the first solo starts. Of 283 pairs, 208 have more distant
solos and 20 lack older forecasts. The remaining 55 reuse 32 distinct
comparison pairs across nine groups. Average repeats together.

Halving the predicted log ratio **raised** mean absolute error by
0.0371 on overlaps and **lowered** it by 0.0624 on the solos. The
difference in savings is −0.0994 against a target of at least
log(1.01) ≈ 0.0100. It is negative in all nine groups and ranges
from −0.1091 to −0.0410 omitting one. The two pairs on sw119a
contribute a large difference of −0.5666. The comparison shares
calls as outcomes and predictors, and time since the last call
can differ. [Earlier work](rubato-overlap.md) also found nearby
non-overlapping calls similar in duration.

### Can one change of speed accommodate the forecasts?

Let one clock run anywhere in a twofold speed range, with any
overall rate for this pair. Allow ±2 ms per current endpoint and
let each forecast stretch by a factor from 1/1.03 to 1.03. The
[exact test](../../experiments/past-pace/#why-the-bounds-are-exact)
keeps just the endpoints. It adds fixed forecasts while dropping
the internal click constraints of #4016. The two tests differ.

* 19 of 283 fail even with separate speeds in the same range.
  A further 48 fail only with a shared speed. On sw061b, rows
  394 and 395 have predicted ratio 0.578 from rows 357 and 380.
  Even stretching both ways reaches only 0.613. The minimum
  shared-clock ratio is 1.006. Local caller credits on this tag
  are [particularly uncertain](../current/second-voice.md).
* 101 pairs can pass or fail depending on where the second call
  starts. The rest always pass (163) or always fail (19) over
  admissible offsets. On the 101, 48 fail. The planned rate weights
  each of nine contributing date groups equally. sw061b supplies
  62 of the 101 pairs. Three groups have just one apiece.

| Comparison on those 101 | Expected failure | Observed | Expected minus observed, percentage points | Omit one date group |
| --- | ---: | ---: | ---: | ---: |
| Uniform allowed placement, planned | 39.52% | 61.79% | −22.27 | −28.55 to −15.38 |
| Reassign observed positions within date and leading role | 57.67% | 61.79% | −4.12 | −6.02 to −2.40 |
| Same, positions from sensitive pairs only | 61.16% | 61.79% | −0.63 | −2.10 to +0.86 |

The target was **+10 points** under uniform placement, following
[@crimeacs's control](https://github.com/DenisSergeevitch/whales2human/pull/4016#issuecomment-8123617652).
The [last two comparisons](../../experiments/past-pace/entry-plan.md)
were added after seeing it fail. An earlier onset increases the
amount of time the two clocks must agree. In each sensitive pair
failure occurs in an initial fraction of the available positions.
The average observed position is at 31% of the allowed range, far
earlier than the 50% uniform mean. Reusing the observed ranks
keeps this tendency. With only sensitive donors, a change of rank
can actually change 78 decisions in four date groups. A near tie
under this control cannot establish absence of adjustment.

### What if we knew the current forms?

Require earlier solos of the current type and click count for both
roles. This uses information available after the forecast. In the
[same-row comparison](../../experiments/past-pace/entry.txt) the
main type field changes the predicting solos for only 28 of 187 pairs.
Mean ratio error falls from 0.1174 to 0.1106. With the decision tree
labels 27 of 185 histories change, failures fall from 12 to 8 and
error rises from 0.0935 to 0.0972. Both error contrasts change sign
under date omission. Neither comparison licenses using future forms
to forecast earlier in the bout.

These are exploratory checks of marked durations. Neither role
guarantees an individual, nor does an overlap establish a recipient.
Early entry could reflect a shared activity, the way calls were
marked or a genuine interaction. No listener or discovery claim.
On fresh localized encounters, issue duration forecasts for every
role before entry, measure timing uncertainty and compare at equal
history age with observed entry distributions. See the guides to
[joint starts](../current/joining-summary.md) and
[chance comparisons](../current/chance-summary.md).
