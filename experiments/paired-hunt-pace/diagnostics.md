# Why did the comparison change?

26 December 2026 · T-3348 · **After seeing all planned scores.**
The first run of the [plan](plan.md) gave 777 ordered rows. The recent speedup
took 0.842% off the rival's error, below 3%. The rival did worse than B alone.
The earlier clock and the stricter ascent screen gave negative gains. These
diagnostics separate changes of rows and changes of inputs or training.
No new predictions on unused data, no changes to the decision or screens.

1. **Is the context obscuring a useful cue?** On the nominal paired rows refit
   B's own model plus just A's L3−L4, and separately B's own plus A's L1−L2.
   Compare both to B alone using the original weighting, training and gain definition.
   A gain of 3% from that single recent variable would show the expensive joint
   model can hide an improvement. This simpler comparison omits A's movement,
   so it cannot establish what the clicks add to a shared situation.
2. **Movement.** Take the original held predictions, retain only the strict B
   ascent subset and renormalize weights from scratch as in the plan. Compare
   the resulting recent gain with both the full score and the original refit on
   the same subset. If it is already negative without refitting, concentration
   in excluded rows suffices to reverse the sign. This is a descriptive split.
3. **Clock.** Intersect all three scored panels by B tag, trimmed run, issue
   minute and A tag. Hold B's outcome and the weights fixed over those rows.
   Refit the four models on that intersection at each clock, rebuilding A's
   entire state at that clock. Then on the same intersection use the refitted
   nominal model throughout but replace only the held recent contrast by that
   from each shifted clock. Always use nominal training standardization for this
   replacement. Compare to the nominal rival on the intersection. If changing
   just the cue flips the sign, altered membership and nuisance fits are
   unnecessary for that reversal. Report how many contrasts change value and
   how many cross the strictly positive boundary in each direction.
4. Report all B run and issue counts, row losses, gains and hard miss changes
   for the nominal analyses. Put the most damaging nominal miss in the report
   with both tag and run locators. No biological inference or permutation p value.
   The original command will also produce these summaries.

## Reporting the two shift sizes separately

26 December, after the checks above. On 675 common rows, replacing only
the held cue changed +0.9128% to −0.0494% for the earlier clock and
+0.6032% for the later one. A minute in the Gulf and three seconds on
the other dates are very different displacements. Report the same three
fixed-fit gains separately for the Gulf block and the other six blocks,
keeping existing predictions, equal block weights and no new decision.
