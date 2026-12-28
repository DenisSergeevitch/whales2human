# Are short gaps pointed one way after both rhythms and switches are fixed?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex.

## What is new

Two regular clocks can alternate without listening. See
[#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
and @abarsegov's [relative-phase test](https://github.com/abarsegov/whales2human/blob/bc30a481b511e4d647ccd76c0cbd3b34c7a7f1b3/experiments/stream-phase.md).
That test found 1,278 switches against 1,288.16 expected after
preserving both rhythms, coarse span and overlap count. We know that
result, the [missed-start problem](https://github.com/DenisSergeevitch/whales2human/pull/3803),
the shorter-gap comparisons in
[#1288](https://github.com/DenisSergeevitch/whales2human/pull/1288)
and [#1324](https://github.com/DenisSergeevitch/whales2human/pull/1324),
and the [joining guide](../../theories/current/joining-summary.md).
[#2369](https://github.com/DenisSergeevitch/whales2human/pull/2369)
examined reversal in fitted response models. We share the 14
already studied dates of #3974, with no reserved or new encounters.
Our new comparison asks which direction gets the short gaps **given
the number of switches in each direction**. The directional scores
under these constraints have not been calculated.

An event is a marked coda onset. W is a wearer credit, O every other
credit. Score adjacent changes of credit, looking forward one marked
start within a block. This is a retrospective description after both
starts, durations and full schedules are available. No live forecast.
There is no verified caller, recipient or behavior. An independent
array with continuous coverage and receiver arrival times would be
needed to test which source led. See the
[chance guide](../../theories/current/chance-summary.md).

## Mathematical prediction

For arbitrary fixed nonempty point sets on a circle of circumference
C, let x and y be their cyclic within-stream gaps. Shift one by a
continuous uniform phase. I expect equal mean counts of neighboring
W→O and O→W gaps up to t, both equal to the sum of min(xᵢ,yⱼ,t)
over all i,j divided by C. Derive the expected switch fraction and
compare with permuting the same numbers of W and O on the circle.
Test the identity for every pair of nonempty subsets of the integer
points on a circle of length six, t from zero through six in unit
steps, by direct merging at all six half-integer offsets. Endpoints
have measure zero. Any discrepancy defeats the implementation until
resolved. Check equal-period clocks as a case where a single observed
phase can keep a direction even on a very long record. These claims
concern uniform relative phase on a circle. The following finite-block
conditional reference has different assumptions.

## Fixed panel

Read only [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag,
Gero, Paradise and Diamant, fieldwork by the Dominica Sperm Whale
Project. Use dswp-2014-2016-retagged-maor-2025.csv at aab40e2,
SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856.
Link only. Follow this [prior selection](https://github.com/DenisSergeevitch/whales2human/pull/3974).
One tag per date in the [register](../../tools/encounters.csv).
Keep the complete rows of Tag sw followed by 106a, 114a, 119a (2014),
061b, 078a, 085a, 090a, 091a, 097a, 100a (2015), 103a, 115b,
133a, 134a (2016). Keep simultaneous views, S01, S06 and alternative
annotations with each date and do not score them. No fitting or split.

Within each tag sort by decimal TsTo in seconds. Exclude every tied
start and any Focal value outside 1.0 (W) and 0.0 (O), breaking
the chain at each exclusion. Start a new block at a change in REC
or onset gap strictly above ten seconds. Keep singletons. Use
published decimal Duration in seconds, stopping on any nonpositive
or nonfinite duration. Recount the 2,888 marks, 221 blocks, 109
mixed blocks and 1,278 switches before scoring. Stop and resolve
any discrepancy. [Known faults](../../tools/known-faults.csv)
include clock breaks, local role numbers, conflicting credits,
shared clicks, loudness effects, missing surface marks, uncertain
clicks and duplicate views. Use one local clock at a time, no
movement alignment, direct-path or coverage claim. Preserve the
listed roles without assigning the outside stream to one animal.

## Primary conditional reference and score

Use @abarsegov's [grid](https://github.com/abarsegov/whales2human/blob/e6b1c21523300fb3911ff1bfd20750f6c79fa718/experiments/stream-phase-plan.md).
Hold all W times fixed. Shift every O time and end in a block by
one common integer number of milliseconds, keeping all decimal
residues. Do not wrap or move events between blocks. Include zero.
Require distinct starts, no consecutive gap above 10 s, and the
observed integer part of (last onset minus first onset) / 2 s.
Keep exactly the observed number of intersecting cross-role pairs
of half-open onset-to-end intervals, counting every pair, not just
neighbors. Search all offsets where the earliest of either stream
remains at most 10 s after the last of the other. Check that these
mixed blocks reproduce 247,691 allowed shifts and an expected
1,288.16 switches rounded to two decimals. Also report the directional
score under this broader reference.

For the **primary** comparison further preserve the first and last
credits and the exact switch total in every block. This fixes both
direction counts. Give equal weight to every allowed offset within
each block. A single-role block has weight one at zero. The reference
is conditional on an observed segmentation and the listed constraints.
Selection from independent schedules need not generate these uniform
offsets.

Count W→O minus O→W adjacent gaps strictly above 0.100 s and at most
1.000 s. One second is the joining horizon. Exclude the closest tenth
of a second from the score to reduce near-simultaneous cases, with
no claim of a propagation-time bound. Include those starts in every
other rule. Sum counts over blocks. Either direction could be favored,
so use a two-sided comparison of absolute distance from the exact
reference mean. Count equal distances in the tail. Convolve integer
histograms for the independent-block fraction. Report both directions
and observed minus expected per 100 switches. No alternative window.

Require at least 20 blocks with variable scores on at least six dates,
an absolute residual of at least one per 100 switches and a two-sided
fraction at most .05 for a candidate. Withhold robustness unless the
sign, size and tail also hold after dropping the largest date 061b,
and when controlling for unknown dependence as below. Report each
date and each linked group. Any lack of support is inconclusive.
No result establishes a response or rules out a listener.

## Reliance on independent phase choices

Keep each block's exact marginal distribution. Allow arbitrary
dependence inside a date while keeping dates independent. Then
allow arbitrary dependence inside each of @abarsegov's groups A
(106a,061b,115b), UF (078a,085a,090a), S (119a,091a,097a) and J
(114a,100a,133a,134a). Drop the unknown 103a in this second analysis,
recomputing the center, residual and denominator. Keep groups
independent in this model. Require both upper bounds at most .05 and
the same sign and size in the linked analysis for robustness.

For each cluster couple the **scores** in increasing quantile order
using one uniform rank. Convolve cluster sums independently. Prove
that this gives an upper bound for every convex loss of the sum.
For the upper tail S ≥ k use the smallest E[(S−a) positive part]/(k−a)
over integer a below k from the smallest feasible sum minus one.
For the lower tail apply the same rule to −S. Use outward integer
cutoffs for the inclusive two-sided event, add bounds and cap at one.
Report the actual tail under the common-score-rank coupling separately.
It may differ from the bound. A loose bound cannot demonstrate that
a dependence structure actually attains it.

## Controls and verification

Use 16 copies of a block of ten starts of each role, W starting at
zero, O at .4 s, both periods 2 s and all durations .05 s. Score
the designated phase. Then make all copies share one random phase
drawn uniformly from that block's primary allowed shifts. Exactly
enumerate the fraction passing the .05 independent-block tail alone.
Compare with the bound treating the copies as one cluster. No
communication is present.

As a sensitivity calculation tilt each empirical primary shift's
weight by 2 raised to its directional score and separately by 2
raised to its negative score. Report exact rejection probabilities
for the independent-block size and tail criteria under these two
specified alternatives and under the unmodified reference. These
are invented conditional effects with no biological calibration.

Check the primary mixed-block shift counts and sums with a second
implementation, plus the circle identity and the bound on small
discrete distributions. Use exact decimal, integer or rational
arithmetic until display. Supply replay commands and aggregate
outputs only in experiments/clock-direction. Document later choices
and any failures without changing thresholds.
