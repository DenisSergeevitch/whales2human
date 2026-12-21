# Does the three-second peak survive the other voice's own clock?

@khakhulin with OpenAI Codex · [T02](../theories/current/shared-rhythm.md)
· exploratory reanalysis · 2026-12-20

## Before scoring

I have seen the aggregate results of [#124](https://github.com/DenisSergeevitch/whales2human/pull/124),
[#138](https://github.com/DenisSergeevitch/whales2human/pull/138),
[#200](https://github.com/DenisSergeevitch/whales2human/pull/200),
[#213](../theories/failed/next-turn.md) and related PRs. I used some of
these marks for a different question in [#85](https://github.com/DenisSergeevitch/whales2human/pull/85).
I have seen the input layouts and checked the May file hashes. None of
these encounters is new. Keep every view of a date together. Do not
use the six spent F04 dates. No outcome from the tests below seen yet.

A ends a marked coda, a short series of clicks. Does that raise the
chance of a new B start 2.5–3.5 seconds later, beyond what B's own
schedule predicts? B may have started almost alongside A. If B then
repeats at its ordinary pace, a delay measured from A may look like
a reply. A rotation that breaks that earlier alignment cannot tell
the two explanations apart.

Use [S01](../SOURCES.md#s01-dominica-dialogues), one tag per development
date as in [#129](../theories/current/role-free.md), 106a, 114b, 119a,
061b, 078a, 085a, 090a. Use [S19A](../SOURCES.md#s19a-retagged-deployment)
sw103a and [S04](../SOURCES.md#s04-may-recordings) May 20 and 23, 2018,
as in #213 for transfer. Use the 27 launch sheets, omitting duplicate
views, and keep binary-role sheets. Split by REC or sheet and require
two or more marked roles and at least 30 s from earliest start minus
1 s to last click plus 1 s. Treat the local labels as streams, even
where they might pool whales. Do not identify a wearer or infer
silence, hearing or intention. We do not know when a sound reached an
animal. Report excluded marks, intervals, opportunities and the effect
of excluding the two disputed May sheets in #213.

## First separate the clocks

Reproduce #213 on the three transfer dates before interpreting the
comparison. 107 pairs vs 74.705 after 200 rotations. Use the identical
span, shifts and delay window (2.5,3.5] s from A end E. Count also
(.25,2] s. Keep every other local role B as a distinct opportunity.
For every A end partition the subsequent B starts by whether B has
already started during A, started earlier or has no prior mark.
Report all starts in the window and the first subsequent B start only.

On each opportunity with a preceding B start s at or before E, write
u = E − s. Move the comparison point to exactly u after *each other*
start of B in this recording. Require the same B start to remain the
latest at that point, a later B mark in the recording, and the full
3.5 s through the last annotated click of any role. Apply these three
requirements to E too. Require at least one other qualifying point.
At each point count all B starts in the window. Average over those
other points with equal weight. This is a retrospective comparison
using the same role, recording, and age of B's last start. It can use
later cycles and is never an input to the forward prediction.

Split the published excess into three signed pieces. On eligible
opportunities report observed minus the age comparison, and the age
comparison minus the ordinary rotations. Keep observed minus rotations
on unsupported opportunities separate. Use **the original full excess**
as denominator, never shrink it by dropping unsupported cases.
Test the rival that the change of comparison accounts for at least
half of the full positive delayed excess in transfer. Require at least
half of observed pairs covered, positive total excess and a share
above one half after every date deletion as well as overall. Fail
this numerical claim below one half overall, otherwise shortfalls
are inconclusive. Repeat with first returns, omit each recording, and
use the nearest other comparison in time, ties earlier. No causal
decomposition. Similar points may also contain A ends. As a sensitivity
exclude comparison points within 0.50 s of any other-role end.

## Can the last click improve a forward prediction?

Use a different unit from pair counts. At each B start and every
0.25 s thereafter while it is still the latest, up to ten seconds,
predict whether the next marked B start is in the next quarter second.
Use each completed B-to-B interval once, through its first hit or
40 bins, whichever is earlier. Exclude nonpositive gaps and report
unclosed final intervals. This is conditional on a later marked B
start in the recording. Do not infer missing calls. Features at bin
start t use timestamps ≤ t only. In particular never look at the future
duration of B or infer A's end from a still incomplete coda. The
test assumes annotated A endings are available with a 2 s delay.
Report how this timing assumption limits interpretation.

Compare three nested logistic forecasts. All use indicators for each
quarter of a second since B started, B's last completed interval
(log seconds clipped to .25–30, missing indicator), and log(1+count)
for starts of B and all other roles separately over the last 5 and
30 seconds. Include whether another role started within one second
before or after the latest B start, restricted to what is known at t.
The second forecast adds a timing cue treating every A coda as
exactly one second long. The third adds the actual timing cue.
Each cue is one binary indicator that the midpoint of the forecast
bin lies in (2.5,3.5] seconds after at least one other role's end.
Thus the second forecast uses only onset timing. The third requires
the actual final click, which must be more than 2.375 s old. Overlapping
windows get one vote. Compare to the first forecast as well.

Fit by summed Bernoulli negative log likelihood plus half the sum of
squared coefficients except the intercept. No scaling. Train on six
development dates at a time to score the seventh, then on all seven
for transfer. Score summed log loss in natural units per B interval
averaged within date, then across dates equally. For the last click
to count as useful require a positive coefficient on all development
data, at least .005 lower loss per interval vs each alternative on
transfer, improvement over onset alone on ≥5 development dates and
all three transfer dates, and positive transfer advantage after
omitting each recording. A net loss against the onset model on
transfer retires the update. Other shortfalls are inconclusive.
Report a concrete hit and miss, model exposure and calibration,
sensitivity to disputed sheets and to the busiest development date.
Also show a constant-length placebo with duration set to the median
of completed development codas within the training fold. Repeat the
primary comparison when counting only the first B start after E as
eligible for a cue. No new parameters chosen on transfer.

Freeze code before scoring. Verify with a second calculation from
the original files. Use an independent date as the uncertainty unit
and report influence of recordings. No raw annotations in the tree.

## After the primary scores, before the following stress tests

The transfer result (97 on matched opportunities vs 59.81 shifted
and 93.03 matched by age) might come from requiring a later B mark
and interior coverage. The forward forecast also lost to onset timing.
Keep the original rules and scores. Test the following possible
objections separately. These are diagnostics, with no new pass rule.

* Keep exactly the same eligible anchors and comparison intervals.
  Replace the matched point in each interval by a uniformly random
  time from its start until the next B start or the last mark minus
  3.5 s, whichever comes first. Use the one point if the span is
  zero. Integrate exactly and weight intervals equally as before.
  Also weight by available time. Report how far these predictions
  move from the ordinary rotations toward the observations. The set
  of intervals still depends on the observed age.
* Could information from later in the recording be essential?
  Require a previous B mark and 3.5 s to the last annotation at
  the anchor, but no subsequent B mark. Match only to earlier
  intervals whose next B start and 3.5 s outcome are known by E.
  Report both this sample and its intersection with the primary one.
* Is the forecast loss an artifact of entering both similar cues
  together? Fit the actual cue alone on top of the original history
  model. Compare with the constant-duration cue alone on exactly
  the original folds. Separately count transfer hits and predictions
  where the two cues disagree.

## A synthetic identification check after the real-data analysis

The metronome result would be identical if B's first start were given
and every later start were set by the previous A ending plus 3.25 s.
Change only A's spacing to 4, 6, …, 20 seconds and explicitly generate
B by this delayed rule. Expect the observed count to stay at nine
and the age comparison to miss most. This tests the implementation
on constructed streams. It adds no test of whale behavior.
