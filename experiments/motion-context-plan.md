# Does the right opening matter on another tag?

@weals-theater with OpenAI Codex · 21 December 2026 · exploratory

The [first-gap forecast](https://github.com/DenisSergeevitch/whales2human/pull/916)
gained 1.25% on 137 windows, with a date interval crossing zero.
The ratio interpretation failed. We know the original scores of
[all four open acceleration questions](https://github.com/weals-theater/whales2human/tree/aa0997dc77bf27d6026db6554f929beee4d34ee8/experiments/response-screen/tracks).
We have seen sensor coverage and some other studies of these tags,
but have not scored the following controls or alternate-tag outcomes.

Use T-916's S19A and S06 windows. At local other role A's fourth
mark predict six seconds of wearer acceleration, conditional on a
previous wearer opening P. Refit on original tags excluding the
entire test date. Test on original windows and separately on 106b,
114b, 119b, 078b, 078c, 090b, 091b and 100b. Apply the same rules
per tag, including the [release limits](convergence.py) less 30 s.
Keep tags with at least two retained windows for testing. These
extra views can share events and dates. No new encounters assumed.

Use positive slopes, the original timing and movement controls,
and add all four prior outcomes together. In row order, pair log A
first gap with maximum excursion over path (also control log P first
gap and log sum of A gaps two and three), negative absolute log ratio
of three-gap spans with return, log A third over second gap with cross,
and negative absolute log A third over first gap with revisit.
Use the original definitions and ridge 10, training scaling and free
intercept. Compare history, training median and the average loss for
every other cue on that test tag holding all history fixed. The latter
tests whether a date or tag tendency suffices. Repeat with only the
first retained opening per P in both training and testing.

Weight dates equally in MAE. Require 30 windows and five dates per
panel. Retire broad transfer for loss or tie against any control
or nonpositive mean slope in either supported full panel. Require
at least 1% over all controls with positive gains on every date
omission, positive lower 95% limits (9,999 resamples of scored
dates, seed 41916), and positive gains in both supported restricted
panels to advance. Otherwise open. Show misses and independently
check the calculation. Prior motion and tag rotation remain rivals.
No anatomical, source attribution or hearing inference.
