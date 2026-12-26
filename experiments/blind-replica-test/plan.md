# Can rejecting delayed replicas rescue both labelled edges on masked mixtures?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR audit

[T-2910](https://github.com/DenisSergeevitch/whales2human/pull/2910)
found that an injected 30 ms replica can destroy span recovery. Can
removing quieter near-copies improve file-labelled recognition without
erasing genuine second sequences? This is a masked technical challenge,
not the missing HEAR field test. All component clips and earlier
scores are familiar. No independent field key or verified whale tracks.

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

Use T-2909 engine SHA-256 2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9.
A second agent holds one randomly chosen unsigned 32-bit seed. With
NumPy default_rng(seed), for each lexical pair swap A and B on
integers(2)==1, draw offset integers(0,19201), gain choice([.5,1.]).
Three scenes per pair in order: clean, echo, single. Single keeps A
alone, same length and both reference templates. For echo and single
add a half-amplitude copy of the whole input at a fresh delay from
integers(1104,1777), zero fill, no wrap. All integer upper limits
exclusive. Each scene then gets a new standard_normal array times
its pre-noise RMS over samples and channels times 10^(−10/20).
Permute all 273 with one final permutation. Decoder sees only a
number, waveforms and isolated first templates. Templates include
the actual first patches, optimistic even on these mixtures.
Commit method and decoder before generation. Record predictions
and their digest on the branch before unmasking. Release seed and
generator for replay. No changes to the rule after unmasking.

Primary decoder uses the magnitude rule above **after** replica
rejection. For a peak p consider each earlier retained q with
p−q in [864,1920] samples. Compare raw stereo windows [−192,+192)
around q and around p shifted by each integer from −24 to +24.
Skip truncated and zero norms. Drop p if any shift gives L2 norm
ratio later/earlier in [.2,.8] and absolute normalized inner product
over both channels ≥.90. Process in time order. Retain original peak
times and labels. Compare unfiltered magnitude, unfiltered stereo,
and assigning every raw peak to A (the first file in time).

For each scene each nonempty direct file yields one true span.
A predicted span gets credit only for its own file and both edges
within 240 samples. Count all proposals, all misses including
abstentions, micro F1 = 2 hits/(proposals + true spans), joint successes
on two-file scenes and false B on singles. Also report boundary-only
hits by maximum one-to-one match ignoring file, ties favor same label.
Match retained peaks to direct centers in sorted order within 240
samples, skipping earlier unmatched items. Count echo-only centers
(no direct within 480 samples) with any retained peak within 240.
No inference of a true switch or an animal from a file. Report by
panel, every missed scene and pooled F1 differences after omitting all
scenes containing each clip, including as a decoy. Require F1 above
each rival pooled and on every omission, with no fewer hits on clean
than unfiltered magnitude, for a useful engineering gain. No biological
gate can pass here, regardless of the proposed 0.90 F1 target.
Separate independent geometry, blind boundaries and real changes
of caller on continuous recordings would distinguish a transfer.

Steward seed.txt SHA-256 before generation: d92f00ea59939836f2d468e69c8d8d0619f79a5e40ac08f51f3cafd32d3c320a.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
