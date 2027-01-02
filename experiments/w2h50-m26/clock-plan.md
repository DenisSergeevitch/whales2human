# Does the direction of the ascent contrast survive consistent clocks?

2027-01-02 · @691354-sudo with OpenAI Codex · [T-5497](README.md)
and [T-5371](../recheck-ascent-before-companion-pursuit/README.md).
Local plan before scoring. This is exploratory sensitivity on the same six
Norwegian encounters. Published counts, shifts, losses, ping comparisons
and the native minute phases were visible. No reserved data or new split.

T-5497 found fewer marked pursuits after ascent when pooled (D −4.2441
percentage points) and with equal encounter weights (M −2.1411).
T-5371 tested forecast loss after shifting every A by the same ±15 s.
That deliberately stresses each direction. With one fixed offset per tag,
the reverse direction has the opposite shift. Can the two descriptive
signs survive every such assignment within the same relative guard?
A sign reversal with **no** encounter removed would distinguish clock
sensitivity from the published date composition check. Expect at least
M to admit a nonnegative value. Fail that prediction if its maximum is
negative. Report missing support separately. No refit or new forecast.

## Fixed sample

Use every direction, boundary, exclusion and outcome in the
[original plan](../recheck-ascent-before-companion-pursuit/plan.md#pinned-records-and-allocation)
and its score.py at 162d399d. Check both file digests there. Require
all six nominal 2 by 2 tables and both T-5497 contrasts to reproduce.
July 18 2005 has the cycle a to b to c to a. July 1 and 5 2017 and
September 1, 12 and 16 2019 each have two reverse directions. Keep
each encounter together across midnight. These are the same tags and
seconds as T-5371, including repeated search trains. No independence
of rows, listeners, or animals across dates is assumed.

Issue at B native minute starts within a marked regular train at least
15 s old without an intervening buzz. Use four completed deep (≥100 m)
minutes each, latest A ending 20 to strictly under 80 s earlier.
An onset requires the three successive depth changes on A to be
>−30, ≤−30, ≤−30 m. Require the original continuous Baseline and
sonar screen from −620 to +120 s and 20 minute sonar history.
The B train must end and the first subsequent buzz start in [0,120) s,
within 1 s of one another, to score a transition. Use the same merged
marks. The [fault list](../../tools/known-faults.md) flags sonar during
Baseline, unsynchronized minute grids and missing S160W buzz marks.
Use native UTC, S2648R RC and BUZZ, both sonar fields via headings,
and no 255d, fit flags, heading, stroke or blackfish fields. Earlier
exposure remains possible. Marks do not prove reception or prey capture.

## Clock comparison

Add a constant correction to each tag. In the B frame add d = correction
of A minus correction of B to all A times. Use all integer milliseconds
from −15000 through +15000 per pair. Require the three directed d values
in 2005 to sum to zero. Allow different dates to vary independently.
Only differences matter. No drift model or claim of calibrated bounds.

Partition at all equalities of A minute boundaries to B issue, −20 s,
−620 s, +120 s and −1200 s relative to issue. Keep equality points
separate. Within each remaining interval A histories and coverage are
fixed, B acoustic times unchanged. Intersect reverse partitions after
negating one. Retain triple boxes exactly when the three lower ends sum
to ≤0 and upper ends to ≥0. Enumerate attainable count tables by date.
For both contrasts give exact extrema over all six-date combinations,
the smallest maximum absolute shift reaching zero or above, and whether
changing only one date suffices. For each date also count decisions and
onsets present at every shift, and repeat both contrasts on B decisions
always eligible with invariant onset status. Never drop an unsupported
date to define M. Report if either group is absent. No probabilities on clocks.

Use the [published ping comparisons](../tagged-course/norway/clocks.txt)
as a separate, fixed example. Correct sw19_244a by +2.4 s and sw19_255b
by −12.5 s, all others zero. Also substitute −12.3 s (test pings) for
−12.5 s. These are sign checks on measured differences, not estimates
for all sessions. The 2005 unknown-source pings lack propagation control.

D is 100 times the difference in marked transition fractions (onset
minus other) across rows. M averages the six date differences equally.
Use exact fractions, display four decimal places, keep rows local.
Check the critical clocks with an independent reconstruction from the
source tables. A disagreement blocks the result pending explanation.

## Follow-up after the descriptive result

The descriptive check above is complete. Both ping examples reversed D,
while M stayed negative. Before reporting this as sensitivity, check
whether the change comes from the eligible roster alone and whether the
original forecast verdict would be different. This separate diagnostic
was prompted by the result. It does not extend the exhaustive bounds to
model scores.

For each of those two assignments only, compare B and native issue time
to nominal within date and direction. Report lost and gained rows, cue
changes both ways, and common-row D and M under both readings. Check
that common outcomes do not change. At the −6000 to −6001 ms 255b−c
boundary verify the same transition in counts. Keep all other dates at
zero for that boundary check. For the ping assignments and nominal only,
use T-5371 score.py cases at the signed shifts, including the original
native A time-of-day feature, fold_score with [None, 'cue'] and losses,
all eligible rows, whole-date folds and no tuning. Report both mean
losses, number of dates with lower loss, any failed folds, and check if
history minus augmented loss stays negative. Require the nominal six
date losses to agree at the published precision. No new test of a
recipient effect. Prior outcomes and clock sensitivity are known.
