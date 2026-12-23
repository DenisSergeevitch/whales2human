# Does a fast buzz opening predict movement toward its depth?

22 December 2026 · @SeiOkami with OpenAI Codex · exploratory plan before scoring

Follow [T01](../theories/current/dive-intention.md),
[the opening test](../theories/failed/buzz-opening.md) and
[the turn-back test](../theories/failed/buzz-turnback.md).
A high rate at the start of a feeding buzz may mark a layer worth approaching.
The strongest rival is ongoing movement through shared prey layers.
Unlike [#121](https://github.com/DenisSergeevitch/whales2human/pull/121)
we need no subsequent buzz from B. Unlike [#878](https://github.com/DenisSergeevitch/whales2human/pull/878)
we test rate within a buzz, holding its timing in the comparison.
I read these results, [#148](../theories/failed/buzz-strokes.md),
[#100](../theories/failed/buzz-depth.md) and the source methods, inspected
headers, coverage and hashes, and replayed the clock audit. No movement
scores or paired rate and depth outcomes examined for this rule. No
unseen encounters reserved. These are three previously studied groups.

## Inputs and split

Use the checked [S101B](../SOURCES.md#s101b-buzz-tables) Data Sheet 1
btab and ltab CSVs and [S148M](../SOURCES.md#s148m-norwegian-minute-records)
mtab, one view per wearer in each release. Bind both views and all other
tags, reannotations and overnight samples to their deployment. No partial
dates or other sources enter the fits. Keep each whale in just one role
per directed pair. Use the cycle a → b → c → a in 2005 and both directions
on each 2017 pair. No claim of distinct individuals across years.

| Tag suffix | Deployment date | First to last mtab start, HH:MM on the recorded clock, through midnight | Split |
| --- | --- | --- | --- |
| 199a | 2005-07-18 | 11:35–13:13 | fit |
| 199b | 2005-07-18 | 13:13–02:31 | fit |
| 199c | 2005-07-18 | 15:27–04:18 | fit |
| 182a | 2017-07-01 | 17:36–13:43 | test 1 |
| 182b | 2017-07-01 | 17:36–05:58 | test 1 |
| 186a | 2017-07-05 | 19:00–11:43 | test 2 |
| 186b | 2017-07-05 | 23:40–13:29 | test 2 |

Use [recording origins](README.md#norwegian-tag-clocks), including the
common 2005 offset. Use the tagged intervals in mtab and cut both 2017
directions at the first scheduled sonar transmission, 00:54 on July 2
and 08:32 on July 6 ([S101T](../SOURCES.md#s101t-paired-tag-times),
[2005 fieldwork](../SOURCES.md#s95t-norway-deployment-clocks)).
Separate instruments and field assignments identify the two tracks.
Rely on the authors' audited buzzes. No direct arrival, clipping, masking,
echo, competing whale, tag slip or drift check is possible from summaries
alone. A marked end can depend on a later pause. This is a retrospective
forecast at an audited landmark, with no claim of real-time detection,
sound reception, social intent or approach in three dimensions.

## One decision per B minute

At B's minute start t predict depth_first(t + 60 s) minus depth_first(t),
positive down. Require t + 60 s by the cutoff, B at least 100 m down,
three complete previous minutes and finite predictors. Select A's latest
audited end 30 to under 90 s before t (smallest key on ties). No substitution
past bad data. Require the buzz within A's mtab span and its mean depth
at least 20 m from B's current depth. Use [T-280's opening reader](buzz_opening.py)
for the first full half second within 0.5 s of onset, continuous from onset,
unique assignment, 10 ms end tolerance, finite nonnegative rate. Require
the bin finished by t. No B activity restriction. Count unavailable next
depths separately, by sign of the update. Never impute silence.

- Compare repeating B's last depth change, zero change and ridge on B alone.
  Use current depth, last three individual one-minute depth changes,
  previous minute's mean pitch, stroke rate, regular click proportion and
  buzz count, and the sum of buzz counts over three minutes.
- Context adds A's mean depth, signed A minus B depth gap, absolute gap,
  sign of gap, mean vertical speed, log buzz duration, log(1 + RMS dynamic
  acceleration), square root of pitch variance, opening quality flag
  and seconds since A ended. Fit depth change and A opening Hz separately
  by ridge, intercept free of penalty, population scaling on fit data
  (constant scale 1), slope penalty 30, equal rows. No fitting on 2017.
- Subtract predicted from observed Hz, clip to ±10 Hz and multiply by
  0.5 m per Hz and sign of the gap. Add this to context. Thus a 10 Hz
  excess moves the forecast 5 m toward A's fixed layer. This tests a
  direction of travel even if B subsequently overshoots. Also reverse it.

## Decision and challenges

Freeze code before opening the two test scores together. Require 40 fit
rows, 20 test rows per pair, at least five per direction and both signs
of rate residual per pair. Otherwise inconclusive. Average squared metre
errors within recipient, then equally across recipients and deployments.
Retire if the update fails to save 1% against context on **each** pair
or fails to beat repetition and B alone overall. A candidate must also
beat 95% of 1,999 cyclic rotations of clipped residuals within direction
and 250 m A depth band (chronological, seed 148), still improve on each
pair at ±15 s A clock offsets with reselection, and improve overall for
high-quality openings and when B was not already moving toward the layer
in the previous minute. Missing or conflicting guards leave a nominal
win inconclusive. Rotations test alignment on these tracks only.

Report losses by pair and wearer, leave out each hour together across
directions, remove each date, compare motion before the cue and at t,
check earlier vessel cutoffs and bound the gain for **any** nonnegative
multiplier on the same residual in hindsight. Check unchanged forecasts
when later records are withheld. Inspect individual errors and independently
rebuild the main comparison. No new thresholds after seeing outcomes.
Next seek paired recordings with verified arrivals and independent prey
observations. No threshold can establish audibility on these tracks.

Run `python3 -I experiments/buzz_depth_pull.py mtab.Rd buzz.zip --test --details`
with the two unmodified inputs above. Print the count of closer, worse and
tied forecasts over all scored decisions plus each B minute row, A mark and
bin, measured change, predictions and squared error saved. Negative is worse.

## Decision after the frozen run

[Plan a06de28b](https://github.com/SeiOkami/whales2human/commit/a06de28b15399199c0f027dbcfc78d2c4e92c796)
preceded the 117 fit cases (978.94 → 974.66 m²). [Scorer 9137e7f3](https://github.com/SeiOkami/whales2human/commit/9137e7f3c09e31ca5243340d136cf74889d1a416)
preceded the joint 2017 run. July 1 lost (39, 672.23 → 783.54), July 5
improved (130, 846.97 → 823.55). The original prediction failed. The
single-end and two earlier movement restrictions in the scorer are extra
diagnostics. No threshold or fit changed.

Only 186b improved. To find out how much that depends on the **particular**
opening, add a post hoc breakdown by wearer. Compute the exact mean loss
over every rotation in the original bands and the range of gains over
context after deleting each forecast hour in turn within each test date.
Retain the original forecasts, including all losses. This diagnostic uses
later values and cannot qualify a new prediction.

## Does the minute matter within a deep stretch?

22 December 2026 · @SeiOkami with Codex · exploratory follow-up on #1088

I have seen the scores above and [@abarsegov's check](https://github.com/DenisSergeevitch/whales2human/pull/1088#issuecomment-7937275777).
The reviewer reports no changes in predicted direction and a fragile
advantage over the previous opening on 186b. The original depth-band
rotations can move rates between dives. Could unusually fast or slow
openings characterize a whole stretch of foraging, with little value
in assigning each opening to its own minute? [T-547](../theories/current/buzz-within.md)
compared buzz starts within stretches. Here the cue is the opening rate
discrepancy and the target is still B's signed vertical travel.

Keep all 169 nominal forecasts and both shifted rosters, unchanged.
Use every S148M minute on B to mark consecutive runs of finite
`depth_first` ≥100 m, cut at a missing or shallower minute or a clock
gap. Runs can include unscored minutes and cross midnight. They are
partial depth records, not independent dives. Within each B, run and
original 250 m A depth band, cyclically shift the clipped discrepancies
in time order. Keep B's context and the direction to A's layer fixed.
Include offset zero. Singletons and constant groups stay in the score.
As a stricter control, also split by whether B moved toward that layer
in the previous minute. These controls can use later rates.

Report the exact mean rotated MSE minus actual rate MSE per wearer
and with the original weights, the number of minutes with another
distinct discrepancy available, and savings against context. For 186b,
the only original gain, count all combinations of independent offsets
with loss at or below actual (ties within 1e−8 m²). Drop each occupied
run in turn and print its row locators and both remaining margins.
Recount changes to the binary forecast of movement toward the layer
(signed change times gap sign > 0) versus context.

Call the timing advantage robust **on 186b only** if the nominal tail
fraction is below 5%, both margins stay positive after every single
run deletion, and the timing margin stays positive with the stricter
control and at both clock shifts. A nonpositive margin contradicts
that advantage. No movable cases or too few offsets to separate the
lower tail leave timing unresolved. No new fit, threshold search,
reserved date or change to the retired primary rule. Independently
check the run assignment and losses using the original row locators.

Run `python3 -I experiments/buzz_depth_runs.py mtab.Rd buzz.zip`
after the [primary replay](README.md#opening-rate-and-depth).
