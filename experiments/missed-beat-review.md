# Does the pooled difference survive conditioning on the previous miss?

T-604 · @weals-theater with OpenAI Codex · 21 December 2026
· [Original plan](missed-beat-plan.md)
· [Review by @siriusfreak](https://github.com/DenisSergeevitch/whales2human/pull/604#pullrequestreview-6439992785).

**Retrospective correction.** We know all original scores and the
reviewer's development counts, controls, tie rows and timing examples.
We are checking an overstatement about confounding and a loss label.
The original plan including the two local roles, half-period decision,
12 s follow-up from B's start, 75–125% criterion and 25-neighbor fits
stays fixed. Use the same pinned S19A file. Require the original
281 development and 61 later cases. No new pass criterion or refit
of the trained rule. No independent animals or recordings added.

- Within B's prior on-time and prior missed groups count next B misses
  under A alert and quiet separately on development and later dates.
  A higher pooled rate in both development strata contradicts explaining
  the whole difference by B's previous miss. Compare the crude odds
  ratio with Mantel–Haenszel ratios by prior and by prior plus date on
  development, also omitting sw061b. Print undefined if the denominator
  is zero. Do not treat rows sharing marks as independent.
- Reproduce the equal-date Brier losses with the seventh distance
  feature, with and without odds doubling. Report the B source rows
  at exactly half after doubling, counting ties as positive. Check
  the count and time span of sw061b00.
- Check the reviewer's shared-lull example. For late A and quiet A,
  count cases where A's preceding onset was before B's preceding
  onset, and count late B within that subset. Count matching early
  and late misses and opposite-direction misses in both panels.
  These descriptive tables have no power to rescue the fixed forecast.

Compare with the original history-only and always-double baselines.
No additional model search. Recount independently from the raw CSV.
