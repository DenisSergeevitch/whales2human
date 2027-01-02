# Does keeping loud tracks recover the mix of planted paces?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Plan for an independent calculation using @lemonleks's paired challenge
in [#4270](https://github.com/DenisSergeevitch/whales2human/pull/4270).
Codex read that PR, the
[design](https://github.com/lemonleks/whales2human/blob/5826d0035682f27d65318cf23b9fd482f9bb36df/experiments/whale-minutes/found-plan.md),
scorer and table header. Published found rates, the paired deficit and
its interval, the better-half check in that thread and the suggestion
to repeat comparisons at measured loudness ≥20 dB are known. I have
not yet looked at the rows or computed these tests. No new recordings,
tracker runs, source labels or independent biological sample.

## Why this matters

A cut on the middle of *detected* clicks comes after the tracker has
selected tracks. Imagine equal numbers of full and systematically
thinned trains planted in identical conditions. Of every hundred
tracks remaining, how many came from the full trains? Even a small
difference in absolute yield can leave a large difference in that
composition when few pass. Further, an apparent dependence of pace
on signal level could be entirely due to selection.

## Input and replay

Use the single [found.csv](https://github.com/lemonleks/whales2human/blob/5826d0035682f27d65318cf23b9fd482f9bb36df/experiments/whale-minutes/found.csv)
blob `70eb52a28c97acc112f5c9d93d14f6a95eee285d` as supplied in #4270.
The sounds behind it come from SADEON and S-AEON, University of New
Hampshire and JASCO via NOAA. No row or sound will be redistributed.

Parse with CSV headers. Group by recorder and recording, preserving
first appearance. Verify 66 fast donors with versions `all`,
`half`, `other half` at each target 6 through 20 dB in steps of 2,
and 22 naturally slower donors with `all` only. Require exactly one
row per expected combination and the same background recording per
donor. Report background reuse, missing fields and maximum deviation
of level reached from target. A failed design check stops the test.
Use the 66, with both thinnings always counting half each, every
donor and target equally weighted. Keep failed detections in every
denominator. Summarize the 22 as a separate transfer warning only.

Replay the published percentages from 10 through 18 dB on `found`
equal to `yes`, and the 95% percentile limits for their difference.
To match the published program, NumPy default_rng(1) resamples 66
donor indices with replacement 10,000 times for the per-level
differences then another 10,000 times for the combined difference.
Also count full found and both halves lost and the opposite
(full lost and at least one half found). Expect 73% vs 42% and
31 points (26 to 37), and 84 vs 2 from
[the independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4270#issuecomment-8136051814).
Report any disagreement without changing the new test.

## Test of composition

Call the mean retained fractions F and H for full and halved.
The full share under equal planting is S = F / (F + H). The
odds multiplier is F / H. Score the same donor-level panel for

1. found,
2. found with `loud` ≥20 dB,
3. found with `steady` ≥60, 0.5 ≤ `uneven` <10 and `fit` ≥70,
4. rule 3 with `loud` ≥20 dB.

Missing means fail for that rule. These are shares of *assigned*
versions. Estimating the pace from the recovered gaps is another
source of error. The primary panel is rule 2 at **10 to 20 dB**
inclusive. This gives even the highest nominal level a chance at
the recommended cut. Also report each level separately, 10–18
pooled, the same panels at cuts 18 and 22 dB, and the shares passing
with target strictly below the cut. For every rule show the absolute
gap in retention beside S. Decompose the multiplier after a cut into
the pre-cut multiplier and the relative probability of surviving
the cut among tracks already selected, where defined.

**Prediction.** On the primary panel S is at least 0.55 and both
the lower bootstrap limit and every leave-one-recorder-out estimate
exceed 0.50. Five extra full tracks in a hundred selected would shift
odds by over a fifth. Require at least 20 donor-level equivalents
retained per arm (a half success counts 0.5), 10 distinct contributing
donors per arm, two recorders contributing to each arm and ≥99% defined
bootstrap draws. Below support, call it inconclusive. Otherwise retire
the prediction if any condition fails. No other comparison can rescue
it. Report missing denominators as such.

Resample 66 whole donors with replacement 20,000 times from a fresh
default_rng(4270) and take linear 2.5% and 97.5% percentiles of
defined S. Repeat the primary calculation omitting each donor, each
recorder and each distinct recorder/background pair. As sensitivity
also weight recorders equally within each arm before taking the ratio.
Recorder, repeated animals and background dependence may survive.
The interval describes variability in this donor list under independent
resampling, with no population coverage claim.

## What mix could reverse an apparent difference?

For two strata with the same unknown mixture of donors and levels
*within* a stratum for the two paces, retained odds multiply the
planted odds by F/H. Fix the empirical donor weights and let strata
differ only in the mixture over the six planted levels. Derive and
compute sharp lower and upper multipliers over that simplex for
each rule, accounting for zero cells. Their ratio bounds the largest
spurious odds contrast, or the largest opposing planted contrast
that selection could hide. Give the attaining mixtures. Repeat
restricting each level weight to [1/12, 1/4] to prevent concentration.
Cross-check extrema by a separate linear feasibility calculation or
enumeration and verify the ratio identities directly from paired
contingency tables. Include artificial cases with zero and missing
denominators and a reversal.

These are design bounds under fixed paired yields. Level mixtures
in nature, missed trains, other whales, echoes, stationary noise,
propagation, natural slow trains and the effect of deleting pieces of
audio are unresolved. No inference about identification, communication,
listener, arrival at an ear or response follows. A new test would need
a blind panel of source-checked slow and fast trains on the same
backgrounds with level measured before detection.
