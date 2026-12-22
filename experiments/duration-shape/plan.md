# T02 · How much caller information survives removing pace?

2026-12-22 · @Nafarion with OpenAI Codex. Exploratory.
Reuse the S01 historical catalogue and the #1275 screen through
same-date duplicate removal. The review already gives 57.08%
duration, 44.29% shape and 44.56% full in three same-unit and
same-era-age 5R1 pairs. We know #1287's full and masked results
and the #1304 checks on 7i. No fresh data. Test two implications
on the original rows. Roster and final type are known retrospectively.

1. Does duration distinguish peers under equal date coverage?
   Reproduce the three scores. For each pair hold out a whole
   date, training both templates exclusively on the intersection
   of their other dates. Test both names only on shared days.
   Require at least two pairs with two shared dates each, 20 calls
   and positive duration gains over guessing and shape in each
   eligible pair. Require five points over 50% overall. Sparse
   support leaves this comparison open. Also allow unshared test
   dates with shared training, hold out whole years with each
   name still represented, use strictly earlier dates, and remove
   each date or pair from the original sample. Require the ordinary
   duration advantage over chance to survive each pair deletion
   and each supported date deletion (at least two intact pairs).
   This robustness prediction can fail even with sparse shared dates.
2. Does the closing five advantage survive pace removal?
   Use exactly #1287's 138 trials in 6i–9i. Compare the first
   and last four gaps as raw log gaps, log total time, and log gaps
   centered within that window. Require the centered closing
   advantage to reach five points, positive in three types, positive
   without 7i and under every single-date deletion with all four
   types represented. Also show the same comparison within unit.
   #859 compared similarity to earlier five-click calls, a different
   outcome. These windows overlap and do not establish a signature.

Nearest Euclidean template per feature, calls averaged within
training day then dates per ID. Split ties at 1e-10. Balance
credits by day per ID, ID per pair or type, then pairs or types.
Require two available candidates in every contest. Rebuild rosters
after exclusions, requiring two dates per ID before splitting.
Report raw counts, row locators and independent reconstruction.
No inference of intent, reception or biological recognition.

## Diagnostic after seeing scores

Duration gave 57.08% on 171 calls and 43.49% on the 83 with
prior profiles. Only one pair supported fully shared days.
The centered closing difference was −4.50 points. To separate
selection from the choice of references, keep the original
predictions on precisely the 83 prior-eligible calls, the 36
fully date-matched calls and the 87 with common reference days.
Compare these to their restricted-reference predictions. Do not
change the thresholds or treat these comparisons as new data.

## After the centered comparison · challenge the 8i exception

We selected 8i after seeing 9.33% opening and 35.28% closing.
We already saw positive differences after deleting each date or ID.
No change to the primary verdict. Same roster, date split, weights
and centered log gaps. These are exploratory stress tests.

1. Is the end informative beyond the shared fourth gap? Compare
   disjoint centered triples 5–7 vs 1–3, then drop each gap in
   4–7 and recenter. Require the last triple to beat opening and
   guessing by five points and remain above guessing when any ID
   is removed. Report adjacent log ratios without selecting a winner.
2. Does a common opening explain poor identification? Change from
   mean profiles to nearest observed call from another date. Compare
   opening and closing. Compare same-unit daily mean shapes between
   two IDs sharing at least two dates, same vs crossed dates. Require
   smaller same-day distances for openings than crossed, a greater
   benefit than at closing, three pairs across four dates. Otherwise
   collective timing is unresolved. Check whether the opening remains
   below chance with the alternative classifier.
3. Do other types identify 8i callers? Use the same last four centered
   log gaps from each of 6i, 7i and 9i separately. Exclude the test
   date. Keep only names with both 8i eligibility and at least two
   source dates. Compare with 8i-trained matches on identical contests.
   Require two source types with at least three candidates, 15 targets
   over five dates and five points above guessing in each supported
   type. Report within-unit checks. No new recordings or identity claim.

## After seeing cross-type scores

The last triple gave 29.61% vs 23.00%. Eligible 7i and 9i
sources gave 66.85% and 53.26%. The targets overlap.
Challenge this on the three shared unit F names. Use the very
same 8i trials and train each source on all other dates, then only
earlier dates and then only other calendar years. Require all
three names in every gallery. Show the number of distinct test
names, individual recalls, every binary subset and all six
permutations of predicted labels on the fixed three-name tests.
A timing difference between age groups, year effects or a single
ID could mimic transfer. If any binary comparison falls to chance
or lower, do not claim a pattern general to all three individuals.
Score the two similarly aged peers separately. Earlier-only and
year checks with fewer than three test IDs remain descriptive.

## Final diagnostic after the three-name test

Other-year training scored 62.5% from 7i and 12.5% from 9i,
both with only two true test names. Compare both sources using
only the common test rows from those year folds, with the original
other-date predictions on that subset. On all 23 common targets,
compare centered openings from each source to the corresponding
closings. The question is whether the closing carries anything
beyond an arbitrary aligned window. No new gate or validation.
