# T-150 · Does one whale’s late peak predict a late peak in another?

**Inconclusive after correcting the recording clocks.** On 65 scored
targets, the matched cue saved 0.813 percentage points over each whale's
own history, weighting the two pairs equally. Rotating cues within tag and
window saved 1.326 points. The matched cue beat rotation on both pairs
when we used the latest tied maximum.

[Plan before scoring](https://github.com/SeiOkami/whales2human/blob/e7c14503107c330e519039da40d4aaf83fa43f2e/experiments/peak-position-plan.md)
· [Replay](../../experiments/README.md#peak-position)
· [PR #150](https://github.com/DenisSergeevitch/whales2human/pull/150)
· [T02](shared-rhythm.md)

## The question

Near prey, sperm whales can produce a fast series of clicks called a
*buzz*. Two series can reach the same maximum rate at very different
stages. If one whale reaches it three quarters of the way through,
should we shift the other whale’s predicted peak later?

[Isojunno and Miller](../../SOURCES.md#s101b-buzz-tables) published
half-second measurements alongside their audited buzzes. We joined
the two tables. We found no test of **where the rate peaks within the
buzz** in PRs #1–148. Related work on the same deployments tested
[effort](https://github.com/DenisSergeevitch/whales2human/pull/101),
[tilt](https://github.com/DenisSergeevitch/whales2human/pull/119),
[vertical velocity](https://github.com/DenisSergeevitch/whales2human/pull/121),
[duration](https://github.com/DenisSergeevitch/whales2human/pull/123)
and [time until another buzz](https://github.com/DenisSergeevitch/whales2human/pull/127).

## What was known at the start?

We used the two successful simultaneous tag pairs in the
[2017 Norway cruise report](../../SOURCES.md#s101t-paired-tag-times).
A and B are separate tag wearers. Within each gap between experiments,
at B’s audited onset we average the peak positions of B’s two most
recent qualifying buzzes completed within 30 minutes. We move that
forecast a quarter of the way toward the position in A’s most recent
qualifying buzz completed 30–600 s earlier. We also try repeating B’s
last position, moving the same distance away from A and moving a
quarter of the way toward the midpoint.

The outcome is the center of the **first** fastest qualifying half-second
divided by the eventual buzz duration, measured from onset. We use the
duration of the new buzz only for scoring. We need an audited onset, so
this cannot forecast the start of a pursuit. Full
[clock, coverage and quality rules](../../experiments/peak-position-plan.md)
preceded scoring. We required the authors’ fine quality flag on the buzz
and on at least four full bins. A missing or rejected target gives no score.

## Recording origins

The reviewer pointed out that the first replay added elapsed times to the
printed attachment labels. The minute-table audit in
[#148](https://github.com/DenisSergeevitch/whales2human/pull/148) gives the
recording origins below. We verified them by subtracting elapsed seconds
from each UTC minute and checking counts against the buzz table. We use
those origins for both starts and ends and reselect from all marks in
the original absolute windows. The releases describe the same recordings.
See
[S148M](../../SOURCES.md#s148m-norwegian-minute-records),
[#101's clock check](../../SOURCES.md#s101c-clock-comparison) and
[#127's four-tag comparison](../failed/search-time.md#recording-origins).

| Tag | Attachment label | Recording origin | Offset | Covered starts matched, recording / attachment |
| --- | --- | --- | ---: | --- |
| 182a | 17:00:35 | 16:55:53 | −282 s | 141/141 · 21/141 |
| 182b | 17:17:16 | 17:17:16 | 0 s | 87/87 · 87/87 |
| 186a | 17:03:51 | 17:03:51 | 0 s | 182/182 · 182/182 |
| 186b | 23:08:53 | 23:08:58 | +5 s | 278/278 · 264/278 |

All assignments below are compared by audited target ID. Every target
issued on both clocks kept its window and two same-tag history IDs.
The 186b shift changed cross-tag leads on July 5 and kept every
assignment on that pair, regardless of scoreability.

| Pair and unit | Attachment | Same IDs | Changed cue | Dropped | Added | Recording |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| 182 issued | 60 | 23 | 23 | 14 | 20 | 66 |
| 182 scored | 41 | 19 | 14 | 8 | 15 | 48 |
| 186 issued | 52 | 52 | 0 | 0 | 0 | 52 |
| 186 scored | 17 | 17 | 0 | 0 | 0 | 17 |
| Both pairs scored | 58 | 36 | 14 | 8 | 15 | 65 |

On the corrected July 1 clock, 10 of the 41 old scored cues ended
after their targets began. One more led by under 30 s and seven led
by over 600 s. Cue eligibility also depends on the forecast window.
With the common `sw17_` prefix omitted, the scored targets that changed are:

| Change | Target IDs |
| --- | --- |
| Dropped | `182a_52`, `182a_53`, `182a_61`, `182a_62`, `182a_78`, `182b_24`, `182b_67`, `182b_75` |
| Added | `182a_57`, `182a_59`, `182a_60`, `182a_63`, `182a_76`, `182a_77`, `182b_4`, `182b_5`, `182b_8`, `182b_26`, `182b_77`, `182b_78`, `182b_79`, `182b_80`, `182b_81` |
| New cue | `182a_26`, `182a_28`, `182a_43`, `182a_44`, `182a_64`, `182a_71`, `182b_28`, `182b_33`, `182b_35`, `182b_37`, `182b_38`, `182b_41`, `182b_66`, `182b_76` |

## How much did the timing help?

Mean absolute error is in percentage points of a buzz. Missing the
peak at 70% with a prediction of 50% costs 20 points.

| Deployment pair | Scored / forecast | Distinct A buzzes | B history | With A | Repeat B | Away from A | Toward 50% | Rotated A |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| July 1–2 · 182 | 48 / 66 | 28 | 18.787 | 17.831 | 19.971 | 20.592 | 17.468 | 17.612 |
| July 5–6 · 186 | 17 / 52 | 5 | 10.439 | 9.769 | 10.147 | 12.211 | 9.597 | 8.961 |

Giving each pair equal weight, error fell from **14.613 to 13.800**
points. Rotating A gave **13.286**. The planned gain of two points
per pair was missed on both (+0.956 and +0.670), and the matched cues
lost to their rotations on both by 0.219 and 0.808 points. Moving toward
50% also beat the cue on both. Both pairs cleared the coverage minimum
of ten scores from three distinct A buzzes. The positive gain over B
history leaves the result inconclusive under the plan.

- For 182a as B, the update helped 13/22 times (25.357 → 24.436).
  For 182b it helped 15/26 (13.227 → 12.242). For 186b it helped
  9/17 (10.439 → 9.769). No ties. There was no score for 186a as B.
- Of 230 and 466 audited starts, 81 and 170 were outside the joint
  windows. Of those left, 35 and 98 lacked B history, then 48 and
  146 lacked an eligible A. Of the 66 and 52 forecasts, 17 and 35
  failed target quality. One more crossed a window boundary
  (`sw17_182b_87`). There were 65 distinct scored targets.
- A single A buzz contributed up to six scores. We rotated
  distinct A positions within tag and time window, keeping reuses
  together. The table averages every nonzero shift in each group.
  All 48 scores on 182 and 12/17 on 186 could change. One group on
  186 had only a single A buzz. Removing all forecasts using any
  one A buzz without rematching left **+0.549 to +1.014** points
  of equal-pair gain. Two overnight pairs cannot support treating
  these forecasts as independent trials.

### The review example and a surviving counterexample

In the first July 1 window, `sw17_182a_21` ended 565.9 s before
`sw17_182b_22`, up from 283.9 s on the attachment clock. The cue still
moves the prediction from 42.85% to 48.07%, closer to 63.33%. For
`sw17_182b_24`, the lead changes from 591.4 to 873.4 s and exceeds
the 600 s maximum. The old update from 56.27% to 58.13% had taken the
prediction farther from 56.11%. The corrected replay finds no eligible
cue for this target, though its own peak remains eligible as history for
later targets.

Later, `sw17_182a_71` leads `sw17_182b_76` by 77.4 s and moves
37.61% to 43.58%, closer to 66.20%. The same cue leads
`sw17_182b_78` by 169.5 s and moves 60.05% to 60.41%, farther from
52.46%.

## Could the advantage be an artifact?

**Ties change the comparison.** In 25/48 and 13/17 targets, the maximum
occurred in more than one qualifying bin. Replacing the first maximum
by the last throughout makes the real cue beat rotations on both pairs
(12.963 vs 13.431 and 8.757 vs 9.672). The gain over B history still
misses the threshold. We keep the first maximum as planned.

| Planned check | Scores 182 / 186 | Gain over B history on 182 | Gain on 186 |
| --- | ---: | ---: | ---: |
| Latest tied peak | 48 / 17 | +1.145 | +0.466 |
| All full bins pass quality | 15 / 17 | +0.709 | +0.505 |
| Recording origin for tag b −10 s | 47 / 17 | +0.925 | +0.670 |
| Recording origin for tag b +10 s | 48 / 19 | +1.041 | +0.869 |
| A and previous B within 100 m mean depth | 12 / 0 | +2.246 | — |
| Before experimental runs only | 27 / 12 | +0.892 | +1.072 |

A move toward an ordinary peak position can help even with an unrelated
buzz. Shared prey conditions and depth could affect both whales. We
cannot establish their distance, verify a direct sound path, or exclude
stray clicks and echoes in the tag detections. The shortest July 1 lead
is exactly 30.0 s at the planned millisecond resolution for
`sw17_182b_65` before `sw17_182a_64`.
Selection at the threshold can change with small clock errors. Minute
agreement cannot resolve precise synchronization or whether B heard A.

## Original attachment-clock sensitivity

The original forecast scored 41/60 and 17/52 on the two pairs. The
equal-pair history, cue and rotated errors were 14.316, 13.517 and
12.987. On 182 the cue lost to rotation 17.266 to 17.013, a gap of
0.253 points before correction. On 186 the gap was 0.808 points on
both clocks. The latest-tied comparison favored the cue on both
clocks. The original ±10 s checks around attachment missed the
282 s difference on 182a. The replay retains all original cases and
checks with `--attachment-clock --details`.

## Reproducibility and next test

@SeiOkami used OpenAI Codex to check prior work, design the test and
write the [scorer before the run](https://github.com/SeiOkami/whales2human/commit/624b336dcaca156ccd09d010ddcb0e67b9df56ca).
The source dates had been studied, and we checked fields and possible
coverage before the plan. This is exploratory, with no fitting or holdout.
After scoring we added a count of tied targets. Scores did not change.

For the attachment-clock run, an independent implementation initially
found 57 scores. It rejected a last bin extending 10 ms past the audit
end. Applying the planned tolerance
restored the fourth full bin in `sw17_186a_70` and the forecast for
`sw17_186b_109`. All 58 target and cue IDs and both errors then agreed
within 0.00006 points. Explicitly rotating the lists reproduced both
control means. Masking target measurements and later starts preserved
all 112 assignments.

For the correction, the [minute-table checker](../../experiments/buzz_clock_check.py)
reproduced all four origins and match counts from the checksummed
releases. A separate calculation walked the bin intervals with decimal
millisecond rounding, selected histories and cues independently and
enumerated rotations explicitly. It reproduced all 118 issued
assignments, the scoreability of their targets and every scored error
and rotation mean. It also reproduced the 112 attachment-clock
assignments. The [replay](../../experiments/README.md#peak-position)
prints both assignments for every changed issued forecast with `--details`
on the recording clock.

A new test needs more synchronized pairs at measured separation and
similar depths. Freeze how to represent a flat peak before looking at
new recordings, and verify the first arrival on the receiving tag.
