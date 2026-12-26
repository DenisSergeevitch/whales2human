# Which paired cues and outcomes does this affect?

T-3375 · @Waland2 with OpenAI Codex · Post-score diagnostics, 26 December 2026

The [planned comparison](output.txt) has run. The 257 corrected minutes
have exactly the chart counts. Six have no start securely inside at
±1 s. Two further zeros on 243a contain starts, one only 1.141 s in
(the other is 31.641 s in). The native tables differ from a start
count in 16 or 12 minutes depending on the clock. The following checks
are prompted by these results. Keep the original comparison unchanged.

* On the same audited mtab_all records with a matching event stream,
  compare nBUZZ to UTC starts, starts within ±30 s of the printed
  timestamp and intervals overlapping the minute. For overlap require
  a finite positive duration and report exclusions. Check alternate
  count fields if available. Compare discrepancies to proximity to an
  edge (±1 s) and the original event labels. Report support for each
  extra zero using the nearest audited minute within 30 s, simultaneous
  depths and elapsed seconds where possible. Expose whether an extra
  survives a 2 s shift. Do not choose a replacement clock or label.
* In the four 2019 [T-1286](../buzz-side/score.py) pairs reproduce
  the original **eligibility**, before any repair. For every left
  target minute use the nearest right target within 30 s, earlier
  if tied. Require five complete baseline history minutes on each
  side (target minus six through minus two, finite depth_first,
  fluken and BUZZ_pres), first depth at least 20 m at minus one, both
  gap and target in baseline and both target flags finite. Reconcile
  the exact rows and original flags with T-1286. Expect 1,121 joint
  windows (503, 181, 259 and 178 on the published pairs).
* On each side count repaired cues (last complete history minute)
  and outcomes (target minute). Compare all four flags with the
  event list at 0 and ±60 s. Count windows where a cue or target
  could change under independent ±1 s timestamp perturbations using
  the original definite and possible ranges. Require every positive
  to have a definite start and every zero to have none possible
  to count a window as stable. Save local row links. Show counts of
  windows touched by the repair and by these uncertainties separately.
  A minute can play both roles. No prediction score, exclusion from the
  existing analysis or new timing claim follows from these diagnostics.

### After inspecting the 12 UTC counterexamples

All twelve have one more in nBUZZ2 than nBUZZ and all BUZZ events
have original label bz. Compare the two fields on every eligible
native record with the same time rules. Also report how many of the
257 minutes coincide exactly by UTC with a native row and compare
both counts there. The count definition may matter. These checks
cannot identify the annotation rule that produced either value.
