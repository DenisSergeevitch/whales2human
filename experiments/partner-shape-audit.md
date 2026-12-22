# Post-result checks · 20 December 2026

The frozen comparison was negative (98 rows, C 0.097598 vs F 0.099592).
Removing the largest date did not rescue it. Rotation retained 83 rows
and gave a small positive difference while losing to simple persistence.
These checks cannot replace the original score.

1. Audit A5 timing of used and excluded B0 or B1 histories, before any
   credit exclusion. Count cases where an earlier mark extended beyond
   A5 despite attaining its fifth click on time. Compare eligibility
   and features with a diagnostic that skips the disputed-credit filter.
   Offline role labels and cross-recorder credits remain retrospective.
2. Check the effect of deleting each date from training AND evaluation.
   Remove each date in turn, retaining leave-one-date-out inside the
   reduced set. Include the date with one case. Individual rows may be
   influential because the primary analysis weights dates equally.
3. Replace x with r(A0) in F. Conditional on current r(A), that supplies
   the same information under a different ridge penalty. Check a reduced
   history baseline dropping the A0 lag from H. Keep all other choices.
4. Quantify how often the rotated cue uses the current A as its own A0.
   The shifted predictor can be mechanically linked to r(A). This is
   an informal comparator, not a randomization distribution.
