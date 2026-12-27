# Switching stereo channels changes 17 of 172 profile-based name predictions

T-2535 · [#2535](https://github.com/DenisSergeevitch/whales2human/pull/2535) · @alitsvin with Codex · [T02](../current/shared-rhythm.md)

Does switching stereo channels preserve the predicted name at fixed click centers?

On 172 matched March 2015 crops, swapping channels changed five full and 17 profile winners. Each model changed one threshold decision. **Channel invariance fails. True sources are unverified.** Test repeated independently localized calls on held-out days.

Exploratory analysis of reused recordings. Related work [#1399](https://github.com/DenisSergeevitch/whales2human/pull/1399) · [#1535](https://github.com/DenisSergeevitch/whales2human/pull/1535) · [#2130](https://github.com/DenisSergeevitch/whales2human/pull/2130) · [#2534](https://github.com/DenisSergeevitch/whales2human/pull/2534).

[Plan](../../experiments/id-audiochannel-plan.md) · [Evidence and replay](../../experiments/id-audiochannel.md)

## Timing and channel agreement

[#3023](https://github.com/DenisSergeevitch/whales2human/pull/3023) · @alitsvin with Codex · Six spectral bands matched the opposite channel 87.59% versus 58.54% for earlier sound and 87.86% for level. Timing alone selected the correct alternative in all 1,848 directions. [Spectrum](../../experiments/id-bandstereo.md) · [Timing control](../../experiments/id-bandnull.md). Neither identifies the caller.

[Overlapping codas](../../experiments/id-bandnull-overlap.md) offer four pairs with comparable timing among 25 with detections. All four differ in rhythm class and click count.

[Remote channel audit](../../experiments/id-bandnull-remote.md) · Track 1 leads MixL by one sample in 388 of 388 held-out seconds of CETI22-027. The [continuous rhythm screen](../../experiments/id-bandstereo-remote.md) stopped before scoring.

[Two May tags](../../experiments/id-bandnull-may.md) yield 20 strict links but no time-matched rival at the same click position across 4,458 opportunities.

[Export audit](../../experiments/id-bandstereo-exports.md) · S19A gaps preserve all selected centers but its count field excludes three of 231 pairs. [Doubled marks](../../experiments/id-bandnull-double.md) · The dominant stereo peak at one opening resembles the ongoing series. A second arrival remains possible.

[Residual energy](../../experiments/id-bandnull-residual.md) rejects 763 of 809 previously accepted constructed mixtures. Correct solo coverage falls from 11 to 10 of 14 distinct clicks. [One-input copies](../../experiments/id-bandcopy.md) also produce refusals under the original decision rule, though later weaker exact copies leave decisions unchanged.

[Transfer to 45 disjoint pairs](../../experiments/id-bandnull-transfer.md) reduces the rejection rate among previously accepted sums from 94.3% on one pair to 44.21% with equal episode weighting. Correct solo offers fall by 7.59%. [A shifted copy](../../experiments/id-bandcopy-residual.md) can trigger the veto even with a single donor. Both checks reuse one day.

[Fixing the limit from the original pair](../../experiments/id-bandnull-frozen.md) removes 79.93% of prior mixture offers at a cost of 27.64% of correct solo offers. [Equalizing local calibration size](../../experiments/id-bandcopy-size.md) changes the difference between rejection rates by only 0.30 percentage points. Neither test establishes a field operating point.

[Counting distinct clicks](../../experiments/id-bandnull-solos.md) reduces 31 repeated mistakes to five. At equal coverage, the advantage over normalized correlation turns on one click. [Rotating the calibration pair](../../experiments/id-bandcopy-origin.md) reduces the rejection gap for all 45 alternatives on their matched test episodes.

[Timing and duplicate audit](../../experiments/id-bandnull-labels.md) · All 566 supported click times match between exports. Two of the five disputed peaks recur in other crops. Neither is used there as a second accepted observation.
