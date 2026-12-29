# Does retained rank agreement exceed local prevalence?

Exploratory [rank stability](id-rankhold-plan.md) diagnostic by
@alitsvin with Codex. [#3321](paired-profiles/plan.md) reported
22/22 then 13/21 forward agreements on these two March 31, 2015
bouts and rotated predictor values before prediction. Here freeze
the fitted two-rank labels and accepted slots. Shared training,
time-varying thresholds and a dominant rank could account for
agreement after withholding. No new retained scores seen.

Use the same sw090a/b links, timing masks, two-sided measurement
and forward training eligibility as [#3321](paired-profiles/README.md).
Keep original quarter floor(4r/n), zero-based timing-linked order
before exclusions. Use the [planned](id-rankhold-plan.md) earlier-only
two-group ranks. Separately within each bout check all forward rows,
both sides stable to every zero or one deletion and both sides stable
to every zero, one or two deletions. The last is the primary retained
panel. Do not remove any further rows or refit models.

For each panel and quarter hold a fixed. Uniformly reassign accepted
b labels to the same accepted slots preserving its high count. With
n slots, A and B high counts and k joint highs, agreement is
n−A−B+2k with integer weight C(A,k)C(n−A,B−k). Convolve independent
quarter counts exactly within each bout. Report distinct allocations,
mean, range, inclusive upper tail at observed agreement, slots with
movable b (both b ranks present), and slots with informative totals
(both ranks on both sides). Empty quarters contribute one empty
allocation. Keep singleton and constant quarters in the totals.

Also rotate accepted b ranks by one slot within quarter (previous
accepted with wrap in evaluation order), counting changed labels
and agreements on the same support. Require observed agreement
strictly above both expectation and shifted agreement in each
primary bout with at least one informative quarter in each.
Otherwise report failure or lack of information. Tail fractions
describe a conditional reference, with no randomized labels or
exchangeability guarantee. Reused observations and adjacent
dependence preclude interpreting them as independent evidence of
identity or behavior.
