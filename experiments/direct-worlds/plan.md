# Can different accounts of who clicked share the receiver trajectories?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#3335](https://github.com/DenisSergeevitch/whales2human/pull/3335)
fits two abstract lag curves on these very marks. Its two paths
need not arise from two sources and a common receiver geometry.
[#3435](https://github.com/DenisSergeevitch/whales2human/pull/3435)
fits one source by allowing a receiver to switch between direct
and reflected rays. Can **two physical sources on direct rays**
explain the same observations, with different speakers on the
last two series of a disputed quartet even if the positions of both
receivers and both sources are fixed across the two assignments?
Can **one** source with reflections also use those receiver tracks?

Hypothesis: both excerpts allow two stationary sources on direct
rays but exclude even one moving source on direct rays. Stronger
counterexamples would leave caller assignments or even the source
count ambiguous at fixed receiver positions. We have seen the
marks, previous exclusions, clock and single-source fits. This
is a different existence test, not new data or a blind forecast.
No new geometry has been scored. No identified caller, listener,
behavior, response window or replication. No change to the bar.
The comparison is between entire explanations of each completed
excerpt. Incorrect links and uncalibrated errors are serious rivals.

## Fix the inputs

Use the two sw090a/b excerpts of 31 March 2015 off Dominica.
One spent date overlapping S01. No pooling, training or holdout.
Dropping the date leaves nothing. Verify these SHA-256 digests
before selecting marks, using the [#3435 releases and credit](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/README.md).

```text
17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  s19a.csv
61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b  pairs.csv
3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371  sw15_090aprh10.mat
277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8  sw15_090bprh10.mat
```

* [S19A](../../SOURCES.md#s19a-retagged-deployment), DSWP and
  Assayag et al., aab40e2. @lemonleks'
  [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  links at 986269c. Link only. Select unique links at both ends
  within S19A sw090a/b matching (Tag, REC, Bout) on both sides
  of header-inclusive lines 2092/2377 or 2173/2460. From TsTo
  add positive finite ICIs up to nClicks or first invalid interval.
  In each link match clicks within 1 ms inclusive on time elapsed
  from row start. Require unique match both ways. Veto either
  mark within 1 ms inclusive of a mark from a different row on
  that tag anywhere in the deployment. Keep all 34 links with
  156 pairs and 42 with 226 or stop. Index pairs by A line then
  original click order. Never change links or use pulse labels.
* [S06](../../SOURCES.md#s06-depth-and-posture), Jacobs et al.,
  Mendeley v2, CC BY 4.0. For each tag take p in metres at 10 Hz
  with sample zero at local zero. Include from one sample before
  floor((earliest mark in ms − 0.5)/100) to one after
  ceil((latest mark + 0.5)/100), inclusive. Require indices after
  3 s and before 36851 s on A and 32423 s on B.
* Use the [published clock](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/results.txt)
  from other [S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales)
  detections, Marques and the tag teams. No refitting. A is
  physical time. B time t becomes b + qt, in ms.

```text
b = 29786908090383526662348837183541179206057099/20545125743756161823323224537000000000
q = 205450067768625183022964074073/205451257437561618233232245370
```

## One direct source

Assume straight direct travel at c = 1500 m/s and independent
corrections strictly inside ±0.5 ms on each local clock. Each pair
marks one distinct emission. For a single source and two receivers
all moving at up to v = 5 m/s, compare every two pairs in each
excerpt. One receiver's travel distance can change by at most v
times the sum of elapsed emission and reception times. Order must
agree since v < c. A positive true reception interval x allows
an emission interval in [x/r, xr], r = (c+v)/(c−v). For a negative
interval reverse the endpoints. Apply this monotone envelope to
both ends of the signed observed difference ±1 ms on each clock,
scaling the B interval by q. Count disjoint closed envelopes,
give the largest gap and count whole-link removals one at a time
leaving at least one contradiction. Repeat with ±1 ms per
timestamp as a stress test. Overlapping envelopes do not prove a
fit. Disjointness excludes even moving direct sources **if
there is just one**, without assuming receiver separation.

## Two direct sources

For each excerpt seek two different stationary point sources,
both used, separated by at least 50 m to avoid a near-coincident
copy. Allow independent geometries across excerpts. Require each
source depth in (0,1000] m, each marked slant range in (0,2000] m
and the same clock, speed and timing rules as above. Use direct
arrivals only. Each linked series belongs to just one source,
without any switch between its retained clicks. As in #3335,
two series with strictly overlapping measured spans on **both**
tags must be different. Specifically, on each tag the later first
retained mark must precede the earlier last retained mark.
Additionally require actual emissions of series on the same
source not to interleave. Their closed spans must be disjoint.
Within each series require strict emission order. No refractory
floor. Unmatched marks and unobserved rays are unconstrained.
A marked difference in source locations has no biological meaning
here. The 50 m is a construction target, not a measured distance.

Both receivers must use one pair of three-dimensional trajectories
for all rays and sources within the excerpt. Require continuous
speed ≤5 m/s, acceleration magnitude ≤2 m/s² and positive depth,
agreeing within 1 m with every selected pressure sample. Throughout
the union from the earliest possible to the latest possible
reception require simultaneous receiver separation ≤20 m. These
are the [#3435 challenges](https://github.com/weals-theater/whales2human/blob/040a3c047a858c3852bb7d16f4c18787f28b107a/experiments/common-tag-clock/plan.md),
not calibrated bounds.

Use rational cubic splines with uniform step 500 or 250 ms in local
or physical time. For piece parameter u in [0,1] the four controls
have weights ((1−u)³, 4−6u²+3u³, 1+3u+3u²−3u³, u³)/6.
Check all first and second control differences divided by physical
step and step squared respectively. The derivative curves are
convex combinations of these quantities. Require positive control
depths. Bound simultaneous separation by norms of relative controls
for a common grid, or the four Bézier controls on each piece split
at either knot list. With piece length h and relative position R
these are R(0), R(0)+hR'(0)/3, R(h)−hR'(h)/3 and R(h).

For each pair choose an emission time in the strict intersection
of its two allowable intervals. At local endpoints T ± 0.5 ms
evaluate c times converted time minus distance from receiver at
that time to the source. This function is strictly increasing.
Enclose distances by rational bounds at most 1 nm apart. Divide
by c for time. Select an interior rational, e.g. the midpoint of
the inner intersection, then independently check arrival signs
at both ends and bisect to below 0.000001 local ms. Enforce range
and ordering on the actual solutions. No numerical tolerance on
any inequality. Assignments, positions and solver parameters can
be explored freely. Only exact certified examples count.

## Which alternatives fit?

1. Primary verdict per excerpt: one direct source excluded by
   a disjoint comparison and two certified stationary direct
   sources sufficient. Require both excerpts for a joint result.
2. Fix both source positions and both receiver tracks. Can
   **ABAB and ABBA** both fit the four consecutive A lines
   beginning at 2092 or 2173, with A and B here naming emitters,
   not receivers? Keep all assignments outside the quartet
   unchanged and recheck every constraint. If this fails, report
   separate fits or wider changes as weaker results.
3. Keep those receiver tracks. Can **one stationary source**
   with a direct or a single flat-surface reflection chosen
   independently for each tag and mark also fit all pairs?
   Reflect by negating source depth. Same clock, depth, range,
   error and motion rules. As in #3435 no series or overlap rule
   on the one-source account, and no detection requirement for
   unmarked rays. Count the echoes per tag. If successful this
   would isolate the role of path attribution at fixed receiver
   positions. In both comparisons emission times and admissible
   timing corrections may differ between explanations.

If 20 m fails search, try 30 and then 40 m as secondary scales
for unresolved examples. Also report the direct lower bound on
required receiver separation from the largest absolute corrected
lag: use max(0, |A−b−qB|−0.5(1+q)) times (c−v), in consistent
units. A failed search never excludes the model. Record search
failures, witnesses and limitations. Test an exact planted direct
case, a single-source contradiction, overlapping rows, a mirror,
and rejection on speed, separation or timing. Verify the decisive
counts and geometry with an independent calculation. No inference
of who was heard, silence, likelihood or translation follows.
