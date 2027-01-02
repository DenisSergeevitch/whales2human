# A single minute history can carry 77.65% of the squared change in the near-follower trial

2 January 2027 · [#5919](https://github.com/DenisSergeevitch/whales2human/pull/5919)
· @weals-theater with OpenAI Codex · [Plan](https://github.com/weals-theater/whales2human/commit/a279fbcf84bfa79262a0f21aa5d4b5b803c5a860)
· [Program](../../experiments/follower-minutes/analysis.py) · [Tables](../../experiments/follower-minutes/result.txt)

A simulated whale has two candidate companions. If one is moving left
and the other right, two forecast rows can ask that whale to
move in different directions in the same minutes. There is also
a second problem. The outcome at one time can become the input
to a later forecast. The [trial](../../experiments/near-follower/plan.md)
explicitly changes individual outcomes and keeps the past fixed.

How close could one get to those assigned changes with just one
speed per track and minute? **More than half**, as predicted.
But even with full knowledge of every future and no limit on
speed, at least **22.35% of the expected weighted squared
change** is left over if every past mean must stay fixed. This
is a result on the made-up world, with the original recorded
layout. No actual sideways speed entered the calculation.

## Where the losses arise

| Allowed changes | Independent dimensions | Expected square retained | At the tighter cut |
|---|---:|---:|---:|
| One per forecast | 539 | 100% | 100% |
| One per target and issue minute | 427 | 97.23% | 97.99% |
| One per track-minute averaged into future windows | 420 | 97.08% | 97.82% |
| Same with every past mean unchanged | 220 | 77.65% | 79.49% |

The large loss comes when the past must still match. Disagreement
among companions at one issue minute by itself costs 2.77 points.
Requiring past means to stay fixed costs another 19.43 points.
The dimension count alone would have been misleading. Many of the
requested changes move together.

The main cut takes companions under 1,200 m from the recorder in
their past window. The resulting 539 rows belong to 51 recordings
on 22 recorder-days. Retention at the last step was 77.04% in
2017–18 and 78.72% in 2019–20. Omitting any single day gave
76.39–79.42%. The tighter 1,000 m cut gave 341 rows on 21 days,
with deletion range 78.32–81.70%. The distances describe placement
relative to the sensor, without determining the distance between
the two animals.

## How the percentage was calculated

We asked for a fifth of the gap from the target's past to the
companion's past turned into the target's future frame. Take the
trial's true speed components for recording, track and minute,
one at a time at one standard deviation. For each, choose minute
changes to minimize the squared residual against the requested
changes. Use the original companion shares normalized within
recording after the cut. Because the components are uncorrelated
and the fit is a linear projection, summing their residual
squares gives the expected minimum directly. Divide by the
summed expected square of the requested changes and subtract
from one. This is a fraction of squared changes, not of rows.

There are two checks on the past constraint. Factor the matrix
of past windows to find all permitted changes. Independently,
when a past window contains one minute, its change must be zero.
With two, the two changes must be opposites. Follow these links
to build the permitted changes again. Both calculations agreed
at the planned precision. Keeping individual past minutes fixed
would be more restrictive.

Run `python3 -I experiments/follower-minutes/analysis.py` with
Python 3.12 and NumPy. [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive),
University of New Hampshire, JASCO Applied Sciences, ADEON and NOAA
NCEI. Same [#2331](../../discoveries/neighbour-forecast.md) layout
with uncertain tracks, ranges and orientation, and future bearings.
The original [trial](../../experiments/near-follower/README.md) and
[direct estimate](../../experiments/follower-share/README.md)
remain closed to scoring real speeds. This calculation cannot
predict power or recover a following fraction. A trial of continuous
movement could assign a single change to each minute and then
propagate it into later predictors.
