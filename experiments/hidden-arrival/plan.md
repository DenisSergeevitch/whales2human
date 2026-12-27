# Can spacing predict the other recorder's arrival time?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

## Distinguishing prediction

Links in a published table are partly selected by timing. After holding
those links fixed, can the measured pulse spacing on just one recorder
bring a prediction of the continuous lag closer than estimates based on
the most recent series, a regular alternation or smooth drift? Do not
call an earlier series the same animal just because the lag is similar.
This uses no Focal or Whale fields, no inferred identities, no silence
observations and no behavioral forecast. The two focal bouts remain
anonymous examples. Dates in the table have all been studied.

## Related checks

* [#3277](https://github.com/DenisSergeevitch/whales2human/pull/3277)
  contrasts IPI with latest readable putative place from thresholded
  lag relative to a ten-minute local median. 18/28 overlapping pairs
  got the same place. The original design had no cases at its first
  thresholds, and after revision 20 in floating point or 23 exactly.
* [#1940](https://github.com/DenisSergeevitch/whales2human/pull/1940)
  compares pulse-based wearer signatures with relative order, 73/77
  agreements on 1 April, but 15/23 on 31 March. Only 1/73 on 1 April
  exceeds #81's movement allowance. [#395](https://github.com/DenisSergeevitch/whales2human/pull/395)
  had no separation >2 ms within 10 seconds in 37 of 41 excerpts.
* [#3259](https://github.com/DenisSergeevitch/whales2human/pull/3259)
  fits a line from other excerpts and compares side to wearer credit.
  28/29 agree with their whole excerpt's side. [#596](https://github.com/DenisSergeevitch/whales2human/pull/596)
  reruns clock fit on earlier matches for another tag's depth sample.
  On 31 March the matched lag drifts by about 159 ms across the day.
* [#3004](https://github.com/DenisSergeevitch/whales2human/pull/3004)
  interpolates the middle lag in completed reciprocal triples.
  [#759](https://github.com/DenisSergeevitch/whales2human/pull/759)
  compares opposing and shared delay slopes within overlap.
  [#1214](https://github.com/DenisSergeevitch/whales2human/pull/1214)
  uses four previous starts to recover links. [#3302](https://github.com/DenisSergeevitch/whales2human/pull/3302)
  reports the completed quartets' alternating-lag gaps.
  [#3321](https://github.com/DenisSergeevitch/whales2human/pull/3321)
  predicts the other recorder's pulse spacing. [#3327](https://github.com/DenisSergeevitch/whales2human/pull/3327)
  checks one within-click shared-mark model. Local coupling is open.
* [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  selected links by requiring at least three and 60% of the shorter
  series within 5 ms of a common shift no more than 0.2 s from a clock
  line. The clock can use the future. This is a *conditional* prediction
  under known links, with no claim to validate the links or perform online matching.

## Eligibility and timing

Use the [same files and hashes](https://github.com/weals-theater/whales2human/blob/5b57525f468d0ce518af9c45d9c703dc1aa7cc68/experiments/pulse-anchor/README.md).
Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment) at
aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93, paired by @lemonleks
[#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
at 986269cf39559b823b2d07670f07982158bcd7b7. Header line 1. All
S19A links including partial links. Require endpoints unique within
the tag pair. Dates sw119 2014-04-29, sw078 2015-03-19, sw090
2015-03-31, sw091 2015-04-01, sw133 2016-05-12. Group by date and
**both** (Tag, REC, Bout) triples. Use catalogue orientation and
reverse it separately. Call predictor A and masked tag B in each
orientation. S01 overlaps these data. No tuning across dates.

Given the catalogue links and block membership, fill a missing B
onset after A's last click. Hide current and later B measurements.
Check by perturbing the hidden times, keeping catalogue membership
fixed. Uncertain drift and multiple sound paths remain rivals.

* On A use TsTo in seconds and nClicks. Require at least three clicks
  and all n−1 earlier gaps positive and finite. End = start + their
  sum. Require at least three finite IPI values among positions 1 to n
  above 2.72 ms except 65535, round each half up to ticks of 1/120 ms
  and take the median. Use median gap between clicks for rhythm.
  No screening on B's values, duration, lag or supplied role.
* Order by A start then line. For each target, take the four latest
  eligible starts at most 30 s earlier by onset, ending strictly
  before the target start on A, in the same block. Filter before
  taking four. Abstain with fewer or tied training start times.
  Earlier B starts are available by this rule. Check actual completion
  on B after scoring.
* Response in ms is 1000 times B TsTo minus A TsTo. Predicting this
  or B onset gives identical errors. Estimate a common slope from
  the median of the six pairwise slopes of lag against A onset seconds
  among the four. Translate each earlier lag by this slope times
  elapsed time to target. Thus adding a linear clock trend to lags
  with fixed A times must not change errors. Also run without trend.
* Predict the translated lag of the row with closest A median IPI.
  Compare with nearest A median gap, each of the four recency ranks
  on its own, and the median of the four translated lags. Use most
  recent to settle all feature distance ties. Never clip.

## Controls and decision

Primary blocks need at least two scored targets. Cycle the sequence
of IPI-chosen recency indices by every nonzero shift within each block
then select that candidate from each target's own four translated
lags. Average absolute errors over shifts, including repeated patterns.
This retrospective control preserves how often the rule picks a
given recency, disrupting where. Report separately all targets vs
the six nonrotated rivals even if a block has only one target.

For each direction use mean absolute error within each date over
eligible targets then equal dates. Require at least three dates each
with at least five primary targets in both directions. Include all
dates with any primary score in the respective means. Retain spacing
only if it beats **each** rival and rotation overall and after each
individual date deletion, and beats recency one and rotation each
on a strict majority of dates. Require both directions. Treat
differences rounded to zero at nine decimal places in ms as ties.
Otherwise retire the rule here or call coverage insufficient.
Show results around 2092–2095/2377–2380, 2173–2176/2460–2463,
2184/2471 and 2193 with its partner. No clickwise inference.

Repeat primary comparisons separately without slope, dropping
opportunities whose four training series do not all end strictly
before target onset on B, excluding from A any series with
a click within 1 ms inclusive of a different series on that tag
over the deployment, dropping IPI1 before taking medians (still
three valid readings), requiring global endpoint uniqueness, and
excluding all of 31 March. Rebuild histories except in the check
on B completion. Recalculate rotation support after each change.

## Sensitivity to an imposed link

On the primary design independently in each direction use Python
Random seed 33271 reset per direction. For each of 20,000 draws
rotate choices left by one uniform amount per block including zero,
in sorted (ISO date, A tag, REC, Bout, B tag, REC, Bout) string order.
Keep candidates, nonspacing predictors, masks and histories fixed.
At strengths h = 0, .25, .50 and 1 use the same rotations and replace
each target by its observed value plus h times (the newly chosen
forecast minus the median-of-four lag forecast). Rescore the new
choices against all controls including all nonidentity shifts of
these choices. Count full passes per direction. This conditions on
seen histories. No later forecast inherits synthetic errors. It is
neither a model of whales nor a p-value. Independently reproduce
the main observed scores. Stop after these checks. No tuning on
the new outcomes.
