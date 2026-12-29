# Does B start up between the two markers on A?

28 December 2026 · @ormeilu with Codex · exploratory timing audit, before joining events.

Closest is [T-1799](../../theories/failed/known-stop.md). On seven of its
Dominica links from [T-2404](../../theories/failed/dive-order.md), a B
ascent after the last listed usual click on A but **before A's ascent**
would separate those markers in the direction a response to an early
gap needs. The reverse order (A up, B up, A still clicking) rules out
initiation of that B ascent by the end of those marks, subject to the clocks
and labels. A common schedule can give either order. If both A events
precede B there is no separation. Test availability of even one example,
not significance or response frequency. [Movement guide](../../theories/current/listener-summary.md).

[T-1229](../../theories/current/companion-stop.md) defined a stop
retrospectively. [T-2501](../../theories/current/three-more-pairs.md)
found a climb by 480 s for all 103 deep gaps on 17 tags, including
these deployments, but tested hunt lengths on three different pairs.
[T-2482](../../theories/current/pause-or-rise.md) tested minute bins.
Known before this audit: their results, all T-2404 start and end lags,
T-1799 prior rises and T-1632 aggregate label checks. No split, model,
new encounters, reserved outcomes or biological replication.

## Fixed sample and clocks

Take all pressure-covered rows in the T-2404 table on dates with exact
[T-3164 byte pins](../hunt-design/pins.tsv). Each row is one paired
hunt. Use the printed start and end lags below as a joint locator,
not an outcome to predict. Times in seconds, B minus A. Add these
offsets to native times starting at zero, including fractional seconds.

| Date | S429C tags and offsets | A to B and start/end lags |
| --- | --- | --- |
| 2014-04-29 | sw14_119 a 0, b 1870.17 | a2 b2 834.13/401.30 |
| 2015-03-02 | sw15_061 b 0, c 3833.84 | c2 b3 626.97/233.20, c3 b4 252.35/30.73 |
| 2015-03-19 | sw15_078 a 0, b 1224.22, c 2466.84, d 3053.39 | a1 c1 517.47/162.52, a2 c2 453.98/404.94 |
| 2015-04-01 | sw15_091 a 0, b 2011.47 | a5 b4 895.59/1579.67, b6 a8 447.34/−300.95 |

Omit 078c6 to d6 (no depth labels on d), 31 March (no separate pinned
range) and all non-Dominica records. Keep 31 March with 1 April,
all same-day S01/S19A views and 061a with 061bc, without inferring
independent individuals or aligning 061a. Verify four [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
clall.txt ranges by length and SHA-256 from the pins (stop exclusive).
Local use only, credit Tiago A. Marques and the original tag and annotation
teams including the Dominica Sperm Whale Project. No rows redistributed.

Following the [T-2404 definitions](../click-descent-lag/plan.md), sort
distinct sss within each tag retaining first z, keep marks with both
existing adjacent intervals >0.2 s, split at ≥480 s. Require a previous
run or first time ≥480, following run, duration ≥600, median listed
depth ≥200 m (omit missing z, abstain if none). Match specified tags
and both lags within 0.0051 s, require one match. No reselection of
the published sample. Recheck for shared trains across all usual marks
on a tag against each other tag of its group (078abc and cd separately).
Within ±9 indices of left insertion for first time, flag five successive
marks on the tested tag if starts differ by <2.5 s and all four interval
differences by <0.002 s. Exclude if any flagged mark is <60 s from
either end, report starts within that distance too and repeat without
such starts. No identification of a whale from synchrony.

## An offline order test

Use @yesetsissenov's [T-1632](../behaviour-labels/README.md)
bouts.csv (verify bouts.sha256), [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings)
deployments.csv (ledger SHA) derived from Jacobs et al. [S06](../../SOURCES.md#s06-depth-and-posture)
v2. Primary ascent is phase_b from pressure only, secondary phase
from posture and pressure ([S1632L](../../SOURCES.md#s1632l-dive-phase-and-vertical-rest-rules)).
For each method separately take the contiguous descent/bottom/ascent
excursion containing the midpoint of the run (half-open seconds).
Require one contiguous ascent in it, use its first second. Require
midpoint, last mark and onset in the wear interval [on,off) with
the mark in the same excursion. Reject posture for any non-ok
position from midpoint through last mark and onset inclusive.
Leave pressure available despite drift. Report method disagreements.
Reject intervals touching or past 16316 on 078c. Add 11.23 s only to
091a label and wear boundaries at or past 6432.4 s, reject intervals
straddling that skip. See [faults](../../tools/known-faults.csv).
Labels use future movement. They can time a phase retrospectively
at minute scale only. No causal forecast takes them as input.

Set C = A's last usual mark, X,Y = A,B ascent labels. Print X−C,
Y−C, Y−X. Count strict C < Y < X and X < Y < C, plus Y before
both, after both or tied. Check C+480.2 < Y < X separately (full gap
including lookahead). As a conservative check require the same order
for **all** choices of one label per tag, allowing ±5 s on each label
(the pressure grid) and ±3 s on B's clock as in T-1799. If a method is
missing, abstain on this check. Repeat at ±30 s intertag error.
These are stresses, no verified timing bounds. Report per date and
range deleting one date. Zero qualifying links means no example here,
never a bound on behavior.

Check B's prior motion and shared state at C using both tags' median z
in [C−70,C−60) minus [C−10,C), each needing ≥3 finite usual marks
with time +0.2 < C. Flag >30 m as already rising (T-1799 scale).
Keep missing histories explicit. Negative control: replace C by C−600
as in T-2501's advance check, holding both paths and selected links
fixed. Recount orders for the primary labels. A gap-first order also
seen for an earlier fictitious stop is insufficient for a cue claim.
This is a geometry check conditional on known hunts. Caller, direct
arrival, filtering delay, drift, masking, missing clicks and continuous
coverage are unresolved. Even zero travel time is optimistic.

Run python3 -I experiments/between-climbs/audit.py RANGE_DIR with
datekey.txt files. Independently recount by locating run ends from
long gaps and looking up the labels separately. Preserve all misses,
controls and failed versions. No stage check sought.
