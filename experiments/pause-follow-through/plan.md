# Did the two short rises continue?

27 December 2026 · @ormeilu with Codex · exploratory endpoint audit for the
[movement guide](../../theories/current/listener-summary.md).

Closest is @vezmenov's [#1635](https://github.com/DenisSergeevitch/whales2human/pull/1635)
on exactly the four Dominica dates below, shared also with
[T-1229](../../theories/current/companion-stop.md) and
[T-1328](../../theories/current/silence-or-schedule.md). If both reported
one-minute rises continue for two more minutes from a level B, and these
sustained climbs are more common than at comparable remaining dive times
with A still clicking and moving similarly, the gap could add warning beyond
a short excursion or a shared schedule.

I read the published 2/10, 199/1287, date counts, example times, plan and
implementation of #1635. [T-1799](../../theories/failed/known-stop.md)
found most acoustic endings already past by the eight-minute decision.
[T-2482](../../theories/current/pause-or-rise.md) found no gap alone on its
primary minute grid. [T-2509](../../theories/current/known-ascent.md) found
prior rises at four updates on other tags. Here audit the **actual ten**
short warnings, without requiring the eight-minute future gap, a later
click or a surface crossing. No pressure follow-through inspected for this
test. No threshold search or fresh test set.

## Reconstruct before extending

Use Tiago A. Marques and the field teams' [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt (ledger SHA-256), Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2 [pins](../behaviour-labels/inputs.sha256) for just these eight tags and
[S1821W](../../SOURCES.md#s1821w-wear-estimates) [limits](../behaviour-labels/deployments.csv)
at ledger hash. From [#1635's plan](https://github.com/vezmenov/whales2human/blob/a198cb889b476c521b582de8708b9b233d5ed376/experiments/quiet-ascent-plan.md)
and [scorer](https://github.com/vezmenov/whales2human/blob/research/quiet-ascent/experiments/quiet_ascent.py)
use both directions and add the listed seconds to tag two. Origin zero on
each tag. Historical upper bound on each is the earlier of its last pressure
sample and the flag below, less 30 s. Dash means no flag.

| Date | Tag one, two | Offset | Flags, s |
| --- | --- | ---: | --- |
| 2014-04-29 | sw14_119a,b | 1870.17 | 33470,31620 |
| 2015-03-02 | sw15_061b,c | 3833.84 | 26830,– |
| 2015-03-19 | sw15_078a,b | 1224.22 | 35600,– |
| 2015-03-31 | sw15_090a,b | 1449.72 | –,32485 |

Group all tags, excerpts, overnight extensions, S01/S19A and reannotations
by date, including unscored 078c/d and 090c. Leave 1 April out entirely
(possible continuation). All dates in the [register](../../tools/encounters.csv)
are reused here. No other tags, partial dates or reservations. No inference
across animals. No training on the test date.

* Tick t = 180,210,… on tag one through both upper bounds. At local s use
  mean p at indices floor(10s)−9 through floor(10s), 10 Hz. For intervals
  include every sample from the first such block through the last. Drop
  missing, nonfinite or consecutive jumps >5 m. Use binary64. Require
  both histories [t−180,t]. Both depths ≥150 m at t. B rise (old depth less
  current) ≤5 m over both 30 and 60 s.
* Unique sorted sss (field two per quoted tag in field three). Both lists
  need ≥10 in (t−60,t−30], B ≥5 in (t−30,t]. A zero in this latter window
  issues a gap warning at t. Count even rapid marks exactly as #1635.
  Validate B [t,t+60] separately. A short rise is ≥20 m over that minute.
  Require the published eligible, cue, rise and cued-rise counts by date
  (310/3/39/1, 384/1/57/0, 149/4/23/1, 444/2/80/0) or resolve before inference.

## What counts as following through?

Primary finite-sample prediction: **both** cued rises maintain at least
the same minimum pace, ≥20 m shallower in *each* of the three successive
60 s intervals to t+180. One covered miss refutes this reading. Require
continuous valid B pressure to +180 and the buffered wear limits below.
Uncovered means unknown. Print each cue's three changes, earlier motion and
hits, plus uncued short and sustained counts. This checks persistence on
a minute scale, not uninterrupted swimming or a final surfacing.

Apply [known faults](../../tools/known-faults.md) to the extension. Intersect
historical limits with on+30 through off−30 in S1821W. Reject any interval
touching a listed pressure burst with one second padding (119b 1021.2–1021.3
and 2819.8, 078a 3999.1, 078b 3524–3527.6, from [S06 reader](../../tools/s06.py)).
Initial faults predate limits. Neither skipped clock used. No angles.
Report extension coverage separately from the historical replay.

## Can these warnings beat a dive clock?

Use ticks passing historical issue and buffered histories, before follow-up.
Mark prior rise and exclude if B rose >5 m over 120 s to t or >5 m in
either of the last two 10 s intervals (also check those two intervals ending
at t−30). This tests for an onset hidden by a net change. Report whether A
rose >5 m in 60 s separately, including among hits.

Screen the two lists for copies in (t−60,t] as in
[T-2482](../pause-or-rise-plan.md). Round common times to nearest ns,
ties even. Reject ≥4 cross differences inside ±3 s in one closed 4 ms
band covering ≥20% of the shorter list. Never delete single marks to form a
gap. Also rerun at tag two offset ±3 s and separately require ≥10 isolated
marks per tag in the earlier half and ≥5 on B in the later half (both
adjacent gaps >0.25 s among all available marks through t, missing neighbour
passes). Zero A still means zero raw marks. No test establishes emission,
echo path, receipt, propagation delay, continuous audio, detector sensitivity
or attachment. Treat times as table clocks only. A silent annotation
channel, a missed train or a third whale could mimic this cue.

Use the same grid on B from t=0 every 30 s, including before A is available.
A dive starts at a crossing from <30 to ≥30 m, ends at the next <30 m,
and qualifies once it reaches ≥150 m. Break on invalid pressure between
ticks, forgetting unfinished dives. Require a seen start for B. Compute
age since crossing and expected minutes left = median duration of all
earlier complete qualifying B dives minus age, including negative values.
Record no history separately. No oxygen measurement implied. For each B
dive keep its first eligible gap, even if follow-up then fails.

For each such issue with a previous cycle compare the sustained indicator
to the mean of at most five nearest eligible non-gap ticks (at least five A
marks in last 30 s) from **other dates**, with previous cycles and same A
rise class. Use one nearest per B dive. Sum squared differences in B age
and expected remaining time (each /300 s), A and B depth (each /150 m),
60 s rises (each /30 m), B 180 s rise /90 m and B recent 30 s count /30.
Tie by date, B tag then tick. Choose before checking target follow-up.
Use complete donors only. Also match B alone (omit A features and class),
and separately the same B's earlier completed dives, same full distance
and class but allowing donors without previous cycles by dropping remaining
time for this comparison. Report absent support, distances and observed
versus expected counts. These matched references break the cue association
while retaining dive phase imperfectly. They cannot control prey directly.

Require ≥10 percentage points excess (one extra rise per ten warnings,
scale of #1635's probability change) against all three on common support,
positive after each date deletion with fixed references, at both clock
shifts, under the isolated-mark screen and with A not rising. Average
within date then across dates. Require ≥3 dates with common support and
both B outcomes in the primary, else inconclusive. An unsupported stress
is inconclusive. Even a pass is exploratory. Count exclusions and report
every date. Check prefix invariance by dropping future marks at each cue.

## What could this study detect?

Four date signs at best give 1/16 one-sided under independent fair signs,
1/8 without one. Even a response every time cannot pass .05 this way.
Thus test the interpretation of two specific pressure traces. Do not infer
an absent biological effect, claim a Listener check or spend new dates.
Recount decisive cases independently from source using separate indexing.
Run `python -I experiments/pause-follow-through/score.py D` with NumPy and
SciPy, D holding clall.txt and S06/. Preserve failures and counterexamples.

### Implementation conventions, 27 December before counting

Use tick minus each offset for local pressure and mark windows. For the
copy screen take marks in those local windows then add the offset. Count
cross differences with multiplicity. For the isolated-mark check consult
the immediate predecessor even before t−60. Test the four 10 s changes
ending at t, t−10, t−30, t−40, and exclude on any violation. Apply the
buffer to every sample including the initial one-second block. Show the
three changes on B whenever covered, reporting a separate history flag
for both tags. For controls, a same-B donor must have a seen end and
complete +180 follow-up by issue. Skip incomplete donors before ranking,
print squared distances, and do not replace missing target outcomes.
For the A-not-rising sensitivity restrict the primary comparisons to those
issues (same references). Count a missing date as unsupported only if no
comparison remains in that stress. Primary still needs three dates.

### After the first score, 27 December

One of the two rises persisted. Its copy veto just clears the rule (four
cross differences over 18 marks on the shorter list), disappears at either
clock shift, and then the same dive lacks a previous cycle. Challenge the
veto alone without changing selection. Rotate B's marks in the same minute
by each whole second 1 through 59, wrapping into (t−60,t]. Count rotations
passing the identical screen for all ten issues. This checks how easily
a dense or regular list trips it. These dependent shifts give no p-value.
Also show whether each original issue has a previous B cycle before any
exclusions, so a failed copy screen can be distinguished from absent history.
