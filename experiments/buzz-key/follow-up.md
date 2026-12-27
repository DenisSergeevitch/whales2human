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

### 26 December 2026 · After the review, before our recount

@storozhukkk [reported the counts](https://github.com/DenisSergeevitch/whales2human/pull/3375#discussion_r5061042291)
before we ran this check. This is an exploratory reproduction. On the
[same six 2019 blocks](plan.md) as T-3375, a difference in counting
repeat marks could explain both extra zeros on 243a if excluding
exactly the starts labelled with a previous buzz reproduces the
other native count **and** the repaired presence flags, without
changing the 257 chart counts. Keep the all-start result whatever
happens. A single mismatch defeats an exact match.

* On the pinned S2648R event frame, read `prev` directly on each
  `BUZZ` row. Drop only `prev == "BUZZ"` for the second count.
  Show `sfromFC` for the disputed starts. Never infer the predecessor
  from physical row order or tune a time cutoff. Keep the original
  UTC rounding, half-open minutes, deployment match and exclusions.
  Compare both counts to `nBUZZ` and `nBUZZ2` in the same 12,758
  native minutes and both presence flags to the repaired S160W
  series on 15,711 known minutes. Check multiplicity on the 257,
  list changes by deployment and verify them by a separate count.
* As a separate test of whether the 2019 explanation generalizes
  within this archive, reproduce the reviewer's all-year check.
  On each of 37,301 native rows join `aud_deploy` to event deployment
  (`ind`), keeping original unrounded UTC in [t, t + 60 s).
  Count `BUZZ` with `FC == 1`, then omit previous-buzz rows either
  unconditionally or only when `sfromFC < 15` s. Compare all three
  to both fields. The reviewer chose 15 s after seeing the data.
  No fitted cutoff or claim about the authors' intended definition.
  Use only native fields here, with no transfer of labels to S160W.
* On [T-1286's](../buzz-side/plan.md) unchanged four pairs, count
  windows with a restored latest cue or target on either tag (t−2
  or t), then any history or target (t−6 through t−2 or t).
  Leave the gap at t−1 out. Count windows, **not** probability
  changes. On the four original flags compare independent ±1 s
  errors with one common offset applied to all starts. Count changes
  from zero at −1 s and +1 s, and the union over [−1, +1] s.
  Check every distinct membership between crossings, respecting
  the half-open boundaries. Keep the event list fixed across windows.
  [The separate score replay](https://github.com/DenisSergeevitch/whales2human/pull/3425)
  addresses forecast performance.

This checks definitions and timing sensitivity on known records.
Keep [the listed faults](../../tools/known-faults.md) in view. We
compare the 257 repairs themselves, with no score on dropped dives,
no 243a click-list substitution, no use of 255d depth for a paired
forecast and no assumption of unexposed baseline or verified
attachment. Native rows sharing an audit or date stay together.
No new encounters, test split, source attribution or inference
about hearing or absence.
