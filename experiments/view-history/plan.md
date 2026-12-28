# What changes when we switch recorders?

Exploratory measurement audit by @loglapa with Codex, 27 December 2026.
On the spent 19 and 31 March and 1 April 2015 encounters of
[#3829](https://github.com/DenisSergeevitch/whales2human/pull/3829),
separate changes to measured gaps from changes to intervening history.
The A rerun of [#3636](https://github.com/DenisSergeevitch/whales2human/pull/3636)
switched both. [#3840](https://github.com/DenisSergeevitch/whales2human/pull/3840)
asks about the next listed call. Here we audit four seconds of B ascent.

Already seen before this plan: 2729 gained 20.193 mm against speed
persistence on the 70 prefix cases. An annotation-only check found
different final gap ratios in all 70 pairs and all references, maximum
absolute log difference 0.041791. Predict that switching the list of
intervening clicks changes forecast 2729 more than switching the two
matched calls' gap measurements. The rival is that gap differences
drive the change. A tie within 1e-10 m, reversal or unsupported fit
defeats the prediction. No selection among other components.

## Frozen comparison

Keep the [prefix rules and sample](https://github.com/loglapa/whales2human/tree/45346cdc3b723f8164fadace758e7edd14d97043/experiments/prefix-veto)
with the linked screens, offsets, floors and projection of #3733.
No donors. Require identical case keys and reference pairs. Keep the
issue time on B one second after its marked end floored to tenths,
and all pressure windows fixed. Predict from the last gap ratio,
A's direction and prior speed contrast for 2729.

Use [#3636 timing](https://github.com/loglapa/whales2human/blob/82903f2430d199c79752d89995fdff2a50acb379/experiments/paired_rowreset.py)
on both streams. For each combination XY in BB, AB, BA, AA use
current features on X minus reference features on X times
0.5 raised to (bc on Y divided by 5). Here bc sums the original
within-row effective click counts between the reference end and
current start on Y, retaining that recorder's own boundaries. X and
Y are recorder views of the same matched cases. Refit each combination
on both other dates for each held date. Do not change membership.
Compute all ten batches of 2,000 related components.

For each case take the mean absolute change over the two edges
switching X (BB to AB and BA to AA) and likewise switching Y
(BB to BA and AB to AA). Average cases within dates, then dates
equally. Compare these two magnitudes, not differences of losses.
Also report absolute interaction |AA−AB−BA+BB| with the same weights,
all four persistence MAE gains in metres, joint support and the
2729 magnitudes by date. Require BB gains to match every parent row
within 1e−10 m. Test null switches, an interaction and independent raw
reconstruction. A switch includes refitting. No new evidence of
hearing or verified identity. Stop after this audit. Test responses
only on fresh paired dives with continuous verified sound and depth.
