# How many disjoint comparisons can any number of calls supply?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory
measurement audit on previously used Dominica encounters

## Why counting triples cannot answer this

[#3381](https://github.com/DenisSergeevitch/whales2human/pull/3381)
found one usable pair in 14,593. In the [original
#3439 test](https://github.com/DenisSergeevitch/whales2human/pull/3439)
a joint timing comparison worked even where each pair failed.
Its first 435 qualifying triples reused a single call. The later
audit has 722 more numerical passes in 3,011 candidates. Four
omit line 1074, including the verified example 644, 838, 845. A
dual calculation supplied the second count. Replaying the full set
of rational certificates and the supplemental diagnostics continues.
We know the roster, pair and triple checks, prior movement and
sensitivity results and a two-group upper bound from that work.

**Compare two possibilities on exactly those same 551 calls.**
Larger sets could supply many disjoint comparisons, or a few
individual calls could still be necessary, even after admitting
every subset. An upper bound needs to cover **sets of every size**.
A list of successful triples or a greedy selection cannot do that.
This audit asks how many composite measurements we can make without
using a trace twice. It uses no new encounters and estimates no
behavioral response, power, or translation progress.

## Scope

Use the unchanged [#3381 roster and reader](https://github.com/weals-theater/whales2human/tree/3cb6ca137854eaa44dd294e0bfc4db685280eea9/experiments/width-guard)
and the [#3439 timing controls](https://github.com/weals-theater/whales2human/blob/b95a5485a5cdb5f54633ddd5759df5718ef8b496/experiments/three-endings/plan.md).
Require the 23 hashes of [T-429](../heard-call.sha256), both selection
readers at b3bc4525 and their digest. All 599 non-wearer targets and
3,010 comparison moments must agree. Exclude three invalid gap lists
and 45 calls without a same-tag, same-click-count partner at least
ten seconds away. Require 551 calls on 19 tags, 14 dates, seven groups
linked through modal wearer names over the 22 original tags, and
14,593 eligible pairs. Stop on a mismatch. Line numbers use header 1.

Dominica Sperm Whale Project recordings, Assayag et al.
[S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2 and
Jacobs et al. [S06 v2](../../SOURCES.md#s06-depth-and-posture).
S06 is for cohort membership only, retaining the original orientation
issues. All dates including alternate annotations such as S01 are
spent. No training, testing split or inference across recordings.
The label need not identify a caller, the wearer need not hear the
call and the timing could be anticipated. A missing mark proves
nothing about silence. Use complete retrospective calls only.

A comparison contains **any subset of two or more distinct calls**
on one tag with equal click count. Include the known passing pair
and triples containing it. Require all start times on the same tag
across and within kept comparisons to differ by **more than 18 s**
using exact printed TsTo. This is the disjoint-trace rule of #3439
including clock shifts. Different tags permit the same clock value.
Disjoint inputs need not be independent animals, bouts or dates.
For upper bounds drop even the spacing rule, retaining no reuse.

## Measurement

For each call let d be the sum of its printed gaps and
p = min(3, (nClicks−1) × ICI1), in seconds. At k = 1.5, 1.6, …, 7.5
after the first click form H(a,b) from the 61 overlap lengths of
[a,b] with [k−.5,k+.5]. Use integer ticks of 10⁻¹⁶ s. The proposed
dip in turning has width 1 to 3 s and center d+2.85 to d+3.15.
Take all vertices V at intersections of the four boundary lines in
(a,b) and a or b equal to k±.5 within the polygon. This suffices
by piecewise affinity. Every row w has absolute sum at most one.
Rows within a comparison sum to zero at each k to remove any shared
profile. Each row also kills its own nuisance columns N, namely
1, k, H(3−r,3+r) at r=.5,.6,…,1.5 and H(p+2,p+4). They remove
each baseline, slope, first-click dip and pace prediction.

For each row and each v in its V require

    (α w⁺ − w⁻) · v ≥ g = .00010001

with w⁺ and w⁻ its positive and negative parts, both nonnegative.
This gives the .0001 floor after the .00000001 deduction of #3439.
Use α=1 as primary and α=1/2 separately, allowing each sample to
lose independently up to half of the true dip. This stresses the
sign near zero, without a claim that the measurement actually
clips in this fashion or that clipped nuisances are canceled.

## Target and decision

Let M be the maximum number of disjoint qualifying comparisons.
Predict **M ≤ 5** for the primary test. At least five linked groups
were needed in #3439, and six comparisons would be the first chance
to have five comparisons after losing one. Even six could be on one
date. An exact upper bound ≤5 supports the capacity prediction,
six constructive disjoint examples defeat it. Otherwise leave the
threshold open and report both bounds. Give the second interval at
α=1/2 independently. Count dates and linked groups represented by
the lower and upper certificates. Compare against a packing limited
to pairs and triples. Report any additional sizes and the effect
of omitting the date of the known pair (2 March 2015). No movement
scores, animal claims or sampling confidence intervals.

## How to certify both sides

* **Lower.** Give explicit disjoint sets and rational weights.
  Check every equality, budget and vertex gain exactly. Verify
  all start differences inside and between sets, across click
  counts too. For construction we can solve linear programs with
  positive and negative parts and convert their proposals to rational
  rows by solving the homogeneous equalities exactly, rounding free
  coordinates then rescaling. Any valid witness supplies a lower
  bound, regardless of the solver or the order of search.
* **Upper.** Name individual calls covering every possible qualifying
  set. Delete those calls, then prove that no surviving class admits
  even one qualifying subset. Every disjoint comparison must consume
  a different deleted call. A class with at most one remaining
  candidate is immediate. We may remove calls and whole classes
  using the exact singleton, common pulse and nested identities
  in #3439. Those also hold for α=1/2 since a complete dip remains
  possible. In other classes seek the certificate below. If needed
  charge every unresolved call, or bound its class by half the count
  rounded down, explicitly labeled as a weaker counting bound.
  Sum separate class bounds and also report by date. Neither a
  solver failure nor a failed search proves absence.

For each surviving call i form a nonnegative combination of its
vertices m_i, with total weight t_i > 0. Seek a single vector b
and arbitrary nuisance coefficients u_i such that componentwise

    α m_i − .0001 t_i ≤ b + N_i u_i ≤ m_i + .0001 t_i .

For any row in a qualifying subset, its product with the middle
vector would be at least (g − .0001)t_i, strictly positive.
Yet the sum across that subset is zero by nuisance cancellation
and the shared profile. This contradiction applies to **any
nonempty subset**, even when some calls play no part at all.
Use exact rational comparisons. An alternative certificate may
have t_i=0 on some calls. It excludes sets containing any positive
weight call. Remove those and repeat on the rest.

Search is only for certificates. Candidate sets can come from
the previous pair and triple tests, a linear relaxation over a
whole class, or smaller subproblems after deleting calls.
One relaxation assigns each call split nonnegative weights
with total mass one across the class. Require row gains at least
.0001 times that row's mass. Unused rows can be zero. Every
qualifying comparison fits after rescaling. A successful relaxation
alone cannot count as a qualifying comparison. Search for a small
cover by branching on members of surviving sets or using a hitting
set program. Try to close the intervals and give both endpoints
if they differ. Only verified bounds count, never optimality or
infeasibility reported by floating-point software alone.

## Independent checks

Reconstruct the exact controls and overlaps separately from the
optimization matrices. Check at least one known passing pair,
the 162/998/1074 triple and a shared-template negative example.
On at least 100 small synthetic classes using seed 34391, compare
the proposed cover and packing bounds with direct enumeration of
all subsets and their disjoint packings. Use exact small instances
or exclude numerically indeterminate labels from any comparison
with numerical enumeration, reporting all such cases. Report any
contradiction and withhold the affected bound until resolved.
Keep inputs and new working tables out of the public tree.
