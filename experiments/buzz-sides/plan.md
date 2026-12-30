# Which way was B swimming before either train?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-2061](../../theories/failed/towards-buzz.md) · [movement guide](../../theories/current/listener-summary.md).

Closest is [#3696](../../theories/current/buzz-priority.md) on the same
Mediterranean trio, 10 September 2003. When B lies strictly between
the two marked depths, closing on the *earlier* one even when B had
been moving the other way before both trains would separate priority
from simply continuing B's trajectory. I expect continuation to match
or beat priority. A smaller forecast error can reward a slower retreat.
I saw the parent summaries, including three error wins, and part of the
published table. The new comparison is actual distance closed, against
an explicit pre-train side choice. [#3157](../../theories/failed/buzz-depth-decoy.md)
took one buzzer and a contemporary alternative. [#3503](../buzz-distance/README.md)
charged overshoots against a fitted forecast. [#3659](https://github.com/DenisSergeevitch/whales2human/pull/3659)
checks overlapping swims, including this date. No new trio with timed
arrivals located in [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
No fit, untouched dates, partial dates or reservations. All directions,
hunts, reannotations and other views form one spent encounter.

## Rebuild every issue before asking about direction

Follow the [parent plan](../buzz-priority/plan.md) and its reviewed
[selector](../buzz-priority/score.py). [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
by Tiago A. Marques and the original DTAG field and annotation teams,
supplement f35af43, clall.txt SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
No separate license identified. Local analysis only, no source rows.
All listed times per view, all roles, one exploratory group.

| View | Add seconds per [#1284](../sonar-on/clock.txt) | Prior uses |
| --- | ---: | --- |
| sw03_253a | 0 | #2061, #3157, #3696 |
| sw03_253b | 582.55 | same |
| sw03_253c | 2363.91 | same |

Round decimal sss to nearest microsecond, ties even. Sort per tag by time
then depth z (positive down), keep first at a time. Mark the 11th click
of each maximal run of successive gaps strictly under 0.1 s, once per
run, number from one before exclusions, use depth at mark. In time then
tag order for each mark C and each other B, take the remaining tag A's
last strictly earlier mark. Require separation (5,180] seconds. At
t = C mark + 5 s veto either mark if another list has any mark within
5 s inclusive. Require both marks ≥200 m deep, ≥30 m apart.

Depth at a clock is the last listed within the preceding 10 s including
both ends. Require ≥200 m at t for all three and at t−60 and t−120 s
for B. No adjacent B gap ≥480 s from the selected t−120 click to t
(automatic with those samples). Within B skip if less than 60 s since
the last issue or either mark already used for B. Consume both at issue
even on later abstention or missing outcome. Check every truncated
prefix through t, including when a new B click is inserted at t+50 s.

## Compare side choices at the same instant

Keep only min(A,C) < z = B(t) < max(A,C), using **fixed mark depths**
throughout. Equality abstains. Record all exclusions, including which
of the parent's wins over pooling survive. Let u be one microsecond
before the first click of A's run. Require B(u−60 s) and B(u) ≥200 m.
Choose the deeper mark if B moved down over that minute and the shallower
if up (P). Flat or missing abstains. Flag whether both pre samples also
lay strictly between targets. No later depths needed to infer this
heading. Compare first A, exchange A and C keeping both depths, t and
history fixed (choose C), P, the nearer mark at t, always deeper, and
the side of B(t)−B(t−60 s). A tied comparator abstains. Also use the
parent history H = z + (z−B(t−60 s))/2 then add half the displacement
from this projection to B's last ≥200 m mark in [t−180 s,t], clipped
to ±10 m **before** halving, zero if absent. Pick H's direction from z.
All choices use the identical pair and hunt moment. An own mark is
only a listed event.

At y = B(t+60 s) missing means unscored. Count a hit only for strict
distance reduction |z−chosen| − |y−chosen| > 0. A large overshoot can
leave neither closer. Record these, ties, actual direction, misses,
and mean metres closed per choice. Contrast with which mark ends nearer
(no movement required). Rebuild the parent wins on **all** scored issues:
from H step toward each target by its displacement clipped to ±10 m.
A wins if its absolute error is strictly smaller than the error of their
midpoint. Tabulate by B, first deeper versus shallower, own mark,
and on P versus A conflicts. Give the same contrasts on cases with
both pre samples inside, and count switches between pre and issue
directions. Omit each B and each occupied floor(t/3600 s) separately
without refilling. Reselect for all four ±1 s changes to b and c
and for c alone ±20 s as in #3696. Report key changes and reversals.
Verify nominal keys and outcomes by a second direct source calculation.

A beats continuation here only with more hits than P, C, deeper and
H on common support, a win against P for both depth orders and after
each clock stress and deletion. A tie or loss fails that contrast.
Missing contrasts or no successful P/A conflict on one side for either
choice leave priority unresolved. These are descriptive checks only.
One date permits at best one-sided sign probability 1/2, none after
dropping it. No population inference, absence test or progress check.

[Known faults](../../tools/known-faults.md) include cross-list copies
and uneven rapid-run coverage. All three are in the same ≥10% group
in [#3718](../buzz-marks/holds.csv), outside the short-list, alias,
skipped-second and sonar exceptions. Recheck with B depth samples
excluding clicks in runs of ≥5 successive gaps <0.2 s, marking the
whole run from the prefix available at each sample clock, retaining
parent issues and marks. Reapply the B depth and side screens.
The shared-click triangle misses by 0.38 s. No drift bound, raw sample
rates, filtering delays, attachment checks, direct paths or received
trains. Echoes, masking, partial copies, missing marks and shared prey
remain possible. Five seconds is hypothetical. Pre means before the
listed train on assumed clocks. No identified callers or listeners.

Replay from root with Python 3.11+ and the local input:

~~~sh
python3 -I experiments/buzz-sides/score.py "$CLICKS"
python3 -I experiments/buzz-sides/check.py "$CLICKS"
~~~
