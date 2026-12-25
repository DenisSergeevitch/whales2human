# Does B match A's vertical speed after a fast coda opening?

@TeaOwl with Codex. Exploratory on the seven spent S01 development dates.
I saw the [T01 paired result](../theories/current/paired-descent.md)
(97 directed links, 25 fast, 24 fast during four descents on one day),
[T-49](../theories/current/convergence.md) depth closure and #41 on
speed variation. No scores seen for this rule. Here the target is B's
own signed speed. Never use A's future movement to score B.

Use paired_descent.py with its 2 ms screen, roles, competing marks,
10 Hz trailing median depth, stops and broad coverage. At click five
on potential listener B's recorder, predict B's next five-second
downward speed. Use depth at floor(click five x 10) + 5 samples and
50 samples after that, so even the first median is wholly after the
decision. A and B prior speeds use the five seconds ending one second
before click one on their respective tags. Require finite coverage.
On a fast opening (first four gaps total under 500 ms) predict the
midpoint of B's and caller A's prior speeds, otherwise B's prior speed.
Compare with B alone and always using the midpoint. Shared dive state
and regression toward ordinary speed may suffice.

Primary score: mean absolute speed error in m/s per date, then equal
date weight. No training. Require at least 0.01 m/s improvement over
both controls and a positive gain over persistence on each date with
fast calls. Report single-date deletion and weight fast dates equally
as a check. Fewer than two fast dates is inconclusive. Report fast
and slow separately. Rotate fast flags by all nonzero offsets in
chronological order within directed pair (identity for singleton).
Require lower error than the mean rotation. Also rotate within pair
and prior B descent state (speed at least 0.9 m/s). Count movable
flags. Test whether the same forecast already works before the call
by shifting all movement windows 15 s earlier with fixed labels and
checking coverage. Report overlapping targets and greedily retain
disjoint B targets within tag for sensitivity.

Challenge failure: minimize the same error over any common fraction
from zero to one on fast calls, checking every slope change. Compare
with the analogous best unconditional fraction. This hindsight bound
cannot validate a rule. Run python -I experiments/pace_adjustment.py
DATA --rows on S01 and S06. Report abstentions and misses by locator
and independently verify timing and scores.
