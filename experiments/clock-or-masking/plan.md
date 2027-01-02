# Does one sample of channel skew hurt grouping before peaks disappear?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

In [#2909](https://github.com/DenisSergeevitch/whales2human/pull/2909)
1,158/1,209 planted clicks were found but only 43/182 stereo spans.
Does a one-sample clock error after calibration cost additional
correct spans while leaving most peaks intact? Loss of peaks through
masking is the rival. These are the same spent constructed interruptions,
with extra corruptions. A field test requires measured clock changes
and independently labelled weak sources.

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

Use #2909 engine SHA-256 2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9.
All 91 lexical pairs at nearest-integer half A duration offset and
unit gain unless specified. Hold training templates clean except
for mono (channel one duplicated in both templates and mixtures).
Each perturbation below is separate, evaluated on the original labels.
Delays shift right with zeros, no wrap. Use NumPy default_rng(42025).
For each pair draw one standard normal stereo array with the exact mix
shape in row-major order, use it for both noise levels. Set noise
standard deviation to clean whole-stream RMS times 10^(-SNR/20).
Compare clean to 10 and 0 dB, B gains .25 and .0625 (spreading proxy,
no actual range estimate), mono, channel two delayed by 1 or 4 samples,
B's second patch removed by subtracting the calibrated unit patch at
its original index (keep first/last, require ≥3 marks), and adding a
delayed half-amplitude copy of the whole stream at 288 or 1440 samples.
5 ms is the center tolerance. The repeats bracket the 18 ms exclusion.
Keep stream length unchanged.

Count peaks, source-free matches (greedy chronological 240-sample
matching, skip earlier if too far), output spans, correct spans, both
correct, lost and gained vs clean, and micro F1 = twice correct over
182 plus proposed. Retain abstentions in denominator. Compare stereo
to magnitude on each panel. Primary: require a net loss of stereo hits
with 1 sample skew and ≥99% of clean matched count both pooled and
after dropping each clip. Otherwise no robust earlier failure.
Also measure how many clean successes survive every stress for that
same file and pair. No suggested field operating point without stable
recovery on these easy mixtures. Geography and different populations
cannot be simulated with a gain change.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
