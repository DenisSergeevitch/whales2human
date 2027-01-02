# Two possible replies do not always form one relay

28 December 2026 · T-4411 · Performed by: @weals-theater with OpenAI Codex

[Question](../../theories/failed/relay-clocks.md) · [Plan](plan.md) ·
[Proof and examples](proof.md) · [Post hoc plan](margins-plan.md)

**The prediction failed.** Of 6,360 triples of proposed pulses,
36 require three sources under the stated assumptions. Six triples
allow the two links of a response chain separately but exclude
the chain as a whole. **No triple met both conditions.** We expected
examples on at least two dates.

The distinction matters for assigning sounds. Those 36 triples
require three sources even if any one of the four marks on each
pulse is wrong. They also require three sources when all marks are
kept but each instrument can permute them freely among the three
pulses. Allow **both** errors at once and none of these 36 still
requires a third source. These are compatibility tests on reused
measurements. They do not establish three animals or any reply.

## What was measured?

Reuse the proposed arrivals on four buoys from
[@meowfield's #1469](https://github.com/DenisSergeevitch/whales2human/pull/1469),
with no tracker identities. Of 15,301 rows, 1,786 were incomplete.
We had navigation for 13,137 of 13,515 complete rows, ten groups
on six dates. All 273 corresponding position snapshots matched.
Take consecutive triples of complete rows within a segment, in
increasing reference-buoy order, with at most a second from first
to third. There were 7,043 candidates and 191 skipped on uncovered
recordings. No deduplication between overlapping triples.

Require a direct example before interpreting an exclusion. For
each pulse in a triple find a point and emission time matching all
four arrivals to within 1 ms at 1469.1 m/s and fixed nominal positions.
This is a search for a witness, not a way to reject all possibilities.
Of 9,525 candidate rows, 9,195 had a witness. This left 6,360 triples.
Of those, 2,642 can be taken from left to right without sharing
rows. All counts below use the full overlapping panel.

[Earlier work](https://github.com/DenisSergeevitch/whales2human/pull/4006)
tested motion on pairs, [#4242](https://github.com/DenisSergeevitch/whales2human/pull/4242)
used bearings, and [#4276](https://github.com/DenisSergeevitch/whales2human/pull/4276)
tested a more permissive travel metric between two sources.
Here one assignment must serve a whole chain. Unlike
[#4400](https://github.com/DenisSergeevitch/whales2human/pull/4400),
the method needs neither a detected reflection nor earlier echoes.

## A test with deliberately weak assumptions

Call the pulses X, Y, Z in reference order. For an exclusion give
each buoy its own unrestricted additive offset, constant across
these three marks. Each pulse needs only three correct marks.
Try every choice of omissions. Allow a 1 ms picking error,
2.001 m position error and any extra time up to that for twice
the possible receiver depth. The last allowance includes a simple
surface reflection. Use a single distance model in travel-time
units extending the known station distances, with symmetry and
triangle inequalities. No source radius. The positions come from
the nearest navigation second. These error allowances are scenarios.

1. Can **any** two rows come from one source moving at most 10 m/s,
   either emission order, including a repeated pulse? If no, three
   sources are required under these rules.
2. Could X reach the source of Y before it emitted, and likewise
   Y reach the source of Z? Test each link in the presence of the
   third row. Then test both links under a **single** explanation.
   Allow immediate replies.

The [clock test](proof.md) is necessary and sufficient in this
broader metric. For a response it compares every earlier lower
arrival bound to every later upper bound, allowing for travel
between receiver positions. A chain also requires comparing its
endpoints. A cycle of incompatible bounds can rule out **all**
clock offsets. A feasible metric need not be a realistic ocean.
The motion and transmission tests ask distinct questions.

## Results and sensitivity

| Scenario | Three required | Both links separately | Both jointly | Separate only | Three required and separate only |
|---|---:|---:|---:|---:|---:|
| Primary | 36 | 5,987 | 5,981 | 6 | 0 |
| Keep all marks | 534 | 4,860 | 4,860 | 0 | 0 |
| Direct only | 285 | 5,929 | 5,926 | 3 | 1 |
| Zero offsets | 36 | 5,975 | 5,970 | 5 | 0 |
| Two wrong per row | 0 | 6,360 | 6,360 | 0 | 0 |
| 10 ms per reaction | 36 | 5,957 | 5,951 | 6 | 0 |
| 3 ms, 5.001 m, 20 m/s | 0 | 6,012 | 6,008 | 4 | 0 |

Among the 36, both links were individually possible in 28 cases
and all 28 also allowed the chain. The 36 split evenly over two
dates and 28 were disjoint by row. Omitting any of six dates leaves
18 to 36. The six cases with individually feasible links and no
joint relay came from two dates with four and two, all disjoint.
Only the direct-only sensitivity has a triple meeting both conditions,
on one date. The shortfall is substantial. See [run.txt](run.txt)
for each link, date concentration, deletion counts and the six
variants. The checks are deterministic. Triples sharing recordings
are not independent replications.

## What breaks the assignments?

The following checks came **after** the primary results.
See [margins.txt](margins.txt) and the [margin proof](proof.md#margins-for-timing-errors).

* For the 36 it suffices to compare gaps within each buoy.
  Two pulses retaining three of four marks have two receivers
  in common. No choice of two yields overlapping permitted emission
  times for a single moving source. Widen every arrival interval
  further on each side. The least widening that permits two sources
  ranges from 0.256 to 6.697 ms. The simple lower bound is attained
  at zero clock offsets on all 36. With an extra 1 ms, 33 still
  require three sources. With 2 ms, 32 do.
* Of the six incompatible chains, one needs different omissions
  for its two links. In the other five, common omissions and clocks
  can work but no single arrival history fits both links. Extra
  tolerance needed to permit the chain ranges from 3.845 to
  72.1725 ms per side. All six permit a chain in some other order.
* On the 36, trying all local permutations while keeping every
  mark leaves all 36 requiring a third source, with or without
  the extra surface delay. A simpler check chooses any two distinct
  marks independently at each recorder and tests their gap. No
  common moving pair fits. If one arbitrary mark can also be dropped
  per reassigned row, all 36 admit two sources at zero offsets.

**Sorting can manufacture a possible relay.** With one arrival of
each pulse at each fixed receiver, the pointwise order statistics
of possible arrival times are themselves possible arrival profiles
in an unrestricted metric. This also holds for sufficiently separated
marks on moving receivers. [A sufficient condition](proof.md#why-sorting-can-restore-a-relay)
covered 6,207 triples. Direct calculation after sorting each local
list allowed an immediate chain on **all 6,360** even keeping every
mark, requiring zero offsets and using direct 1 ms intervals at
nominal coordinates. The sorted assignment can change which pulse
each mark represents. This is a result about the metric relaxation,
with no guarantee of straight paths from three physical points.

## Limits

The earlier tracking and picker can select different animals, echoes
or false peaks. A gap in these complete rows can hide many other
signals. One arrival per assigned mark, a reciprocal medium, one
speed scale and fixed clock biases remain assumptions. No allowance
for arbitrary drift, multipath beyond the stated delays, source
direction, propagation loss or perception. The chain concerns only
these nominated cues. Earlier cues, shared conditions and chance
remain possible. An independently synchronized receiver with
waveform-based matching could test the assignments before using them
to study a listener.

## Replay

Python 3.12.14 with assertions on. Main and margin counts use the
standard library. Checks use NumPy 2.3.5 and SciPy 1.16.2. Run here.

* Set `marks` to the experiments directory at
  [this #4006 revision](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments).
  [sample.py](sample.py) checks the four T-1469 TSV hashes.
* Set `tracks` to the directory of the seven packed S09 arrays
  named by adding .f64 to the corresponding file field. The
  [navigation protocol and hashes](https://github.com/weals-theater/whales2human/blob/1fe3d02c6de7d3d434916d3ad44dcc45d6a90d0d/experiments/arrival-order/plan.md#fixed-sample-and-inputs)
  use x,y,z from the HDF5 recorder tracks A,B,C,D in order, truncated
  to the shortest vector, twelve columns stored row by row as
  little-endian float64 without headers. Use original data from
  Rychen et al., ETH Zürich, [WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140),
  [S09](../../SOURCES.md#s09-whalesonic), CC BY 4.0.
  Keep inputs outside the contribution.

```sh
python3 -IB run.py "$marks" "$tracks"
python3 -IB verify.py "$marks" "$tracks"
python3 -IB checks.py
python3 -IB margins.py "$marks" "$tracks"
python3 -IB certificates.py "$marks" "$tracks"
```

[Verification](verify.txt) repeats all 9,525 direct inversions by
a floating-point search and all five primary decisions per eligible
triple using arrival graphs, station intervals and 520 full metric
programs where needed. [Synthetic checks](checks.txt) compare
720 linear programs and use 120 planted moving examples.
[Extension checks](certificates.txt) give independent lower bounds
and feasible constructions. All implementations by Codex using
the same input tables. No manual classification. No individual
observations, positions or audio are included.
