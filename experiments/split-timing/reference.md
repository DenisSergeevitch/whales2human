# Follow-up protocol · Does the apparent agreement depend on the reference?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

After the [original plan](plan.md) was scored we knew the timing AUC
(.944), the IPI AUC (.724), and the result without the anchor
hydrophone (.673). We also knew one important reason from the independent
audit. On 15 December five negative examples lose support. Pair
6895/6896, previously uncertain, is now the single negative. It ranks
above the two positives. The night changes from AUC 1 to 0. The
single-hydrophone sensitivity changes both the examples and the
reference. Before any additional calculations, specify the following
question separately. These checks do not change the original verdict.

## Which pairs can we actually compare?

Keep the original close IPI criterion and six-block score. Start with
every pair with four shared sensors, both timing lists and the original
exposure. Show the cross-tabulation of labels before and after excluding
the anchor from the delay calculation. On pairs with binary labels in
both, compare the two labels at the same support. Include only site-nights
with both classes under each definition. Report nightly and equal-night
AUC for timing and IPI. Then use only the remaining four sensors outside
the local three-hydrophone group (C and B1–B3 at site A, C and A1–A3
at B). Use the same support rule and report abstentions. Labels
based only on remote delays still depend on the local extraction.
No claim of an independently tracked whale.

In the full original binary close set report a confusion table for
S >= .90 vs lower (the synthetic threshold, applied to real pairs
after seeing outcomes). Show the positive fraction among flagged
pairs and the raw class prevalence. Repeat on the no-anchor labels.
These are descriptive fractions for selected pairs. Do not translate
an AUC into the probability of a correct count.

## Partial identification under unresolved labels

For each definition (original and removing anchor), keep its own
site-nights containing at least one known example of each binary
class. In each, take every pair meeting all eligibility criteria
with exactly three aligned delays and at least four common receivers.
Each uncertain pair may take either label independently. Include
all of them in this analysis, even if they were excluded under
another definition. This bounds unknown assignments at fixed support.
Report the number of binary configurations and the exact minimum and
maximum site-then-night mean AUC for timing, for smaller IPI gap, and
for the paired difference between those two AUCs. Use the same
assignment in each difference. Do not assume equal likelihood.

For a given count k of new positives the AUC numerator is the sum of
midranks of positives minus p(p+1)/2 for total p positives. Thus the
k lowest or highest uncertain midranks give the endpoints. For the
paired contrast sort the differences of midranks. Check all k from
zero through the number uncertain. The denominator p times the number
of negatives is common to both methods. Combine stratum endpoints
with positive equal-site then equal-night weights. Verify by an
independent implementation. These are bounds for labels on the
restricted data, not a confidence interval or a replacement for
missing timing lists.

Call the ordering robust to filling the uncertain labels within
a definition only if the *lower* bound for the paired difference
exceeds zero. Compare to .50 for the timing bound separately.
All earlier outcomes remain visible. Stop this audit after this test.
