# Do both channels miss the expected cycle after a coda?

[Parent #426, @Takexito](https://github.com/DenisSergeevitch/whales2human/pull/426)
· @vezmenov with OpenAI Codex for design, implementation, replay
and checks. Exploratory. On the same days #426 reported 14/91 late
pitch crossings after other-role codas against 825/12,890 controls.
We have seen these labels and rebuilt three dates including the
[additional 103a file](https://github.com/DenisSergeevitch/whales2human/pull/426#issuecomment-7898113645).
No magnetometer outcome inspected when planning. This is a new
measurement comparison in those recordings.

## Why this test

The other animal's clicks may predict an interruption in B's rhythmic
motion. Or the pitch proxy may lose a cycle as B tilts, accelerates or
glides. If the motion stops, a second signal that tracked B's pitch
rhythm before prediction should also miss the next upward crossing.
Use the magnetic vector M, separately measured but on the same tag.
Train a local projection before each issue and freeze it. Both inputs
can reflect the same turn or tag shift. Agreement is not ground truth
about tail strokes.

## Scope and clocks

Rebuild #426's sampled moments from S19A and Jacobs et al. S06 v2.
Use the same twelve development tags and all later scored tags,
adding sw103a. Keep the two panels separate. Treat tags sharing a
day as one date. No selection on the six spent S01 dates. Report
every exclusion. Replicate #426 at coda end including their handling
of incomplete intervals and displaced duplicates. Report the extra
tag separately. A is annotated non-wearer, B is the tag wearer.
An absent coda label does not mean silence.

For the actual forecast issue **500 ms after the marked end** of an A
coda. Rebuild eligibility then, separately from the end-time recount.
No wearer call during the cue or up to issue. Keep #426's 10 s spacing,
control grid, duplicate screens, causal pitch band, history, depth and
regularity criteria. Omit opportunities with a history or target within
30 s of or after a suspected W02 release. Later dates have no such W02
flags. Use the same rule for controls. Skip unknown lengths, do not
infer an end from the next series. Selection on cross-tag duplicates
can use later marks for auditing. Series labels and a half-second
end decision are assumptions, not an online detector. A second check
will require no new click by any source during this half second.

Fit the prior 30 seconds. Band-pass each of the three M channels
exactly like pitch (causal Butterworth order two, .10 to .35 Hz).
Predict filtered pitch from filtered M by linear least squares through
zero on the first 20 s. Add a ridge of .01 times the trace of the
three-column Gram matrix to each diagonal. Freeze coefficients.
On the final ten seconds ending at issue require RMS error at most
.60 times RMS filtered pitch. Abstain on missing sensor samples,
degenerate fits or failed calibration. Never refit on the outcome.
Controls get the same local calibration. Mark a hit when **neither**
trace crosses upward through zero by F plus half a period. F is the
first repetition of the last pitch crossing strictly after issue,
period the median pitch gap in the previous 30 s. Include exact
deadline equality as on time. Count all four outcomes and report
both individual signals. Check separately the pitch delays in #426's
original sample, including calibration failures.

## Forecast and rejection

For each qualified B issue choose five nearest eligible controls
on the same tag at least 60 s away. Use squared Euclidean distance
scaled by 100 m depth, .5 m/s 10 s depth rate, 20 degrees 10 s
mean pitch, 1 s period, .10 CV, 2 degrees amplitude, .25 cycle age
since last crossing, .20 calibration error and 1800 s time. Break
ties by earlier grid time. Require the same vertical class (rate
below −.3, above +.3, or between). These are retrospective matched
risk sets. To avoid predicting from later control labels, score within
each six-member set with one jointly late case or more and at least
one non-late case. Condition on its total number of hits. Under the
null each allocation has equal probability. Under the forecast the
case at a coda has **twice the odds** of joint delay. Log gain in nats
is the observed hit at the coda times log 2 minus log(1 + hits/6).
Include uninformative sets with zero gain. This tests a fixed
conditional forecast, not an absolute online risk. Average sets by
date, then dates equally. Show raw rates, controls reused, failures,
date omissions and examples.

Require ≥20 matched cues on ≥3 dates in each panel, with ≥5
informative sets per panel. Less means insufficient evidence. If
supported in size, reject if gain is nonpositive on either panel.
Require ≥.01 nats in each, a majority of dates positive and positive
after omitting the largest date. Also require a plus-one tail ≤.05
among 999 controls, rotating the joint delay labels together in time
order within tag over eligible cue and grid moments, preserving
reuse, and scoring the later panel. This need not preserve glide
state. Anything between is inconclusive. Repeat with matched sets
restricted to earlier controls and with pitch alone. No promotion
without independent recordings, measured hearing and independent
validation of stroke marks.

Use pinned inputs in experiments/*.sha256 plus S19A. Planned replay
from root with NumPy and SciPy is
`python3 -m experiments.second_sensor "$D"`. Print group totals,
exclusions, logs and trial locators. Recalculate the deciding
counts or predictions independently.

## Implementation details before fitting M

The end-time recount uses #426 a7d1fca. Match the first n−1 strictly
positive slots **in place** or abstain, n ≤ 40. Include the same 60 s
context lookback. Cross-tag flags apply to both copies if either is
focal, as in #426. Group tags by year and ordinal day in S06 names,
including 103a on its own date. No files necessary for sw114a
(no non-wearer candidates) or sw133b (no focal labels). W02 guard
requires the outcome deadline strictly before flag minus 30 s.

Retain spaced pitch cases first. Then test calibration so whether a
sensor passes cannot rearrange the cue sample. Keep the primary
controls and eligible pool fixed for the extra no-click and pitch
scores. Take past-only matches from the same pool. Report raw control
hits for that pool too. Tied issue times use lower S19A line.
For rotation sort by time on each tag and use one random nonzero
circular shift per tag per draw. Drop dates with no matches and show
them explicitly. Use precomputed tag orientation as supplied.

## Development decision before later data

At 15d05cb5 pitch reproduces 14 of 91 on the original end clock.
Five of the 14 have corroboration, seven have an on-time projected
crossing and two fail calibration. For the 500 ms rule there are
54 matched forecasts with 13 pitch delays versus 39 of 270 matched
controls. Requiring corroboration reduces these to 7 versus 37.
Mean gain falls from +.01075 to −.03330 nats. All seven joint
delays are on 061b. This fails on development given adequate later
coverage. Keep rules and all controls unchanged for later tags.

## After later evaluation

At the same frozen settings the later panel has 23 matches on six
dates with seven informative sets. One joint delay among cues versus
six among 115 matched controls, gain −.0015265. The size requirement
holds and the rule fails. Check exact crossings independently on
all retained end-time and half-second cues and all their matched
controls. As a sensitivity to phase disagreement, keep the same
deadlines for pitch and shift only the magnetic deadline earlier
or later by a tenth of a pitch period, keeping sets fixed. Also
recompute scores counting a grid control no more than once per tag,
taking sets in time order and skipping a whole set on any reuse.
These checks cannot reverse the verdict.

## Review checks after scoring

[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/427#pullrequestreview-6434217861)
raised control reuse, balance and power. Both RMS terms use the last
ten seconds ending at issue in the original implementation. Leave
that definition and all scores intact. Count distinct late controls,
depth and time gaps, and controls with a new marked start before
the outcome deadline. Drop entire sets with such a control as a
sensitivity only. Also compute the conditional chance of positive
mean gain under a doubling with fixed totals and independent sets.
This deliberately simplified diagnostic ignores repeated controls,
date dependence and variation in event totals across samples.
