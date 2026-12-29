# Testing the ends and the clock after seeing the internal masks

2026-12-28T15:53:58Z UTC · Performed by: @weals-theater with OpenAI Codex

This is exploratory. The [first plan](plan.md) gave 2,298 correct
singletons in 2,368 masks at 0.5 ms using the motion rule. A rival
list was admissible in 899 masks. Three of the eight natural
one-extra cases admitted an internal slot, all eight admitted one
when the ends were allowed. These counts are known. None of the
checks below changes that test.

* Keep the primary panel and rates. Delete each position including
  each endpoint once in each direction. Run the motion rule at .5 ms
  with all positions eligible. Give the same five outcome counts for
  internal and end masks separately. For the original internal masks
  count the pairs that succeed for every possible single deletion
  in each direction. Also count those always successful among all
  positions when the ends are candidates. If selection caused the
  success, the smallest usable arrival allowance may be much smaller
  than the one that makes an incorrect position possible.
* At each original interior mask and at each one-extra natural case
  with endpoints allowed compute the exact least allowance under
  motion for each proposed position. Take the positive part of the
  maximum of (|w−u|−κ(w+u))/4 across retained pairs. For a given
  mask compare the minimum over wrong positions with the value
  for the correct position. For natural cases order the values.
  Report the smallest wrong threshold, the largest allowance needed
  at the correct position and whether a common interval separates
  them all. Compare with thresholds for unordered unknown slots on
  natural cases. Do not infer which real list is wrong.
* A sufficient rule for uniqueness based on X alone is that every
  interior k satisfies (1−κ)² (x[k+1]−x[k]) >
  4κ (x[k]−x[k−1]) + 8σ. Check k from the first interior index
  through the penultimate interior index, the only possible first
  disagreement between interior hypotheses. Prove the condition,
  count passing directions at σ=.5 ms, and check the gap-only
  limits for shift and affine rules. Contrast uniform protection
  with a construction using unusually long flanking gaps.
* Return to the 899 masks with a timing rival. Among exactly the
  same offers require the same X recording as the true X. Take
  the least absolute difference of the two recorded X start times
  TsTo in seconds. Report how many original masks have any such
  passing rival, and how many have one within .4 s inclusive.
  The latter is a necessary condition if both recorded starts
  are within .2 s of a common reference instant, motivated by
  [T-3074](../../tools/coda-pairs.md). This is a conditional check,
  without estimating any clock or using withheld positions. We
  compare two X times directly. In particular, this is not the
  residual of a newly fitted two-recorder clock. No new negative
  pairs are assumed to be true distinct emissions.
* For a descriptive check of selection, keep rank in the 43
  partially aligned pairs alone. Compare the same three levels
  under the original internal deletion at .5 ms with no date
  floor. Test also the subset having usual_rule equal to 1 in
  the primary sample, again without reapplying the date floor.
  Dates with no qualifying pairs never contribute to a mean.

Before the stress calculations, 2026-12-28T15:54:30Z, add two summaries of the
same primary masks. Among masks with no passing rival, give the
pooled fraction uniquely correct, also restricted to masks with
at least one alternative offer. Supply equal-date sensitivity for
the unrestricted pool, first averaging within eligible pairs and
ignoring pairs with no such masks. Also state how many natural
extra positions are first or last, without assuming either that a
real emission was absent or that an annotation was spurious.
