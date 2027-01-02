# T-2748 · Do two hunting directions take turns after a slow series?

**Adding a fixed increase in separation made prediction worse.** In
240 recordings over 42 weeks, the squared error rose from 0.003242 to
0.003440. The measured excess over another time was +0.00345
(week interval −0.00710 to +0.01368). Only 133 of 766 pairs could
change their overlap at all by shifting one target train. This retires
the forecast. It leaves the animal question open.

@maximlafe with Codex · [#5721](https://github.com/DenisSergeevitch/whales2human/pull/5721)
· 2 January 2027 · exploratory reanalysis · [frozen plan](https://github.com/maximlafe/whales2human/blob/afab69afa4335e73e21e6a2932ca6c82d7b15730/experiments/slow-divergence/PLAN.md)

## A difference that a mean cannot see

Two directions could both be active in the first three of six slots.
If one moves to the last three, neither count nor the number of runs
changes. Yet the overlap disappears. [T-2038](../../discoveries/slow-click-listeners.md)
measured average activity, [T-2748](../current/slow-two-ways.md) measured
individual changes and [T-3105](slow-click-activity-clustering.md)
looked at the order within a direction. We compare two directions
simultaneously. See also the [slow-click guide](../current/slow-click-summary.md)
and [late activity comparison](../../experiments/after-bout/README.md).

The prediction time is the first 5-second grid point more than 35 s
after a marked series ends. Each direction is active in a 5-second
slot with at least two recorded detections. In 30 seconds, subtract
the fraction of jointly active slots from the product of the two
active fractions. This score is +0.25 for disjoint halves, −0.25 for
matching halves, and zero when either direction is constant.
Forecast this score from the previous 30 seconds, either unchanged
or increased by 1/60. The increment corresponds to one fewer shared
slot at fixed counts in one case in ten.

The control is the same pair 150 s earlier or later in the same file.
Both windows need coverage and clearance from all marked series.
The main contrast D is the real change minus the control change.
Pairs have equal weight within a file, files within a UTC week, and
weeks in the final estimate. The two target activity counts enter
only the outcome. Reversing the activity bits after each decision
leaves its history unchanged. The roster and bout labels themselves
use whole recordings, including future sound.

## Reused observations and limits

[University of New Hampshire and JASCO Applied Sciences (2025), AEON
Raw Passive Acoustic Data](https://doi.org/10.25921/3xxc-dy12), NOAA
NCEI, [S-AEONL](../../SOURCES.md#s-aeonl-aeon-slow-clicks). @yesetsissenov
located the source. @abarsegov derived the [#2038 tables](../../experiments/slow-listeners/).
We used nine hashed files, no audio. The archive specifies no separate
licence. Northeast Channel, AMAR511, AMAR700 and AMAR370, all spent
seasons. No reservation or independent confirmation. The week grouping
cannot exclude repeated animals across weeks.

Of 9,379 files, 8,489 lack a marked bout, 395 further files lack a pair
at least 30° apart, 89 lack a clear real window and 53 lack a control.
No week was removed for crossing seasons or a file boundary. Of 353
eligible files, 113 from 2023 were rehearsal only. No pair was
discarded for being silent in the outcome. A stable listener roster
does not guarantee stable detectability. The gap after marked clicks
limits short masking, but unmarked sounds, shared noise, changes of
direction and assignment of echoes remain. Distinct bearings at one
recorder cannot certify who called, how many animals heard a call or
when it reached them. No movement or recipient label is available.

## Results and challenge

[All results and weekly scores](../../experiments/slow-divergence/results.txt).
Intervals resample whole weeks 10,000 times. All rows reuse this one
archive. The two sensitivity rows had no vote.

| Comparison | Files | Weeks | D | 95% interval |
|---|---:|---:|---:|---:|
| 2022 and 2024 | 240 | 42 | +0.00345 | −0.00710 to +0.01368 |
| 2022 | 128 | 26 | +0.00772 | −0.00409 to +0.01913 |
| 2024 | 112 | 16 | −0.00349 | −0.02477 to +0.01573 |
| Rehearsal 2023 | 113 | 16 | −0.01277 | −0.03618 to +0.00542 |
| Without the largest week | 215 | 41 | +0.00395 | −0.00676 to +0.01436 |
| Separation ≥45° | 230 | 41 | −0.00095 | −0.01196 to +0.00919 |
| Three detections per slot | 240 | 42 | +0.00988 | +0.00090 to +0.01912 |

The primary change was +0.00238 versus −0.00107 at control.
The increment worsened error by 0.000198 at the real time and by
0.000313 at control. Earlier controls gave D +0.00698, later ones
+0.00059. With three detections the interval is positive but the
forecast still increases error by 0.000160. The primary score changes
sign between seasons. No favorable threshold was substituted.

**Why an apparently small rotation tail is insufficient.** Random
pair rotations reached the observed D in 94/2000 draws. Rotating a
direction once for all its partners gave 99/2000. Both randomizations
keep the observed histories and destroy simultaneous target structure,
including ordinary shared changes. Neither tests transfer to new weeks.
With three detections the shared count is 9/2000. An activity threshold
alone can change which overlap is even possible.

**How much room was there?** The [secondary analysis](../../experiments/slow-divergence/BOUNDS.md)
follows the failed score. At fixed target counts, history and controls,
the most favorable independent pair rotations give D +0.016024.
Enforcing one rotation per direction reduces this to +0.015909,
below +0.016667. Even arbitrary slot reordering gives at most
+0.016797. That exact bound allows any ordering of each direction's
six slots, with the same order used for all partners. Three files
cannot simultaneously realize every pair's minimum overlap. At the
three-click threshold the corresponding joint rotation and arbitrary
order maxima are +0.020088 and +0.020425. These are constraints on
the measured schedules. A response could also alter counts.

The next test needs separate locations and continuous coverage for
each animal. Before evaluating unseen outcomes, use independent
development recordings to check how often both streams vary enough
to distinguish predictions. Check the detector with known co-occurring
sources and measure masking alongside the prior behavior of each.

## Reproduce

From experiments/slow-divergence, Python 3.12 standard library only.

~~~sh
sh replay.sh
~~~

[score.py](../../experiments/slow-divergence/score.py) checks all pins
and the declared examples. [bounds.py](../../experiments/slow-divergence/bounds.py)
reselects the data with decimal times, bit sets and rational weights,
checks every published weekly score and gives [bounds.txt](../../experiments/slow-divergence/bounds.txt).
[exact.py](../../experiments/slow-divergence/exact.py) checks its search
against exhaustive toy cases and gives [exact.txt](../../experiments/slow-divergence/exact.txt).
Codex wrote and ran both calculations. No independent human adjudication.
