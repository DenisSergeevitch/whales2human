# Which performance changes survive removal of constant levels?

Follow-up after [the endpoint challenge](cross-phase-edge.md). The second implementation reported stronger late pairing after demeaning but little recovery under one-to-one global matching. It also reported broad overlap in reciprocal ranks, large offsets, and instability of the onset phase rule after mean removal. [#811](https://github.com/DenisSergeevitch/whales2human/pull/811) used shorter tapered snippets. The [May detector](may-deadline-plan.md#detector-failure-and-correction-before-retry) already needed level removal. We have seen those results.

A 240-sample constant in a 256-point transform contributes (1−q^240)/(1−q) times that constant for q = exp(−2πik/256). It vanishes exactly for k divisible by 16 in bins 9 to 68. Four bins of 60 are thus immune. This does not say that the offset dominates the remaining bins.

For each of our three opening rules and for late power in [#766](../theories/failed/audio-index.md), compare the original setting with the following.

1. Subtract the cut mean before padding.
2. Subtract one offset per recording. Take the median of 4 ms means from five cuts 24 to 4 ms before the fourth mark of each eligible linked series. This uses later marks for diagnosis only.
3. Apply a symmetric Hann taper with and without removing cut means first.
4. Use the unpadded 240-point transform, bins 8 through 64 inclusive (2 to 16 kHz), with 1,920 delay points. Both the bins and the phase grid change.

List exact successes and changes of success by call. Stress the onset method by adding or subtracting the estimated constant in each tag separately or together, with no numerical clipping. These are mathematical perturbations. They leave the centered physical signal unchanged. Ask how often correct assignments disappear even though no time, gain or noise changes. Keep the two excerpts separate. Verify exact invariance of unpadded and mean-removed scores to adding offsets. The phase-only zero-bin convention needs a numerical check.

Separately, repeat the fourth-mark pairing controls for these preparations. Give the best one-to-one assignment, all optima to roundoff or a positive separation from second best, using exact optimization. Test whether a large count of successful paired swaps implies recovery of the original labels. Use an algebraic example and verify on small cases by enumeration. Do not select any of the transformations as a new primary hypothesis. Both recordings are from a single date.
