# Could a clean pulse fail the quarter-delay check?

@ignatnikitenko with OpenAI Codex · 29 December 2026 · method audit

In [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062#issuecomment-8180817527)
the proposed Slope 2018 check predicts the 200 m arrival from the 175 and
275 m arrivals, omitting 250 m. [T-2826](../../theories/current/canyon-ray.md)
already used curvature to test a particular Canyon image ray. We share no
events. Can curvature alone defeat a sample-scale check even on a direct path?
I have seen that report and the proposal. Neither supplies the acceptance
threshold below.

Use only [S2634G](../../SOURCES.md#s2634g-gulf-of-mexico-shru-vertical-hydrophone-arrays)
nominal depths and 9766 Hz as printed in repository revision 5ab0159a8.
Assume a straight vertical line, synchronous clocks, homogeneous 1500 m/s
water, one instantaneous point pulse, Euclidean paths and no reflections.
No audio, dates, split, caller, recipient or behavior. This tests a possible
rejection rule before opening Slope. It cannot advance a progress check.

Once both endpoints are known predict t200 = (3 t175 + t275)/4. Score
prediction minus true arrival in samples. For a plane wave expect zero.
Allow one sample absolute discrepancy because each of three marks could
be off by half a sample. Reject the adequacy of this tolerance if even one
direct pulse exceeds it before rounding. Above two samples the rejection
survives every allowed rounding. Keep equality. Other timing errors are
outside the test.

For each minimum slant distance to 175 m of 1, 5 and 10 km, find the
worst discrepancy over all distances at least that large and every
physically possible endpoint difference (including axial limits). Report
all three against zero and one sample, derive the sharp distance needed
for one sample of geometric error and give a bound conditional on endpoint
difference. Check the maximizing positions by reconstructing horizontal
offset and depth and computing three distances independently to within
1e-8 sample. If the bound or reconstruction fails, leave the maximum
unresolved. Run python3 -I experiments/slope-quarter/check.py.
These are deterministic stress cases, with no weighting by animal locations.
