# Can one moving stereo path fit all three clicks at once?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Exploratory reuse.** The sphere argument below, previous scores
and the disputed assignment were known before this plan. No joint
triple scores were available. Codex will implement the calculation
and separate numerical checks.

## Motivation and what changes

In [#4246](https://github.com/DenisSergeevitch/whales2human/pull/4246)
one choice of second clicks among openings checked with
[#4249](https://github.com/DenisSergeevitch/whales2human/pull/4249)
changes the test of compulsory half adjustment. Hold all untested
rows listed, use the restricted panel, independent ±1 ms stamp
errors and one latency per deployment in [0,50] ms. Find the
unique stereo opening where switching the seconds alone restores
compatibility with the timing rule. Use this only to report its
outcome. No timing feature enters the acoustic decision.

* Our earlier local exercise considered a single moving path for
  **four** unassigned cuts from each opening, with six separate
  pairwise necessary bounds and a constructive upper bound. It
  could not decide which second belonged to which start.
* [@abarsegov's later-anchors study](https://github.com/abarsegov/whales2human/blob/c03fee4621d2b1c8733a895cb9a423165d4f960c/experiments/later-anchors.md)
  already compared each start and candidate second separately
  against a common third, testing both third orders. Only 11/33
  held-out controls were uniquely correct. Of 15 eligible openings,
  five supported only the listing, four allowed both, and six
  allowed neither, including the disputed one.
* Here each proposed path through a triple must use **one and the
  same corrected middle spectrum** for its two steps. The two
  endpoints can move relative to it. Try every second and third
  permutation, with no delay, level or source-label preference.

## Fixed measurement

Use [S07](../../SOURCES.md#s07-wham-clips), Dominica Sperm Whale
Project via Project CETI, Paradise et al. [WhAM](https://arxiv.org/abs/2512.02206),
[audio revision](https://huggingface.co/datasets/orrp/DSWP/tree/a2e5d6dd02fc60343e1288c33314e14e8b7aa5be)
CC BY 4.0, and [S19A](../../SOURCES.md#s19a-retagged-deployment)
from the same field project, Assayag, Gero, Paradise and Diamant
([2026](https://doi.org/10.1080/09524622.2026.2684665),
[CSV revision](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv),
separate terms unclear). No audio, marks, identifiers, times or
rows redistributed.

Reuse the digest checks, @egbred mapping, activity blocks, isolation,
120-frame symmetric Hann windows, 3–35 kHz spectra and four original
cuts from the [#4249 plan](https://github.com/weals-theater/whales2human/blob/6a65d9d37f75b9c8085c027fc826e24744d0fae4/experiments/second-pairing/plan.md).
Extend these cuts to triples under the
[later-anchors rules](https://github.com/abarsegov/whales2human/blob/1cd0958de0acca28a72a9b1eb8d55e9cd7024216/experiments/later-anchors-plan.md)
by an independent implementation. Require both third marks after
both seconds. Use the earlier crop if the whole 721-frame window
fits, otherwise the aligned later crop, always with its own noise
floor. Verify the original four cut signatures and reject repeated,
overlapping or shared cuts. Check 22 openings and 98 isolated calls
become 15 openings and 97 triples. Resolve discrepancies before
interpreting the pivotal case. Only one reused deployment, with
no independent date.

## Joint fit

At each frequency a two-channel complex vector determines a line.
Allow an arbitrary complex scalar for each click and bin. Distances
between lines are angles in [0,π/2], the arccosine of absolute
normalized inner product. Allow a line to move by at most

    δ(f) = min(π/2, π f h)

per step. Primary h = 2.5 microseconds, suggested by 25 microseconds
per second over a reference 100 ms in the earlier motion exercise.
This is a fixed angular allowance for each step, independent of
observed gaps. No physical rate assumed. A relative phase delay
change of that size fits the allowance, as do many nonphysical
motions with independent choices across bins. Repeat at h = 0 and
5 microseconds, recalibrating independently at each allowance.

Minimize the largest of the three relative Euclidean errors of
orthogonal projection onto the proposed lines, pooling energy over
frequencies separately per click. Map the measured unit lines to
unit three-vectors q with doubled angles. At each frequency optimize
one common middle vector m. The closest possible endpoint has
normalized squared error

    (1 − cos(max(0, arccos(q · m) − 2δ)))/2.

For the middle use δ = 0. Weight by that click's fraction of energy
in the bin. Prove the convex relaxation |m| ≤ 1 is exact for three
vectors and derive independently checkable upper and lower bounds.
A numerical solver flag alone cannot separate decisions. Give an
artificial example where even every pair separately fits but a
common explanation fails. Test duplicated clicks, exchange of both
channels, phase and level invariance and reversal of a triple.
Compare against an independent calculation using complex lines and
direct projections. Also compare the weaker maximum of three
separate optimal pair costs with allowances δ, δ and 2δ using the
**same** primary triple tolerance, without readjusting that limit.

## Decision fixed before scoring

For each held-out block, set the tolerance to the nearest-rank
90th percentile of isolated triple errors on **other blocks**.
Require at least 12 references and two training blocks. Propagate
the upper and lower bounds through that quantile, both train fits,
both permutations of thirds and the choice of seconds. Require a
strict separation exceeding 1e−6 in error from the relevant
threshold. Label unresolved if an outcome cannot be certified
numerically. Keep counts of both, neither, only listed, only
exchanged and numerically unresolved. Check that swapping the
order of presentation cannot change the result. A repeated second
on both sides must never give a unique assignment.

Score controls first. Within held-out block, order eligible isolated
triples by start within each role and zip without replacement to
make the same 33 pseudo-openings as the earlier study. They have
known pairing by construction and lack simultaneous interference.
I predict at least two thirds uniquely correct and at most one
uniquely reversed at the primary allowance. A miss on either count
retires this forecast. Also require at least 12 controls in three
blocks. Abstentions stay in the denominator.

Then score all eligible actual openings. For the disputed case
require a unique outcome at the primary allowance and after each
single additional calibration-block omission, plus the control
gate. Report omissions also on the remaining cases. Even a pass
would distinguish path fits on a selected retrospective subset.
Interference, multipath, crop or label error, omitted pulses and
unknown channel changes remain open. No correction to annotations
and no claim of a listener or a response.
