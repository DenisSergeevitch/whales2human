# Should the forecast depend on the companion's sex?

@Waland2 with OpenAI Codex · exploratory follow-up to
[T-49](../theories/current/convergence.md), [#90](https://github.com/DenisSergeevitch/whales2human/pull/90)
and [#112](https://github.com/DenisSergeevitch/whales2human/pull/112).
[#196](https://github.com/DenisSergeevitch/whales2human/pull/196) looked
across days at repertoire. Here both whales wear movement tags. Codex
chose the test and will implement it and independently check the scores.

**Prediction.** An adult female A's quicker opening carries more information
about coordinated vertical travel. Predict more following of A's recent
vertical speed by another adult female B than by a juvenile male. Test
this on B's own depth five seconds ahead, so A cannot close the gap for B.
Sex, age, individual, date and activity can be confounded. Test a rule for
these wearers separately from asking if a sex effect can be identified.

## Before scoring

I have seen published results and examples, including the depths for
1350/1501 in T-49, the #90 angle comparison and #112's negative depth
result. I checked labels, deployment metadata, onset offsets and prefix
support. Fork is credited opposite Tweak on March 19 and Pinchy on March 31.
The first two gaps look different between those days. I have not scored
the forecasts below. These are reused observations.

Use [S01](../SOURCES.md#s01-dominica-dialogues), [S19A](../SOURCES.md#s19a-retagged-deployment)
and [S06](../SOURCES.md#s06-depth-and-posture) v2 at the project's pins.
Match the wearer by tag, name, nonzero ID and date to
[Tønnesen et al. 2018, Table 1](https://marinebioacoustics.wordpress.com/wp-content/uploads/2018/09/tonnesen-et-al-2018.pdf#page=5).
Use the three development pairs anchored in T-49, in this order.
Keep **all** views of a date together.

| Day | First tag | Second tag |
| --- | --- | --- |
| 2014-04-29 | 119a Sally 6052 | 119b TBB 5759 |
| 2015-03-19 | 078a Fork 5151 | 078c Tweak 6070 |
| 2015-03-31 | 090a Pinchy 5560 | 090b Fork 5151 |
| 2015-04-01, separate stress test | 091a TBB 5759 | 091b Sam 5726 |

All adult females except Tweak, a juvenile male. No sex from acoustics.
Only one male and one mixed date. A rule that singles out Tweak or this
date can reproduce any sex split. April 1 is spent in F04. Run once after
freezing the implementation, with no selection of settings on it. No other
spent dates. No claim of replication.

## One decision per linked opening

- Calibrate each pair retrospectively on annotations only. Require a unique
  modal nearest-second difference in local onset times with ≥5 links
  matching four gaps within 1 ms each. Count decoys displaced ±1…10 s.
  Use the two local arrivals for sensor indices. No assumed wall clock
  agreement (078a/c tag-on times differ by about an hour more than expected).
- Link first three clicks, gaps ≥15 ms, span ≤1.2 s, both gaps matching
  within 1 ms in that bin. Require one-to-one, exactly one S01 wearer
  (role 1) and both S19A focal flags agreeing uniquely by tag, start and
  two gaps. Drop another click marked within 2 ms of a prefix click or
  a similar competing prefix within 1 s (2 ms per gap), using marks
  through 1.5 s after onset on each tag. Count reciprocal male calls
  separately. Use female A only in the primary test.
- At 2 s after first arrival on B, use the first three clicks and history.
  Space retained starts ≥6 s apart on both tags in first-tag order.
  Use 10 Hz indices rounded down, ≥200 s history and 6 s follow-up,
  finite pressure and pitch and T-49 release buffers. Never infer silence.
  Assignment and clock calibration are retrospective, independent of
  movement outcomes. Missing echoes, copied marks, propagation and
  annotation error remain possible. No evidence of hearing.

## Fixed forecasts

Use trailing ten-sample medians (depth floored at zero). Measure A at
first arrival, B at decision. Compare the present with the 35 states
10 to 180 s earlier in 5 s steps. Use T-49's absolute distance sum over
each depth / 5 m, two successive five-second depth changes / 1.5 m each,
pitch / 10°, preceding ten-second annotated starts / 3 and absolute
depth gap / 2 m. Take the five nearest, most recent first on ties.
H is B's current depth plus the median subsequent five-second change in B
there. L continues B's last five seconds. Also score unchanged B depth.

D is B's current depth plus A's last five-second change. Floor all depth
forecasts at zero before mixing. For first-to-third span s in seconds
on B, use w = 0.5 × 0.25 / (0.25 + s). Weight is a quarter at half the
[W02](../discoveries/dive.md) five-click threshold, tapering continuously.
Use H + w(D − H) **only for female B**, otherwise H. Compare with
the same update for everyone, for males only, and a flat quarter for
females regardless of tempo. Repeat on L. No cross-date fitting.

## Falsification and stop

Mean absolute depth error in metres within date, then equal dates.
Report all rows, wins/ties/losses, date deletions and Fork as common A.
On ≥10 female-B cases across ≥2 dates, nonpositive saving versus H
on those cases retires the fixed following rule here. Less coverage
is inconclusive. A useful candidate must save ≥0.05 m overall versus H
and beat L, holding, all-recipient and flat rules, survive each date
deletion versus H and beat 95% of 9,999 circular shifts of spans within
date and direction (seed 83, add-one tail). A sex explanation additionally
needs both sexes within life stage, repeated independent dates and
individuals of each sex, and overlapping cues from the same A. Count
cross-sex matches within 10 ms per gap for the same sender. Do not count
clicks as independent replicates.

- Check whether |A change − B change| already shrank from the preceding
  five-second interval to the last interval before onset. Repeat with
  those cases removed, move B by ±0.2 s and score 10 s earlier as a
  timing control. Inspect pulse spacing within clicks as a retrospective
  check on disputed roles. Do not tune cutoffs to rescue a failure.
- Give following its best chance. Bound the gain over H by optimizing a
  multiplier on w in [0,2] on the outcomes themselves, pooled and by sex.
  Also compare the best constant weight in [0,1]. Use absolute-error
  breakpoints. These are optimistic bounds for this sample only.

Run `python -I experiments/recipient_sex.py "$D" --details` in the
[T-49 environment](README.md#vertical-gap), then add `--spent` for
April 1 alone. Print exclusions, outcomes and errors by S01 line pair.
Rebuild decisive cases from the original files using a separate calculation.
If this contrast cannot resolve sex, seek independently sexed, age-matched
companions of both sexes recorded with the same caller on the same days.

## Implementation choices before movement scores

Use T-49's four-gap eligibility for clock calibration. Count a competing
prefix only if complete by the local 1.5 s screen. For spacing, first
exclude male callers. For the pre-call check compare the two consecutive
five-second changes on both tags ending at first arrival. Keep the same
annotation features when shifting just B's sensors. For the earlier
control, shift both state and target windows, including activity.

Following [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
and [#76](https://github.com/DenisSergeevitch/whales2human/pull/76),
compare median pulse intervals within the first three clicks (≥2 values
in 1–6 ms) against the tag medians from unlinked, agreeing wearer calls.
Require ≥3 such references per tag, ≥0.20 ms between medians and both
views within 0.10 ms of one reference alone to support that assignment.
This retrospective check uses the same recordings and may share evidence
with the labels. It never sets a prediction.

## After development, before the April stress test

The [first scorer](https://github.com/Waland2/whales2human/commit/f0fe81bc7f235f74aecced04616e9b215a15ccc2)
gave 62 forecasts. Errors were .351094 m (H), .317583 (female rule),
.368701 (everyone) and .302958 (flat female). The female rule saved
.033511 m, below .05. The only male case, 1350/1501, has both D and L
at the surface floor. D also hits zero for 2210/2498 but L stays positive.
Five other potential male forecasts have competing marks on the caller
tag. Keep the exclusions and original verdict criteria unchanged.

Two descriptive challenges, selected after seeing these scores.

1. Does a physical limit explain the apparent sex advantage? Give
   everyone the tempo update except where L reaches zero. Also try
   abstaining from the update where D reaches zero. Either keeps H in
   those cases. Count predictions identical to the sex rule. Compare
   with equal weights per case to show the leverage of the lone male.
2. Perhaps blending a noisy history estimate with any current trend
   helps. Substitute L for D at the same weights for females. Compare
   with a flat quarter toward L for females too. Recheck the controls
   on April 1 without changing any settings. That day adds no male.

## After both scores

[Frozen stress test](https://github.com/Waland2/whales2human/commit/6aff501b829175a6e2c92050b3194c92444d4efb)
on April 1 gave .821501 m versus 1.003994 (H), .846713 (flat) and
.459699 (L). Its shift tail of .0341 is more favorable than development's
.6956. L > 0 reproduced all 62 and 22 decisions. I also checked raw
extrapolations locally around the two D = 0 cases. Check L > 0 across
all retained cases at the planned clock shifts. Enumerate every rotation
as an arithmetic check on the simulated tails. Compare rotated gains
using the same weights on B's trend instead of A's and in the 10 s
earlier control. Ask if actual spans favor A over B more than displaced
spans do. These are retrospective diagnostics of why the original scores
differ, with no new predictions or change to the decision rule.
