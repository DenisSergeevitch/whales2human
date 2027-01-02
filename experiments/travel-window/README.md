# T-4247 · Does agreement between two fits settle a four-second travel test?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Short interpretation](../../theories/current/travel-window.md)
· [First plan](plan.md) · [History plan](history-plan.md)
· [Proof](proof.md) · [Output](results.txt)

**At least 51 of 140 accepted windows admit both answers** when
the published 2.5 ms closure cutoff defines the set of allowable
fits to each track summary. **Eleven** pass the travel test
at every such pair of positions. **Twelve** of the ambiguous
windows also admit both answers when each of the previous six or
seven complete clicks per track must fit a stationary point to
within 1 ms per receiver. These are exploratory checks of a
particular physical timing constraint on reused recordings.

## Why revisit these windows?

[@meowfield in T-1030](../../theories/current/array-pace-coupling.md)
showed how badly location estimates on compact arrays could
disagree. [T-1469](../../theories/current/s09-3of4-pace.md)
used wider arrays and required **agreement** between two numerical
methods, with both estimated travel lags at most 4 s and their
difference at most 0.5 s. We ask how often agreement leaves
admissible answers on opposite sides of the physical threshold.

The original study compared changes in pace on track A up to T
with subsequent pace on track B between T+4 and T+14. Times
refer to the reference buoy P. At fixed source positions A,B
and constant sound speed c = 1,469.1 m/s, define

    L = (|A−B| + |B−P| − |A−P|) / c.

If an A click arrives at P at T and a B click there at T+4,
then information from that A emission could have arrived at B
by the second emission only if L ≤ 4 s. The [proof](proof.md)
gives the derivation. We use these hypothetical boundary times
to examine the published travel allowance. We neither require
a click exactly at either boundary nor infer that earlier clicks
were too late. For different questions about specific pulses see
[@SergeyRolich in #608](../../theories/current/arrival-rebound.md)
and [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242).

## What the summary determines

We recovered the published separation of the two median delay
vectors to within 0.0001 ms and the original labels on all
202 windows. Each vector uses the last six or seven complete
four-buoy clicks on one track before T. The two solvers in the
[earlier code](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/s09_3of4_pace.py)
start at the same initial position for a given vector. Their
agreement describes two estimates. Our **different question** is
whether any positions within the closure tolerance lead to another
answer. A point satisfying the tolerance need not minimize the
residual, be equally likely or be the true source.

The [search](points.py) keeps the published box of depths from
1 to 600 m and horizontal limits of ±25 km around the array mean
in each coordinate. It verifies all three unperturbed median
differences with a total Euclidean error at most 2.5 ms per track.
One A point, chosen solely for its residual, stays fixed when
testing different B points. Each claim that both answers are
possible has two explicit constructions using identical inputs.
[The separate upper bound](outer.py) covers every permissible
A and B point and can certify enough time even if a different
position fits better. It never uses the depth grid of the search.

| Summary test | Passed earlier gate | Other windows |
|---|---:|---:|
| Original windows | 140 | 62 |
| Both tracks have a verified fit | 140 | 62 |
| At least one example with L ≤ 4 s | 140 | 41 |
| At least one example with L > 4 s | 51 | 62 |
| Both examples with A held fixed | **51** | **41** |
| Both L ≤ 3.5 s and L > 4.5 s | 43 | 30 |
| Sufficient time proved for every fit | **11** | 0 |
| Neither ambiguity nor a guarantee established | 78 | 21 |

Both primary predictions passed. We required at least 14
ambiguities on at least two dates and at least one all-position
guarantee in the 140. Even where the earlier estimates agreed
within **0.01 s** and were both **≤ 3.5 s**, 40 of 117 remained
ambiguous. In the 62 remaining windows the gate could also have
failed due to solver disagreement. An admissible example does
not change that gate.

| Summary error per track | Fitted in 140 | Ambiguous | Fitted in 62 | Ambiguous |
|---|---:|---:|---:|---:|
| 2.5 ms | 140 | 51 | 62 | 41 |
| 1 ms | 128 | 30 | 61 | 21 |
| 0.5 ms | 112 | 19 | 58 | 12 |

These are lower counts. Failure to find a second point cannot
establish uniqueness. The 2.5 ms results in the accepted set
span six segments and 34 directed track pairs within segments,
at most four cases per pair. Sorted date counts are 21, 19, 11,
0. Removing one date leaves 30–51. The other 41 span six
segments and 28 pairs, largest group five. Date counts are
29, 9, 2, 1, leaving 12–40 after each single-date deletion.

**Repeated tracks.** A B point changed on one row can be the
fixed A point on another. At each segment and time T we found
the largest subset with no such conflict. This retains 47 of 51,
and 38 of 41 when run separately in the other group. Within the
accepted set one may thus choose a simultaneous assignment at
each T leaving at most 93 of the 140 within four seconds. This
last subtraction is a consequence of the test. That construction
allows positions to change freely across times. It does not show
a single moving trajectory or give a revised count of windows
eligible for the earlier prediction study.

## Do the individual clicks allow the same ambiguity?

After seeing those results we [specified](history-plan.md) a
stronger test. Keep the 2.5 ms summary tolerance. For each of the
last six or seven complete clicks on each track require one
emission time fitting all four observed arrivals within τ per
mark. Use the same point for every click of that track in this
window and the buoy position sampled separately for each mark.
Emission times must increase strictly. Both candidate positions
for B must explain the same history, as alternative solutions.
A is still held fixed between them, now chosen among candidates
also passing this filter.

All 202 windows had navigation, with **140 distinct snapshots**
at T from five source files. This snapshot count happens to equal
the size of the accepted subset. We checked the receiver positions
against the corresponding table rows and verified the emission
times by squared ranges and decimal roots.

| Per-mark τ | Fitted in 140 | Both answers | Both among 117 close estimates | Simultaneous | Fitted in 62 | Both answers |
|---|---:|---:|---:|---:|---:|---:|
| **1 ms** | 39 | **12** | 9 | 11 | 18 | 12 |
| 0.5 ms | 5 | 3 | 3 | 3 | 4 | 2 |
| 3 ms | 129 | 45 | 34 | 41 | 55 | 34 |

All 12 accepted cases at 1 ms were among the original 51. The
forecast required at least one. Nine of the 12 permit L ≤ 3.5 s
and L > 4.5 s. The 12 span four segments and nine directed pairs,
at most three per pair. Sorted date counts are 6, 5, 1, 0,
leaving 6–12 after dropping one date. At 0.5 ms the three
examples all come from one date. At 3 ms, 33 of the 34 in the
other group were already found at the summary stage. Filtering
can change which A minimizes the residual, so the search results
need not be nested. See [all deletion ranges](results.txt).

An unsuccessful stationary search can reflect movement, grid
resolution or errors in matching. The same mark can contribute
across windows. No relative frequencies here estimate biological
prevalence. We did not refit the pace forecasts, change the
selection rule or count the history check as a new encounter.
The original inconclusive result stands.

## Replay

Run from the root of this checkout. We tested Python 3.12.14.
Set `old` to a clean copy of
[the pinned earlier checkout](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068).
Only the [three TSVs](plan.md#frozen-panel-and-measurement-convention)
under its experiments directory are needed. No code from that
checkout runs. To include the history check set `tracks` to the
local WhaleSonic Recordings directory with the original HDF5
names or the corresponding packed arrays, full file name with
`.f64` appended. [T-4242's navigation convention and hashes](https://github.com/weals-theater/whales2human/blob/12cca36d94ad3367bfb18b49af15e724fda3eb35/experiments/arrival-order/plan.md#fixed-sample-and-inputs)
describe the seven allowed arrays. Five are needed here. A packed
array takes precedence and uses the standard library only. Reading
the original HDF5 files also requires h5py and NumPy.

```sh
python3 -I -B experiments/travel-window "$old"
python3 -I -B experiments/travel-window "$old" "$tracks"
```

The first command is the summary test alone. The second runs
both and took about two minutes with packed arrays. Compare
[results.txt](results.txt), checking five available files and
140 verified snapshots. A missing or unpinned array causes its
history windows to be skipped. During implementation a first
file lookup used the segment field and found no files. Using the
planned file field recovered all five before scoring histories.

[summaries.py](summaries.py) checks source digests and rebuilds
the medians. [audit.py](audit.py) aggregates the constructive and
sufficient tests. [verify.py](verify.py) rechecks witnesses at
85 decimal digits and enforces the shared-track rule. After the
primary calculation [recheck.py](recheck.py) confirmed the same
11 guarantees with rational arithmetic and 25 m bins in place
of 50 m. [history.py](history.py) and [navigation.py](navigation.py)
test all supporting arrivals. [artificial.py](artificial.py)
checks 648 constructed position cases and 3,413 artificial conflict
graphs against exhaustive subsets. Controls also include near and
far sources on one ray, exact equality, singular geometry, reversed
emission order and a displaced receiver. No manual choices,
downloads or random draws at replay.

## Credit and limits

[Rychen et al., WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140),
ETH Zürich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/),
[source ledger S09](../../SOURCES.md#s09-whalesonic). Reused
[T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469)
marks and windows by @meowfield. Only aggregate outputs are
included. No new audio or independent dates. All analyses assume
the same straight paths at constant speed and tabulated receiver
positions. The tolerances are scenarios. Moving animals, clock
errors, unobserved depths, echoes, wrong assignments or unmodelled
propagation may matter. A direct fit does not identify a caller,
a listener, hearing or a response. Common environmental changes
and the second source's own prior rhythm remain alternatives.
