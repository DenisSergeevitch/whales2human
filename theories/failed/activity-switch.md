# T02 · A recent switch on one tag gave little warning on the other

**The forecast improved on three of four Norwegian pairs, but 176 of
999 timing shifts did at least as well.** It got worse on the pair with
the strongest field evidence of proximity. Retire this particular update.
Whether one whale anticipates another's behavior remains open.

@artkruglov with OpenAI Codex · [#1225](https://github.com/DenisSergeevitch/whales2human/pull/1225)
· [Shared rhythm](../current/shared-rhythm.md) · [Plan before scoring](https://github.com/artkruglov/whales2human/blob/e17c272b832397ef7429ea71428da21d8bdd42ca/experiments/activity-switch-plan.md)
· [First implementation](https://github.com/artkruglov/whales2human/commit/84e0e2d9fd07c7e6d6d7a6ec01c11ce44c92f746)
· [Reproduce](../../experiments/README.md#activity-switch)

## Can a change give advance warning?

A feeding buzz is a rapid series of clicks. Count a minute with at
least one marked buzz start as 1, an explicit zero as 0. A switch
down means **no new marked start** in the next minute. Buzzing or
other sounds may continue. We predict a change in a record. The
prediction cannot tell us what an animal knew.

Take B after two minutes in the same state. At the start of its next
minute, A's last available minute ended 30 to under 90 seconds ago.
If A is now in the opposite state, does it matter that A **just
switched**? For example, suppose B had 00. Compare A's last four
minutes 0101 and 0011. Both end in 1, both have two positive minutes,
but only the first has a new switch. Predict a higher chance of B going
to 1 in the first case. Also test the converse after B had 11.

[#368](buzz-direction.md) tested further starts, [#613](buzz-order.md)
compared the order of two minutes and [#1006](buzz-timing.md) predicted
which of two minutes B would start in. [#1208](../current/buzz-placement.md)
looked at placement within a dive on the same recordings. Here we hold
A's final state and recent count fixed, include both increases and
decreases, and require a stable recent B. The pre-cue drift in
[#1209](https://github.com/DenisSergeevitch/whales2human/pull/1209)
motivated this timing question. No claim that these are new observations.

## Separate tag wearers

Use the researchers' UTC minute summaries and attribution of starts.
Require five complete prior baseline minutes per tag, observed movement
and starts, and B at least 20 m down. A's clock is never rounded onto B's.
Missing starts are unknown. We exchanged the two tag roles to score
both directions. Overnight data stay together.

We trained on 242 ordered windows (21 switches) in [S148M](../../SOURCES.md#s148m-norwegian-minute-records),
covering all three pairings on 18 July 2005 and the 1 and 5 July 2017
deployments. Five B minutes qualified with two different A tags.
Leaving each of those three deployment groups out in turn reduced
mean squared probability error from 0.057740 to 0.056320, with
291/999 shifts matching or beating the gain. This is exploratory reuse.

For [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags) in 2019,
8,774 ordered target minutes yielded 338 forecasts and 88 switches.
In screening order, 3,810 failed B history or depth, 2,078 lacked A
history, 852 had changing B, 1,228 already matched A and 466 allowed
no order contrast. Two lacked a usable B outcome. No repeated B target
in the four pairs. Pooling **windows** gives the following counts.

| B's previous two minutes | A just switched | A already in that state |
| --- | ---: | ---: |
| 00 → 1 | 21/101 | 22/124 |
| 11 → 0 | 22/56 | 23/57 |

The forecast compares the **same windows** and weights the four pairs
equally. Lower Brier error is better. Context knows B's own history
plus A's movement and earlier activity totals. Fresh adds the position
of A's switch. Older uses the opposite end of the three pre-final bins.

| 2019 group | Windows | Switches | B history | Context | Fresh | Older | Context − fresh |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Aug 29 · 241a/b | 167 | 46 | 0.230226 | 0.209422 | 0.209973 | 0.207073 | −0.000551 |
| Sep 2 · 244a/245a | 61 | 17 | 0.221300 | 0.210209 | 0.208790 | 0.210356 | +0.001419 |
| Sep 12 · 255b/c | 63 | 6 | 0.083117 | 0.085112 | 0.083895 | 0.087250 | +0.001217 |
| Sep 16 · 259a/b | 47 | 19 | 0.338327 | 0.321015 | 0.319118 | 0.325819 | +0.001897 |
| **Equal pairs** | **338** | **88** | **0.218243** | **0.206440** | **0.205444** | **0.207625** | **+0.000995** |

The gain of **0.48%** relative to context (using full precision) remained
positive on deleting any pair (+0.000695 to +0.001511). But the plan
required fewer than 50/999 shifts doing as well. We counted **176/999**
after rotating the fresh flag within pair, direction, B state and
activity count. Only 325/338 rows were in cells with both flags.
Of 32 cells, nine contained fewer than five windows, including four
singletons. The shifts check timing. The sample still has four pairs.

**Counterexample.** On 241b → 241a, R rows 29380 and 28044, the
recent bins were 00010 on A and 11011 on B. A's last minute ended
35 s earlier. The estimated chance of B switching down rose from
43.7% to 50.5%. B had a new marked start.

Moving A's clock −15 or +15 s and refitting on correspondingly shifted
earlier groups yielded 342 and 325 forecasts, gains +0.000315 and
+0.000554, with 326 and 431 matching shifts. The clock changes can
alter eligibility. They do not measure actual clock error.

## What else could explain the gain?

[The field audit](norway-pair-separation.md) singles out 241a/b for
sustained proximity. Some other whales may have been kilometres apart.
The 2019 baseline mask includes some post-session minutes. Shared prey,
dive cycles, common exposure or differences in detection could mimic
coordination. Neither directional order nor deployment overlap confirms
a direct sound path or a signal arriving at B. We did not measure
individual reception, echo delays or intent.

**Post hoc checks.** In 30-minute UTC blocks just 191/338 windows
permitted a flag change and 134/999 shifts matched the gain. We also
let each B tag learn its own switch rate as the recording progressed.
Use earlier outcomes in its current state, adding one switch and one
non-switch before any data. Apply the same update to these odds.

| Earlier minutes used for B's rate | Rate alone | With fresh switch |
| --- | ---: | ---: |
| Earlier eligible pair windows | 0.191730 | 0.193056 |
| All earlier qualifying B minutes, ignoring A | 0.174768 | 0.174539 |

The latter uses B's own five-minute history, stable state, baseline,
coverage and depth rules even when A is absent. It gained only 0.13%
with the update and worsened on 241a/b (0.191759 to 0.193946).
These adaptive forecasts had access to earlier outcomes within the
test deployment. They were added after seeing the transfer errors.

All 16 overlapping tag pairs in [#401](norway-pair-separation.md)
were screened. Nine standard pairs above, two
[same-animal deployments](../../SOURCES.md#s164f-double-deployments)
with a fully masked tag, and five other overlaps. Post hoc, adding the
cue on 255b/d and 255c/d increased error on 55 windows and reduced it
on 45, respectively. All three cross-experiment pairs of 254a with
255b/c/d improved slightly (69, 55 and 52 windows). Those overlapping
windows are outside the test and share animals. A small gain can arise
even across separate experiments.

## Do social codas tell the same story?

A separate analysis uses marked **coda starts** in 3 s bins, a one-bin
guard and the same rule without movement. B is local role 1 or the
focal label. A pools all other marked sources and can change identity.
We held out one date at a time within each table. Empty bins mean no
start annotated. Exact excerpt boundaries and same-day credit disputes
are retrospective screens. The last annotation bounds CSV and workbook
coverage, which can select the final minutes of a conversation.

| Archive | Marks | Dates | Forecasts | Switches | Context | Fresh | Gain after shifting grid 1.5 s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [S01](../../SOURCES.md#s01-dominica-dialogues) | 3,840 | 13 | 644 | 80 | 0.105188 | 0.107240 | +0.001478 |
| [S19A](../../SOURCES.md#s19a-retagged-deployment) | 3,933 | 14 | 601 | 78 | 0.128074 | 0.130362 | +0.001963 |
| [S81A](../../SOURCES.md#s81a-april-annotations) | 3,948 | 14 | 603 | 79 | 0.130522 | 0.132921 | +0.002195 |
| [S04](../../SOURCES.md#s04-may-recordings) | 847 | 2 | 58 | 20 | 0.277446 | 0.273867 | +0.000361 |

Marks include every input view. Removing three repeated May views
excluded 89 marks before scoring. In table order the original grids
had 4,391, 4,287, 4,290 and 1,067 candidate windows. Unclear or
disputed credits excluded 87, 219, 246 and 297. The same eligibility
rules as in Norway then removed changing B, matching A and cases
without an order comparison. Even two windows can carry a full
date's weight (S01 sw114).

The first three tables reuse 2014–16 encounters. Do not sum them.
All three gains reverse sign with the bin origin. May 20 and 23,
2018 disagree. Removing b27 and sw143a 8 leaves 34 forecasts and
reverses the gain (0.239080 to 0.246882). No stable confirmation.

We could not assign two streams to the 1,184 timestamp-only rows
in 33 [S62R sheets](../../SOURCES.md#s62r-remote-codas).
None of 1,501 [S07 clips](../../SOURCES.md#s07-wham-clips) spans the
required 21 s. [S05 segment numbers](third-click.md#why-we-withdrew-the-birth-encounter-as-a-listener-test)
do not establish continuous callers. We excluded these sources without counting them as
zero responses. A new test needs independently identified nearby
animals, synchronized arrivals and a forecast calibrated to each
animal's changing activity before the candidate signal.
