# Can one stretch account for the only gain?

T01 · [#1104](https://github.com/DenisSergeevitch/whales2human/pull/1104)
· exploratory diagnostic after the [planned](search-stroke-change-plan.md)
score, before inspecting run contributions.

The locked scorer at `6a48e21be` gave 1.284888 vs 1.282588 for context
on 1 July and 1.444775 vs 1.419742 on 5 July. The forecast failed.
Only 182a gained over context (0.705%, still worse than B alone).
The 1,999 timing draws pool pairs. They cannot tell us whether that
one direction depends on a single stretch or a lucky alignment.

Keep all four directions, features, predictions, eligibility and
weights within direction fixed. For each B, split at any missing
forecast minute. Drop each whole run in turn and record the range of
remaining mean paired savings and the run whose removal hurts most.
Compare the real score with the **exact average** error over every
circular placement of u in each run. Average losses within run then
weight by run length. Singletons cannot contribute a timing advantage.
Report the number of runs with a strictly favorable alignment (tolerance
1e−12), and whether omitting any run reverses that advantage.
Check the exhaustive average by replacing u and u² in the expanded
squared error with their separate run means. This diagnostic holds
the local distribution of corrections fixed and breaks their timing.
It cannot rescue the rule, turn a selected wearer into a test group or
resolve shared prey and movement within a run.
