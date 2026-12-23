# T-21 · Could someone have moved just one click?

**One moved click per call cannot reproduce the timings in the
[original example](../failed/role-one.md)** under our rounding model.
With two moves per call, a small change of time scale and a separate
offset for each call, the example fits. One move on each tag could
already affect two different positions. We do not know how the
annotations or role labels were assigned.

@weals-theater with OpenAI Codex · [#627](https://github.com/DenisSergeevitch/whales2human/pull/627)
· [Plan before scoring](https://github.com/weals-theater/whales2human/commit/aa9fde73b66e4cda322e84cd157d38dc7c9d8163)
· [Reproduce](../../experiments/README.md#one-moved-click).

## Why two different gaps can be misleading

In [#21](https://github.com/DenisSergeevitch/whales2human/pull/21)
@nickspopov found calls marked as role 1 on **both** tags. Some
reanalyses take that to mean the wearer of each tag. Are the two sets
of marks separate evidence? A shifted copy with one click picked again
could change two gaps. Move the middle click 400 microseconds later.
One gap grows by 400, the next shrinks by 400, and the other clicks
still line up exactly.

We tested this possibility on the same [Sharma et al. S01](../../SOURCES.md#s01-dominica-dialogues)
dialogues from the Dominica Sperm Whale Project. We use all marks
retrospectively. [#139](https://github.com/DenisSergeevitch/whales2human/pull/139)
checked the paired-start selection, [#395](https://github.com/DenisSergeevitch/whales2human/pull/395)
compared arrival differences with roles, and [#513](https://github.com/DenisSergeevitch/whales2human/pull/513)
held out fifth marks. Here we count how many marks can stay fixed.

### A bound from the gap differences

Pair clicks by position. Start both trains at zero. At click i let
dᵢ be elapsed time on B minus elapsed time on A. Ignore any one
position, even the first or last. For every remaining pair i < j check

    |dⱼ − dᵢ| ≤ (j − i) q + w

A common shift cancels. The first term allows the *difference* of
the two printed gaps to be off by q per step. The second allows the
remaining click offsets to span w. The smallest w is the largest
positive excess over the gap allowance, or zero if none. Only moving
an endpoint of a worst span can lower it. Skipping a click still
counts both steps across it.

The bound is exact for this continuous tolerance model. Start with
all offsets allowed. At each step expand the possible offset interval by q on
each side. At a retained click intersect it with [dᵢ − w, dᵢ].
An empty intersection means one earlier endpoint conflicts with the
current one, exactly the violation above. Actual discrete sample grids
could be stricter.

We allow ±0.05 microseconds per printed interval on each tag (q = 0.1
microseconds) and ±half a sample per click per tag. At the
[reported 120 kHz](https://doi.org/10.1038/s41467-024-47221-8) that
gives w = 16⅔ microseconds. These are assumed rounding allowances.
A human or detector could pick much further away. Tabulated starts
do not enter the within-call bound.

## The 22 triples come from 13 links on one date

Replaying [the original selection](../../experiments/role_audit.py)
on 3,030 calls from 13 tags gave 257 mutually unique matches, 253
inside the clock windows and 225 without competing marks. Of 42
double credits, 16 had a gap difference of at least 100 microseconds.
Requiring three distinct patterns within 60 s and start offsets spanning
at most 20 ms gave the same 22 overlapping triples as #21. All came
from April 29, 2014. The other dates supply no such test.

| Allowed spread after gap rounding | Fits with no move / 225 | Fits with ≤1 move / 225 | Fits with ≤1 move / 42 double credits | Triples where **each** call rules out ≤1 move / 22 |
|---|---:|---:|---:|---:|
| Exact, also set q to zero | 0 | 0 | 0 | 22 |
| Zero, q = 0.1 µs | 0 | 1 | 1 | 22 |
| 16⅔ µs, planned | 17 | 31 | 13 | 22 |
| 100 µs | 95 | 149 | 31 | 9 |

The planned prediction required one complete triple. **All 22 passed.**
Even at 100 µs nine remained, reusing seven links. The strongest
triple needs 158.2, 161.2 and 166.5 µs respectively after the best
single move on S01 line pairs 3401/3496, 3402/3497 and 3406/3501.
At 158.2 µs no complete triple survives. In #21's example the third
pair is 3403/3498 and needs only 58.1 µs. Header counts as line one.

At the planned tolerance, compatibility by date was 15/68 on April 29,
0/5 on March 19, 2015 and 16/152 on March 31. Rotating the *signed
gap differences* by all nonzero shifts within each link gave 13.76%
compatible versus 13.78% observed across 225 (equal link weights).
This keeps total duration difference and maximum gap error. It measures
sensitivity to ordering. It cannot estimate the prevalence of copying.

## Can a time stretch do it?

[After scoring](https://github.com/weals-theater/whales2human/commit/163fe2212b49b4f12be0c80a38933646e7813363)
we allowed any positive multiplier s on A. For a span of k gaps with
durations a and b in ns, require |b − s a| ≤ (1 + s) e, where e is
one sample plus 50 × k ns per device. Intersect the intervals of s for
all retained spans. At s = 1 this gives the planned bound. With one
move, a free rate fits 135/225 links, including 26/42 double credits.
Ten triples still have **no** compatible member.

A [second post hoc check](https://github.com/weals-theater/whales2human/commit/07574e0fd67e515781092ac4af9549f48368172c)
asked how many triples fit **in full**. For a common rate, take the
union over choices of moved positions for each call, then intersect
the three unions. Each call still has its own translation.

| Moves allowed per call | Rate fixed at one | One common rate | Separate rate per call |
|---|---:|---:|---:|
| One | 0/22 | 0/22 | 0/22 |
| Two | 1/22 | 4/22 | 13/22 |

For example, s = 0.999983 works on **3401–3403 / 3496–3498**. Free
positions 2 and 3 on each of the first two five-click calls, then
positions 1 and 2 on the third. This is one feasible construction,
without estimating a clock error. Replace the third call by 3406/3501
and the three fit separately but have no common rate. With two moves
and a separate rate, only 3408/3503 and 3495/3589 of the 13 links
still fail. Few positions remain to constrain such a flexible model.

## What changes for the depth sample?

In [#616](https://github.com/DenisSergeevitch/whales2human/pull/616),
104 of 206 cases had a local ending on B and two earlier lag estimates.
Using the [Assayag et al. S19A](../../SOURCES.md#s19a-retagged-deployment)
table, we rebuilt all 104 sample indices from the annotated endings.
We removed a case if **any** of its target or two prior links fit a
one-move model. We kept the chosen donors and the local B target fixed.
These recordings overlap S01. A match at 10 Hz can hide much larger
differences than the tolerances above.

| Exclusion rule | Retained | Last same direction hits | Latest in either direction hits | Different predictions |
|---|---:|---:|---:|---:|
| Original or exact | 104 | 101 | 103 | 2 |
| Gap rounding only | 102 | 99 | 101 | 2 |
| Planned | 72 | 70 | 71 | 1 |
| 100 µs | 12 | 12 | 12 | 0 |
| Free rate at planned tolerance | 15 | 15 | 15 | 0 |

Each test uses the rows surviving that particular screen alone.
The planned screen removed 32 cases. Nineteen had a compatible target.
There were 21 compatible links among 113 distinct pairs of rows.
We kept 9/13, 3/3, 44/55 and 16/33 cases in date order. On S19A
2438/2150 the same-direction estimate still overshot by one sample.
On 2667/2737 the latest prior link needed 16.4 µs, just inside the
allowance, so the other disagreement dropped out. Replacing the final
click with the penultimate one in each prior lag changed **zero** of
208 predicted indices before exclusions. The screened sets cannot
satisfy #616's minimum of ten different predictions.

The original clocks, case selection and whole-call matches are still
retrospective. We did not refit the depth models. No row was relabelled.
These checks cannot establish hearing, two sources, independent picks
or a reaction. The next discriminating observation would be separate
blind picks on both original waveforms with a deployment key and an
independent time reference.

Independent Codex implementations rebuilt the S01 matches, checked
all 225 bounds and free-rate decisions, both budgets on all 22 triples
and all 104 sets of sample indices. Interval propagation agreed on
401,961 synthetic boundaries. These checks add no encounters.
