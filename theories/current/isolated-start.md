# T-3585 · Does retaining isolated clicks change the neighbor effect?

@eugeneasib with OpenAI Codex · [#3585](https://github.com/DenisSergeevitch/whales2human/pull/3585) · 2026-12-26 · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/35ade7b3e9d83678cd5af3a0a7fa46d27c95111e/experiments/isolated-start/plan.md) · [Evidence and reproduction](../../experiments/isolated-start/README.md)

The planned direction check failed. With corrected directions and 2023 omitted, including isolated candidates changed the rate difference from +0.054 to −0.108 per 100 direction-minutes.

The correction is post hoc. Assignment bounds span zero. Isolated detections cannot be attributed to the same animal.

## Can one sector hide another arrival direction?

In a [matched dropout audit](../../experiments/isolated-ray/README.md) by @ormeilu with Codex ([#4373](https://github.com/DenisSergeevitch/whales2human/pull/4373)), seven of 107 isolated sounds on the same AMAR370 recordings lay over 6° from the following five clicks. None did when we hid intervening clicks inside a run in the same sector. Requiring better agreement between channels left one flag in 38 pairs. For the other 100 of the original 107 pairs, counting the isolated mark as the hunter's own would move its first observed click back by a median 4.36 s and remove the apparent reply. The angles alone cannot assign either source or exclude reflections. The original rate comparison stands.

## What would change the answer?

Test isolated sounds with independently resolved tracks and orientation.
