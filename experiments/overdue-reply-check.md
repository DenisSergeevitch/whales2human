# T-48 · Development decision before opening the May scores

The [original test](overdue-reply-plan.md) is unchanged. At 5fc2cc9 there
were only three second-two repeats on 235 scored S01 opportunities
(2/116 missing, 1/119 entered). Leave-day-out Brier 0.0109941 → 0.0111008,
all three missed by both models. The standardized training slope is +0.0346641.
The median of all 957 within-excerpt gaps between successive role-2 starts
on the primary instruments is 4.2677 s. May clip lengths, counts, within-row
ordering and annotation bounds have been checked. No May repeat scores,
pulse checks or inter-call distributions viewed.

## Secondary test

One change in outcome: model the entire wait over the same time scale
as the eight-second history, without searching for a better binary cutoff.
From t+1 measure seconds until the next A start, capped at t+8 (seven seconds
at risk). An absent mark in a fully covered window scores seven. Require
coverage to t+8 for *both* short and long waits, including the same S01
excerpt-edge proxy to t+8. Use identical features, flags and folds. Ridge
on seconds, summed squared residuals plus five times squared standardized
slopes, free intercept. Clip predictions to [0,7]. Predict shorter waits
after a missing B start. Compare equal-date mean absolute error in seconds
and the same frozen-model rotation control. Report the uncapped-event subset
as a selection diagnostic. Same external dates as the original forecast.

With >=20 opportunities, >=5 per flag value overall and both values each day,
a nonnegative fitted flag slope, less than 0.10 s gain, or a loss on either
day defeats this secondary forecast. Otherwise require the original
sensitivity and rotation guards. Less support or failed guards means
inconclusive. This development-motivated extension cannot rescue the first test.

## Transfer checks

Show whether A was still clicking in the last 200 ms of the first second,
as well as the original B activity control. For positive pulse controls
separate cases with at least three available unmasked B clicks in-window
from all B starts. Compare level ratios and inspect suspected hidden replies
using independent peak times. For outcome quality report how many marked
repeats have three clicks in the sound above one quarter of the initiating
call's median peak, with ±2 ms tolerance and excluding marks within 3 ms
of B. This is a check on marked events only. The same predeclared 25–400 ms
triple rule tests unlabelled pulses. Record any disagreement. Use a second
implementation for both outcomes and scores before claiming a result.

## After the two transfer scores, before checking the intervening audio

At 4dd9de6 there were 5/40 repeats after no marked entry versus 0/28
after an entry. Brier 0.0601621 → 0.0601931. The capped wait lost
0.0419627 s. All five repeats came from 140b/25. The quarter-level
screen found 12/28 positive windows (4/6 with three unmasked B marks),
flagged 143a/3 cues 16 and 18 and supported only four of the five repeats.
The five cue/target row pairs and 2 s and 8 s tables are now known.

Check a narrower reading of the raw counts: did B stay unmarked all
the way to each repeat? Report the first subsequent B onset relative
to cue, forecast and repeat. Any intervening entry contradicts uninterrupted
absence in that example. Report same-role overlap and whether A was already
clicking after the one-second deadline. Inspect the sounds at these marks
and both flagged no-entry windows. Compare with local offsets away from
the marks. Do not change the planned events, models or score. This is
a retrospective timing and source audit, not a new prediction.

## Source challenge after inspecting the five pairs

Row 36 enters between rows 34 and 35. Four of the five pairs have
worksheet inter-pulse differences above 0.7 ms. These were noticed
after seeing the rows. Compare all five absolute differences with
those between consecutive focal marks on the same sheet no more than
eight seconds apart, and between successive non-focal marks outside
the five pairs there. Report the actual distribution, without an
identity cutoff. These are different arrival classes with uncertain
paths. Nearby focal marks are an imperfect reference for one animal.
An inter-pulse difference cannot identify a caller. No rescoring based
on this post hoc observation.

## Post hoc signal bound

The triple detector misses many labelled entries. In 143a/3 the
unmasked peaks also appear close to A's own pulses. Having seen the
five repeats' marked levels, test a more conservative, descriptive
bound on the *recording* without masking any samples. Check whether
the absolute maximum throughout the first second is below half the
preceding B median peak. Use the original quarter and eighth levels
too. Compare with every annotated positive window and with peaks
around actual B starts. Report repeat counts and repeat the bound
until 2 ms short of each repeat. No subthreshold response or weak
source can be excluded. Keep all previous results regardless.

For the intervening-entry check report median ±2 ms peaks at marked
onsets and at +15 ms local offsets, and distance to A marks of all
quarter-level candidate peaks in the two flagged windows.

## How surprising is five out of five?

After seeing that all five repeats were in a clip with 19/23 missing
flags, additionally enumerate all within-clip circular shifts for the
raw number of repeats with a missing flag. The other clips have no
repeats, so only the position of those 23 flags can affect this count.
Keep this descriptive comparison separate from the planned Brier test.
