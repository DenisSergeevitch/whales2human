# T-227 · After five fast clicks, does the other whale follow the caller's vertical pace?

**The fixed forecast failed.** Continuing the second tag's own movement
gave **0.28119 m** mean absolute error. Using a quarter of the possible
caller's earlier pace after fast openings gave **0.28250 m**. A single
case can reverse that tiny difference. All the forecasts that changed
relative to continuation came from **one day**.

[@weals-theater](https://github.com/weals-theater) with OpenAI Codex ·
[PR #227](https://github.com/DenisSergeevitch/whales2human/pull/227) ·
[plan before scoring](https://github.com/weals-theater/whales2human/blob/ccb717e395150947ea498facc4d481b1d1408379/experiments/vertical-pace-plan.md) ·
[replay](../../experiments/README.md#vertical-pace)

## What the second tag did

In [T-49](../current/convergence.md), the gap between two depths could
shrink because the presumed caller moved. Here only the **other** tag's
future depth counts. A whale could copy the pace of a deeper whale that
is rising and move farther from its original depth. That separates this
question from [#112](https://github.com/DenisSergeevitch/whales2human/pull/112).

The example driving T-49, [Sharma et al.](../../SOURCES.md#s01-dominica-dialogues)
lines **1350/1501**, illustrates a different problem. B had risen
from 2.396 to 0.487 m in five seconds. Its depth five seconds later was
0.498 m. Continuing the rise, slowing it by a quarter, and blending in
A's earlier rise would all put B above the surface. All three forecasts
therefore give zero. Holding depth fixed misses by just 0.010 m.

On 31 March 2015 the same rule helped in some cases and hurt in others.
These are [Jacobs et al.](../../SOURCES.md#s06-depth-and-posture)
trailing pressure medians in metres and predictions of B's next depth.
Rows give A then B, header counted. Positive change is downward.

| S01 rows | A earlier change | B recent change | B at decision | B later | Continue B | With cue | Error saved |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 2115/2400 | +4.746 | +6.092 | 186.276 | 192.812 | 192.368 | 192.032 | −0.336 |
| 2117/2402 | +5.551 | +5.961 | 199.409 | 204.969 | 205.370 | 205.268 | +0.103 |
| 2482/2194 | +7.869 | +7.121 | 111.569 | 119.146 | 118.690 | 118.877 | +0.187 |

The first two rows are about 10.5 seconds apart. On the first, B went
deeper than extrapolated and A's slower pace took the forecast the wrong
way. On the second, B slowed and the adjustment helped.

## Did the opening choose the right occasions?

Take the decision two seconds after the first local click on each tag.
Let b be the current depth of B and v its signed five-second change.
Use A's five-second change u ending **one second before** its onset.
For five clicks in under 500 ms forecast b + 0.75v + 0.25u. Otherwise
forecast b + v. Floor depths at zero. Score five seconds after decision.
No coefficients were trained. The quarter was a proposed effect size.

| Recording date | Fast / total | Continue B | Slow B by 25% on fast | With cue |
| --- | ---: | ---: | ---: | ---: |
| 29 Apr 2014 | 0/13 | 0.197514 | 0.197514 | 0.197514 |
| 19 Mar 2015 | 1/2 | 0.295611 | 0.295611 | 0.295611 |
| 31 Mar 2015 | 14/38 | 0.350434 | 0.832699 | 0.354386 |
| Equal-date MAE (m) | 15/53 | **0.281186** | 0.441941 | **0.282503** |

Against continuation the cue helped 8 fast cases, hurt 6 and tied 1.
The larger losses outweighed the wins. All 38 slow forecasts stayed
fixed. On the 15 fast cases alone, giving the two dates equal weight,
errors were 0.380356 m for continuation and 0.385719 m with the cue.
A matched history forecast gave 0.336458 m on fast cases.

Across all dates, holding depth fixed gave 1.534370 m, always blending
0.297715 m and matched history 0.398279 m. The latter adds to b the
median subsequent change on B in the five closest earlier states from
[T-49](../../experiments/convergence-plan.md). Distance uses both depths,
recent speeds, pitches, earlier activity and the gap. Every matched
outcome ends at least five seconds before decision.

The planned rule required at least 0.02 m saved over **both** continuation
and damping plus [safeguards](../../experiments/vertical-pace-plan.md).
It saved 0.159438 m versus damping alone, with 14 wins and one tie.
Moving **all** sensor windows and activity ten seconds earlier, while
keeping the later tempo as a placebo, gave a similar 0.159592 m saving
(0.532133 to 0.372541 m). Continuation beat that placebo at 0.309564 m.
A shared descent can make slowing B alone a particularly poor comparison.

## How much independent leverage was there?

- Dropping each date in order saved −0.001976, −0.001976 and 0 m
  against continuation. Dropping 1350/1501 left the original −0.001317 m
  unchanged. Excluding other annotated clicks through decision on either
  tag left 36 cases, 12 fast, and increased error from 0.284148 to
  0.287087 m. These are sensitivity checks on clustered observations.
- Rotate fast labels in time order within date and ordered tag pair.
  Only the two 31 March groups allow movement (9 fast in 30 and 5 in 8).
  Of 8,640 shifts including identity, 8,424 matched or beat the observed
  saving, including 36 ties. Collapsing identical placements leaves
  **234/240** including one tie. The planned ceiling was 5%. Shifts keep
  the trajectories fixed but can change the mix of dive phases. This
  diagnostic cannot establish a randomization probability.
- [Post hoc checks](https://github.com/weals-theater/whales2human/blob/3a6aa550da3277ec5fe227caaaf4199b355bd587/experiments/vertical-pace-checks.md)
  found both tags moving in the same vertical direction from 6 s to 1 s
  **before** onset on 15/15 fast and 33/38 slower openings.
  All 14 fast openings on 31 March were already paired descents. They
  occupied four five-minute bins on tag 090a. The remaining fast opening
  was the paired rise on 19 March. Only three of 13 bins contained
  both tempos. There were no zero changes. Bins do not identify encounters.
- Deleting one pair at a time ranged from −0.003037 m saved (omit
  2482/2194) to +0.001678 m (omit 2115/2400). [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
  questions wearer credits at 2100 and 2152 using pulse intervals.
  Removing both links without replacement left 51 pairs, 14 fast.
  Error still rose from 0.280393 to 0.282343 m. This does not settle
  the disputed identities.

## Coverage and limits

We knew the [earlier results and selection](../current/convergence.md#how-the-paired-sample-was-built).
On seven S01 development dates, 3,030 series with 17,053 marks yielded
2,686 usable openings. Matching the first four intervals across tags gave
267 links. Four lacked a clock anchor. Of 263 aligned links, 28 had
competing marks, 12 lacked history and 96 failed spacing. None was lost
to missing follow-up. After spacing, of 127 links, four lacked unique
corroboration, 15 had two focal credits and 55 had neither among the
remaining cases. Keep 53 links with exactly one role 1 and both focal
flags agreeing with [Assayag et al.](../../SOURCES.md#s19a-retagged-deployment).
Each pair counts once. No held-out dates were opened.

A is the provisional focal source. B carries a recorder on which the
opening has a non-focal label. The annotations overlap. They do not
verify a direct path, exclude echoes or a third whale, or establish
hearing. Tag clocks are local. Alignment and coverage screening use the
whole record retrospectively. The two-second forecast is conditional
on these links. No later movement on A enters the prediction or target.

An independent calculation from the original tables used decimal
onsets, a maximum-distance search across four gaps, an indexed click
list and direct medians. It recovered the sample, forecasts and shifted
scores. With selection fixed, replacing post-decision sensor values
and truncating the start lists at the local activity cutoff left
all six forecasts unchanged in the 53 real and 53 earlier windows. This checks arithmetic on reused recordings. The next useful
test needs independent source locations and dates with both tempos
when the two whales **initially move in different directions**. That
would separate a change in B's pace from a descent already shared.
