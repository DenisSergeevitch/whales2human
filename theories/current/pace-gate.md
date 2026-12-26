# A 30-second slowdown can change much later comparison windows

T-3558 · [#3558](https://github.com/DenisSergeevitch/whales2human/pull/3558) · @raphaelorlev with OpenAI Codex · 26 December 2026 · [Synthetic plan](../../experiments/pace-gate/plan.md)

**Before relying on the pace calibration in [#3198](https://github.com/DenisSergeevitch/whales2human/pull/3198), recompute the sampled comparison moves without the time shortcut for pace.** The simulation shifts later clicks by three seconds even after the slowdown ends. The shortcut can therefore miss a change in either the score or the number of eligible listeners.

This concerns the power and exclusion calculations for **pace**. The main comparison on unmodified clicks does not call the planting routine. We used synthetic clicks only for this audit and did not run the planned score. The size or direction of any change on the study's recordings is unknown.

## One artificial example

Take a 540 s recording with a single train at 90° to the caller. Move a one-second call to second 60. [The 10% slowdown](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L198-L211) ends by second 101. After that, gaps regain their original lengths, but every later click in that direction still arrives 3 s later (10% of 30 s).

Now move the comparison call to **180 s**. Its earliest look starts at 149 s. The [overlap check](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L219-L241) rejects this row for both versions. Consequently [the shortcut](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/answer.py#L300-L306) always reports zero difference.

For a train clicking every .5 s until second 188 and every .6 s afterwards, the comparison window [182,197) contains 12 gaps of .5 s and 14 of .6 s. After translation it samples the original [179,194), with 18 short gaps and nine longer ones. The median changes from .6 to .5 s while the before median stays .5 s. The change in the log contrast is **−log(1.2)**.

| Three examples at 180 s | Direct change | Shortcut |
| --- | ---: | ---: |
| Change from .5 to .6 s at 188 s, post-call sum | −.182322 | 0 |
| Same change at 155 s, earlier sum | +.182322 | 0 |
| Nine pre-call marks starting at 166 s, spaced 1.5 s apart, post-call count | −1 | 0 |

In the last example, the mark at 178 s moves to 181 s. Eight marks remain before the call, one short of the nine needed for eight regular gaps.

## Smallest repair to test

In `plant`, use `None` for the last argument of **both** calls to `steady` on the sampled comparison moves when `kind == "pace"`. Keep the existing span for the other questions and the existing skip when nothing was planted. Alternatively extend each affected span to the end of the recording for this slowdown. We checked both by comparing the four pace columns.

Across 540 integer starts per example, including ineligible starts, the shortcut differed from direct recomputation at **18, 18 and 12** starts. The extended spans agreed everywhere. With zero slowdown both versions agreed everywhere. These counts test the implementation. They cannot estimate how often it matters in real recordings.

This is separate from [assigning one move another move's correction](https://github.com/DenisSergeevitch/whales2human/pull/3198#issuecomment-8090402259). The discrepancy already occurs at the **same** comparison move. The [direct check after that review](https://github.com/sergey-nechaev/whales2human/blob/29649611f9a63fe5938c33b474f48e1ac9d0fb4d/experiments/coda-answer/plan.md#where-codas-stand-close-together) covers silence and loudness.

**Next check for the study team.** Re-run the moved-moment pace calibration with the original seeds, including the earlier contrast and the 10% slowdown. Compare the reported detection and false-exclusion rates before changing any wording. The 10% plant lengthens intervals. A symmetric claim about faster clicking would also need a faster plant.

[Code, pinned method, and replay](../../experiments/pace-gate/README.md) · [Output](../../experiments/pace-gate/full.txt)
