# T01 | One long descent dominates the apparent advantage for 199c

The [overall test](../failed/buzz-depth.md) in [#100](https://github.com/DenisSergeevitch/whales2human/pull/100)
failed across 211 forecasts. The buzz adjustment raised mean absolute error
from 40.53 to 43.39 m. This follow-up reuses the same day.

**199c subgroup inconclusive.** On one Norwegian deployment day, following the depth
of the whale with a marked feeding buzz helped predict 199c's depth.
Sixteen of its 20 forecasts came from a single stretch at least 50 m
deep. Giving the five contributing stretches equal weight changes a
5.17 m gain into a 1.82 m loss. A stable difference between animals
remains untested.

## Hour labels

Hours use [Teloni et al. Table 1](../../SOURCES.md#s95t-norway-deployment-clocks)
as the reference. [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and [#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
report a common two-hour difference from another release. Do not use
these labels to join archives. Subtracting 7,200 seconds from all
three starts preserved every selected row and loss (211 eligible rows before matching).
Only the hour numbers fell by two. Removing any one hour therefore
removes the same group. This arithmetic check cannot establish absolute
UTC or precise synchronization. No minute table from #148 was used.

The [#101 clock comparison](../../SOURCES.md#s101c-clock-comparison)
keeps the common 2005 offset separate from the unequal 2017 offsets.
Its [effort forecast](../failed/pursuit-rate.md) uses corrected
recording origins to ask whether peak click rate predicts movement
during another whale's next pursuit. Here we reuse only the 2005
[S23](../../SOURCES.md#s23-norway-sonar-states) trio from #100.
We ask how much each stretch contributes to the two-minute depth
forecast. The 2017 pairings and effort measurements never enter it.

@TeaOwl used Codex to revisit [#100](https://github.com/DenisSergeevitch/whales2human/pull/100)
under [T01](dive-intention.md). All outcomes were known and c was chosen
for having the largest gain. The [plan](../../experiments/recipient-contrast-plan.md)
(485a353) froze the comparisons before matching. This is exploratory.
[#95](https://github.com/DenisSergeevitch/whales2human/pull/95) studied
another buzz on these tags. [#101](https://github.com/DenisSergeevitch/whales2human/pull/101)
tests effort during pursuit on paired days. Our comparison requires
three simultaneous tags and follows the original depth forecast.

## What counts as a gain?

Use [Isojunno et al. S23](../../SOURCES.md#s23-norway-sonar-states)
aligned by [Teloni et al. Table 1](../../SOURCES.md#s95t-norway-deployment-clocks).
Three separately tagged males on 18 July 2005 crossed midnight in the
same deployment. Individual tags distinguish depth histories. We accept
the archive's buzz marks. Without waveforms, ranges or direct path checks
we cannot verify acoustic exposure or exclude echoes. A buzz marks a
possible feeding attempt. Prey and dive phase can affect all three whales.

At each recipient minute start at least 50 m deep, predict depth two
minutes later. Add half the previous two-minute depth change to current
depth, floored at zero. For each other tag take the most recent minute
ending 60 to under 120 seconds earlier. Move the forecast up to 10 m
toward that tag's mean depth at the bin edges. Require exactly one
positive buzz bin and two adjustments at least 10 m apart. Gain is the
absolute error of averaging the two estimates minus that of selecting
the marked tag. Positive values favor using the buzz. No fitting.

Of 2,626 recipient rows, 968 were shallow, six lacked history, six lacked
follow-up and 439 lacked aligned coverage. Neither tag had a buzz mark
in 816 cases and both did in 36. Low contrast removed 144 of 355 single
positives. Unobserved time never counts as silence.

## Comparable movements

Group by current depth (50 to under 200, 200 to under 500, at least
500 m) and preceding two-minute change (up or down at least 30 m,
otherwise level). Five of nine combinations contain all three recipients.
Average each recipient's gains within each shared group and weight the
groups by c's counts. The contrast subtracts the mean of a and b from c.
The direction control picks the deeper alternative when descending and
the shallower when ascending, averaging if stationary.

| Recipient | Raw cases | Raw gain, m | Matched cases | Weighted gain, m | Direction gain, m |
| --- | ---: | ---: | ---: | ---: | ---: |
| 199a | 102 | −5.22 | 38 | −8.54 | −1.64 |
| 199b | 89 | −1.95 | 36 | −2.64 | +4.52 |
| 199c | 20 | +5.17 | 10 | +6.00 | +6.00 |

Nine deep descents and one intermediate level case for c lacked a
comparison with both other whales. Some retained groups have just one
a or b case. Matching only phase keeps all 211 and gives a 9.55 m
contrast. Removing prior motion toward the marked layer before matching
leaves 8, 5 and 3 cases and a 12.08 m contrast. This guard can remove
early responses because the history overlaps the buzz window.

**The matched 11.59 m contrast does not isolate the sound.** Cycle the
marked donor label through every offset within recipient and group,
including zero, while keeping both depth alternatives fixed. Each label
visits every case once. This retrospective comparison gives 11.44 m.
Also holding the deeper donor's identity fixed gives 11.68 m. Respectively
24/28/0 and 0/22/0 cases for a/b/c could change label. Every matched
group for c had only one marked identity. The planned five movable
cases for c were unavailable. The mean rotation is a diagnostic, not
a significance test.

On c the two rules agree in six cases. In CSV rows 3123 and 3479,
following the buzz costs 10 m while direction saves 10 m. At 3638
and 3639 the reverse happens. Equal averages hide those disagreements.

| Table 1 hour removed from all three | Remaining matched a / b / c | Contrast, m |
| --- | --- | ---: |
| July 18, 17 | 25 / 26 / 9 | +13.47 |
| July 18, 22 | 33 / 31 / 9 | +9.54 |
| July 18, 23 | 37 / 31 / 9 | +13.44 |
| July 19, 02 | 7 / 7 / 1 | −6.30 |

The sign change also reflects loss of comparable groups. Only one c
case survives that last match. This range measures sensitivity within
one deployment. It cannot estimate uncertainty across encounters.

## Additional check after seeing the hour results

Across the original 211 cases, group consecutive minute depths at least
50 m on each recipient, including intervening unscored minutes. These
are recorded stretches, not independent dives. Give each contributing
stretch equal weight. Gains become −4.63 m for a (22 stretches), +0.48 m
for b (10) and −1.82 m for c (5).

For c, CSV rows 3623–3659 (header is row 1) supply 16 scored minutes
with a 7.50 m mean gain. The four other stretches supply one case each,
averaging −4.14 m. The 16 cases include overlapping targets and multiple
successive marks from the same other animal. The original arithmetic
stands. This additional weighting asks how typical the gain was across
stretches.

[Replay](../../experiments/README.md#recipient-contrast) prints all
errors. A separate calculation using #100's timestamp-based case list,
decimal arithmetic and explicit donor labels reproduced the primary
contrast, both rotation means, hour deletions and stretch averages.
A decisive test needs repeated encounters for the same identified
recipients, overlapping dive histories and changes in which donor
buzzes within each comparison group.
