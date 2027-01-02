# Can a nonlinear decision rescue timing when at most one call has a dip?

26 December 2026 · exploratory measurement test by @weals-theater with OpenAI Codex

## Why change the question?

In [#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381)
one pair out of 14,593 could give a slowdown a **positive** score
on either trace, protecting against onset, pace and varying widths.
[#3439](https://github.com/DenisSergeevitch/whales2human/pull/3439)
found more comparisons with triples.
[#3466](https://github.com/DenisSergeevitch/whales2human/pull/3466)
bounds disjoint comparisons of all sizes at four. These results,
the inputs, individual timings, earlier clipping and movement checks,
and the concentration on 2 and 19 March 2015 are already known.
We have not run the isolated-dip programs or counted their support.

The positive direction matters if both traces can contain a dip.
Suppose instead that at most **one** trace can contain it, and we
must say **which one**, or neither. The sign of a difference could
locate the active trace while its absolute value detects activity.
Test whether this assumption makes many more disjoint pairs usable.
The exclusivity assumption is deliberate and unverified. The same
whale could react twice. A difference could also precede the call.

## Inputs and scope

Use exactly [#3466's roster and spacing](https://github.com/weals-theater/whales2human/blob/da7b932de5ebf55a4fa68259836a6c69208957bd/experiments/end-capacity/plan.md).
Require its 23 input hashes, both T-429 selection readers at b3bc4525
and [the #3381 reader](https://github.com/weals-theater/whales2human/blob/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard/cohort.py).
Require the pinned digest, 599 non-wearer targets and 3,010 matched
moments. Three invalid gap lists and 45 calls without a same-tag,
same-click-count partner at least 10 s away leave 551 calls on 19
tags, 14 dates and seven groups linked through modal wearer names
across 22 original tags. Require 14,593 candidate pairs. Stop on
disagreement. Use S19A line numbers with header one.

Dominica Sperm Whale Project recordings via Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 and
Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture)
for selection only, retaining the original orientation limitations.
All dates including S01 overlaps are spent. No movement scores,
splits, forecasts or animal claims. A non-wearer mark establishes
neither caller identity nor hearing. Missing labels cannot establish
silence. Complete retrospective calls and later labels are used.

Within a pair require equal tag and click count. Within **and**
across pairs require every same-tag start distance strictly over
18 seconds using printed decimal TsTo. No call reuse. A tag can
supply multiple pairs. Disjoint measurements need not be independent.

## Observation game

Take the 61 times k = 1.5, 1.6, …, 7.5 seconds after the first
click. H(a,b) is the vector of overlaps between [a,b] and each
[k−.5,k+.5]. Use exact ticks of 10⁻¹⁶ s. Put d equal to the sum
of printed gaps and p = min(3,(nClicks−1) ICI1). A dip has any width
from 1 to 3 s and any center in d+2.85 to d+3.15. It contributes
A H(a,b) in deficit coordinates, with arbitrary A ≥ 1 on an active
trace and zero otherwise. No clipping. This is a deterministic
template model, with one unit setting the scale of the noise bound.

The two traces have any common additive background and unrelated
coefficients on 1, k, all H(3−r,3+r) for r=.5,.6,…,1.5 and that
trace's pace H(p+2,p+4). Also allow additive error on **each trace**
with every absolute entry strictly below g/4, g=.00010001 as in
#3466. Thus the trace difference has error strictly below g/2 per
coordinate. These are bounds for a mathematical comparison. They
do not describe the noise in these tag recordings.

**Primary.** One real linear measurement of both traces followed
by any deterministic decision must always distinguish neither,
first only and second only. Because the nuisance coefficients are
arbitrary, a useful measurement must cancel them, hence be a row
w on the difference with absolute sum normalized to one and killing
both sets of controls. For an active trace the scalar must keep
one sign throughout its connected pulse family. Its magnitude for
unit amplitude must be at least g, else open noise intervals overlap
the null. Unbounded amplitudes mean equal signs on the two active
alternatives would overlap. Thus, after one global sign choice,

    w · v ≥ g for every allowed pulse v of either trace.

This condition suffices with a two-sided threshold at ±g/2.
Check the reasoning and continuity at the endpoints explicitly.
Compare with binary detection of any activity when either or both
traces may be active with independent amplitudes ≥1. In that case
opposing signs can cancel. Check whether arbitrary decoding of the
single scalar then recovers exactly the positive-direction condition
of #3381. Do not generalize that conclusion to more than one scalar.

**Secondary.** Also bound the isolated-dip problem for an arbitrary
decoder of both complete profiles. Every scalar success works. A
pulse that is itself a nuisance is indistinguishable from the null
even with access to the complete profiles. Exclude such pairs. For
example, d within .15 of zero or of either pace admits a protected
pulse. A difference of traces suffices for exact ambiguity because
the common background is arbitrary. A mixture of pulses does not
by itself prove impossibility for a general decoder. Report a gap
where needed. No empirical fit of a nonlinear classifier.

## Decisions and certificates

Compute the maximum number of disjoint usable pairs. Predict a
packing of **at least 20 isolated-dip scalar pairs on at least five
linked groups**. This would provide five times the capacity count
in #3466 and the minimum group count in #3439 under changed
assumptions. An explicit packing meeting both thresholds supports
the prediction. An upper bound below either rejects it. Otherwise
leave open. Report lower and upper counts by date and overall,
groups covered and results after removing 2 and 19 March together.
Report the corresponding arbitrary-decoder bounds and the #3381
baseline. Do not use any positive example to infer a listener effect.

* For a fixed pair, minimum gain occurs at a vertex because H is
  affine in each cell. Intersect the four width and center boundaries
  and the lines a or b = k±.5 inside the polygon. Use signed linear
  programs to propose weights. Check exact homogeneous equalities,
  unit budget and every vertex after rational reconstruction. A
  smaller nonzero budget can be scaled up. For exclusions unique to
  the scalar case allow mixtures of admissible pulses equal to a
  nuisance combination, including exchanges of endpoints between
  two protected width-two pulses when the new widths and centers
  are allowed. More generally a nonnegative mixture of total mass
  one within strict coordinate error g of a nuisance combination
  excludes the scalar by the absolute budget. Check all bounds
  exactly. A solver status alone proves nothing.
* Construct a graph per tag. Use all pairs passing necessary checks
  as an upper graph. Search for disjoint edges obeying spacing,
  using matching, integer programs or branching. Verify actual
  packings and spacing. For upper bounds use interval counts on
  allowable positions, per-click-count limits, vertex covers,
  branch certificates or exhaustive integer recursion. A failed
  candidate may remain in the upper graph. Aim to close bounds,
  withhold optimality wherever any gap remains. No need to classify
  an unused pair unless the bound depends on it.
* Check at least 100 small synthetic graphs with seed 34661,
  comparing bound and selection logic to exhaustive enumeration.
  Include direct tests of the decoder on the null, both isolated
  cases and a two-active cancellation, plus a common pulse negative
  control for the older criterion. Rebuild final bounds from the
  pinned inputs. Keep raw records and exploratory tables private.
