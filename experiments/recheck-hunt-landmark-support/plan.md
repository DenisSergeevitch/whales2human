# Can an observable gap be compared at the same point in another whale's hunt?

Plan before counting · 25 December 2026 · @SeiOkami with OpenAI Codex.

[T-2525](../../theories/current/hunt-slots.md) moved A's retrospectively
defined last click and found that B's comparison group changed enough to
move six of twelve contrasts by at least a minute. We take the same seven
dates and ask whether comparisons are even available when B's decision
times are fixed from its own history. [T-1799](../../theories/failed/known-stop.md)
checked how many endings were still ahead after an eight-minute wait within
previously selected cases. [T-1274](../../theories/failed/partner-silence.md)
scored bouts selected by a three-minute gap.
[T-2482](../../theories/current/pause-or-rise.md) counted disagreements between
A's gap and rise. Here we tabulate support for a gap versus ongoing clicking
on A at comparable B landmarks. [#2911](https://github.com/DenisSergeevitch/whales2human/pull/2911)
forecasts departure after a long stay, and
[#2306](https://github.com/DenisSergeevitch/whales2human/pull/2306) studies
prior workload and rest.

## Contrast and decision

A is the candidate producer of regular search clicks. B is the concurrent
tag wearer whose own listed clicking is the candidate outcome. A later
forecast would ask whether B ends its own search train in the ten minutes
after issue more often during an already observable gap on A than during
ongoing clicking on A. It would condition on B's prior activity and depth
and on the shared timing of the two hunts. Shared prey, ordinary hunt
schedules, and A's climb can predict the same outcome. The table gives
depth at marked clicks. It does not measure B hearing A, independent
assignment of the source, or recording continuity. A missing mark alone
cannot establish silence.

This audit measures how many distinct pairs of B bouts can supply that
contrast. We predict fewer under exact B age and signed start-order matching
than under the broader same-tag comparison. Equal counts falsify this
prediction. Zero exact pairs with positive broad support resolves the
comparability question for this design even under optimistic annotation
coverage. Zero in both leaves no comparison and does not distinguish age
matching from the underlying scarcity of marked gaps. Positive exact support
licenses a more precise coverage check, with no response score. We inspect
no B outcomes or future follow-up for admission. For an eventual outcome,
the last B click would have to occur within ten minutes of issue and its end
be adjudicated from continuous, independently assigned records through the
additional eight minutes. Motion already under way would have to be checked
using continuous pressure.

## Input, clocks and previously used dates

Use the [S429C source](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
by Tiago A. Marques and collaborators (supplement revision
`f35af43d1978877a95bf832dc5c2b2725512b377`). Credit the original field,
annotation and tagging teams, including the Dominica Sperm Whale Project
and Shane Gero, and the clock checks in
[#429](https://github.com/DenisSergeevitch/whales2human/pull/429) and
[#996](../../theories/failed/gulf-tag-depth-clock.md). Read `clall.txt` only
after verifying SHA-256
`266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2`.
No separate source license was found. Publish original code and aggregate
counts only. Group all views on a recording date together. Every date was
already used by [T-1229](../../theories/current/companion-stop.md) and
[T-2525](../../theories/current/hunt-slots.md). Their results and the related
published timing and coverage summaries are already known to us. Exploratory.

Use offsets in seconds added to local time, from the
[T-2525 plan](../hunt-slots-plan.md). Each row identifies the deployment and
the only contemporaneous comparison groups considered.

| Date | Tag prefix | Offsets by suffix |
| --- | --- | --- |
| 2002-09-11 | sw02_254 | a 40164, b 37731, c 38055 |
| 2014-04-29 | sw14_119 | a 0, b 1870.17 |
| 2015-03-02 | sw15_061 | b 0, c 3833.84 |
| 2015-03-19 | sw15_078 | a 0, b 1224.22, c 2466.84 in one group, c 2466.84 and d 3053.39 in the other |
| 2015-04-01 | sw15_091 | a 0, b 2011.47 |
| 2018-05-20 | sw18_140 | a 0, b 2093.46 |
| 2021-08-03 | sw21_215 | a 0, b 13570.05 |

Omit 2015-03-31 and nominal 2010 clocks as in T-2525. The shared-click
alignment can establish common marks, with no independent arrival-time bound.
The Gulf fit is based on depth. Use 55200 s or later on that common clock
for issue and for the A anchor, following the original air-gun exclusion.
Set the first sw15_078c segment to local time ≤16316 s and the second to
≥16376 s. Whenever c is A or B, require both its run start and its issue
time in the correct segment. Apply the group limits implied by c's breaks
to all A/B opportunities on 2015-03-19, translating c's respective boundary
to the common clock. Require issue inside the group and require each
A or B run start inside the group. For the earlier group there is no
additional lower boundary, and for the later group no additional upper one.
Do not regard the two groups as independent.

## Freeze B from its own past

1. For each tag, sort by time and keep the first original depth at exact
   duplicate timestamps. Compare decimal seconds exactly. Keep a mark at
   local time s if the previous and next raw unique times are more than
   0.2 s away, ignoring a missing neighbor. The verdict is available at
   s + 0.2 s. At issue time t use only raw marks through t and only regular
   marks at or before c = t − 0.2 s, including equality. A mark at exactly
   0.2 s from its neighbor is excluded. Use the same rule on each tag.
2. A run start is the first such mark after a gap of at least 480 s from
   the previous such mark. Exclude the first run on each tag because there
   is no preceding regular mark. Do not require a minimum final duration,
   a median depth over the whole run, a later run or a gap after B's end.
   Identify a B run by its tag and first regular-mark timestamp.
3. Issue at ages 300, 360, …, 3600 s after each observed B start. Use that
   start only if it is B's most recent start visible by t. Require at least
   three regular marks with finite depths in each closed B window
   [c−20,c] and [c−80,c−60]. Exclude missing depths from the median.
   The recent median must be ≥200 m and no more than 30 m shallower
   than the earlier median. These windows and cutoffs come from the
   [parent definition](../companion-stop/plan.md#exact-definitions), shifted
   back by 0.2 s for the regular-mark lookahead and with complete depth
   cases. Apply the B clock/exposure checks above. Fix this roster and
   these depth histories before assigning any A labels.

## Reveal A from its past

Consider each directed tag pair on the common clock at these same B issue
times. Map t and c to A's local clock using the listed offsets. Choose the
most recent regular mark l on A at or before c and its run start. A's run
cannot be its first. Require the absolute difference between the A and B
starts on the common clock to be ≥180 and <900 s. Keep its sign. At l
require an A run age of at least 600 s, last depth ≥100 m, and at least
three regular marks of that run in [l−20,l], including l. Apply the common
clock/exposure checks above. Classify A as a gap if 480 ≤ c−l <540 s.
Classify A as active if there are at least three regular marks of that run
in [c−20,c]. The arms cannot overlap. Other cases abstain. The finite gap
window defines the first whole-minute B issue after confirming a candidate
480 s gap and avoids counting prolonged gaps repeatedly at later ages.
No later mark can turn a provisional A gap into a confirmed long stop.

For the primary upper bound, treat the mark lists as complete in the
histories used and the indicated clocks as exact. This optimistic treatment
applies only to the listed-data design. Report a second count after screening
possible cross-tag copies. As in T-2525, flag five consecutive regular
marks if another contemporaneous tag repeats their four gaps with absolute
differences <0.002 s and starts them <2.5 s away on the common clock.
Check all candidates in that time band with both five-mark sequences
fully resolved by t and inside their clock groups. On dates other than
the Gulf, abstain for a label if a flagged mark is <60 s from that label's
A start, A last mark, B start or B issue time on the corresponding tag.
The B roster stays fixed. Report separate counts using the A clock moved
by −60 and +60 s in the Gulf and −3 and +3 s elsewhere, relative to nominal
B. Leave the B roster, other tag offsets, and known time-group boundaries
unchanged. This is clock sensitivity, not a calibration interval.

## Counting and replay

On each date, connect two distinct B bouts if they have opposite A labels
for the same A tag and the same B tag on that date. This is the broad
comparison. The exact edge additionally requires equal B age and the same
sign of A minus B start. Both arms take B histories from the fixed roster.
For each graph maximize the number of disjoint edges. A B bout can appear
once across both roles, all ages and all possible companions, even if it
has both labels at different times. Count a B bout once by tag and start
across recording segments. Do not count pairs of directed tag labels as
independent deployments. Report totals by date, both arm counts before
pairing, the number of distinct B bouts, and the date deletions without
re-estimating anything. Report counts excluded by the start, clock,
depth/activity, unclassified and copied-mark screens. Publish no per-mark
records.

A separate program will reconstruct the label opportunities from the same
input and verify maximum disjoint counts with a different search. Check
prefix invariance by recomputing representative issue times from records
truncated at t on each relevant tag and comparing both B admission and A
label, including at the 0.2 s cutoff. Stop on disagreement before any
interpretation. No training, model fitting, significance test or new data.

Planned commands from the repository root with the source file kept
outside the repository:

```sh
python -I experiments/recheck-hunt-landmark-support/score.py /path/to/clall.txt
python -I experiments/recheck-hunt-landmark-support/check.py /path/to/clall.txt
```
