# Three faults together can erase an excess that survives every pair

T-4398 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Which times can move changes the answer.** With the updated
cutoff for both roles, timing, row and omission errors together
can erase excess changes. At a 0.2 s advance for either role,
up to 28 bad rows and up to 141 missed starts, the least excess
is −29.19. Every pair of allowances still leaves at least +39.32.
Allow at most one missing start per internal gap. If starts
credited to the wearer stay fixed, even all three allowances
leave **+14.80**. These are adverse possibilities under unmeasured
budgets, not estimates of actual errors.

[Post-review sensitivity](pin.md) · [Pinning plan](pin-plan.md) ·
[Earlier comparison on the updated cutoff](cut.txt)

The first plan used the then-current advice to remove only 25
assignments. We retain its historical results below. After
[@egbred's correction](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
we give priority to ending the affected recording for both roles.
[@siriusfreak's independent recount](https://github.com/DenisSergeevitch/whales2human/pull/4398#pullrequestreview-6529546550)
prompted the wearer restriction. On the historical roster the
three-way result holds at D=0.2 s for E=16–53 when M=143, or
M=102–195 when E=28. The same comparison at the updated cutoff
gives E=16–54 when M=141, or M=102–195 when E=28.

Counting **31 moved starts** is an exploratory worst-case result at
D=0.2 s, using the full row and omission budgets and allowing either
label to move. Its plan first appeared publicly with the score.

[Initial plan](plan.md) · [Count moved rows](moves-plan.md) ·
[Fix end times](anchors-plan.md) · [Proof and algorithms](proof.md) ·
[Question](../../theories/current/joint-order.md)

## What was measured

We count changes S between consecutive binary Focal annotations.
For n starts including b ones, the reference U is 2b(n−b)/n.
This is the mean number of changes on a uniform shuffle of those
labels. Recompute both numbers inside every corrected block, then
sum S−U. A positive sum need not imply individuals take turns.

The [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
roster begins with 3,933 entries from 23 tag views on 14 reused date
groups. Keep one view per group, giving 2,896 rows. Split at eight
tied starts. All other roles are binary. Split also at recording
changes and gaps over ten seconds. Require 2,888 starts, 221 blocks
and 1,278 changes. In the historical comparison following [@egbred's #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389)
we break again at 25 late assignments possibly made after tag loss.
The original table retains the other role.
[The updated check below](#ending-the-whole-affected-recording)
ends the recording for both. No new adjacency crosses any removal.

| Roster | Starts | Blocks | Adjacent pairs | S | U | S−U |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Main | 2,863 | 228 | 2,635 | 1,258 | 996.546 | 261.454 |
| Omit largest original date | 1,597 | 157 | 1,440 | 697 | 553.397 | 143.603 |

Blocks stay fixed. A listed time may be shifted independently up
to D earlier, with strict order after correction. Each wrong role
or spurious row costs one unit of E. Each missed binary start costs
one unit of M. Place them only between **consecutive surviving
listed rows in their corrected order**. With fewer than two
survivors there is no such gap. Allow no start outside them and no
wholly hidden block. D applies to listed rows only. Insertions
need strictly distinct times but no minimum span.

The 0.2 s scale follows [#4283](https://github.com/DenisSergeevitch/whales2human/pull/4283).
We divide roster size by 100 for E and by 20 for M and round down,
as in [#4142](https://github.com/DenisSergeevitch/whales2human/pull/4142).
Their free ends could accept insertions. Their calculation kept
the order fixed. These budgets are sensitivity scenarios with
no estimated probabilities or assumptions of independent faults.

## Why choose edits together?

A toy example found after scoring illustrates the problem. Take
the artificial order 010010, one flip and at most one internal
insertion. The two best flips before inserting anything give
110010 or 010011, each at zero excess. With the insertion they
reach −3/7. A different flip, giving 000010, leaves a larger
excess of 1/3 before insertion. Adding a one next to the remaining
one then reaches −6/7. A first pass that keeps only the best
corrected score can discard the better completed sequence.

## What survives each combination?

Each number is the minimum S−U on one roster, at one missed start
per internal gap. The reduced roster uses 15 bad rows and 79 misses.

| Allowed faults | Main | Omit largest |
| --- | ---: | ---: |
| None | +261.45 | +143.60 |
| Time | +170.45 | +81.60 |
| Rows | +179.62 | +102.01 |
| Omissions | +128.76 | +76.47 |
| Time and rows | +88.77 | +40.79 |
| Time and omissions | +37.79 | +14.47 |
| Rows and omissions | +60.23 | +40.63 |
| **All three** | **−30.63** | **−21.35** |

The prediction held on both rosters. It does not show a biological
interaction between the errors. With budgets recalculated, the
three-fault minima range from −47.71 to −8.10 under each single
date omission. Nearby detachment cutoffs and removing both roles
from the original cutoff give −32.34 to −29.19 on the main roster.
The [#4275](https://github.com/DenisSergeevitch/whales2human/pull/4275)
screen for unreliable clicks, competing labels and clock breaks
leaves 2,368 starts after the late cut, giving −36.78. Without the
largest original date it leaves 1,265 starts and gives −35.10.
These controls test the **all-three** result alone.

### Ending the whole affected recording

[@egbred withdrew the advice to retain the other role](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
The original sensitivity output already tests all three faults after
ending the record before 30,625 s. The [follow-up plan](cut-plan.md)
was fixed locally after those numbers, before extending the checks.
Removing the other 34 rows too leaves 2,829 starts with E=28 and
M=141, or 1,563 with E=15 and M=78 without the largest date. The
minima over all pairs of faults round to +39.32 and +15.17 respectively.
All three permit −29.19 and −20.66. The minimum moved counts remain
31 and 21. At 0.2 s, erasure still takes 102 and 49 omissions, or
114 and 57 with fixed ends. The open delay boundaries are 129.7
and **128.6** ms, or 144.7 and 153.2 ms with fixed ends. The reduced
free-end boundary changed from 125.6 ms. [Both solvers](cut.txt)
check the revised limits. Run `python3 -IB experiments/joint-order/cut.py "$source"`
with the same inputs as below. The cutoff is a sensitivity choice.

### How many omissions can be tolerated?

First number permitting S ≤ U, varying the maximum per internal gap.
A row budget is an upper bound. An attainable correction may use
flips instead of spurious marks at the same price.

| Roster | D seconds | E | One | Three | No cap |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 0 | 0 | 340 | 293 | 231 |
| Main | 0 | 28 | 232 | 190 | 150 |
| Main | 0.2 | 0 | 196 | 173 | 138 |
| Main | 0.2 | 28 | **102** | 84 | 66 |
| Omit largest | 0 | 0 | 207 | 174 | 134 |
| Omit largest | 0 | 15 | 144 | 115 | 88 |
| Omit largest | 0.2 | 0 | 101 | 86 | 67 |
| Omit largest | 0.2 | 15 | **49** | 38 | 30 |

At one per gap with D=0.2 and E=28, 101 omissions leave at least
+0.642. At 102 a feasible correction gives 1,118 changes against
1,118.123. With no per-gap cap even timing and omissions alone
can erase the excess within the original budgets on both panels.
Hence **the claim about every pair depends on a gap restriction**.

### How far and how often must the clock be wrong?

Keep one miss per slot and the main E,M budgets in each panel.
The first sufficient delay has an **open** boundary. At equality
the excess stays positive. Every positive increase beyond that
boundary permits erasure. One common shift preserves all orders.

| Roster | End times | Delay boundary | At boundary | Just above | First erasing omissions at 0.2 s |
| --- | --- | ---: | ---: | ---: | ---: |
| Main | Free | 129.7 ms | +0.236 | −1.631 | 102 |
| Omit largest | Free | 125.6 ms | +1.652 | −0.348 | 49 |
| Main | Fixed | 144.7 ms | +0.369 | −1.631 | 114 |
| Omit largest | Fixed | 153.2 ms | +0.652 | −1.348 | 57 |

[Fixed ends](anchors.txt) keep the first and last surviving rows
in their original positions and at their original times. Both
models forbid all additions outside their corrected endpoints.
At 0.2 s with fixed ends, all three allowances still yield −21.63
and −15.35.

[Counting moved starts](moves.txt) gives another limit. Relocating
a single row can improve the optimized excess by at most two at
fixed inserted label counts, even when the gaps change. Hence
+60.23 requires at least 31 moves and +40.63 at least 21. We reach
both bounds by swapping disjoint pairs of neighboring starts.
In each pair only the later row moves, both labels stay unchanged
and the gap was strictly shorter than 0.2 s. End times stay fixed.
The schedules use 28 flips elsewhere and 143 insertions, or 15 and
79 without the largest date. They leave −1.77 and −1.37. These
minimum counts hold at 0.2 s. They need not be attainable arbitrarily
close to the delay boundaries in the table.

## Limits

These are retrospective bounds on annotated arrivals at one
receiver. The observed date groups, other views and reannotations
were already used. No independent replication, listener behavior,
forecast or multiple significance tests are involved. A pooled
label, missing coverage near the surface, multiple paths, mistaken
onsets and serial caller errors remain possible. Neither the order
of emissions nor the existence of directed replies follows.

An internal slot in a corrected schedule may span different listed
rows from a slot in the observed order. Sampling the latter does
not verify the assumed capacity. Duration, rebuilding blocks after
repair and dependence between travel times would change the
feasible set. See [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238)
and [#4286](https://github.com/DenisSergeevitch/whales2human/pull/4286).
The linked-observer assumptions of
[#4005](https://github.com/DenisSergeevitch/whales2human/pull/4005)
remain external. A finite list's robust sign cannot recover a
population switching fraction by itself.

## Replay and credit

From the repository root with Python 3.12 and NumPy 2.3.5, set
`source` to the unmodified external [S19A CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Use the three [pinned tables](plan.md#roster) from the plan revision.
Their directory may be supplied as an optional final argument.

```sh
python3 -IB experiments/joint-order "$source"
python3 -IB experiments/joint-order/moves.py "$source"
python3 -IB experiments/joint-order/anchors.py "$source"
python3 -IB experiments/joint-order/independent.py "$source"
```

[Main results](results.txt) include date contributions, omission
tests, 24,000 direct comparisons and 13,728 larger slot checks.
[Moves](moves.txt) include 239,042 relocation checks.
[Endpoint controls](anchors.txt) repeat the 24,000 comparisons
with both ends fixed. [Independent outputs](independent.txt)
rebuild the roster, insert bits directly during enumeration and
use the opposite rounding direction. They reproduce the one-per-gap
thresholds and all four delay boundaries. The cap of 400 misses
and the boundary values in that separate check were chosen after
the main run to verify its results.

The original second solver checked implementation within the same
agent. It did not supply an independent field replication.
The first plan preceded the primary score. The two follow-up
plans were fixed locally after that score, each before its
own calculation. The moved-start result was known before planning
the fixed-endpoint follow-up. Both supplements should be read
as exploratory. OpenAI Codex designed the calculations, wrote
the programs and independently checked their arithmetic.

Credit the Dominica Sperm Whale Project for field observations
and Assayag, Gero, Paradise and Diamant for
[S19A](../../SOURCES.md#s19a-retagged-deployment), together with
@ormeilu for the [register](../../tools/encounter-register.md),
@lemonleks for the [links](../../tools/coda-pairs.md), and
contributors to the [fault list](../../tools/known-faults.md).
Separate data terms unclear. No raw or edited sequences distributed.
