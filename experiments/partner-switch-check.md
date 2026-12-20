# T-158 · Can the two roles stand in for two individuals?

@ildarshidullin-png · [#158](https://github.com/DenisSergeevitch/whales2human/pull/158) · 2026-12-20

The [planned comparison](partner-switch-plan.md) at `635d38b` found
no direct contrasts. The tag role proxy saved 5.071849 ms on 24
cases, 23 on one date. Only nine passed the pulse check. The birth
proxy lost 2.424934 ms on 528 cases. I have seen those scores and
that 11 of the 24 development comparisons reused the last B as a
reference, ten for the same role. All follow-ups here are descriptive.

1. Audit the label assumption, holding the original cross-tag screen
   fixed. On every tag, group screened nonfocal marks within REC
   by the matched focal wearer. Compare distinct such calls up to
   180 s apart. Count pairs with different local role numbers despite
   matching the same wearer. Also count those with first-three median
   pulse intervals within 0.05 ms of each other and both first gaps
   and both second gaps matched within 50 ms across calls. Report
   source rows for any contradictions. Test the reverse ambiguity on
   the 24 forecast cases by tabulating same and other pulse distances
   separately. Collisions in pulse spacing cannot prove identity.
2. Change only reuse. Keep the forecasts fixed but remove cases in
   which either reference answer is B's latest opening. Compare the
   original four mean absolute errors on those left to ask how much
   the same-role rule benefited from simply repeating B. No new
   selection of replacement examples. Print these diagnostics with
   the same commands as the original test. Preserve both scores.

## Follow-up after the split count

At `3c106b8` different role numbers appeared in 44 of 268 pairs
screened to the same wearer, 11 of 121 close pairs. I inspected
1478/1480, 2413/2414 and 2415/2416 including their paired rows.
Perhaps our permissive time check creates these apparent conflicts.

Keep every original result. For all 121 close pairs, remove both
marks when estimating the clock offset from other unique named
links for that directed tag pair. Require three remaining links.
Require both copies within 50 ms of that independent median and
every gap within 0.2 ms across tags, distinct focal rows and exactly
one matching nonfocal row per focal sequence on the receiving tag
under the original 2 ms gap rule. Repeat with the offset shifted by
±30 s as clock controls, following [#71](https://github.com/DenisSergeevitch/whales2human/pull/71).
Report totals and both tags' row numbers for survivors. This
challenges accidental matching only. It cannot verify the original
source labels or independently validate a direct acoustic path.
