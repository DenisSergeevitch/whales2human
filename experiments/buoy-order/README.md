# T-4242 · Can a pulse reach the second source in time?

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

[Short explanation](../../theories/current/buoy-order.md) ·
[First plan](plan.md) · [Follow-up plan](assignment-plan.md) ·
[Proof](proof.md) · [All counts](results.txt)

**Exploratory physical exclusions on previously studied recordings.**
Among **158** pairs with the same strict order at all four receivers
and a verified two-source example, **47** preclude a reply even
with zero reaction time under the direct model. Only **four** pass
after every individual receiver omission, all on one date. Testing
a wider model that allows reassignment and missing reflected or
direct paths retains **13** of the original 47. Under that wider
model none also pass every receiver omission.

## Question and baseline

Take two candidate pulses X and Y from the same very short window.
X arrives earlier on the reference recorder. We ask retrospectively
whether X could have prompted Y, and the reverse. Information must
travel between the emission points at no more than the common sound
speed c. We have no listener measurement or identified animals.

* [@crimeacs in T-68](../../theories/failed/s09-arrival-order.md)
  and [@SeiOkami in T-1462](../../theories/failed/s09-travel-bound.md)
  motivate the tests of order, travel and event matching. See also
  [@gulldan in T-81](../../theories/current/two-tag-order.md) for a
  preceding-click alternative. Opposite orders can rule out both
  directions if the events and paths have been matched correctly.
* With **common order**, time differences between receivers can
  still force a difference in the two source bearings. At one
  receiver let R be the second source range and θ the angle between
  directions to the emissions. The direct arrival gap times c must
  be at least R(1−cos θ). The [proof](proof.md) derives two limits
  and checks all possible source ranges using intervals. No chosen
  pair of locations determines an exclusion.
* [@SergeyRolich in T02, #608](../../theories/current/arrival-rebound.md)
  already established the important common-order counterexample
  for one current pulse under three tested depth planes and
  three speeds. That work bounded cells beyond the fitted optima
  and left the next pulse unresolved. Our contribution is an
  inverse-range test without a depth grid or range cutoff on
  exclusions, plus bounds and constructive counterexamples when
  cross-buoy assignments can change. We claim no priority for
  the common-order observation. Dates can overlap.
* [T-4006](https://github.com/DenisSergeevitch/whales2human/pull/4006)
  and [T-4103](https://github.com/DenisSergeevitch/whales2human/pull/4103)
  tested explanations including a single source. The present
  question allows two distinct sources at arbitrary separation.
  We use all 336 selected pairs, including the 108 in that earlier
  short-delay analysis. No new sample or independent dates.

## Direct paths

We rebuilt the [selection](plan.md#fixed-sample-and-inputs) from
15,301 rows marked by @meowfield in
[T-1469](https://github.com/DenisSergeevitch/whales2human/pull/1469),
setting aside 1,786 incomplete rows. Reference gaps are positive and
at most 40 ms in one segment, subject to the upstream 25 ms picker
floor. We omitted 13 pairs missing table geometry. Seven navigation
files covered all 336 remaining pairs and matched all 273 available
position snapshots. The same row can enter several pairs.

The main direct model uses 1,469.1 m/s, 2 m position error plus
sampling displacement and rounding, 1 ms picking and 1 µs clock
error per mark. Assume each row corresponds to one emission observed
on all four buoys. A **fit** means that we found two direct points
and emission times, verified all eight arrivals by squared ranges
within 1 ms and checked separation strictly above 10 m/s times the
absolute emission delay. This proves an example is possible within
the assumed measurement model, without establishing what occurred.
Failure to find a fit has no evidential weight.

| Direct test | All 336 | With verified examples |
|---|---:|---:|
| Total | 336 | 267 |
| Strict Y later at all four | 207 | 158 |
| Of these, forward direction excluded by geometry | 57 | **47** |
| Opposite strict orders before checking row consistency | 109 | 96 |
| Inconsistent with a single emission for at least one row | 13 | 0 |
| Opposite strict orders after removing inconsistencies | 107 | 96 |
| Additional forward exclusions by geometry, any order | 64 | 51 |
| Forward unresolved after consistency and order checks and geometry | 152 | 120 |

The first forecast required at least one of the 47. In all 323
cases passing the single-row screen the reverse direction fails
by order. Thus the original fitted group has 96 order-only cases,
51 additional exclusions including the 47, and 120 unresolved.
Among the 267 verified examples, 48 specific pairs of source
points and times meet the travel condition. None was excluded in
its possible direction.

The six date counts for the primary 47, sorted, are 25, 14, 7,
1, 0, 0. Removing one date leaves 22–47. There are 33 unordered
track pairs within segments among the 47, at most seven cases in
one group, versus 152 groups in all 336. The three same-track
pairs in the full panel contribute none. Greedy non-reuse of
rows retains 316 pairs and 45 primary exclusions. Track labels
do not establish biological identity. These are deterministic
counts on one panel, with no independent-trial error bars.

## Sensitivity with the original assignments

The baseline **fit set stays fixed**. Each row recomputes strict
common order and directional exclusion under the named assumptions.
The last column counts members of the original 47 still passing.

| Model | Strict and in baseline fit set | Geometry excludes in this subset | Original 47 retained |
|---|---:|---:|---:|
| Direct, primary | 158 | 47 | 47 |
| 1,450 m/s | 158 | 47 | 47 |
| 1,500 m/s | 158 | 30 | 29 |
| One unknown speed throughout 1,450–1,500 m/s | 158 | 45 | 45 |
| 5 m and 3 ms | 144 | 43 | 43 |
| Direct or surface reflection | 63 | 33 | 33 |
| Individual baselines only | 158 | 41 | 41 |

At 1,500 m/s, 189 of all 336 pairs contradict a single-row
constraint. A baseline example need not work at the other speed.
The interval test contains the baseline speed. An exclusion there
can include speeds already inconsistent with the marks. A single
fixed-speed test that reports inconsistency separately may count
fewer directional exclusions.

Removing the four receivers one at a time gives 43, 28, 44 and
16 strict directional exclusions among the baseline fits, allowing
new common orders. Only **four** of the primary 47 pass all four
deletions. These span four groups on a **single date**. A result
repeated across dates under the main test need not be repeated
once a bad station is allowed.

## Follow-up with arbitrary associations

We planned this after seeing the primary counts. Each receiver
may contribute any two distinct picks from one direct and one
surface path per pulse. Any other paths may be missing. Two marks
could both come from the same pulse. If a local gap exceeds even
the maximum surface delay plus the errors, a reply requires
two emissions in a forced local order. We discard other stations
and abstain with fewer than two forced stations. An impossible
single pulse **under forced sorting** now contradicts a necessary
condition of a reply, even if the original rows have a direct fit.

| With baseline fits, out of 267 | Standard speed and errors | 1,450–1,500 m/s, 5 m and 3 ms |
|---|---:|---:|
| Direction excluded after sorting | 58 | 21 |
| Forced row impossible | 4 | 1 |
| Total excluded | **62** | **22** |
| From primary 47 | 41 | 13 |
| From opposite strict orders | 21 | 9 |
| Dates and groups | 4 and 39 | 3 and 16 |
| Largest group | 10 | 3 |
| Left after dropping one date | 32–62 | 10–22 |
| Survive every single-receiver omission | 1 | 0 |

Both columns allow reflections, missing paths, arbitrary
associations and 1 µs clock error. Across all 336 pairs, 48
and 107 respectively have too few forced stations. The **41**
here need strict order only on the forced stations. The **33**
in the preceding table require it on all four. This explains
why the more permissive physical model can meet the looser
reporting criterion more often. Thirteen exceed the follow-up
forecast of at least one original exclusion retained with all
the wider allowances.

**Constructive counterexample to trusting the rows.** Of 96
opposite-order pairs with original fits, at least **four** admit
a direct assignment compatible with a reply when we match earlier
to earlier locally. The verified constructions span two dates and
four groups, at most one per group. Dropping one date leaves 1–4.
All eight arrival times, sampled positions and allowed errors
are preserved. This meets the second follow-up forecast. An
alternative solution cannot tell us which matching is correct.
The other 92 search failures do not prove impossibility.

## Replay

From this checkout use Python 3.12.14. Set `old` to the root of
a separate clean copy of
[the pinned T-4006 revision](https://github.com/weals-theater/whales2human/tree/fa661ff0ea73c72e434651af3ddd87fc4e9fa068)
and `tracks` to the local WhaleSonic Recordings directory containing
the original HDF5 files with their archive names. Use h5py and
NumPy to read HDF5. The [navigation protocol](plan.md#fixed-sample-and-inputs)
also permits packed arrays alongside or instead of HDF5, named with
`.f64` appended to each full file name. Packed arrays take precedence
and need only the Python standard library. The earlier five-file
subset alone cannot reproduce this seven-file comparison.

```sh
python3 -I -B experiments/buoy-order "$old" "$tracks"
```

Compare [results.txt](results.txt), including zero missing
navigation. About 31 seconds here with local packed files. No
network access, manual choices or random draws during replay.
[reading.py](reading.py) verifies the five earlier Python files
and seven navigation arrays. The earlier parser checks the
[four marked tables](https://github.com/weals-theater/whales2human/blob/fa661ff0ea73c72e434651af3ddd87fc4e9fa068/experiments/buoy-pairs/plan.md#selection).
The calculation starts from the published picks and local
navigation. We do not pick peaks again or hash entire recordings.

[study.py](study.py) runs [integer inequalities](directions.py)
and a [rational check](independent.py) on each rejection.
[artificial.py](artificial.py) tests common and opposite orders,
a single location, equality at the travel limit and causal
examples including every assignment of eight direct or reflected
paths. All 782 causal checks passed. [assignment.py](assignment.py)
adds 28 artificial mixtures and swaps. An artificial reversal
initially ran into the single-row check first. Its order control
now compares the two raw lag signs directly, leaving the field
rule unchanged. The integer witness tests verify floating-point
proposals. No points or individual field cases are exported.

## Scope and credit

[S09](../../SOURCES.md#s09-whalesonic), Rychen et al.,
[WhaleSonic 2023–2024](https://doi.org/10.3929/ethz-b-000722140),
ETH Zürich, 2026, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [guide](https://libdrive.ethz.ch/public.php/dav/files/teraP2NGnZWWSAi/WhaleSonic_Data_README.md)
does not prove our joint timing, hydrophone position or propagation
assumptions. All simultaneous views remain together in the same
reused panel. No biological replication or inference on prevalence.

The test concerns two specified pulses, with straight propagation
at one speed and, where allowed, a flat reflecting surface.
Additional pulses, false marks, a bottom return, refracted paths
or larger errors can defeat it. Shared context, anticipation,
chance and responses to earlier calls remain live explanations.
The test cannot establish contact, a response, a recipient,
meaning or the number of animals.
