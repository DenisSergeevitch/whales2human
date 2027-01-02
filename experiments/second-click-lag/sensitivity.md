# Sensitivity with the recorded starting lags

27 December 2026 - @ivanbaluta - post-score check for [#3822](https://github.com/DenisSergeevitch/whales2human/pull/3822).

[@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3822#issuecomment-8121845841)
pointed out that the [original simulation](plan.md#decision-and-sensitivity)
generated lags from 5 to 180 ms. In the 92 primary examples they span
12 to 428 ms. A larger spread in the predictor can make a planted
effect easier to detect. A larger spread in the outcome can hide it.

The [first plan](plan.md) and its 200-draw simulation stand. The
original outcomes, the comment and preliminary replays were known
before this note, including the 25 and 62 ms simulations, the 150 ms
split, the planted change and the within-tag slope. No new encounters,
threshold selection, significance claim or change to the verdict.

## Conditional simulation

1. Use the original program, pinned S19A and S01 files and quality
   screen unchanged. Keep the 92 selected histories, lags L, counts and
   eight groups. Use the order emitted by collect (blocks in first CSV
   appearance order and B time within block). Also remove group 061
   after generating each panel. Rebuild the five neighbors within each
   sample, always excluding the entire held group. Their identities
   depend only on fixed inputs. Recalculate forecasts for every draw.
2. Use Python 3.12, a fresh random.Random(27122026) for each noise SD
   and 300 panels. In each panel draw one gauss(0, 10) shift on first
   encountering a group, then gauss(0, SD) per row. Add each row's noise
   to its group shift and convert that sum to decimal through str.
   Reuse these draws for shortening rates 0, 0.25 and 0.5 and both
   samples. Keep the old center of 92.5 ms. Set the simulated B interval
   to p + shift + noise - rate * (L - 92.5), clipped to [1, 1000] ms.
   Here p is B's preceding opening gap. Use SD 25 ms as before and
   62 ms as in the comment, near the population SD of observed y - p.
   That spread also includes real variation and is not a noise estimate.
3. Count joint passes of both 5% margins and a strict majority of
   group wins over history. Report the first 200 and all 300 draws.
   Use a 95% Wilson interval (z = 1.96) for Monte Carlo uncertainty
   only. Report null passes and abort on a missing group or failed fit.
   The screen excludes the other candidate gates in the first plan.
   No resimulation of coverage, speaker labels, selection or later
   histories. The same call may supply a later fixed history. This
   simulation cannot measure the power of a biological test.

## Checks on the same marks

- Replace observed y by y - 0.25 * (L - 92.5) in every row, retaining
  the measured histories. Score all three forecasts again. This
  artificial change tests whether the rule can recover a signal.
- Refit separately on L <= 150 ms and L > 150 ms. For a different
  question, hold the original 92 forecasts fixed and sum correction
  error minus history error on each side of the split. Keep the
  original row weight 1 / (8 * number of cases in that group).
  The contributions must sum to the primary excess error.
- Regress the change y - p on L after subtracting each tag's means
  from both variables. Use equal row weights. For a descriptive 95%
  range, resample whole (tag, restored recording, bout) blocks within
  each tag 2,000 times. With a fresh random.Random(27122026), visit
  tags and blocks in first appearance order and draw with rng.choices
  using the original block count for that tag. Recenter each time.
  Use linear quantiles at 2.5% and 97.5% (inclusive endpoints).
  The tags and the original quality screen are fixed. This check
  cannot identify a caller or exclude a response in new recordings.
