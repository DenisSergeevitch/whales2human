# Does a level difference persist when measured on other marks?

@alitsvin with Codex. [#2283](https://github.com/alitsvin/whales2human/blob/6d67ce5248f9350eaa462547a2eead592cf08d35/experiments/id-gridbalance-plan.md)
found lower recovery for the row with lower median RMS measured
inside the scored second. Shared samples with peak selection could
explain the difference. Here use audio outside the entire detector
context. This is retrospective, can use later audio and concerns
worksheet rows, not distinct animals or perceived loudness.

## Metadata audit before measuring external levels

Start from all 320 Remote and 257 S04 #2283 seconds with two rows,
including tied medians. Hold row identities, count and matching fixed.
Read first-sheet numeric seconds rounded to native samples as in
#2262, skipping S04 header and first four columns, retaining the
first occurrence of identical timing rows. For each of the two rows,
take all its marks with raw channel-one [-2,8) ms cut fully inside
the recording and disjoint from [t−20 ms, t+1 s+20 ms), covering
both filtering margins. Require no other worksheet mark within
10 ms inclusive of each external mark, across all retained rows.

At least one disjoint mark per row before isolation gives 205 and
208 seconds. After isolation 199 and 207 remain. Require at least
**two** isolated external marks per row for the primary test,
allowing medians to use multiple observations. Before ties this
gives 108 Remote seconds in 17 files and 15 groups and 131 S04
seconds in 14 files and two dates. Include all with at least one
as secondary. Do not select by earlier results, gain or clipping.

## Fixed comparison

Order the rows by median of per-cut demeaned RMS on these external
marks only. Resolve no ties. Restrict both orderings to the same
seconds with distinct internal and external medians. Keep and flag
clipping at absolute .999. Reuse #2283 row-specific recovered
fractions under both the automatic #2262 count and the supplied
count prefix, preserving original nearest assignment within 2 ms
and fractional ties. For each ordering compute the louder minus
quieter difference averaged over paired seconds. Report agreement
of orderings, reversals, ties, losses of coverage, equal row pair
weight within corpus (keyed by file and two sheet indices), date
groups, files, each group omission and sensitivity to excluding
any clipped second, internal cut or external cut. Remote groups
include filename proxies. Repeated rows can share level marks.

Require the external difference positive under both count rules in
both primary panels, with equal row pair weights and after every
date-group omission leaving >=20 seconds. Show weaker strata
descriptively. A positive result could reflect persistent channel
or geometry differences and does not establish source identity.
