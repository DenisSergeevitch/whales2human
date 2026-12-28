# Can tag rotation pick the wearer’s coda in a held-out recording block?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

One previously examined Dominica day 2015-03-02. Wearer label ATWOOD
(5586), sw061b only. [#914](../stereo-caller-label-plan.md) separates
directions using stereo and [#1474](https://github.com/DenisSergeevitch/whales2human/pull/1474)
relates them to orientation. Hide one REC block's labels. Ask which
member of a close pair fits a calibration on the *other* blocks.
The alternative is loudness or a fixed near-body delay. No generalization
across days here. REC counts and prior results are known. The target is
S19A's Focal flag, not a physically verified tag emission.

Use [S07 and S19A hashes](../stereo-caller-label.sha256) and Jacobs
[S06](../../SOURCES.md#s06-depth-and-posture) sw15_061bprh10.mat
SHA-256 3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861.
T-1632 attachment estimate [0,26738] s, keep full spans within
[60,26678]. No clock shift. In physical S19A lines 2–219 group REC
by first appearance then sort within REC by numeric Whale, then
line. Zip with ascending S07 1204–1422 skipping 1390. Require stereo
120 kHz, duration + 1 s within 2.5 samples. Reconstruct TsTo and
cumulative positive ICIs until first missing or nonpositive, at most
nClicks. Start in clip at .5 s. Use all sw061b reconstructed marks
as collision veto. No inference of silence outside listed marks.

Reimplement #914 lag. Fourth order 2–45 kHz Butterworth zero phase.
For each mark at nearest sample reject if the ±240 sample inclusive
search lacks 1200 further samples per side or another row has a
mark in [−3,+3) ms. Peak p is first maximum of summed absolute
filtered channels there. Reject if raw abs ≥.999 anywhere p±60 or
either filtered peak abs over p±3 ≤10 times that channel's median
absolute filtered sample. Hann window [p−60,p+60), per channel.
Use real FFT at length 240 and inverse at 240×32 on conjugate left
times right, multiply by 32. Max positive signed correlation divided
by windowed norms over ±40 μs, first lag on ties. Reject endpoints
or <.70. Require three accepted clicks. Use median lag and median
of summed absolute channel peaks at p as level.

Read motion at floor(10 TsTo). For A,M form a frame with columns
unit(A), unit(A cross M), and first cross second. Likewise Aw,Mw.
Predictor is element [0,1] of second frame times first transposed.
Skip invalid frames. For each withheld REC, fit unweighted least
squares with intercept on remaining REC medians of predictor and
lag among measured Focal=1.0 rows, at least five such rows per
training REC. Require ≥3 training blocks and variation. Baselines
are median of these lag medians and simply higher level.
No selection of training labels inside withheld REC.

Within each withheld REC take every measured focal/nonfocal (0.0)
pair with starts ≤1 s apart and lags >4 μs apart. The pair pool
assumes one of each. Pick lower absolute prediction error at each
candidate's own orientation. Half for ties. Report excluded counts,
per-block and pooled scores and equal-block means, omit one scoring
block from mean, plus greedy disjoint pairs sorted within block
by start difference then focal line then nonfocal line. Repeat
including all lag separations. Require ≥15 primary pairs and
≥3 test blocks, ≥80% equal-block correct and ≥.05 above both
baselines, positive gains on each omission, otherwise failed or
insufficient. Same-day calibration can use later blocks. Neighbouring
audio, inferred attachment, repeated rows and annotation cues limit
the interpretation. No blind diarization claim.

No listener, action, causal ordering or forecast horizon assigned. Previously studied encounters only. No reserved test set, independent replication or progress change. Base revision `da5ea16887bf82a157260ee8d5582ea6ca8b3151`.
