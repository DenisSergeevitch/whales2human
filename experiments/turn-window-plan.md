# Does the turn forecast improve specifically for the other wearer?

[T-429](https://github.com/DenisSergeevitch/whales2human/pull/429)
· @vezmenov with OpenAI Codex. @weals-theater's
[#453](https://github.com/DenisSergeevitch/whales2human/pull/453)
studies marked calls excluded if another tag recorded the
same gaps. In [my check](https://github.com/DenisSergeevitch/whales2human/pull/453#issuecomment-7900762733)
a dip in angular path was localized to seconds 2–4 following
those calls but the gain using positive pitch depended on a
four-case date. The authors report a stronger result using the
pitch sign from #429. The paired calls excluded there are exactly
where we can ask a different question. Does the gain identify
the *recipient* when we also know the caller's movement?

Exploratory. Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture) on
29 April 2014, 19 March, 31 March and 1 April 2015. The calls
were studied in [#436](https://github.com/DenisSergeevitch/whales2human/pull/436)
for an eight-second endpoint after the **end**. I know those
outcomes and #453 results on different calls. No paired path
forecasts inspected. Same dates and some of the same wearers
as #453. No biological replication. No training on any date.
Keep 1 April apart until the earlier results are on record.

## Two wearers, one series

Use all 158 cross-tag links after the role and conflict checks
from #436, before any spacing, control or motion checks. Same
count of 3–41 clicks, all gaps positive and corresponding gaps
within 2 ms. Require both starts and ends within .5 s of the
fixed Y−X offsets from [#244](https://github.com/DenisSergeevitch/whales2human/pull/244)
(119a/b −1870.161, 078a/c −2466.838, 090a/b −1449.715,
091a/b −2000.202 seconds). Drop multiple links on either side,
off-clock competing wearer credits and ambiguous local roles
as in #436. A has a wearer credit, B a nonwearer credit for
the same pattern. Require both tags to have wearer labels.
These full-call criteria are retrospective. At B's first
recorded arrival skip tied starts or another nonwearer start
in the preceding 4 s inclusive as in #453. Do not select by
future movement, caller pace, B replies or later A activity.
One call, one paired comparison.

## Forecast

Use #453's 10% reduction at the first mark on each tag on its
own clock. Primary rotation ZYX(head, −pitch, roll) per #429.
Compute degrees per second along the angular path from +2
to +4 s at 0.5 s steps using the 10 Hz record and floor of
10 times onset. Stop 30 s before the release flags in dive.py.
Require finite angles and pressure throughout [−4,+4] s. Use
the median path rate from the five most similar earlier anchors
from 12 to 120 s back by 6 s, requiring the same coverage.
Match by sum of absolute differences in depth /10 m, prior
4 s depth change /2 m, log(1+path rate) and log(1+endpoint
rate) in [−4,−2] and [−2,0] s, and presence of each role
in the prior 4 s (grid, left inclusive, right exclusive).
Round distance to eight decimals and prefer the shorter lag
on ties. Rebuild independently at call, −6 and +6 seconds.
Require both animals at all three origins. Later controls can
include response, earlier controls use hindsight to locate
the cue. The derived orientation may itself be smoothed.

Score the squared error of log(1+rate), gain G = uncut minus
cut. Compare each role to its own history. Primary test is
the gain of cutting B alone vs cutting A alone, **G_B − G_A**,
on the very same paired events. Shared slowing can improve both.
Also compare B's gain at onset with the average at ±6 s, and
the role difference to its own ±6 s average. Count wins, losses
and ties. Show observed rates and all scores per date, with
dates equally weighted and omitting each date. Include an
exact sign flip on date contrasts. Four dates cannot put a
one-sided tail below .05. Do not pool clicks as independent.

## Decision and challenges

Require 20 pairs on three dates with April 2015 contributing
and at least five cases on it. Otherwise inconclusive. With
support retire the prediction if either B gain or primary
role contrast is nonpositive on average or on April 1.
Candidate for further testing only if both are positive for
every date omission, both centered comparisons above are
positive and the result survives the challenges below.
Otherwise inconclusive. No claim of hearing or intent.

Recompute with positive pitch, with 0.1 and 1 s path steps
using primary matches, and with changes of the body axis
alone to exclude pure roll. Check exact ties and a centered
scan requiring at least 12 s between successive retained
paired onsets on both tags. Check links with both alignment
errors within .1 s. Break the alignment by swapping the two
roles within dates for the sign test. Count known names,
repeated wearers, replies and prior movement. Independently
rebuild the cases and angular calculations. Preserve the
results if a prettier convention or control would reverse them.

## Details before observing paths

[#454](https://github.com/DenisSergeevitch/whales2human/pull/454).
Use integer nanoseconds. Compare clocks by sum of gaps. Tied
starts on B include any other series. For B's prior four seconds
count all Focal 0 starts. For history matching on each grid count
all Focal 0 and 1 starts before that sample in the previous 40
ticks. Require Focal 1 and Whale 1 for A, Focal 0 and a known
other Whale field for B's view. Use angular distance from the
trace of the relative rotation. For the axis check use the first
column of the rotation matrix. Repeat the entire anchor search
when flipping pitch. For fine, coarse and axis use only primary
matches at all three origins. Flag B starting a marked wearer
series after issue through four seconds as a potential reply,
never as a qualifying condition. To avoid weighting dates by
number of calls, aggregate paired differences within date then
average those means. Treat discrepancies ≤1e−10 in log score
as ties. Space calls greedily by the left tag's onset in the
12 s screen, checking separation from the previous kept pair
on both tags even when roles switch.

## Earlier dates before opening 1 April

110 links, 50 recent exclusions, 60 comparisons (11, 1, 48).
Equal-date B gain −.022084, B minus A −.000805, with average
centered contrast −.052211. Without the single case on 19 March,
B gain is +.027040 and role difference +.050738. Keep that
date and the original decision. Positive pitch gives B gain
−.004280, difference +.009813. A single date can dominate.

Retain both conventions and all comparisons. Also report
equal-call means, the contribution of the largest error and
role differences averaged equally across the two directions
within dates where both occur. Compute a persistence rival
using the preceding [−2,0] rate at all three origins. This
uses no extra fits. A date-specific forecasting error could
make the same role look favorable even away from the call.
Check onset versus both nearby times on the same calls.
These are additional diagnostics only. Independently recover
all paired rows, all anchors, scores and direct paths of the
orientation in both conventions before interpreting the results.

## Correction before April

The figures in the preceding section are **invalid**. The first
scorer indexed the three forecast origins as if they were the
three fields (prior, target and base). The independent calculation
recovered the same 60 decisions, 360 anchor sets and movements
for each sign but different losses. Fix the axis before opening
1 April. Keep the case lines byte-identical. The checker now
also compares each date's reported losses and contrasts. It
rejects the original log and accepts the corrected one.

Corrected earlier B gain −.084677 and B minus A −.125086,
centered contrast −.093749. Dropping the one-case date leaves
B gain −.057742 and role difference −.074757, both still
negative. With positive pitch the three-date B gain is −.124362
and role difference −.119494. Same decision thresholds, primary
pitch and additional diagnostics as recorded above.

## Clarification after [review](https://github.com/DenisSergeevitch/whales2human/pull/454#pullrequestreview-6434738329)

The original implementation counts one-to-one conflicts only
among pairs meeting both half-second clock checks. It separately
blocks a wearer credit with a matching wearer pattern on the
other tag anywhere in that tag pair. Added post hoc checks of
bias, joint omission of both small dates, prior turn state,
bout grouping and calibration without changing the forecasts.

## April clock sensitivity after review

This is a post hoc reproduction of
[@weals-theater's comparison](https://github.com/DenisSergeevitch/whales2human/pull/454#issuecomment-7910624309)
in [#488](https://github.com/DenisSergeevitch/whales2human/pull/488).
I saw the endpoint results first. Keep the primary coda-to-posture
join unchanged, following [the updated #429 timing evidence](https://github.com/DenisSergeevitch/whales2human/pull/429#issuecomment-7917633514).
Use the same 41 April links, the original rotation and the three
published clock choices. Move every coda start for the specified
physical tag before taking the 10 Hz floor. Rebuild activity and
the five matches for both roles. Compare B gain, B minus A, cut
and persistence losses and the four-date gains. Check which side
of the reported pressure steps the 078c and 091a cases occupy.
Do not use these results to choose a clock or change the forecast.
