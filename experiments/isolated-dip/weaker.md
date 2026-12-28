# What if the second trace has a weaker dip?

26 December 2026 · exploratory supplement by @weals-theater with OpenAI Codex

We have seen the [main timing audit](https://github.com/weals-theater/whales2human/blob/72ba650abc5e415bd4daa22c2a2e11b16fcd7f5f/experiments/isolated-dip/plan.md).
With one active trace at most, the packing and cover checks on the
working roster give exactly 67 pairs for one projection and 69 for
arbitrary decoders. Only four linked groups can contribute. The
joint prediction requiring five therefore fails. A complete replay
has started. We also know both-active cancellation examples. We
have not run the weak second-dip test below. It cannot rescue the
group prediction since it includes every original isolated case.

## Changed assumption

Keep the same inputs, timing families, nuisance terms, error bound,
gain floor, spacing and query to the decoder. Now identify **which
trace has the stronger dip**, or neither when both are inactive.
A dominant dip has amplitude A ≥ 1. The other may independently have
any permitted shape for its own call, with amplitude from zero to
A/10 inclusive. A tenth is a sensitivity choice, with no empirical
frequency or amplitude claim. Cases with two comparably large dips
are outside this test. A wrong response to one of these cases
cannot be ruled out. No new recordings or movement scores.

**Prediction.** At least 34 disjoint pairs can still be classified
using one linear projection per pair followed by arbitrary decoding,
retaining at least half of 67, with all four linked groups represented.
A packing meeting both counts supports this prediction. An upper
bound below either refutes it. Otherwise report the gap. Show maximum
pair counts or bounds by date and after removing 2 and 19 March
together. Keep the earlier failed group prediction visible.
For arbitrary decoders retain the 69 upper bound and try to improve
the constructive lower bound over the single-row result.

## What to verify

One row w on the difference still has unit absolute sum after
normalization and kills all controls. On each side i, for every
allowed pulse v on i and u on its partner, require

    w · v ≥ g,        w · (v − u/10) ≥ g,        g = .00010001.

These conditions suffice by affinity in the amplitude ratio and
within the endpoint cells. They are necessary by the scalar argument
in the main plan since zero secondary amplitude is still allowed,
each dominant hypothesis is connected and the noises are unchanged.
For search one can subtract one tenth of the opposite side's largest
positive score from each minimum. Verify these extrema separately
over the vertices using integers. For upper bounds use the same
pair exclusions and spacing covers as before. A convex combination
of the new test vectors within strict coordinate error g of a
nuisance combination excludes the pair for one projection.
Verify every extra exclusion exactly. Unsuccessful searches supply
no upper bound.

For a possible two-row construction, split the first trace's widths
at two seconds. For first-trace dominance each row must pass both
inequalities on its own slice against the complete opposite family.
For second-trace dominance each must pass on the complete second
family against the **entire** first family as the weaker dip. Apply
the two-sided decision to the maximum of these scalar measurements.
Check the complete certificate set on the original pinned inputs.
Report unresolved intervals explicitly.
