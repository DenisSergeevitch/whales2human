# How many sources does one receiver alone require at a specified click spacing?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [paired test](https://github.com/DenisSergeevitch/whales2human/pull/3361)
limits emission spacing at 14.615 ms on the .001 ms grid in the second
conversation. At the [#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350)
reference of 17.173325 ms a single pair is decisive. The B side alone
of that known pair already supplies a bound, even if a mark can be
a copy. This suggests a separate test of **how many deletions** are
needed for one, two and three sources using every mark on each tag.
False correspondences between tags could invalidate the paired test.
A bottleneck that depends on one mark, or on artifacts inside rows,
could be an annotation effect. We will test both possibilities.

Use each tag alone, no linking, synchronization between tags,
source labels, lag, direction or pairing of series. This will
also test whether there is any conditional need for a third
source beyond the two-curve gains in
[#3349](https://github.com/DenisSergeevitch/whales2human/pull/3349).
Both sw090 conversations are from one previously studied day
off Dominica, 31 March 2015. S19A overlaps S01. The pressure
values on linked clicks, complete timing pools, counts in the
previous tests and earlier matching scores are known. The new
whole-pool edit counts have not been scored. This is a feasibility
audit after the fact. Neither a behavioral prediction nor a claim
about the number of animals actually present.

## Inputs

Use Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93. Header on line one.
Use the [complete pools from #3345](https://github.com/weals-theater/whales2human/blob/5c879a5a14203df8453340f3a8431dbd8a11496e/experiments/free-path/plan.md).
Select every row having (Tag, REC, Bout) as on line 2092 for A
and 2377 for B, then 2173 for A and 2460 for B in the second
conversation. Reconstruct from TsTo seconds then add ICI1, ICI2,
... until nClicks, stopping before the first missing, nonpositive
or nonfinite gap. Sort each side by time, line, then click ordinal.
Every mark is available once, even ties. No #3074 links, pulse
spacing, caller labels, row or within-series constraints. As a
sensitivity only, delete on each tag all marks within 1 ms inclusive
of another row on that tag anywhere in the deployment. This second pool is called
isolated. Require counts 173/174 then 311/311 before, 167/170
then 295/291 after this deletion (A/B). Zero-based within-row
indices in output. Use only sw090a/b. The mask is held fixed when
testing further deletions. Each tag is a separate problem.

Use the [pressure rule](https://github.com/weals-theater/whales2human/blob/0cf6eb53b8ecf6ca5a1e96232c564f7907ab7c0b/experiments/surface-ceiling/plan.md)
as follows.

* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.
  version 2, sw15_090aprh10.mat and sw15_090bprh10.mat. Check
  [file hashes](../pair-range.sha256), 10 Hz fs, finite 1-D p
  after squeezing. No angles. The 090b initial fault and both
  release exclusions in [tools/s06.py](../../tools/s06.md) are
  outside the target. Require all samples used after 3 s and
  before 36851 s for A and 32423 s for B, the earlier listed
  B cutoff. Abstain on any missing coverage in a conversation.
* Use each mark's own clock in seconds, with the zero lag join
  motivated by [#488](../../theories/current/coda-clock.md) and
  floor convention of #640. Mark time t has a possible pressure
  join shift ±w seconds including any time-label error at the
  join. The sample at index k is at k/10 seconds, starting at
  zero. Take every integer k from floor(10(t−w)) through
  floor(10(t+w)), inclusive on both ends. Use the largest p
  there rounded **up** to .001 m, with minimum zero, add the
  per-read error e and 0.101 times the receiver speed cap V in
  m/s to allow movement to the mark from its preceding sample.
  This is Z, an upper bound conditional on pressure calibration,
  the join allowance and at most .101 s per pressure interval.
  Mark movement at the join is included in w. Permit different
  shifts for every mark. Do not infer dilution of the delay
  difference from this join window.

## One-tag inequality

Use ms, mm and m/s. Assume straight rays at speed C under a fixed
flat surface. All sources below the surface have speed at most U
and the receiver at most V. Each source may use a direct ray D
or one surface reflection R independently at each mark. Allow
copies of one emission, missing arrivals, no known direction of
motion and arbitrary emission order. Distinct emissions by the
same source have separation at least g. This is a conditional
parameter, never a biological floor.

For two observed marks in time order write T for their separation,
E=2µ+γT, a=T−E, b=T+E. Allow every state pair if a≤0. Also
allow all if A=(C+V)b/(C−U) ≥ g. For a>0 and A<g two different
sources are always allowed. For one source

* DD and RR fail. Same-ray increments must have the same order
  and emission gap at most A.
* DR can have a positive emission increment only up to A. For a
  copy or a negative increment the distance change must cover
  at least Ct at true separation t. Thus allow DR exactly when
  (C²−V²)a² ≤ 4 Z_i Z_j.
* RD requires a positive increment, and the mirror triangle bound
  gives (C−U)g ≤ Cb + √(V²b²+4Z_i Z_j). Allow exactly then.

These rules relax the two-tag inequalities in #3361. They ignore
global emission times, unobservable duplicate counts and joint
positions, so they give only necessary conditions.

## Scores

Primary C=1500, U=V=10, µ=.5 ms, γ=.0001, w=1 s and e=1 m.
For each source budget k=1,2,3 and each g in 10,17.173325,25,50
ms compute exactly the **minimum number of individual marks to
delete** so all remaining pair rules hold. One state per retained
mark in {1,…,k} × {D,R}. Minimize over assignments, allow disuse
of sources. Use finite-window dynamic programming or equivalent
exact method. Provide a feasible assignment and check objective
against exhaustive small cases. For primary settings also find
the largest g allowing zero deletions on the .001 ms grid [0,100]
or mark right censoring. Never use a weighted sum across tags.

Repeat the four benchmarks with constraints only between different
rows, only within the same row, without pressure caps (both switches
free) and with C=1450, U=V=20, µ=1, γ=.0002, w=11.27 and e=5.
The within-row test checks whether calling each row a clean
single-source sequence is itself in trouble at that spacing.
The between-row test keeps every mark free to change source.

For the 17.173325 ms reference call an obstruction robust to one
loss if at least two deletions are required on **both** tags, in
full, isolated and between-row (both masks) primary runs. Apply
this criterion separately to k=1 and k=2, per conversation. Also
show the result on either tag, all failed controls, and any
within-row failure. No confidence interval across marks.
No inference about hearing, behavior or identity. The challenge
is to avoid turning local annotation density into a head count.
