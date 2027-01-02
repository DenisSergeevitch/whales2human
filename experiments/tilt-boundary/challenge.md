# Challenge after the interleaved comparison

The initial script used an inclusive 1e-9 tolerance on lag and ratio
thresholds (and no tolerance on sample rounding, level or collision).
S07 uses the component root's rounded nominal frame origin plus each
aligned offset, converted to seconds rounded to ten decimals. Keep these
decisions. Check a strict no-tolerance count and flag any difference.

There were 155, 211 and 186 interleaved targets in primary May, Remote
and stereo. All 186 stereo rivals have the opposite Focal flag. Only seven
pass level matching in that comparison. Treat that subset as insufficient
for generalization even if the aggregate gain is positive. No new archive.

1. Could a fixed frequency response coupled to a varying source spectrum
   induce locality of the stereo statistic? Replay the exact T-3208 sample
   using its published scorer and remeasure all original and interleaved
   triples. Compare (a) the ratio of summed band powers, (b) mean per-bin
   channel gain in dB in the high band minus the corresponding mean in
   the low band, on the same 500 Hz bins, and (c) a synthetic second
   channel, holding its per-bin gain fixed at the median across usable
   marks from all other RECs. Apply that median gain to the first channel
   powers before summing. This retrospective surrogate shares actual
   input spectra and a constant frequency response. It is not a prediction
   or a full propagation/noise model. Abort on zero bin powers. The
   per-bin statistic cancels a fixed multiplicative response in this
   power model. Check cancellation numerically. Use T-3208's 0.5 dB
   threshold and positive gains after each REC omission for its original
   836 targets. Also run on its 811 same-Focal donor cases. Preserve all
   exclusions, comparisons and labels. No refitting by outcomes.
2. Reconstruct every primary locator and error directly from underlying
   samples and independent transforms. Check all dispositions against the
   reader, recount both interleaving and separate-series choices. Report
   each archive's worst reversal. On the same primary triples compare
   choosing the donor closest to the target in total level alone with
   choosing by spectral tilt. Report both wrong and discordant cases.
   As a control for distant recordings, remove CETI22-027 and then the
   whole CETI23-2xx block. These are file proxies only. In May report
   each date and alternate view. Check chronological collision screening
   with samples at both sensor channels where available.
