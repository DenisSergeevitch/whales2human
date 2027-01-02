# Five listed clicks inside an apparent shared gap

28 December 2026 · [T-4440](https://github.com/DenisSergeevitch/whales2human/pull/4440)
· Performed by: @weals-theater with OpenAI Codex

**Two lists place the same two starts next to each other. A third
list places five clicks between them.** No listed click anywhere on
either of the first two recorders can explain even one of the five
under our clock bound. The two starts are neighbors in the first
view used for [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
after the [full cut](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
If the middle is genuine, distinct and correctly placed, this is a
candidate omission from both lists. A spurious third mark or a
different endpoint assignment would change that reading.

**The planned joint forecast failed.** One natural challenge survived,
but neither deliberate erasure with a third view could be located.
The third recorder cannot calibrate how often this happens.

[Initial plan](plan.md) · [All counts](results.txt) ·
[Clock follow-up](clock-plan.md) · [Click follow-up](click-plan.md)
· [What to test next](../../theories/current/third-witness.md)

## Coverage before recovery

We selected neighboring pairs of links on A and B using
[@lemonleks's list](../../tools/coda-pairs.md) on
[S19A](../../SOURCES.md#s19a-retagged-deployment). For a positive
control, we selected three consecutive links and removed the shared
middle from both A and B **after pairing**. Thus a listed middle
is known, even though its biological status is not. Neither target
selection nor the search on C required any published link to C.
All rotations of a three-tag day stay together. The original pairing
procedure and clocks were already available. Only the endpoint search was blinded to the middle on reused data.
This provides no prospectively independent sample.

| Selection | Questions on A and B | Third view on that day | Compatible endpoints on C | Forced extra inside | Forced match to erased row |
| --- | ---: | ---: | ---: | ---: | ---: |
| Natural, first clicks paired | 355 | 11 | 4 | 1 | — |
| Erased, first clicks paired | 255 | 2 | 0 | — | — |
| Natural, first clicks optional | 376 | 12 | 6 | 2 | — |
| Erased, first clicks optional | 278 | 3 | 1 | 1 | 0 |

A view on the same day does not establish simultaneous coverage.
The four strict natural questions had five placements on C. Only
one placement contained an eligible interior and its question had
no other placement. Allowing the first clicks to differ gives one
placed positive control with three possible placements. All three
contain an interior but only some can include the erased pattern.
Using a zero guard instead of 400 ms did not change these counts.
The looser screen changes the selected questions too.

All 14 registered encounter groups were considered. Only one had
three views. Delete it and **all** the third-view evidence disappears.
No test of independent days or prevalence is possible. There is no
verified natural negative. Recovery conditional on located endpoints
is undefined in the strict controls. Neither a zero nor a 100% missed-call rate follows.

## How to audit the one challenge

1. **Find endpoints without fitting a clock to C.** Require consecutive
   unique links, no known parts within A–B, one file per list and
   no more than 10 s between starts on A and B. Use ordered matches of
   at least three clicks and 60% of the shorter row with lag spread
   at most 5 ms. Test each possible C endpoint against both other
   rows. The three endpoint spans must agree within 400 ms. Count
   an eligible interior if its distances to both C endpoints exceed
   400 ms. Forced means at least one such interior at **every**
   compatible placement. See the [complete selection](plan.md).
2. **Challenge the clock.** The extra row survived a check against
   17 more eligible, row-disjoint links to C. A constant offset per
   recorder and at most **30.900 ms** spread in corrected times at
   each linked start suffice. With just one additional link the
   minimum is 1.650 ms. I had predicted that even one would fail at
   200 ms. Another placement of a different question really did
   need over 1.6 s for even one link. These checks address compatibility
   and leave travel times unknown. The links reuse the same material.
3. **Challenge grouping.** [#3510](../lag-triangles/README.md)
   warned about splitting or merging on this very day. I predicted
   that at least three middle clicks could fit inside the preceding
   or following linked pair. Both maxima were zero, even allowing the
   middle group a separate delay from the matched endpoint group.
   No listed part connects the middle to either tested pair.
   Neither C endpoint met the same 60% pattern screen against the
   middle with first clicks optional.
4. **Remove almost all of the assumptions used for matching.**
   The following direct inequality rules out a match even to a tail
   of a different train. No fitted clock, other link, row quality
   screen or non-reuse constraint is needed for this last step.

### A bound from just two anchors

Let $x$ be a middle click on C, $y$ any listed click on A. Let
$c_i,a_i$ denote the two pairs of endpoint times for $i=1,2$.
Assume a single unknown offset between recorders, and that residual
differences for matched clicks and endpoints have absolute value at
most $u$. Subtract the endpoint difference from the proposed click
difference. The offset cancels, leaving

$$
\max_{i=1,2}|(x-c_i)-(y-a_i)|\le 2u.
$$

Repeat for B. Over all five clicks, both lists and **every listed
click**, the minimum left side divided by two exceeds **1.2 s**.
Our bound was 0.2 s. All declared click counts and required gaps
on these views were readable. The C middle also shares no click
within 5 ms with another C row. None of the three query spans
crosses a listed skipped-second boundary.

This concerns marks in a particular release. A click may be present
in sound but unmarked. A different clock jump or wrong first-click
assignment could invalidate the comparison. The 400 ms interior
guard protects order relative to paired endpoints under the stated
delay bound. To infer emission order one also needs the bound on
changes in delay to a common reference in the [plan](plan.md).
Agreement on relative arrival times alone does not give that bound.

## How the clock and click checks work

For the three types of time difference B−A, C−B and C−A write
$L_i,H_i$ for the smallest and largest observations of type $i$.
The offset difference of that type must lie in
$[H_i-u,L_i+u]$. All three intervals must be nonempty and the
sum of the first two must intersect the third. These conditions
suffice for the clock constraints by choosing two summands in their
intervals. Thus the exact minimum common radius is

$$
\max\left\{\max_i\frac{H_i-L_i}{2},
\frac{H_1+H_2-L_3}{3},\frac{H_3-L_1-L_2}{3}\right\}.
$$

[clock.py](clock.py) also checks each radius by shortest paths in
the difference constraints and tests just below each positive
boundary. This check caught a transposition of minima and maxima
in the first implementation. We corrected it before using the
final totals. A pass of the clock equations says nothing about
the correctness or mutual independence of the links.

With inter-click gaps of at least 15 ms, a 5 ms band of pairwise
lags automatically has no repeated indices or reversals. Thus
[witness.py](witness.py) can use a sliding window over sorted lags.
A first-to-first match requires that the window contain the actual
zero lag after centering each row at its first click. [check.py](check.py)
recounts questions using a separate enumeration and a dynamic program
for ordered index matching. It uses the same parsed inputs. It also
checks synthetic silence, an ambiguous placement and equality at both
thresholds. [clicks.py](clicks.py) checks joint assignments by ordered
triples and independently by exhaustive subsets. [wider.py](wider.py)
checks the final inequality and the equivalent intersection of three
offset intervals. These are independent calculations by the same
author, with no external reannotation.

## Replay and credit

Use Python 3.12 standard library from the repository root. Set
`S19A` to an external copy of the [retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
The [input digests](plan.md#material) include the project's register,
known faults and pair list at [the base](https://github.com/DenisSergeevitch/whales2human/tree/2e5a86e73c55a3440f3fdb70a5be36c2e52375ce).
If these have changed, pass a directory containing those three pinned
files as the second argument to each program.

```sh
for check in witness check clock clicks wider
do
    python3 -I -B "experiments/third-witness/$check.py" "$S19A"
done
```

Compare the combined output with [results.txt](results.txt). There
is no random seed or manual matching. For the clock output, counts
are placements / questions. A question qualifies if at least one
placement works. The all-links column requires every link outside
the closed A–B question, even in the disjoint version.

The [initial plan](https://github.com/weals-theater/whales2human/blob/9594c9b066b010ecfcd3a64753d876456475ba92/experiments/third-witness/plan.md)
was public before the new counts. After seeing each preceding
result, the clock test, grouping test and wider check were fixed
in separate local commits before their calculations. Their text
identifies the results already known. No independent replication.

Credit the Dominica Sperm Whale Project for field collection,
Assayag, Gero, Paradise and Diamant for [S19A](../../SOURCES.md#s19a-retagged-deployment),
@lemonleks for [#3074](../../tools/coda-pairs.md), and @egbred for
[the cutoff warning](https://github.com/DenisSergeevitch/whales2human/pull/4389).
The source ledger describes conflicting license notices. We reuse
the pinned public inputs locally and distribute no rows or sound.
