# T-300 · Can a minute boundary choose which feeding order wins?

@TeaOwl with Codex · 26 December 2026 · exploratory timing audit
after [#3355](https://github.com/DenisSergeevitch/whales2human/pull/3355)
and [@lazarevtill's #300](../theories/failed/buzz-ffi.md).
In 2019 #3355's newer emphasis lost to the fraction and reversal.
The [earlier clock comparison](../theories/failed/buzz-blocks.md)
used other records. I know #300's July 2017 turn counts, forecast
results and timing ambiguity and have inspected plot extents,
vertex spacing, circle counts and archive metadata here. No new
encounters. S148M was unavailable for this run. Test whether the
direction of the order comparison survives an arbitrary minute
boundary using a plot-only forecast on both 2017 dates.

## Freeze inputs

Use S300F Appendix B pressure on the black trace only. Use #300's
panels 94/110 on 1 July and 132/148 on 5-6 July, both directions.
Relative seconds end at zero on the S101T first exposure convention
used in #300. Its checks against minute depths passed. Use only
the plotted pre-exposure stretch. Read the centres of blue buzz
circles in the depth panel, excluding the legend. Check against
S101B starts with the [#127 recording origins](../theories/failed/search-time.md#recording-origins).
Report nearest differences, counts within 3 s and worst cases.
Keep the primary plot timing fixed and repeat with S101B. A common
annotation can appear in both. A zero means no plotted start,
never evidence of silence. A and B are wearer records, with no
arrival, echo, source localization or reception claim.

At each integer second t on the overlapping black traces require
coverage from t-360 through t on A and from t-300 through t+60
on B. Never bridge a gap over 6.1 s. Use the last available vertex
at each boundary, first black value at ties. Apply #300's vertical
travel and turn rule unchanged including its predecision slowing
screen (report the earlier travel subset). Require at least 10 m
back from the next minute's extreme and at least 3 m back over
the last 15 seconds. Follow-up checks and labels are separate
from predictions. Keep the date together across midnight.

## Forecast

A's five binary flags cover [t-360,t-60) oldest first in minute
bins. Compare the fraction with the same fraction plus and minus
their dot product with (-2,-1,0,1,2)/6 as in #3355. Reversal
retains the exact number and absolute spacings of marked bins.
Use #300's penalized logistic fit (sum log loss plus twice sum
of squared slopes, intercept free) trained on the other date only.
For each common minute origin t modulo 60 refit using that grid
only. Predict turn log odds from B's current depth /500, signed
last and previous minute displacements /100, absolute versions
of both, absolute final 15 s share of the last minute displacement,
B's own five-minute marked fraction ending at t, absolute current
depth gap /500 and A's marked fraction. This holds shared activity,
relative depth and recent motion fixed. Add or subtract log(1.5)
times the order term, no other change. Shared prey and dive stage
can still drive both records.

## Decision and checks

Use natural log loss averaged within B, then date, then equally
over all 60 grids. Require both B directions scored and at least
one turn on each date at every grid. Otherwise report insufficient
coverage for the full comparison. The 60 grids are alternative
views, not trials. Predict #3355's direction survives: later costs
more than both fraction and reversal on every grid. Any tie or
loss of that ordering defeats invariance. Give ranges, counts
and individual examples of reversals, each date separately,
including the number of turns exposed to nonzero order. Compare
a common grid with independent origin choices by deployment
(all 3600 pairs of date losses, training on the opposite date's
own chosen grid). Also test A marks shifted by -3 and +3 s.
Check what remains if the earlier travel screen is required
for training and testing. No selected grid can promote a rule.
This can establish sensitivity on reused records, not lack of
an animal response.

Run python -m experiments.buzz_grid_origin PLOTS.pdf DATA.zip
--rows with S300F and S101B outside the repository. Check marks
and black paths with a second reader, reconstruct risk sets and
solve the forecast equations separately. Keep the scores and
any failures. No tuning.

## After seeing two winning origins

The proposed invariance failed at origins 0 and 51. Both also
won under the alternate PDF reader. The original reader initially
counted four legend symbols outside the scored windows in the
alignment check. Filtering them out by the horizontal panel limits
left every decision and score unchanged.

Check how many individual turns at each winning origin suffice to
remove the advantage over the fraction. Hold weights, test cases
and training fixed. Replace the order forecast by the fraction at
one turn at a time. Report those that remove the advantage, with
relative time, flags and contribution. For each, also report
whether the decision one second later qualifies and turns, with
its flag history if present. Inspect the preceding second too.
This is retrospective attribution, not model selection.
