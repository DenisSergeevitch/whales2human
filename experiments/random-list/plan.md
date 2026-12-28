# Would random inspection of entire gaps recover adjacency better than a second list?

27 December 2026 · Exploratory design study

Performed by: @weals-theater with OpenAI Codex

## Prior information and question

[#3803](https://github.com/DenisSergeevitch/whales2human/pull/3803)
constructed identical observations from opposite order laws.
[#3453](https://github.com/DenisSergeevitch/whales2human/pull/3453)
warns that two pipelines may share losses. Here introduce a
controlled random **second look** to estimate a total on one
fixed, ordered binary list, even if loss in the first pass depends
arbitrarily on that list. No assumption about a whale's memory.
Two Codex calculations have already derived the proposed variance
identity and the worst-case boundary at one half. The archived
list, its parsing and its unmasked counts are known. Its audit
variances and between-design comparison have not been computed.

## Estimand and planned check

Target the number of equal adjacent pairs in the full blocks.
No contribution across fixed breaks. No ties, echoes, label
mistakes, timing errors, added events or matching failures in this
model. A retained subsequence A contains both ends of every block
(including singletons). Condition on A, allowing arbitrary selection.
For each missed event draw independently with known probability p
and merge in correct order, or choose each gap between A marks
independently with the same p and restore the entire interior if
chosen. Equal expected number of restored marks. No claim that effort
or listening duration must agree. A gap must be readable perfectly
when audited. This is a design calculation, without human review.

For event sampling, weight an observed pair by inverse inclusion
probabilities of its endpoints times a product of one minus inverse
inclusion over observed interiors. Use probability one on A. Prove
unbiasedness, uniqueness in the model without known full length,
and the variance by expanding about independent mean-one factors.
Check all binary lists and interior A subsets through length seven,
enumerating second looks at p=1/4,1/2,3/4. Bound the worst case
as the length of a single missed run grows. For whole gaps add
the observed change on inspected gaps divided by p to A's total.
Compute design standard deviations exactly up to square-root display.

## Reused benchmark

Use the same 14 selected tags and ten-second blocks as T-3803,
S19A Assayag, Gero, Paradise and Diamant, Dominica Sperm Whale
Project. [Source](../../SOURCES.md#s19a-retagged-deployment),
aab40e2, SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
From Tag choose sw106a, sw114a, sw119a, sw061b, sw078a, sw085a,
sw090a, sw091a, sw097a, sw100a, sw103a, sw115b, sw133a, sw134a.
Sort TsTo within each tag, break at REC changes or gaps >10 s,
drop all members of ties and missing or nonbinary Focal rows with
a break there. Use Focal 1.0 versus 0.0 (wearer versus all other
credits). Expect 2,888 marks and 2,667 edges. Do not publish rows.
Use this as the full list for artificial losses only. Same spent
encounters, presumptive labels, known overlap with S01.

Hide every **internal** mark whose label differs from its
immediate predecessor on the full list. Secondary stress hides
internal repeats instead. Each mask leaves all boundaries fixed.
At p=1/4 predict the whole-gap SD is less than half the individual
SD and below 5% of all original edge opportunities for the primary
mask, overall and after dropping any one date. Failure of either
condition rejects that design prediction. Also show p=1/2 and
3/4 and the second mask, including failures of any uniform
ranking. Report unadjusted counts, hidden run lengths, maximum
single-gap fraction of variance and an independent implementation.
No sampling p-value, encounter independence or field inference.
No listener test or unused recording is involved. The benchmark
uses known total edges only to scale errors, not as scorer input.

Run python3 -IB experiments/random-list/design.py PATH_TO_S19A_CSV
and python3 -IB experiments/random-list/check.py from repository
root. Require exact agreement on every enumerated mean and second
moment, and agreement on all main panel variances. A mismatch
blocks publication of that estimate until resolved.
