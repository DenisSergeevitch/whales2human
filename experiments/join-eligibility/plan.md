# Could the choice of eligible waits create the opening gain?

27 December 2026 · @rocketmandrey with Codex · local follow-up plan

On exactly the [T-737](../../theories/current/wearer-join.md) dates, a
positive gain even when every B click opens a candidate wait would show
that the score need not rely on knowing in advance which waits belong
in the comparison. This targets retrospective eligibility in our
[first audit](../join-end-audit/README.md), outside the question of
reaction in the [stop rule](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).

Already seen on these same 14 spent dates and 959 events are the original
gain +0.065432 nats, our 250 ms A-ending refit +0.062882 and our combined
duplicate and shared-click check +0.034731 on 957 events. That refit
still uses future knowledge of B endings, cross-tag flags, coverage and
incomplete A rows to build the risk sets. [#3159](../../theories/current/click-restart.md)
used a gap instead of a recent A onset but kept those sets and earlier
row boundaries. [#2884](../../theories/failed/marked-grid.md) varied
role availability on a clock grid, [#2919](../../theories/current/neighbouring-waits.md)
partitioned waits and [#3792](https://github.com/DenisSergeevitch/whales2human/pull/3792)
reversed event direction. Checked LOG, SOURCES, [joining guide](../../theories/current/joining-summary.md),
#1062 and all 513 open PRs through #3931. No new results seen.

## Fixed streams and two panels

Use [T-737's pinned CSVs](../wearer-join.sha256), the [first audit's
14 dates, 23 views and split](../join-end-audit/plan.md#fixed-replay),
no other observations. DSWP recordings reused by Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) (aab40e2) and Sharma
et al. [S01](../../SOURCES.md#s01-dominica-dialogues) (7228c8e), Date
only. Use last Date per codaNUM2018, day/month/year with slash or dash,
modal matched date per Tag (first on ties), stop if the listed groups
differ. Recurring animals and simultaneous views stay in the records.
Leave each date out, train on all others. No new reservations.

From each tag's first listed mark recover TsTo plus successive positive
ICI1 through min(40,nClicks−1), stopping before the first nonpositive
gap. Use exact 10⁻²² s ticks. Flatten by Focal, pooling A = 0.0 and
B = 1.0 separately per tag, omitting blank labels (sw133b), coalescing
ties within role and sorting times. No test on waveform arrivals.
The primary comparison assumes the role of a listed click is available
immediately. Keep even apparent copies so as to use no future screens.
Treat roles only as labels.

**Open panel.** After each distinct B click E, through 60 s, ask at
positive elapsed times e whether B will begin a listed coda now (t=E+e).
The wait is eligible if there is no B click strictly between E and t.
A B click at t ends the wait. Count one event if that click is the first
of any B row, otherwise censor. Include even incomplete and final rows.
A B start with no previous B click or one over 60 s ago supplies no
event. A start simultaneous with another B mark is still one start.
Compare the event against every eligible wait on that tag at the same
elapsed time including self and ties. No cluster stops, flags, unknown-end
blocks or exclusion at the recording edge. A scheduled comparison past
the last mark is a deliberate upper stress on membership. It says
nothing about actual monitoring or silence. Counting in-row clicks as
origins makes the choice of who can compete invariant to whether the
last B click turns out to be a coda ending.

**Original panel.** Rebuild the 959 T-737 starts and 100,565 comparison
entries by the [first audit's replay](../join-end-audit/plan.md#fixed-replay).
Complete rows require nClicks ≤40 and no missing marks. Flag both sides
of every cross-tag same-date equal-count pair with a B role and all
stored gaps through the cap within 2 ms inclusive. Group starts by tag
in time and line order through 30 s after farthest listed reach, block
[reach,reach+7 s) of each incomplete A. Keep complete B ends E with no
flagged span touching [E−60,E] inclusive, next B not already started,
E unblocked. Follow through group reach or E+60 or next B start in
group, B wins ties. Censor on a new block strictly inside follow-up
or a flagged new start through stop inclusive. Require positive
follow-up. For each event compare with waits of at least that duration
on its tag. Match to open waits by tag and E, events by tag, E and t.
Stop on nonunique original keys or if any original event or comparison
is missing from the open panel. Additional events are one source of
change and additional competitors another.

## Identical, strictly past features on both panels

Use [#3159's](../click-restart/plan.md) gap rule for both roles, in the
history as well as the cue. A restart is the first listed click in that
role on that tag, or a click more than one second after the preceding
click of that role. This operation can be done before the next mark.
All windows ignore t and later. For each A restart before t consider
the last visible click through that run, i.e. before the next restart or
t, whichever comes first. It provisionally ends the run if its age
exceeds 0.25 s as in [the earlier audit](../join-end-audit/plan.md#replace-endings-in-both-models).
Retract if the run continues. A and B restarts do not use coda labels.
The event itself is still a marked B coda onset.

The baseline uses log(1+count) of B restarts in [t−60,t), A restarts
in [t−60,t−1) and provisional A ends in [t−60,t−2), and any provisional
A end in [t−2,t). Add one bit for any A restart in [t−1,t).
Compare also adding only that bit ten seconds earlier [t−11,t−10),
no wrap, as before. An activity rival replaces the added bit by any
A click in [t−1,t) regardless of recent gap. Fit each model separately
by maximizing summed observed linear score minus log sum exp across
its set, minus half squared coefficient norm once per fit. No intercept,
Newton from zero, max absolute step <1e−10 in 100 iterations.
Score unpenalized held-date log probability gains against that panel's
own baseline. Refit deleting all of 2015-03-02 to check dominance.

## Try to make the gain disappear

Require a positive mean added gain beating both rivals on the open panel,
and a positive mean on its original-event subset (full open competitors
and training). Require both with and without March 2. Otherwise retire
the corresponding prediction. A decision margin within 1e−9 or a failed
replay is inconclusive. Report per-date gains, equal-date means, wins,
ties within 1e−10, losses, worst cases, and both panels' results.
The original-panel gain is descriptive because all histories have
changed since the first audit.

**Competitor bound.** Fix the open fits. At each open event require
its own entry and all original-panel waits still at risk on its tag
at that elapsed time. Independently include or exclude every additional
competitor. Optimize the gain at that event by sorting optional entries
by exp(base score − full score) and trying every ascending prefix for
the minimum and descending prefix for the maximum. The ratio of sums
is a weighted average of individual ratios, so an improving change
always adds a value below the current mean or removes one above
(reverse for maximum). Add the observed full minus base linear score
to the log ratio. Average extrema on the original events. Also allow
each additional event to be kept or lost. Try every prefix of optional
event minima sorted ascending and maxima descending, dividing by the
actual number kept. A lower bound above zero certifies robustness to
this family only. An interval crossing zero signals dependence on
the selected alternatives under an adversary that can choose inconsistent
sets. This is separate from the primary decision and does not bound refits.

**Copies.** As a retrospective sensitivity only, re-form the A click
stream after discarding every A row with any recovered mark within
1 ms inclusive of any B mark on the same tag. Keep the open B waits
and outcomes fixed, retrain all four models. Also report the original
open analysis restricted to one tag per date by refitting on the first
tag alphabetically with a known B label (even if no event). Dates
with no event cannot be scored. This last check removes duplicate
views, without verifying which labels to trust. Both separate challenges
use all dates before applying their own screens.

The [known faults](../../tools/known-faults.md) and [limitations](../join-end-audit/README.md#what-still-matters)
still apply. No use of cross-tag alignment, capped S01 click counts,
IPI or nonwearer numbers, no claims about observed absence or response.
The test can resolve sensitivity of a conditional score to eligibility.
It cannot pass a listener-stage check. Labels and missing marks, clock
jumps, prior unobserved movement, clipping, surface coverage, attachment,
a shared schedule and delayed copies all remain open.

Run with the same inputs and interpreter as [before](../join-end-audit/README.md#replay).
Check the open risk sets and features from timestamps separately,
including future-mark deletion and insertion at the deadline. Check
the bounds by another optimization or full enumeration on small sets.

    python3 -I experiments/join-eligibility/run.py "$D"
    python3 -I experiments/join-eligibility/check.py "$D"

## Follow-up after scoring the unconstrained bounds, 27 December

Opening the waits gave +0.08125676 nats against +0.06031534 using
any A click. Fixing all 1,308 events and allowing arbitrary competitor
choices yielded a minimum of −0.03476283. That calculation permits
a scored wait to disappear as a competitor before its own event. It
therefore does **not** show that any coherent selection can reverse the
gain. We also saw the counts of added events per tag (0 to 82).

Before testing the stronger constraint, require a scored wait to remain
in every other set on its tag up to and including its event. Fix weights
at the open-panel fits. Analyze two allowed selections.

1. Keep all events. At each event require all original competitors and
   every open competitor whose own wait ends in an event. Let all
   remaining competitors enter or leave independently. This remains
   conservative because decisions on these unscored waits can vary
   between events.
2. Decide once per tag whether to restore **all** its additional events
   or none. This models a change in which recorder views to trust.
   If all, use the bounds above. If none, require the original event
   waits and original competitors at each retained event. All remaining
   entries, even an unscored wait that could have an event on the full
   table, can vary independently. For each possible retained event count,
   record the minimum and maximum total gains over the two choices for
   each successive tag. Divide by the final counts, take the extrema
   over counts and list the tags attaining the minimum. Do this both
   with and without the largest date, omitting it from training as well.

A minimum above zero rules out a reversal under that relaxation. A
minimum ≤0 is inconclusive about coherent selection. No inference for
choosing events individually. Check the tag calculation by summing
independent tag minima at a trial gain and bisecting the zero. Retain
the unconstrained results. No refitting for selection choices.

## Can the same wait disappear and then return? Post hoc, 27 December

Under the restoration choices above, requiring every scored wait as a
competitor through its event gave a minimum of +0.05451081 for all
events, +0.02910279 varying tags and −0.00066448 varying tags after
removing March 2. That last number still allows an unscored wait to
disappear and then return as elapsed time increases.

Before computing a tighter lower bound, give each unscored wait a
single censor time. It must supply all original comparisons where
it was originally eligible. Among other available entries it can
supply only an initial segment in increasing elapsed time, tying equal
times. Continue to choose extra events all or none per tag.

For one comparison let a and b be the exponentiated baseline and
expanded scores of its alternatives, and r the minimum possible ratio
of their sums with arbitrary optional entries. The minimizing set
includes every optional entry with a−rb negative. Changing that decision
costs D=abs(a−rb) in the numerator minus r times denominator. With Q
the sum of D over optional entries and B the sum of all b in the
comparison, the increase in log ratio over log r is at least

    log(1 + Q/(r B)) / Q  ×  sum of D over changed choices.

Use zero contribution when Q=0. This follows by replacing the actual
denominator with its upper bound B, then taking the chord of log(1+x)
on [0,Q/(r B)]. Thus a sum of guaranteed penalties separates by wait.
Minimize each wait's sum over all initial segments and add these minima
to the independent lower bound. Combine tag totals as before. A
positive result certifies the gain under the specified monotone
censoring family. Also evaluate the actual gain at these penalty-minimizing
cutoffs, shortest segment on ties, and minimize it over the tag choices.
A nonpositive feasible value would exhibit an actual reversal.
Otherwise a nonpositive lower bound is inconclusive. Repeat without
March 2. Verify by another calculation of the single-switch costs,
including a check of the inequality on the feasible assignment.
