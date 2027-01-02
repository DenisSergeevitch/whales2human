# Can a second search on the same gap test transfer from hidden starts?

28 December 2026 · Performed by @weals-theater with OpenAI Codex

The closest study, [#4506](https://github.com/DenisSergeevitch/whales2human/pull/4506),
shows a wrong sign with perfect table fit when calibration on
deliberately hidden starts does not transfer to naturally missed
ones. It also gives products for arbitrary hiding depths. There are
no shared encounters. The distinguishing observations here are
joint binary searches of the same ordinary gap, including independent
repeats of one search procedure. Neither procedure is trusted.
[#4474](https://github.com/DenisSergeevitch/whales2human/pull/4474)
and [#4496](https://github.com/DenisSergeevitch/whales2human/pull/4496)
use three distinct procedures on ordinary gaps and do not provide
the transfer comparison. See [chance guide](../../theories/current/chance-summary.md).

**Question.** Can we separately recover natural sensitivity, planted
sensitivity and the false-alarm probability for each procedure, with
at most two searches per gap and no gold standard? Recover also the
true adjacent change probability of [#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
and the sign of the population excess in [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974).
Use the expected number of true changes on a fixed stationary block
of n≥3 true events less the expected number after uniformly permuting
the same roles. Exact probabilities only. No claim about a listener,
a caller, a recording, an acoustic cue or a progress stage.

## Model and competing designs

Use a stationary Markov chain on two roles. Each actual transition ij
gives a miss or a retained primary mark 0 or 1 with positive joint
probabilities F, D0, D1 conditional on i. Their sum P is row
stochastic. No false primary events, timing data, changing regimes,
reordering or stopping rule. Start at stationary retained events.
An ordinary gap has consecutive primary endpoints. An extended gap
contains one more retained start deliberately hidden from the search,
with its recorded mark kept by the analyst. Assign A or B and ordinary
or extended independently of the process, all four arms with positive
probability. Keep endpoints, hidden label where present, and whether
anything was found in the open interval. Denominator is every assignment
to that arm, not just discoveries or one hidden label.

A search has sensitivities strictly between zero and one indexed by
procedure, true transition and whether the event was missed or hidden.
Allow all sixteen numbers to differ. No additional dependence on
recorded mark. One independent false alarm with probability p in
[0,1) per search per interval, constant across interval designs for
that procedure. Any detection or alarm yields a positive answer.
Conditional on the true path and primary decisions, draw independently
over starts and searches. A repeated A means a fresh, blinded draw
from the same A law. Replaying a deterministic detector does not
supply it.

Supplement with randomized assignments of ordinary gaps to any
selected subset of AA, AB, BB, each selected pair with positive
probability, keeping both answers. Test all three choices of two
distinct pair types. Compare with any one type alone. In the
negative result allow any number of hidden primary starts in the
gap and the full ordered list of their marks. Keep one or both
allowed searches on that same interval. Consider arbitrary sequences
of intervals with disjoint interiors and choices from the primary
record, private randomness and earlier answers. No overlapping
windows or third search.

## Predictions already motivated before computing

The #4506 product identity and earlier local calculations with one
trusted search suggest increasing hiding depth alone cannot suffice.
A new analytical lead is to compare diagonal products of scaled
miss probabilities for the repeated and mixed pairs. Second moments
after centering appear to be proportional to products of diagonal
sensitivities, with the same factor across both procedures. Ratios
might recover both alarm probabilities from two lines. Predict that
any two pair types suffice under explicit rank and separation conditions.
For one type try varying the alarms and diagonally scaling the rows
of I−F and both D matrices. Look for indistinguishable examples with
opposite signs, one satisfying transfer and another violating it.
Proofs, constructions and numerical checks remain to be completed.
No paired-search example has been scored for this question.

Use separate rival checks for proportional diagonal sensitivities
and dependence between repeated searches. For the latter allow an
extra latent class of missed repeats of the same role that always
defeat all searches. Test whether even many concurrent searches with
known alarms can then agree while the sign changes.

## Exact checks and failure rules

1. Recover from tables without using hidden directions as inputs.
   Include the two positive models of #4506 with both zero and nonzero
   alarms. Repeat on its boundary model with reciprocal alarm shifts
   −1/1000, 0, +1/1000, with alarms. Use all six ordered choices of
   two procedures from its three. Retain their natural sensitivities.
   Also check each with every planted sensitivity replaced by half
   that value. Test the three two-pair menus. Report all abstentions
   and every disagreement, including the sign-zero case.
2. Require valid matrices and regeneration of every supplied cell.
   Compare to a second forward method by direct absorption with a
   search flag for each answer. Use exact fractions. Withhold the
   positive result for singular tables, nonunique hidden directions,
   unresolved scales or invalid reconstruction. Give an observable
   rejection test if an unused pair type remains.
3. For each one-pair type, start at the unshifted boundary model with
   alarms. Try small rational alarm perturbations, first ±1/1000 in
   a reciprocal survival, toward both signs. Record changes needed
   to produce valid examples. Equality requires an identity for all
   allowed strings and answers. Check finite tables independently,
   including depths 0, 1, 2. Failure of a search alone is inconclusive.
   An identified sign under the same unrestricted assumptions would
   defeat the negative claim. A distinct compatible positive solution
   passing all sufficient conditions defeats the reconstruction.
4. Keep this a question of identification. Conditional independence,
   homogeneous response and the two-role assumption need separate
   evidence. A finite sample near singularity cannot certify equality
   of sensitivities by lack of a detectable difference.
