# Does a higher level on the caller's tag locate a missing mark?

28 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of T01

Closest is [#3980](https://github.com/DenisSergeevitch/whales2human/pull/3980)
(@SeiOkami), sharing all five 2019 passes on 241 and 244–245. An archived
start behind a zero on A specifically when A's cue minute was certainly
louder than B's overlapping minutes would document a lost table mark
even after allowing the shared vessel pass. A change in both animals'
feeding cannot alone explain two exports disagreeing about that start.

[Movement guide](../../theories/current/listener-summary.md) ·
[session pairing](../sonar-restart/plan.md) · [measured exposure](../../theories/failed/sound-at-the-tag.md) ·
[separation](../../theories/failed/norway-pair-separation.md) · [mark repair](../buzz-marks/README.md)
and [event keys](../buzz-key/plan.md). The published results, including the
parent's 77 and 49 forecasts, 27 and 6 positive cues, the lack of known
repair overlap and 241's small gain, are known. I have inspected field
names, prior studies and open work, including #1062. No new scores yet.
This asks how many **individual comparisons of exposure** the running
maxima identify. The parent deliberately used a running index. It did
not claim these were fresh peaks.

## Reused records and assumptions

* [S160W](../../SOURCES.md#s160w-norway-2019-paired-tags), Wensveen et al.
  and 3S-2019-OPS. Supplementary_data.Rdata at 0a36e4c7cccc514bf19796b3ae5f087bda9d4904,
  SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
  [Table 3](https://doi.org/10.1016/j.marpolbul.2025.117742) defines the running
  single-pulse maximum. Paper CC BY 4.0, supplement license unclear, link
  only. [S2648R](../../SOURCES.md#s2648r-norwegian-sound-intervals), Burslem,
  Miller and Isojunno and 3S acoustic auditors, OSF v1 CC BY 4.0, via
  @rskvazh's [extract](../dc-blackfish-audit/extract/README.md)
  s2648r_audit_rc_buzz.csv.gz SHA-256 68d88fb970c1ad06bb1cf91c164db3cca8798b9c39ae91916c93977f2cc6a52d.
  Use only aggregate results. These are views of the same recordings,
  potentially even the same annotation. Positive control for table loss
  outside the comparison: check all finite sw19_244a flags against starts
  for the published 140 extra minutes. Never train on this control.
* Hold sw19_241a/b (29–30 August 2019) and sw19_244a/245a (2–3 September
  2019) together within each pair across midnight, plots and releases,
  no training or reserved test. Do not mix in 2017 per-minute levels.
  No 255 or 259 matched pass in #342. No duplicate devices 248 or 250.
  Use only the study's attributed wearers during their published records.
  Only 241 has positive evidence of proximity. No raw channels, verified
  attachment, individual ping levels, echo or clipping checks, clock
  bounds, within-minute onset, propagation or direct receipt at B.
  The external emitter is the ship. A zero is no listed start.
  [Faults](../../tools/known-faults.csv): no state, baseline, compass or
  blackfish flags. If any of the six history/cue flags on a scored row
  differs from the event view, also show results excluding such rows.

## Exact denominators

Rebuild the 2019 arm of the [parent plan](https://github.com/SeiOkami/whales2human/blob/bf335d9f86fe8ccd19c9e74ac61348b7abb59562/experiments/recheck-norway-paired-pass-pressure/plan.md).
Read mtab by ind, UTC datetime in seconds rounded to 0.1 s (nearest,
ties even). Reject duplicate times or a changing minute grid. Per tag
take maximal runs of positive SEL_max_incr 60 s apart, first start to
last start plus 60 s. Pair all runs lasting 35–45 min on each side with
both boundaries within 120 s inclusive. Stop on decreasing running levels
within such a pass or departure from 3 and 2 pairs respectively.

Use both directions. From first B grid start at or after the later run
start, step 180 s while [t,t+60) fits the intersection. Repeat shifting
the alphabetically first tag's clock and boundaries ±20 s as in #3980,
same pairs and same original B rows. Require shifted target inside,
then both cue starts inside. Each tag's cue c is its last grid start
at or before t−120 s. Require both tags' depth_first at last grid time
≤t and 60 and 120 s earlier, BUZZ_pres in {0,1} at c,c−60,c−120 and
positive finite level at c. Separately require B depth at t+60 for
follow-up. No target value selects the exposure class. B's two steps
and marks are the parent's prior history, target is the absolute change
in signed vertical step over the next minute. Do not refit or interpret
behavior: audit support on these exact decisions. Stop if nominal
parent totals above differ. Tabulate exclusions, by encounter and pass,
and clock stability on common B rows with unchanged A cue.

## Test and attempted refutation

1. On A's native cue minute compare its single-minute peak X with the
   largest single-minute peak Y across **every B bin touching that
   minute for positive duration**. This conservative comparison covers
   the whole cue even with different grids. It includes the fringe
   outside the minute and cannot isolate a simultaneous ping. Require
   all those B bins in B's matched run and finished by t. Missing
   coverage is separate. Repeat against just B's outcome bin [t,t+60)
   as a retrospective diagnostic, never an input. Record both windows
   separately and jointly. As the tempting comparison for each use A's
   running value at c versus the last running value in the B window.
   Also show the comparison using B's parent cue bin alone.
2. Assume exact running maxima at bin end, reset at run start. The
   first or strictly rising row fixes its own peak at the reported
   level. A plateau only upper bounds it (allow arbitrarily low).
   A window's lower bound is the largest fixed peak within it or
   minus infinity, upper is its largest running value. Classify X>Y
   as certain if lower X > upper Y, impossible if upper X ≤ lower Y,
   otherwise ambiguous. For joint dominance take the union of B bins.
   Report sharp per-decision limits, not simultaneous completions
   across reversed roles. Hypothesis: the naive higher-A comparison
   identifies A dominance for every such zero. One feasible reversal
   on a zero defeats that sufficiency. Verify both extremes independently
   by constructing compatible peak sequences (all plateau entries equal
   to their ceilings or 1 dB below the two passes' smallest value),
   rebuilding running maxima, and recounting via row indices. Show
   one counterexample by encounter, pass, direction and slot when possible.
3. On the same native grids, round original datetime and finite GMTtime
   to nearest millisecond, ties even. Compare flags to any same-ind BUZZ
   start including repeats in [start,start+60 s). Shift listed starts
   +60 s for a broken-link control. Report disagreements in both
   directions by mark and exposure class. No start conflict leaves
   acoustic masking versus joint response unresolved even with certain
   exposure order. A conflict demonstrates export disagreement only.
   Report encounter-specific results (also each leave-one-out), no
   independent biological inference or power claim from two used groups.

Run python3 -I experiments/pass-levels/score.py FILE and python3 -I
experiments/pass-levels/check.py FILE from the root with the pinned
supplement as FILE. Inspect coverage, event mismatches and naive versus
identified counts. No listener-stage check can pass from this audit.
