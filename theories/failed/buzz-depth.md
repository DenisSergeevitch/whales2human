# T01 | A feeding buzz did not improve a two-minute depth forecast

Three male sperm whales carried separate tags off Norway on 18 July
2005. When just one of the other two tags marked a terminal click
series, giving that whale's depth more weight **raised mean absolute
error by 2.85 m**. This specific adjustment failed on this day. The
smallest recipient sample favored it.

## Hour labels

Hours use [Teloni et al. Table 1](../../SOURCES.md#s95t-norway-deployment-clocks)
as the reference. [#148](https://github.com/DenisSergeevitch/whales2human/pull/148)
and [#157](https://github.com/DenisSergeevitch/whales2human/pull/157)
report a common two-hour difference from another release. Do not use
these labels to join archives. Subtracting 7,200 seconds from all
three starts preserved every selected row and loss (1,056 rows across the three shift settings).
Only the hour numbers fell by two. Removing any one hour therefore
removes the same group. This arithmetic check cannot establish absolute
UTC or precise synchronization. No minute table from #148 was used.

@TeaOwl used Codex to select, implement and independently check this
[plan](../../experiments/buzz-depth-plan.md) (7d04a41). Follow-up to
[T01](../current/dive-intention.md), [#89](https://github.com/DenisSergeevitch/whales2human/pull/89)
and [#95](https://github.com/DenisSergeevitch/whales2human/pull/95).
We use the same simultaneous tags as #95 and change the target from
another buzz to measured depth. Unlike [#74](https://github.com/DenisSergeevitch/whales2human/pull/74),
we have independent instruments on individual animals. One deployment
day through midnight, no fitting, no independent replication.

## The forecast

Use [Isojunno et al. S23](../../SOURCES.md#s23-norway-sonar-states) minute
bins aligned by [Teloni et al. Table 1](../../SOURCES.md#s95t-norway-deployment-clocks).
A buzz is a rapid series associated with a feeding attempt. We rely on
the released per-tag marks. There are no waveforms here to check individual
clicks, echoes or the direct acoustic path. Tags separate the depth
measurements. They cannot tell us what another whale heard.

At minute start t for a whale B at least 50 m deep, take each other
tag's latest bin ending 60 to under 120 seconds earlier. Exactly one
must have a marked buzz. Approximate each whale's layer by averaging
its depths at the two bin edges. The precise buzz depth is unknown.
Project B's current depth forward by half its previous two-minute
change, floored at zero. This is **B alone**. Move that estimate up
to 10 m toward each layer separately.

- **Shared** averages the two adjusted estimates without using which
  whale buzzed. The comparison is conditional on one positive bin.
- **Cue** takes the adjustment toward the buzz-positive whale.
  **Swap** takes the other adjustment.
- **Rotation** cycles the positive label through every offset within
  recipient, holding observed depths fixed. It tests alignment and can
  use later labels. It is a retrospective control.

The adjustment is relative to B's projected depth. It can predict a
slower ascent even if both other whales are shallower than B. We scored
absolute error at t + 120 seconds where the two adjustments differ by
at least 10 m. No state estimates or future stimulus fields enter.

## Mean absolute error in metres

| Recipient or check | Minutes | B alone | Shared | Cue | Swap | Rotation |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 199a | 102 | 30.73 | 30.76 | 35.98 | 28.81 | 32.64 |
| 199b | 89 | 35.32 | 35.24 | 37.19 | 35.59 | 38.05 |
| 199c | 20 | 114.15 | 113.97 | 108.80 | 119.15 | 110.11 |
| All informative | 211 | 40.57 | 40.53 | 43.39 | 40.23 | 42.26 |
| Include low contrast | 355 | 47.63 | 47.63 | 49.35 | 47.44 | 48.69 |
| No prior movement toward layer | 98 | 39.56 | 39.42 | 42.62 | 39.26 | 42.09 |
| Other clocks −60 s | 209 | 40.74 | 40.82 | 43.98 | 40.12 | 42.72 |
| Other clocks +60 s | 208 | 41.74 | 41.77 | 45.21 | 40.91 | 43.43 |

The movement guard excludes B if its two-minute net displacement
points from its current depth toward the marked layer. This interval
can overlap the buzz bin. The guard cannot date a response and could
remove an early one. The question concerns movement still to come.

[The 2019 transfer](../current/buzz-choice.md#why-the-direction-check-gives-away-the-answer)
also checked this restriction on the 2005 rows. Within the 98 retained
cases, B's direction and the two depths recover every marked choice.
This limits the interpretation of that subset. The scores and the
failed verdict on 211 minutes stand.

The cue improved 74 forecasts and worsened 137. Coverage exceeded the
30 total and five per recipient floors. The required 1 m improvement
failed. Dropping any Table 1 hour left 2.42–3.68 m excess error. These are
sensitivity ranges, not population intervals. Shifting timestamps changes
the eligible sample. The −60 s diagnostic also consumes the safety margin.

**Post hoc checks.** Dropping one recipient left 0.64–3.69 m excess
error. The 211 cases used 202 distinct positive bins. Keeping the earliest
non-overlapping two-minute targets per recipient and using each positive
bin once across whales left 131 cases (41.29 vs 38.61 m). Restricting both
other layers to at least 50 m left 77 (43.16 vs 42.19 m). This reduces
the contrast with a surfacing animal. Shared dive phase, prey, distance
and incidental sonar remain unresolved.

## Audit and examples

Of 2,626 recipient rows, 968 were too shallow, six lacked prior coverage,
six lacked follow-up and 439 lacked aligned donor coverage. Of the
remaining 1,207, neither bin was marked in 816 and both were marked
in 36. Of 355 single positives, 144 had low contrast. Missing coverage
does not imply silence. Other deployments were excluded before alignment.

With header counted as row one, at 1564 whale a had risen from 103.69
to 97.57 m. Whale b's marked layer was 134.40 m (2518), c's near
the surface (3183). Whale a kept rising to 91.39 m (1566). The update
missed by 13.13 m vs 3.13 shared. At 3123, c was already rising rapidly.
Weighting b (2455) over a (1499) forecast 73.82 m vs 63.82 shared.
The actual depth was 6.80 m (3125), another maximum 10 m penalty.

[Replay](../../experiments/README.md#buzz-and-depth) prints every scored
case. A separate calculation used integer minute offsets from attachment
times and decimal arithmetic instead of timestamp searches. It matched
all selected rows and four direct errors at all three clock settings.
The next test needs fresh simultaneous deployments, independently measured
ranges and buzz times, and a comparison matched for dive phase and prey.
