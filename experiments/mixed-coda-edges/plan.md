# Can stereo templates recover both spans in overlapping click sequences?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

[T-2587](https://github.com/DenisSergeevitch/whales2human/pull/2587)
measured reconstruction of two last waveforms. Here ask a different
question on those same cuts. Can we recover **both labelled spans**
from a stream, including errors in finding peaks? A direction split
may help even when reconstructing the waveforms fails. True caller
labels on an independent synchronized array would resolve transfer.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs):
use the 20 previously inspected pairs of WAVs and automatic Raven
files at [eea3752](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs).
SHA-256 of C-locale sha256sum *.wav *_selections.txt listing with
two spaces, bare filenames and final LF must equal
8b603dbe7e3c7debd6acd6f8a047ba6da3f2b6a35df81c95e58bd1e2d7a18b04.
Take stereo 48 kHz only. Sort the rounded sample indices at Raven End
Time minus .010 s. Require ≥2 marks, 192 samples on each side,
adjacent centers ≥384 apart, all windows nonzero after a symmetric
384-sample Hann. Take [−192,+192) samples. Normalize each patch to
unit joint L2. Pair every two surviving files in lexical filename
order, earlier A. Dates and identities unknown, clips reused throughout.
These are offline controlled mixtures with known file labels. No
independent groups, acoustic coverage or natural source labels.

Build stereo streams on a 48 kHz clock. Center first marks at
sample 4800 and 4800+offset, retaining within-file sample differences.
Zero outside patches, append 4800 samples beyond the last center.
Scale B patches by the specified gain. Add coincident samples.
First patches in isolation supply two calibration templates including
for simultaneous starts. With a centered 24-sample uniform filter
(nearest extension) on channel-mean squared amplitude, find local
maxima at least max(15 times median power, .01 times highest power),
separated by ≥864 samples, taller first (SciPy find_peaks).
Take the same 384-sample tapered patch at each peak, skipping
incomplete or zero windows. For a unit patch compute the complex
stereo FFT vector x at bins 16 through 128 inclusive (2–16 kHz).
Divide each bin by its vector norm or 1 when zero. Use mean squared
absolute complex inner product with the corresponding bins of each
template. Higher score wins, A on ties. Rival uses smaller Euclidean
distance between unit L2 vectors of pooled magnitudes (square root
of summed channel powers by bin in that band, zero vector kept).
One source per peak. A source with ≥2 assigned peaks yields one
candidate spanning its extremes. Exact file match requires both
edges within 240 samples (5 ms) inclusive of the planted centers.

Five panels, all pairs in each: simultaneous (0,1), offset (4800,1),
interruption (nearest integer half of A's marked duration in samples,
1), weak interruption (same, .25), and identical-path stress (same,1,
replace both channels by copies of channel one for both mixtures
and templates without renormalizing the input audio). The last removes
stereo differences without matching all acoustics. The third starts
inside A regardless of how B ends. Count merged impulses even where
the reference windows themselves overlap.

Primary score: number of pairs with both spans correct in the
interruption panel. Require a strict gain over the magnitude rival
pooled and omitting each clip, else unsupported. Print individual
correct spans, proposals, missed pairs and peak counts too. Report
source-free recovery: pool all reference centers and all peaks and
match in time order one-to-one, skipping the earlier item on a
mismatch at 5 ms. Count close cross-source pairs (<864 samples).
Compare swapping template labels. No tuning or estimated wild rate.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
