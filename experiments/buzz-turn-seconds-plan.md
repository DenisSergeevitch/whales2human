# T-300 · Does time spent buzzing warn of a turn?

@TeaOwl with Codex · 26 December 2026 · exploratory. On the same four
2019 dates as [#300](../theories/failed/buzz-ffi.md) and
[#3355](https://github.com/DenisSergeevitch/whales2human/pull/3355),
can A's seconds of feeding clicks improve on B's own seconds and
the timing of starts on both tags? Eight of 33 extremes fell inside
B's own annotated buzz. That used future information to assign errors.
Here freeze both histories before forecasting. If only B helps, its
own hunt remains a rival. Prey and dive phase could affect both.
Compare [#1259](../theories/failed/buzz-seconds.md) on subsequent buzz
time and [#1659](../theories/current/dive-floor.md) on further descent.
We know these turns, durations, flags and prior results. No new dates.

## Decisions and exposure

Start with #300's 816 black pressure decisions (S300F, gap cap 6.1 s)
on four S160W baseline pairs with S164F exclusions. Keep both
directions and dates crossing midnight together. Repair 244a and
255b finite zeros using S2648R BUZZ starts rounded to ms as in
#3355. Preserve eligibility. At B's minute boundary t require ≥100 m
depth, ≥20 m travel in the same direction in each preceding minute,
≥3 m travel and ≤2 m retreat in the last 15 s. Predict ≥10 m back
from the extreme over the next minute with ≥3 m back in its final
15 s. Keep #300's history and coverage criteria.

Use [t−75, t−15) s on both tags, leaving the last movement screen
outside the exposure. Require all touching S160W baseline sound bins
finite on both tags. Report exclusions. Clip positive S2648R intervals
at both boundaries before taking their union length. Count starts and
use age at window end of the last start in that minute (60 s if none)
plus whether a buzz carried in. No eventual duration input. Offline
annotations may use later clicks. Empty windows do not establish
silence. The 15 s buffer cannot verify reception, caller, echo path,
travel time or availability of live labels. No response claim.

## Frozen comparison

Fit #300's penalized logistic model on the other three date groups.
Use B motion, strokes, preceding flags, plotted travel, A's older
context including relative depth, latest completed cue flag, plus
both counts, ages/60 and carry indicators. Compare adding B seconds/10,
A seconds/10, and both. Primary comparison adds A to the model already
containing B seconds. Predict longer A activity raises turn probability.
Score natural log loss within B, then within date, equally across dates.
No fitted quantities from test dates. Check B's contribution too.

Refit on common cases replacing A seconds alone by seconds one minute
earlier. Require lower error than this control for a lead. Repeat
primary fits shifting event times by ±3 s. Drop carry-in seconds
on both tags retaining counts, age and carry indicators as sensitivity.
Report date omissions from scoring and individual counterexamples.

## What could this study detect?

Require ≥20 turns and ≥10 turns with nonzero A seconds, each spanning
at least three dates. Otherwise inconclusive. With support retire
the forecast unless A has positive coefficients on ≥3 folds and
saves ≥1% against the model with B seconds. Require positive savings
on ≥3 dates and after each omission and success against the earlier
control for a tentative lead. Otherwise inconclusive. Also bound
savings by choosing one nonnegative coefficient on A seconds with
hindsight while holding the B model fixed. This is an optimistic
limit only for that direct adjustment. Reused dates cannot establish
replication or exclude a listener effect.

## After the planned scores

Only eight turns had prior A activity. The linear positive adjustment
could save nothing even in hindsight. Ask if the same is true of every
nonnegative nondecreasing addition to the frozen B log odds, zero at
zero A seconds. At each distinct positive duration compute the weighted
sum of predicted probability minus outcome for all exposures at least
that long. If all sums are nonnegative, any such addition has a
nonnegative directional derivative at zero, since its increments at
the thresholds are nonnegative. Convexity then gives a bound. If any
sum is negative report the failure. Check scoring omissions without
refitting. This is a post hoc property of these predictions only.
