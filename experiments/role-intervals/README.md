# Counting changes when one label cannot overlap itself

T-4275 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**The predicted reduction of at least half failed.** Of 954 changes
on 2,058 edges, the ordinary comparison expects 759.68. Giving one
label only one available voice raises the expectation to 851.24.
That removes 47.12% of the excess. Without the largest date it removes
51.77%. The test required both. The residual is positive under both
comparisons. It cannot establish that animals take turns.

[Question](../../theories/current/role-intervals.md) ·
[First plan](plan.md) · [Additional controls before scoring](robustness-plan.md)
· [Exact replay output](results.txt)

## Why intervals matter

Think of three calls, the first two overlapping, the last separate.
Require two ones. The unrestricted orders 110, 101, 011 have 1, 2, 1
changes. A single stream of ones excludes 110, giving a mean of
1.5 in place of 4/3. The first pair now has to change, while the
last pair's change probability falls from 2/3 to 1/2. Restricting
overlaps also changes the reference for **nonoverlapping** neighbors.

| Adjacent pairs after screening | Pairs | Changes S | Free mean U | One restricted role F | S−F | Always change under F |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Overlap | 514 | 401 | 223.60 | 333.36 | 67.64 | 96 |
| Separate or touch | 1,544 | 553 | 536.08 | 517.87 | 35.13 | 2 |

U shuffles the two role counts per piece, F conditions that shuffle
on no overlapping ones. Neither rule fits a caller's resting time.
The 35.13 remaining on separate pairs still depend on nearby overlaps.

## Support and sensitivity

We reproduced [#3974](https://github.com/DenisSergeevitch/whales2human/pull/3974)
from 3,933 entries and 23 views across 14 reused date groups. The
first views contain 2,896 rows, eight tied and none lacking a binary
role. Removing ties gives 221 blocks and 1,278 changes against 1,015.85.

The [rules](plan.md#frozen-roster-and-checks) flag 48 rows for unusable
clicks, 298 for close marks, four for possible copies, 51 for ones
on both views, four for a split link and 119 for clock breaks.
These sets overlap. Removing their union of 495 and splitting there
leaves 335 pieces, 66 singletons, on 13 dates. Twelve dates contribute
changes. The largest original date, fourth in register order, supplies
1,103 of 2,393 rows. With that date removed 11 dates contribute
503 changes, above the minimum of five dates and 100 changes.

| Comparison | Rows | Pieces with variable s / all | S | U | Restricted mean | Reduction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Primary | 2,393 | 149/335 | 954 | 759.68 | 851.24 | 47.12% |
| Without largest date | 1,290 | 90/191 | 503 | 409.06 | 457.69 | 51.77% |
| Click validity only | 2,840 | 128/257 | 1,242 | 975.97 | 1,101.85 | 47.32% |
| Also drop every linked row | 2,110 | 133/288 | 880 | 694.58 | 781.48 | 46.87% |
| Tolerate 20 ms of overlap | 2,393 | 149/335 | 954 | 759.68 | 850.82 | 46.90% |
| Fix counts per 12 rows in both models | 2,393 | 149/335 | 954 | 753.28 | 846.73 | 46.56% |
| Two-role subset, protect one | 1,720 | 128/283 | 751 | 589.03 | 665.37 | 47.14% |
| Same subset, protect both | 1,720 | 125/283 | 751 | 589.03 | 704.99 | 71.60% |

No pair of ones overlaps within a screened piece. Applying the rule to zeros too
drops 52 entire pieces with 673 rows and 117 conflicting pairs of
zeros. Pooling several callers among zeros is a serious alternative.
The two-role exercise changes both selection and the hypothesis.

The [date contributions](results.txt) include three active dates
below their F means. The residual ranges from +45.31 to +106.99
when dropping a date or a run of successive dates, the reduction
from 44.54% to 51.77%. Dropping the fourth date also removes both
[known disputed endings](../../theories/current/ending-sound.md).
The exact upper tail under independent uniform admissible labelings
of each piece is 2.16 × 10⁻¹¹ for the primary panel and 4.36 × 10⁻⁵
without date four. These are probabilities in a stipulated assignment
model. They say nothing about independence of dates or a population
rate of turn-taking.

## How many opposing label errors could erase the residual?

Each pair of errors swaps a zero and a one in a single piece. Keep
each model's occupancy rule in force for the final order. Its reference
mean stays fixed because intervals and counts stay fixed. A swap can
change at most four edges. Thus at least ceil((S−mean)/4) pairs are
needed when the residual is positive. We attained this bound in every
row below. The adjacent columns give the minimum S at one fewer pair
and at the threshold. Neither a count of estimated errors nor the
budget of unconstrained flips in #3974 follows from these calculations.

| Roster | Rule | Pairs needed | Before | At threshold |
| --- | --- | ---: | ---: | ---: |
| Screened | Free | 49 | 762 | 758 |
| Screened | One role | 26 | 854 | 850 |
| Without largest date | Free | 24 | 411 | 407 |
| Without largest date | One role | 12 | 459 | 455 |
| Two-role subset | Free | 41 | 591 | 587 |
| Two-role subset | Both roles | 12 | 707 | 703 |
| Two-role subset without largest date | Free | 23 | 366 | 362 |
| Two-role subset without largest date | Both roles | 6 | 434 | 430 |

Reclassifying any single retained row as false and recomputing both
means within the same pieces gives S−F between 100.72 and 104.49.
All 2,393 single deletions still miss half by 4.40 to 7.09 changes
in F. This does not account for a new split, reselection of deleted
pieces, or jointly missed starts. For effects of rebuilding blocks
see [#4238](https://github.com/DenisSergeevitch/whales2human/pull/4238).

## Derivation and checks

In [labels.py](labels.py) a partial order remembers the number of
ones, previous label and the next free start index of each protected
role. Since each protected role has at most one active interval, its
latest end suffices. At each row try both labels still available
and capable of meeting the next quota. Count a change exactly when
the new label differs from a nonempty predecessor. Every legal word
gives one path and conversely. A counter by changes on these paths
gives the exact distribution, with convolutions across pieces.
At an edge the product of path counts before and after it counts
all complete orders using it. This gives the marginal probabilities
in the first table, including pairs that must change.

For corrections keep the minimum changes at each count of zeros
turned to ones and the corresponding assignment. Each such row
has a balancing one turned to zero by the end. At the same state
discard an option with at least as many changes and higher cost,
since it has identical possible futures. Add costs and changes
across pieces, keeping minima. Recheck each selected order directly
against every pair, its totals and original roles. No assignments
are exported.

[check.py](check.py) enumerates tiny examples, including infeasible
ones, and checks all primary histograms independently. For a count
`a` of ones, pick `a` mutually disjoint intervals in increasing order.
The number of changes is 2a minus each endpoint occupied by a one and twice
each pair of adjacent ones. Counting by last selected interval and
these deductions agrees on all 335 pieces. A separate local CSV
reconstruction with decimal arithmetic and independent-set counts
ordered by end times also reproduced the primary means. These are
algorithm checks on the same recordings.

## Replay and credit

From the repository root with Python 3.12, standard library only,
set `source` to the external
[retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
Use the project tables at the [plan](plan.md) revision. Supply their
directory as an optional final argument if the tables change.

```sh
python3 -I -B experiments/role-intervals "$source"
```

Expect 2,250 small tests and the counts in [results.txt](results.txt).
[roster.py](roster.py) checks all hashes and implements the screens,
[analysis.py](analysis.py) runs the comparisons. No manual judgments.

[S19A](../../SOURCES.md#s19a-retagged-deployment) is from the Dominica
Sperm Whale Project via Assayag, Gero, Paradise and Diamant
([2026 paper](https://doi.org/10.1080/09524622.2026.2684665)).
Separate data terms unclear, link only. Credit @ormeilu for the
[register](../../tools/encounter-register.md), @lemonleks for
[paired records](../../tools/coda-pairs.md), @sergey-nechaev and
contributors for the [fault list](../../tools/known-faults.md).
OpenAI Codex prepared the design, calculations and checks.
