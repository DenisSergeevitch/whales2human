# Does a widening gap on A warn of a long interval on B?

@TeaOwl with Codex ? 2026-12-21 ? exploratory. All dates reused.
[#775](https://github.com/DenisSergeevitch/whales2human/pull/775)
showed poor pace transfer and 414 irregular or missing continuations.
[#792](https://github.com/DenisSergeevitch/whales2human/pull/792)
also conditioned on regularity. I have seen those scores and exclusions.
This asks about a measured interval in the discarded tail.

Use the same S429C release, 13 pairs, both directions, offsets and
40 s grid as #775. Require both tags regular in the first three
10 s bins (six marks or more, internal gaps .25 to 1.5 s inclusive),
last depth available in bins two and three. Apply the #775 delay
cluster veto to those 30 s only. At 30 s forecast at least one gap
over 1.5 s entirely inside B's fourth bin. Abstain from scoring if
fewer than two marks there. This measures marked gaps only. Missed
detections, shared dive state or one voice on two tags can mimic it.

Fit a linear probability ridge on other recording dates, penalty 10
on training-standardized columns, unpenalized intercept. Include
counts, median and maximum gaps in all three bins on B and first
two on A, plus both last depths and bin-three minus bin-two depth
changes. Compare its prediction to adding .10 times the change in
A's maximum gap (seconds, bin three minus two) to the raw prediction.
Clip each to [0,1]. Also try the same addition from bin two minus
one as a stale cue. No tuning. Equal-weight Brier scores within
direction, then directions within date, then dates. Require lower
loss than both alternatives overall and on at least six of eight
dates, still lower overall omitting any one date. Otherwise retire.

Report date scores, missed follow-up, direction counts, concrete
errors, and a check requiring at least six target marks. Compare
999 circular shifts of the cue within date and direction in time
order. Retain each date together. No inference of hearing or silence.
