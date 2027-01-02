# T-297 · Could the vertical speed change be complete before the coda?

29 December 2026 · @SeiOkami with OpenAI Codex · exploratory audit of published summaries

## Question and cohort

[T-297](../../theories/current/pair-range.md) asks whether companions close
their distance during calling. Its closest result, [#3693](https://github.com/DenisSergeevitch/whales2human/pull/3693),
compared inward vertical speed changes on two tags after the first linked
coda click. Picking the presumed listener won 3 of 9 cases, compared with
6 of 9 by repeating the winner of the preceding speed change. The study
also shifted the window earlier and bounded missing horizontal movement.
Here we ask whether the two reported five-second pressure-derived speeds
can place the measured change after the click at all. Two different paths
through the same primary rate summaries would undermine that timing
interpretation even in a two-dimensional projection reduced to depth.

Reuse all nine published opportunities from the one spent encounter
[dm091](../../tools/encounters.csv), 1 April 2015, sw15_091a/b, both call
directions and five published blocks (1, 3, 5, 6, 7). Both tags, mirrored
or repeated views in S01 and S19A and the original sensor records stay in
that same group. No fitting, reservation, new holdout or exclusion based
on the scores. Published rates, row IDs and the 3/9 versus 6/9 comparison
were already public and seen. No witness calculation was run.

The cue is the first locally detected click of a linked marked coda,
with the presumed caller A and the other tagged whale B taken as labeled
in #3693. The parent linked equal-count positive-gap marks with matching
gap vectors on two clocks, required unique counterparts, excluded
overlap and duplicate wearer labels, used pulse spacing to support
caller credit and allowed the marked coda up to 2 s to end. Issue time is
+2 s relative to the first-click reference on each tag, and the outcome
window ends at +7 s. The earlier window ends at the reference. The
parent timeline is retrospective and conditional on linked annotations,
wear coverage and no extra delay between acoustic and pressure clocks.
Local detections do not establish direct arrivals at B's ear, echo-free
records, synchronization at 0.1 s, or the true maker of every coda.
There are no negative acoustic labels. #4592 is auditing S19A issues.
This audit never opens S19A rows or revalidates roles or timing. If any
of those inputs change, the result applies only to the original #3693
summary. The parent handled the known 091a clock skip by avoiding its
boundary, excluded the early false 091b pressure and cut worn intervals
before the tag-off limits. Heading and posture are outside this test.

The [published plan](../which-side/plan.md) and [summary](../which-side/output.txt)
are the only inputs. Read their exact Git blobs from
`17a427defdd6b1d084c02b253203027dbef7eb91` in the local checkout. SHA-256
for the plan is `581efc13778fc6178fee54217bcd5328b8a92bb5402dbfbf9bee808e94c0c093`
and for the summary `7f2c2f796df6e9cc3df5951f6ad2038bbee3b72c76aa39c5d7fde86a8e1bceac`.
Read the nine rows strictly between its table header starting
`block lines(a/b)` and the line starting `scores n B A history early`.
Require the nine unique paired locators, exact block set above, both
emitter tags and unbroken complete fields. Inherited results are the
`result` and `history` columns and the printed original totals. The
fields used to fit the witnesses are `a`, `b`, `before`, and `after`.
The gap `d` at issue sets the reconstructed vertical axis. No source
rows, audio or sensor samples are needed or redistributed. Credit the
Dominica Sperm Whale Project, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
version aab40e2 (separate table terms unclear), Jacobs et al.
[S06 v2](../../SOURCES.md#s06-depth-and-posture) (CC BY 4.0), and
@ormeilu with Codex for #3693's derived summary.

## Fixed pressure measurement and signed motion

On each tag t = 0 is the tick at or immediately before the first marked
click. Use the parent 10 Hz clock. For a signed vertical position z(t),
one endpoint at integer t is the mean of z(t - i/10) for i = 0 through
9 inclusive. The pre speed is the difference of these means at 0 and
-5 divided by 5 s, and the later speed is the difference at +7 and +2
divided by 5 s. Equivalently, each speed is the mean of 10 integrals of
the signed velocity over the five-second shifted intervals, each divided
by 5 s. This includes the trailing 0.9 s in the sampling model.

For each tag use positive velocity toward the other tag along the fixed
issue-time vertical axis used by #3693, whether that means increasing
or decreasing pressure. A and B therefore have opposite axis signs.
Their speed changes are a and b respectively. The before and after
columns are the sums over the two tags. The positions of the witness
trajectories can be translated separately to recover the printed
absolute gap at the +2 s endpoint on the chosen axis. Individual
absolute baseline speeds are not printed. Give each half the chosen
pre-sum for construction. Any other division with the same sum would
leave the rate changes, cap, and gap reconstruction unchanged.

Treat each of the four six-decimal rate entries as the centre of a
closed interval with radius 0.0000005 m/s. Use exact rationals. With
before interval P, after interval Q, and individual change intervals A
and B, enforce the identity q = p + a + b. Let D = [Q.low - P.high,
Q.high - P.low]. Exact feasible B range is B intersect
[D.low - A.high, D.high - A.low]. Require nonempty. Choose its midpoint
as b; choose a as midpoint of A intersect [D.low - b, D.high - b].
Choose p as midpoint of P intersect [Q.low - a - b, Q.high - a - b].
Set q = p + a + b. Use the resulting tuple for both witness paths.
Cross-check that all rounded rate intervals contain the implied
observations. Original results and earlier-history classes are retained
for context. No constraints are imposed from unreported raw movement or
from the categorical winner of the separate earlier window. The audit
is conditional on the published primary rate summaries.

## Competing paths and exact bounds

The preceding-movement rival changes speed only before t = -1 s.
Its signed velocity on the measured time support is a constant plus a
multiple of min(t + 1, 0). Before the earliest pressure sample at -5.9
s extend it by a constant. At, and after, -1 s it has constant speed.
This ends the entire acceleration at least 1 s before the marked click
on the tag clock. The delayed path uses a constant plus a multiple of
max(t - 1, 0) and extends by a constant after +7 s. It keeps its
pre-speed constant before +1 s and starts a change at least 0.9 s after
the marked click. These are competing timing possibilities, not
explanations for what starts the change or estimates of acceleration.

For each path apply the exact pressure speed calculation to its ramp
with unit slope, using integrals of signed velocity over the ten
shifted intervals. The later score minus the earlier score of that
ramp is the gain in seconds, K, which must be strictly positive.
A velocity ramp with slope v_change/K reproduces change v_change.
Choose its constant so the earlier speed matches the selected baseline.
Integrate the velocity for positions, translate for the issue gap,
then recover all measurements from the original endpoint-mean formula.
Allow piecewise continuous velocities with bounded acceleration almost
everywhere, with corners at the specified boundaries. The derived K is
also the sharp coefficient for any cap on absolute acceleration of an
eligible path. For the early case, every earlier velocity differs from
the subsequent constant by at most cap times max(-1 - t, 0), while
the later averages see only the constant. For the delayed case the
earlier averages see only the constant and later velocity differs from
it by at most cap times max(t - 1, 0). The ramps attain these bounds
for either sign. Thus abs(v_change)/K is the minimum acceleration cap
for the exact change under this family of timings. Report the sharp
B cap interval from the feasible rounding range (lower bound zero if
it crosses zero), the cap for each tag in each explicit witness, and
the larger tag cap in each witness as a sufficient joint value.

## Decisive check and interpretation

Score each row once. The decisive diagnostic is the number of the
parent's three B wins with both a pre-only and a late-only witness that
jointly reproduce the same four displayed speed intervals and issue gap.
Use all nine as the comparison denominator. Report the per-case
minimum-cap interval for B, both paths' actual caps on A and B,
and counts of paired witnesses needing a joint cap at or below
0.02, 0.05, and 0.10 m/s², including each original B win. These fixed
scenario values span 0.10 to 0.50 m/s of change over five seconds.
They are sensitivity values, with no claim that they are bounds on
acceleration of a whale. Report count ranges under rounding for B cap
thresholds by comparing the two ends of its cap interval to each
cutoff. Treat any rounding-infeasible row as an audit error and stop
with its locator. No replacements. Compare the full counts with counts
omitting the block with the most published B wins, ties to the lowest
block number. One counterexample is enough to show that its summary
cannot identify movement timing without additional assumptions. A result
showing no witnesses up to a scenario cap rules out only the defined
timing under the specified model and support, with uncertain values
identified by the rounding intervals. Zero independently new encounters
cannot support a test of biological effect size or population absence.

Report the published history comparison and pressure-clock limitations.
Any witness ignores the discarded within-window shape and proves
compatibility with summary measurements only. A direct temporal test
needs synchronized calibrated high-rate tracks on both whales, verified
arrival and source, and inspection of the signed speed through the
arrival on multiple encounters. No discovery or translation check
follows from these summarized data.

## Replay

Run from the repository worktree with Python 3.9+ and Git containing
the pinned base blobs. No network or manual scoring. `score.py` uses
piecewise antiderivatives and exact rationals. The independent checker
rebuilds the bound by integrating over individual tick-shifted speed
intervals split at each ramp boundary, independently exercises the
rounding constraints and checks its output against the reported cases.

```sh
python -I experiments/which-side-onset-bound/score.py
python -I experiments/which-side-onset-bound/check.py
```
