# One, two or three contributing files from six clicks without a caller template?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

[T-2163](../../theories/current/id-blindpartition.md) supplied two
tracks. [T-2912](https://github.com/DenisSergeevitch/whales2human/pull/2912)
used the target first clicks for calibration. [#2920](https://github.com/DenisSergeevitch/whales2human/pull/2920)
exposed a count shortcut. Keep exactly six shuffled clicks, unit energy
each, and give no target templates, timing or labels. Is the shape
of the distance distribution more informative than its mean? The
same recording chain or two paths of one animal can also leave a
file signature. Field counts need independently monitored callers.

Reused [S07](../../SOURCES.md#s07-wham-clips) /
[S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) patches from all
20 previously inspected Raven file pairs. Use the fixed [T-2909 engine](https://github.com/eugeneasib/whales2human/blob/3971cb902df660d4d80972fa3efb4c1eb011162b/experiments/mixed-coda-edges/engine.py)
with SHA-256 2056f6dd12700c0acca8d132eaf937d0216b800259f7c3667491d224fbef24f9.
Take 48 kHz stereo, rounded samples at automatic End Time minus .010 s.
Sort, require six or more, ≥384 samples apart, nonzero symmetric-Hann
windows from 192 samples before to 192 after (end excluded), all
inside clip. Normalize jointly across both channels to unit L2. Nine
lexical filenames qualify. No biological date or individual split
possible. New mixtures, familiar component pool.

## Masking

A second agent holds one unsigned 32-bit seed, SHA-256 of decimal
digits plus LF 407582bf5d76b72d2adb58c52de142a1615421ea0491d75ed9fc3e29e8d44431.
Commit programs before generation. With NumPy default_rng(seed), for
each lexical triple of files in combinations order, use permutation(3)
to assign A, B, C. In order make five scenes contributing (6,0,0),
(3,3,0), (2,2,2), (5,1,0), (3,2,1) clicks. For each nonempty file use
choice(n,k,replace=False) over all patches, concatenate and permute
the six. Finally permute all scenes once. Store patches and only the
six remaining training IDs per example. Fit without any file of the
held triple. Infer per example without pooling guesses within triples.
Commit predictions before unmasking, release seed afterwards.

## Frozen fit

At the end of each six-click window, take the real FFT of each patch
per channel and pool squared magnitudes over both channels and groups
of eight adjacent bins from bin 24 through 143 inclusive (3 to below
18 kHz). Take square roots then L2 normalize the 15-vector, leave
zero unchanged. Compute all 15 squared Euclidean distances between
clicks. Primary features: these distances sorted ascending, then for
k=2 and k=3 the minimum over all k click medoids of the mean distance
to the nearest medoid. Rival: the mean of the 15 distances only.
No amplitude, timing, filename or knowledge of trial balance in the
predictor.

For each training set of six files start default_rng(47025) anew.
For k in 1,2,3 in order, for each lexical k-subset of training files
make 20 windows. In file order choose 6/k patches without replacement
per file, independently for each draw. Use all draws with equal
weight. For each model center and scale columns by training mean and
population SD (one if zero). Subtract each class mean to obtain residual
matrix R. Classify by nearest standardized class mean using inverse
of R'R/n + 0.1 I as metric, n total training windows, equal priors,
smaller class breaks a tie. No abstentions. No real mixtures in fitting.

Primary: first three panel types, 84 scenes each. Report 3x3 confusion,
accuracy, paired wins and losses vs rival, errors, omissions of each
held file including unused positions, no refitting. Require better than
both one third and rival pooled and on every deletion. Otherwise reject
stable gain. Single-file overcounts are false splits. Separately score
the two singleton-contributor panels, compare recall to balanced
versions within count. Clip reuse forbids trial-level inference.
No evidence of the number of animals in a wild conversation follows.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
