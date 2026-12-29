# Release the endpoint restrictions

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

Follow-up to [#4233](https://github.com/DenisSergeevitch/whales2human/pull/4233). The [initial plan](plan.md) and its verdict remain fixed. On the 14-day calendar selection, the observed equal-label minus unequal-label correlation is +0.490703. Holding local role, episode and both endpoint codes gives a conditional expectation of +0.455812, leaving +0.034890. Holding count too leaves +0.004951. We have seen these results. The new comparison has not yet been run.

## Why release a restriction?

The initial benchmark keeps the tempo distributions of incoming and outgoing endpoints by transition kind. What if placing particular tempos at changes of role creates the apparent agreement? Releasing that constraint could lower the reference correlation difference. I predict that the residual still stays at most 0.10 when records exchange across those endpoint types. The alternative is that this test only worked because it retained which transitions the tempo values belonged to.

## Sampling rule

Keep the source, largest calendar view, adjacency, thresholds, gap categories, rank scores, 14 dates and role-in-bout grouping from the original plan. All original slots with an incident eligible pair participate. Isolated slots remain fixed. **Remove both incoming and outgoing codes from the grouping key.** Apply the same four-way outgoing gap category split and deterministic feasibility tree afresh to the pooled groups. This may change their subdivisions. An absent edge still imposes its timing constraint. Repeat with rounded click count as an extra group key. Only the role-in-bout comparison is primary here.

Exchange whole acoustic records uniformly without replacement within every final block, independently between blocks and dates. Keep one assignment per slot shared by both incident edges. Use 32,768 draws per model, no optional stopping. For the two models in stated order initialize NumPy `default_rng(4233)` and `default_rng(4234)` respectively. Process days in lexicographic calendar-key order, blocks by first original row number. For each block with at least two slots use `rng.permuted` on a matrix with 32,768 copies of its slot vector in feasibility-tree order as rows, independently permuting axis 1. Do not draw for singleton blocks.

Recompute midranks and norms separately for the two endpoints of each pair type in every draw using the observed eligibility graph. If any endpoint distribution is constant, mark the day invalid. Discard a draw of the 14-day mean only if at least one of its days is invalid. Report valid counts per day and for the complete panel, plus the conditional average on each day's valid draws. Average days equally. Use at least 90% complete draws for an interpretation. Report draw SD, Monte Carlo standard error and the fraction at or above the observed 14-day value (within 10⁻¹²). Report the leave-one-day residual range using the same complete draws. The observations remain a used panel.

## Verdict and checks

Use a conservative 95% simulation half-width for the bounded mean, sqrt(8 log(40) / N), where N is the number of complete draws. This follows by applying the two-sided Hoeffding bound to correlation differences in [−2,2], conditional on acceptance. It quantifies simulation error alone. Require adequate draws and at least 20% of contributing pairs incident to a movable mark. Count the released primary benchmark as retaining the practical result if residual plus the half-width is at most 0.10. A residual minus the half-width above 0.10 counters it. Otherwise leave this comparison unresolved. The count-constrained model diagnoses another explanation.

Verify the first draw for each model and date by assigning actual records to the slots and explicitly rebuilding the time screen. Recompute the rank correlations with a separate rank implementation. Also compare the Monte Carlo mean with exhaustive enumeration on an artificial example where the endpoint codes matter. None of these diagnostics changes the earlier guards in #4170 or confers evidence of reception.
