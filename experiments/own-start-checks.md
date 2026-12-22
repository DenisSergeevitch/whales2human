# T02 #1341 · Can the immediate result survive a timing guard?

After the [first run](https://github.com/artkruglov/whales2human/commit/f232d91e8ba11916bf93232dab0ec09fa000f66b)
the one-second forecast failed on 3,096 later decisions. The planned
immediate comparison lowered Brier error from 0.05250202 to 0.05003931
on the same windows. These **post hoc** checks concern that secondary
result. They do not change the [original rule](own-start-plan.md).

- Repeat the immediate comparison with the entire sensor lookup
  ending 0.1, 0.2 and 0.5 s earlier. At 1 s the same target clock can
  be checked as a diagnostic, though the call histories are still
  current. Report all four. Keep the same dates and refit on the early
  data. Short delays could remove a real last-moment change or a signal
  smeared across an onset by sensor processing. Do not select a delay.
- Repeat on the quarter-second grid, in sections with a B start in
  the past five seconds, with a stricter two seconds clear of B clicks,
  and in the absence of **any** marked clicks in the past second.
  Check the excerpt edge convention and the other two annotation views.
  Distinguish shared bouts and overlapping views from new encounters.
- Hold context fixed in specification. Add the four acceleration
  features alone or the four magnetic features alone, refitting each.
  Test the same update for the negative control of an immediate
  nonfocal start, without using the subsequent events to change who
  qualified. These labels can contain true simultaneous activity.
- Check contamination by restricting to tags without a known
  focal identity from training. Retain the original early fit. Report
  uncertain identities separately or abstain on them. Compare one
  decision per second instead of every half-second to reduce overlap.
- Rebuild the primary and immediate decisions with a separate reader
  and optimizer. Count distinct target rows, effect of timing within
  the bin, and threshold crossings on the same decisions. Check the
  effect of removing future marks from the prefix with roles fixed.
  File seconds may not reflect true production time. None of these
  comparisons verifies clock alignment, source identity or intent.

After the nonfocal forecast also improved, ask which role began in
bins with exactly one role starting. Use the same context and latest
movement models, refitted within these selected bins on early dates,
at the original clock and 0.2 s earlier. Report simultaneous and empty
bins separately. This diagnostic is conditional on a future start and
cannot serve as a real-time alarm or establish caller identity.

The forecasts scored different numbers of starts (231 and 207).
Without refitting, align the already saved forecasts by REC and target
bin. Recount losses where both exist. Eligibility for the immediate
clock uses more recent labels, so this is a retrospective comparison.
