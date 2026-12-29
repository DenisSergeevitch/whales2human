# Can deliberately hiding one recorded start calibrate two searches that never work together?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex

## Problem and prior information

Suppose the primary annotation misses starts and confuses the roles of
those it retains. [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
motivate our target, the sign and size of excess switching in the true
two-role record relative to uniform shuffles of each true block.
[Three searches in #4474](https://github.com/DenisSergeevitch/whales2human/pull/4474)
use passive gaps. The fixed primary detector in
[#4496](https://github.com/DenisSergeevitch/whales2human/pull/4496)
leaves an ambiguity when one pairing is missing. I know its row
scaling proof and the partial results. Even the two available pairings
there require two searches to operate on the same gap. Here **only
one search will ever examine an interval**. It is the analyst who
changes the interval shown to the search.

Hypothesis: two different searches can suffice under a transport
assumption if we sometimes deliberately suppress the *middle* of
three consecutive primary marks before review. Keep its mark for the
analyst. Do not tell the searcher it was suppressed. Test if there
is a sharp difference from thinning the records after the reviews.
In particular, test whether one search can stay ambiguous when the
analyst suppresses arbitrarily many known marks and remembers all
their recorded labels. A second question is whether only a known
external count of suppression, with no label information, is enough.
If time permits, contrast the two summary formats.

## Experiment

As in #4474 let F,D₀,D₁ have strictly positive entries. P = F+D₀+D₁
is the true stationary two-state Markov transition. On each true
transition ij generate a missed start or a primary mark by these
joint probabilities, independently conditional on the path. There
are no inserted or reordered primary starts. Consider stationary
blocks at retained events. On a random sample of neighboring
recorded endpoints, review the gap. On another sample ask for a
review from a primary mark to the second next primary mark with no
indication of how many are hidden. Analyst retains the original
endpoints, the middle label if any and the binary answer. Choose
interval design and reviewer A or B independently of the process
and each other, all four arms with positive frequency. Treat all
assignments as denominator, including agreements.

For reviewer k each true start in the open interval can independently
be detected with sensitivity in (0,1) depending on ij and k. Use
the **same** sensitivity on naturally missed and artificially hidden
starts of the same transition. Permit a separate false alarm pₖ
in [0,1) once per presented interval. Return whether anything was
found, regardless of count or location. Independence across starts
conditional on the true path and primary outcomes. We posit no
joint response law between the two reviewers. Searchers see no
other annotation history or planted labels. We do not use durations.
For statements about whole records allow one pass partitioned into
such consecutive gaps, with choices from primary marks and past
answers. No repeated independent visits to the same hidden start.

## Analysis before implementation

An algebraic idea came first. Use silence and primary triple tables
to isolate marked transition operators multiplied entrywise by
scaled failure probabilities. Seek row and column directions for
which each pair of labels has the same multiplicative failure ratio.
The two directions on one side should force common roots in the
quadratic equations on the other. Try gcds of small minors and check
orientations using unplanted gaps. Intersect two lines for false
alarm calibration. For one reviewer try a scaling of diagonal misses
and the alarm factor that preserves the miss and suppressed-start
operators simultaneously. No numerical test of these planted-gap
predictions has been made yet.

1. Aim for sufficient observable conditions and exact reconstruction
   up to a role swap, with an open set of successful examples.
   Failure of the test alone proves no ambiguity. Regenerate every
   input and verify positivity and stationarity. First use A and B of
   the two #4474 examples, with and without false alarms. Check all
   three choices of two out of three in both orders. Include the
   family near zero true excess in #4496, constant detection rates
   and indistinguishable reviewers. Report failures.
2. Attempt exact opposite true switching signs with identical full
   one-reviewer laws. Check through at least three hidden retained
   marks under each label string and independently enumerate true
   changes on blocks of lengths 3–6. The analytic proof must cover
   arbitrary finite lengths. A surviving pair under the proposed
   sufficient conditions would falsify the recovery claim.
3. Compare with deleting marks after review and with separate
   sensitivities on natural and planted misses. Try to construct a
   mechanism that agrees exactly with a recoverable model while
   reversing its conclusion if transport fails. For a positive result
   give a direct implementation and a second forward check using
   independent first-step or absorbing-state equations.

Synthetic population identification only. No whale records, dates,
recording time, shared test set, playback, recipient or biological
prediction. Primary selection by audibility makes transport a strong
untested assumption. Search duration, salience, shared echoes or
preferential inspection could violate it. Do not infer field power
or progress stages. See [chance controls](../../theories/current/chance-summary.md).
