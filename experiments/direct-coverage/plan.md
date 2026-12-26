# How many unmarked direct arrivals does one stationary source need?

26 December 2026 · @weals-theater with OpenAI Codex · exploratory
follow-up to [#3379](https://github.com/DenisSergeevitch/whales2human/pull/3379)

We have seen the complete timing lists, the pressure readings,
the fixed-ray conflicts and smooth examples with three then
fifteen selected reflections. No scores yet of the direct-path
coverage test below. Same two conversations on one previously
used day, 31 March 2015 off Dominica (S19A overlaps S01).
[#3384](https://github.com/DenisSergeevitch/whales2human/pull/3384)
bounds delays in two March 26 examples. Here we ask about
coverage in a whole deployment, ignoring earliest caller
assignments. No listener outcome, forecasting or progress claim.

The matched #3379 marks can fit a smooth one-source trajectory if
only selected rays have to be observed. This assumption concerns
what was marked. A reflected mark could have a previously unused
direct counterpart elsewhere in the full annotation file. Ask how
often that possibility is still insufficient. Use the same paired
marks separately, every pair from a distinct emission and no
spacing floor. No clock drift, C=1500 m/s, µ=.5 ms, V=5 or 10 m/s,
same pressure tolerance 1 m. Include all S19A sw090 marks on the
same tag across the deployment as potential direct counterparts.
No extra pairing, caller or row constraint.

For each marked arrival i on a tag, let d_i be when the direct
ray from the same emission reaches this receiver. If the retained
mark is direct, d_i is its own time. Otherwise it is earlier.
For a marked reflection at true t_i, the difference between the
two distances at that receiver location is at most twice its depth.
The receiver moved at most V(t_i−d_i) between the two arrivals.
Thus 0≤t_i−d_i≤2Z_i/(C−V) = B_i, in ms for Z in mm. Bound
Z_i at nominal time T_i using each bracketing 100 ms pressure
sample k by p_k in mm plus 1000+V(|T_i−100k|+µ). Use the
smaller bound, with #3379 validity checks.

The unknown d_i lies in [T_i−µ−B_i,T_i+µ]. Options of cost zero
are its intersections with [M−µ,M+µ] at any marked time M on
that tag, including its own. This already grants an unresolved
copy at the same time. A cost-one option is the whole interval,
even with no candidate mark. Allow reuse of a mark across options
to keep the necessary bound conservative. Repeat with the
other retained pairs' marks unavailable as direct counterparts,
since they already represent distinct emissions. As a merger
sensitivity also give the own-time option 1 ms extra on its
earlier side within the physical interval.

One state per paired emission specifies two direct intervals.
For every pair of emissions, difference intervals on both tags
must admit a common signed emission increment P. For an interval
[L,H] of possible direct increments on one tag the allowed P is

    [ L−(V/C)|L|, H+(V/C)|H| ].

The same-ray triangle inequality gives this expression, including
either possible order. Disallow disjoint intervals across tags.
Use complete search by connected component to minimize the total
number of cost-one options, counting separately for A and B.
A lower bound from disjoint impossible edges is also useful.

Report primary lower bounds, controls and exact small certificates.
Check arithmetic and search against hand examples and brute force.
A positive result means that many distinct direct arrivals cannot
all be represented in S19A under the stated model. The unmarked
direct signal might be inaudible or absent from the annotation
pool for any reason. This estimates neither recording completeness
nor the number of actual callers.

## Inputs and decisions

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

Use the same TsTo and positive interval reconstruction for
every row on that tag as a potential counterpart. A mark is a
particular (line,ordinal), even at a time tie. Pressure brackets
use k=floor(T_i/100) and k+1. Retain exact binary values or
outward enclosures verified to leave the same comparisons.
Each recorder uses its own clock. The stationary source and V
limits hold back to the earliest possible direct arrival,
including before the first selected return. No acceleration,
heading or constant range assumption is needed. The difference
of unknown clock offsets cancels.

Report the minimum total cost in tag arrivals, counting a missing
direct on both tags twice. Present all combinations of the
two speeds, same-mark tolerance expansion 0 or 1 ms, and
other matched marks available or unavailable. Primary V=5,
no expansion and all candidates available, including reused
ones. A positive minimum there defeats complete direct coverage
only in this conditional model. Compare the model allowing
all direct counterparts to be missing. An empty feasible set
even there would challenge the links or geometry instead.
