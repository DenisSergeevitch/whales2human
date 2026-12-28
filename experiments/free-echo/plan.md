# Can variable surface paths preserve the gap in #3350?

26 December 2026 · exploratory · @weals-theater with OpenAI Codex · before scoring

Take the same two previously used 31 March 2015 sw090 conversations
separately. Freeze the selection, pressure joins and units of #3360,
including the 156 and 226 matched marks and their error budgets.
Its pressure and timing results are known. This is a new necessary
test on those inputs. It supplies no fresh encounter or caller labels.

A single moving source must explain both tags of each matched mark.
Choose a direct (D) or single planar surface reflection (R) independently
on each tag for every mark. Permit missing arrivals, arbitrary order
of emissions, repeated marks from the same emission, variable mean
travel times and variable reflection delays. No J, H or lag rate.
Keep the fixed horizontal plane, constant propagation speed C and
speed bounds U,V on source and receivers, below C. The primary
question asks if distinct emissions can stay at least g=17.173325 ms
apart, the reported joint optimum in #3350. This is a benchmark, not a
physiological assumption. Also test g=0 with no spacing floor.

Closest comparison is
[#3360](https://github.com/DenisSergeevitch/whales2human/pull/3360).
Its constant means fail in the second at 60 ms excess with measured
depth. That could be an artifact of requiring constant means and common
rays across receivers. The competing model here permits either ray on
each tag, even two sightings of the same emission. We test if pressure
still obstructs the spacing in
[#3350](https://github.com/DenisSergeevitch/whales2human/pull/3350).
Also report the original 50 ms spacing target there, and 10 and
25 ms. Evaluate all four benchmarks and zero at each control.
[Earlier four-buoy test](../../theories/current/surface-delay-budget.md)
requires a putative copy. Here we do not designate one. This is
retrospective, with neither movement forecast nor recipient outcome.

## Mark and pressure selection from [#3360](https://github.com/weals-theater/whales2human/blob/0cf6eb53b8ecf6ca5a1e96232c564f7907ab7c0b/experiments/surface-ceiling/plan.md)

* Reuse the [#3350 input mask](https://github.com/weals-theater/whales2human/blob/0f1f2426e0425dfde6a5c85db05536c0c4431736/experiments/image-source/plan.md).
  [S19A](../../SOURCES.md#s19a-retagged-deployment) at aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93
  and @lemonleks' [#3074](https://github.com/DenisSergeevitch/whales2human/pull/3074)
  at 986269cf39559b823b2d07670f07982158bcd7b7. Header line one.
  Keep links unique at each endpoint within S19A sw090a/b.
  Require (Tag, REC, Bout) on A and B as for 2092/2377 in the
  first or 2173/2460 in the second. Start at TsTo seconds and add
  successive positive finite ICI1, ICI2, ... through nClicks or
  stop before first failed gap. Pair elapsed times from each
  row's own start within 1 ms inclusive, unique both ways.
  Drop a pair if either member is within 1 ms inclusive of
  another row on its tag across the deployment. Keep every
  remaining pair, no pulse, credit or overlap filter. Stop on
  count mismatch (34 series / 156 and 42 / 226).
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

## Pair bounds

Use ms, mm, speeds in m/s. For every two marks i,j let P be the signed
emission increment and T the measured arrival increment on one tag.
The true increment t lies within E=2µ+γ max(|T_A|,|T_B|) of T.
Let D(t)=V|t| and R(t)=√(D(t)²+4Z_i Z_j) with caps Z in mm.
Then −U|P|−Q(t) ≤ C(t−P) ≤ U|P|+L(t), where L=Q=D except
L=R on DR, Q=R on RD. This follows by mirroring one receiver
position as in #3360. On the other side use that reflection at fixed
positions can only increase distance. All Ct±D(t), Ct±R(t) increase.

For P≥g require one common point for the two tags in

    max(g, [C(T−E)−L(T−E)]/(C+U)) ≤ P ≤ [C(T+E)+Q(T+E)]/(C−U).

Also test the reverse order by swapping i,j. Allow P=0 if both tags'
intervals at g=0 contain zero, regardless of g. Thus two marks may
be copies. Ignore copy multiplicity and consistency of P across edges
to keep this a relaxation. For a distinct-emission control omit that
zero exception at g>0.

## Decision

Each mark has four states DD, DR, RD, RR across tags. Forbid any
pair of states failing every branch. Report both single-edge failures
(all 16 states forbidden) and whether one state per mark can satisfy
every pair, by complete constraint search or equivalent certified test. Give the largest g on the
.001 ms grid from 0 to 200 passing each test, or report failure at
zero or right censoring. Compare radicals exactly by integer squaring
after checking signs. Verify on synthetic trajectories, copies,
boundary ties and small exhaustive labelings.

Use C=1500, U=V=10, w=1 s, e=1 m, µ=.5 ms and γ=.0001.
Repeat with no pressure cap, constant 300 m caps, copies disallowed
and the combined #3360 stress setting C=1450, U=V=20, w=11.27 s,
e=5 m, µ=1 ms and γ=.0002. For controls report both verdicts
at zero and the benchmark. For each benchmark with primary settings list each
series pair with a single-edge failure and the maximum disjoint
count at mark and series level. For a within-series edge
count its series only once. Also give the signs and times of a
witness at the first failing grid point if a local failure exists
(tie by the string of ordered integer A lines and retained ordinals
compared numerically). A pressure exclusion requires
failure with measured caps even allowing copies and passage without
caps. A pass does not construct a source trajectory or a globally
consistent timeline. A failure depends on the links, assumed rays,
speed and error budgets, and any nonzero spacing floor.
