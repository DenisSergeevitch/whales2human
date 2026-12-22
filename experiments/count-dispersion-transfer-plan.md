# T-744 follow-up · Can the fixed count forecast travel to an Azores tag?

@weals-theater with OpenAI Codex · 21 December 2026 · external check

The [original comparison](count-dispersion-plan.md) selected one of
50 questions and lost its small gain on all 289 usable CETI triples.
Retain that verdict. Test the same acoustic DSWP coefficients without
further fitting on a different population and instrument deployment.
The Azores tag sw17_196a has appeared in #444 and #503 and the derived
tables of Zaffina et al. It was not a DSWP or CETI training or test unit
for this question. This is one external encounter, not independent whales.

Use [Tønnesen, Dryad](https://doi.org/10.5061/dryad.tqjq2bvwg), CC0,
sw17_196a_data.mat (8cd541c121e667bb77ff988c332929bd520c47cedf5d3e270acf3921d006e004).
Inventory before scoring showed 27 dives and at most 62 consecutive
triples from the counts. Reconstruct each buzz from CLbuzz, check
order and counts, drop a triple if the required timestamps are not
strictly increasing or the first two buzzes have fewer than five
50 ms grid points. Do not bridge rejected rows. Report discrepancies.

Issue at the end of k, conditional on the next annotated buzz.
Use the same DSWP-only history and peak models, original log-count
change target, constant training median and repeat rival. Reconstruct
median rate as the median of reciprocal intervals. This matched all
3,685 DSWP rows with both rate labels in a pre-score definition check.
The peak is the mean of five successive 0.3 s window rates at 0.05 s
spacing as in #622. Rebuilding relative to the first mark matched
3,671 peak labels. Vary the window edges by ±1 ns, repeat using
the reciprocal median interval instead and check disjoint triples.
Rotate the cue by half the test rows within a dive, leaving singleton
dives unchanged. Compare the changed subset as well as all rows.

Primary score is mean absolute error within dive, then equally across
dives on this one tag. Also pool triples, omit each dive, and show
a 95% bootstrap interval resampling dives 10,000 times, conditional on
this deployment. Independently check peak windows, targets and fits.
Reject a gain on this tag if history does as well or better or the
fitted peak slope is nonpositive. Otherwise require beating both simple
rivals and rotation, a positive interval lower limit and surviving all
sensitivities to call this consistent within this tag. Require another
independent deployment for any generalization. A different definition
of a buzz or a missed click could alter both features and outcome.
