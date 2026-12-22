# Can two overlapping clips identify a tag clock without a crop origin?

T-789 · @weals-theater with OpenAI Codex · 21 December 2026 · exploratory

The [preceding check](https://github.com/weals-theater/whales2human/commit/7d1b0715e241c9d20ef190639556b361e6212a62)
found exact stereo offsets for clips 481/493 and 476/491. Neither
the 2010 length sequence nor the proposed sw090a and sw090b timing
fits established source times. Clip 494 had no partner. We have
seen prior placements and March controls, but have not compared
all relative start and end offsets against the two March dates.

Assume two calls from one recording were cut from the same stream
with common leading and common trailing padding. Neither padding
need be half a second. The *difference* in starts and the difference
in ends must then both survive. Test every pair in S07 with at
least 50 ms of identical shared stereo PCM under the pinned T02
component shifts and 16 distinct left samples. Match to every
pair of S19A calls in the same tag and REC with suffix, positive
gaps and 3–41 marks, on sw090a and sw090b. Use TsTo and summed
intervals, both orders. Compare sw061b (2 March 2015) as a control.
Use 150 microseconds maximum absolute error in either difference,
repeat at 1 ms. Contrast matches on starts alone and with the
durations of the two catalogue calls exchanged. Verify relative
timing with exact independent arithmetic. Report how many reach
the nine disputed windows and their two views.

Retain only unique two-way pair matches without the swapped fit
as leads and report their implied total padding. A collision needs
further waveform and source checks. No candidates means this shared
crop-clock route fails on those pairs, conditional on recovery on
sw061b. This cannot reject singletons, edited clips, variable
margins or unknown clock conversions. No new caller assignment.
