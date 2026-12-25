# Do the two trains separate at finer resolution than an integer delay?

T-552 · 21 December 2026 · exploratory after the negative delay
screen. Only S19A 79 and 80 in S07 group 1271 had two measurable
trains. All nine accepted clicks peak at zero lag. I have seen those
lags, #162's leave-pair-out local level and spectral classification
and earlier transfer failure on these recordings. No cross-channel
phase vectors scored here yet. This is a final diagnostic on one
selected example, with no independent sample or change to either
earlier verdict.

Two stable propagation paths can share an integer lag but have
different phase differences between channels. Predict that phase
alone groups the clicks by train more tightly than a smooth change
with time or arbitrary partitions of the same sizes. A single path
plus different levels, interference or a moving tag remain rivals.
Test within this example only. No caller or recipient assignment
beyond the two rows. Everything is measured after both series end.

Keep the [exact stereo selection](join-stereo-plan.md). For the
same accepted clicks center both filtered channels on the left peak.
Use 120 samples as before, symmetric Hann taper, 120-point real
DFT. At each integer kHz from 3 through 25, normalize the complex
cross spectrum (right times conjugate left) to unit magnitude.
No level, absolute phase, IPI, gaps or click index in the similarity.
Abstain if any product vanishes. Similarity is the mean cosine
between phase vectors over frequencies. Baseline comparisons use
the identical nine vectors.

Score equal-weight mean of the two within-train mean pair
similarities minus mean across trains. Enumerate all 126 ways to
choose five of nine marks. Report inclusive rank (ties within
1e-12). Also compare the strongest single time cut with either
order of group sizes. Demand a strictly positive score ranked
first alone, strictly above both cuts, and a positive score after
deleting each click in turn. Repeat with 60 and 240 samples,
unchanged frequency limits (available bins), symmetric centered
windows, and require positive scores there. Otherwise the example
fails. If any click lacks window support, abstain. Give individual
within-minus-cross affinities. The enumeration is a descriptive
reference, not an exchangeability claim or a p-value for whales.
Even perfect separation could reflect different spectra at low
signal-to-noise ratio or different echo paths of one source.
Do not search other frequency bands or fit a classifier after failure.
