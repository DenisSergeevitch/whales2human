# Audit log after the first replay

[Initial plan](obs403-plan.md), [73ad352](https://github.com/weals-theater/whales2human/commit/73ad352e7b95dfb071448163ac49d73cf16751ae). The two parent parsers agree. A literal REC join to S01 returned no Whale=1 for 46 published positives. A same-tag clock lookup recovered them. This is a key collision already described in [#366](https://github.com/DenisSergeevitch/whales2human/pull/366), [#343](https://github.com/DenisSergeevitch/whales2human/pull/343) and [#417](https://github.com/DenisSergeevitch/whales2human/pull/417). It does not demonstrate lost sound.

Post hoc resolution for the final tables: use a unique S01 REC per (tag, exact stored onset), requiring agreement of the section across ties. Keep ties and different click counts visible. Cross-check outcomes at the original t, recording any disagreement. Keep S19A groups for the parent and the shared-onset calculation. Check that no target bridges S01 sections. Never relabel a window for the sensitivity result on the basis of this lookup.

The paired audit also found many failed shape matches near an onset. Include time-only neighbours as a post hoc diagnostic, with the unchanged 50 ms radius. Keep the strict numerator. Record the five-onset result as a logical tipping example, not a fitted missingness model. Include control with all labels released. No validation split added.

## Prospective retrieval priority after the sensitivity calculation

An extra planning calculation on the same rows, specified after the five-start result. For each denominator ask how many higher-IPI windows it would take to rule out a nonnegative MH difference if all checked negatives held up and all marked positives and assignments were correct. Lock the most influential individual windows first by descending positive per-window MH weight, tie by S19A row. Leave *all* other higher windows maximally adverse. Report this as a sufficient certificate under the armwise upper bound. Do not infer that any proposed review happened or that an event outside a selected window is absent. Also list a simple complete queue for all windows, without response labels on rater forms. Check overlaps with #2's planned sensor review and pending jobs and the W02 release warnings only as context. No newly observed outcomes.

The metadata check then found 11 sw106a windows beyond the W02 suspected release, including all seven H windows there. Show a post hoc exclusion sensitivity without these windows (retain unflagged and unassessed data, no claim of attachment). Recompute counts, MH, bounds and the conditional tipping example. Do not treat a release warning as silence, EOF or an audio defect. #207, #225 and #643 apply similar guards to other endpoints.

## Retrospective check of click labels on 22 December 2026

The maintainer reported the outcome before this check. Keep the six
May 23 contradictions among detected anchors and the original start
and coverage rules. For each strict reference onset, list every crop
that reports that onset within the original 0.30 ms clustering span.
Add the crop origin to all click predictions in that crop. Compare
the nearest prediction to the crop's own reference start using the
manifest's ±15 ms click tolerance. List all predicted clicks and
reference clicks for inspection, including detections before the
onset. Check the ±45 ms start criterion separately across all crops
in the file. Treat repeated views of an onset as one case. These
time comparisons establish neither click membership in a coda nor
audibility or identity. Leave the original scores unchanged.
