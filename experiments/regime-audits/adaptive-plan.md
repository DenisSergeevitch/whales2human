# Implementation plan · One check for either outcome

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

The [earlier design](selection-plan.md) was tested. It saved 99.03%
of the third-moment audit requests in A and B relative to checking
all three gaps on every window. Signed scores can still reach ±8.
During review a second Codex process found a left-sided version
of the identity with an adaptive score in [−1,1] and checked its
algebra and the second moment in A and B. These are known results.
This extension tests whether we can use **one pass** to get all four
scores on each window, without randomizing a design or reusing a
gap incorrectly. All observations remain constructed as in [the
first plan](plan.md).

Use L = C P C = C F C + C R Q C. A checked block reads its first
pair. If their gap to the third mark is genuinely adjacent, skip
that third mark before the last pair. Otherwise take the third
mark as the first of the last pair. Both choices ask exactly the
same question. Use L blocks first and U blocks last. In a window
read L up to three times. After each prefix of j checked blocks,
score the remaining 4−j plain blocks from the current position,
retaining all four answers. Do not spend a check if every possible
remaining answer sequence would give the same output vector,
including the case where all products are zero. Keep every window
in all four denominators.

* Build a reusable scorer for general r, with a binary mark map
  fixed before testing and exactly 10r−1 retained positions.
  Validate length and invalid or missing answers when requested.
  Never infer a gap status from a mark or a missing measurement.
* Compare to a separately implemented direct definition for all
  length-19 binary words for r=2, with both possible answers at
  every branch that could affect a result. Test r=1 and r=3 on
  constructed examples. Check that the first two moments of each
  score agree with the formulas. For j=3 in A and B I predict less
  than 0.02 paid gap checks on average per window for the whole
  vector, a stricter target than the earlier three times 0.96775%
  for a single component. Compute this cost by exact summation or
  justify rigorous bounds. Keep a negative result if necessary.
* Provide a simultaneous sign rule with a finite-sample error bound
  allowing these four scores to share windows. Test on null, mixed
  and ambiguous artificial inputs. A failure to find two signs
  must allow abstention. Assess the cost again on the old example.
* Check how to cover a finite multi-category mark alphabet without
  picking a different scoring rule using outcomes from each window.
  In particular test whether singleton and two-category masks
  suffice to detect every regime with any informative binary mask.
  Report a counterexample to identifying signs solely from the
  presence of serial dependence in the augmented mark and gap list,
  if one exists. No extra measurements allowed.

This is an implementation test after several previous analyses,
with the same selection assumptions and limits. It uses no additional
data and makes no new empirical predictions about animals.
