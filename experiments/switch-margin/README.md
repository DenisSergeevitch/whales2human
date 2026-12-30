# Two exact questions about a sequence of role labels

T-3974 · Performed by: @weals-theater with OpenAI Codex · [Result](../../theories/current/switch-margin.md)
· [First plan](plan.md) · [Plan for the shorter proof](certificate-plan.md)

## Reproduce

Use Python 3.12 from the repository root. The first three commands need
only the standard library. The separate recount also needs NumPy
(tested with 2.3.5). Supply the unmodified
[retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
as S19A.csv outside the repository. Replace the example path in each
command. Source and checksum per [S19A](../../SOURCES.md#s19a-retagged-deployment),
Assayag, Gero, Paradise and Diamant, *Bioacoustics* (2026), field
recordings by the Dominica Sperm Whale Project. Dataset reuse terms
unclear. No individual rows or edited sequences distributed.

```sh
python3 -I experiments/switch-margin/check.py
python3 -I experiments/switch-margin/score.py ../S19A.csv
python3 -I experiments/switch-margin/certificate.py ../S19A.csv
python3 -I experiments/switch-margin/margin_solve.py ../S19A.csv
```

* Expect 5,920 short-word comparisons through length six and six budget
  allocations. Direct edits check minima up to each budget, plus
  feasibility of witnesses.
* [Threshold output](edits.txt) shows ordered counts, exclusions and
  four types of edit. Each result contains the number of listed marks,
  first cost attaining a nonpositive score, original score (after any
  free swaps), least score at one fewer edit and at this cost, number
  of insertions and blocks edited in one witness. Ties may have other
  witnesses. A zero threshold needs no intervention.
* [Certificate output](proof-size.txt) starts with 1,536 exhaustive
  small cases. The columns before and after are the best guaranteed
  excess one label short and at the first success.
* The independent program uses [separate parsing](margin_check.py)
  and [a boundary calculation](margin_solve.py). Expect wrong 104 and
  missing 230. For flips start with the observed number of changes.
  An edge crossing into or out of the edited set gains one if equal,
  loses one otherwise. Track both counts of flipped labels. For
  insertions use the balance lemma below. This implementation joins
  blocks in a tree and checks both sides of every threshold by
  reconstructing edited strings and testing their validity. The cap
  560 exceeds all required costs. A second Codex agent used the plan
  without reading the primary code. No new observations.

## What was counted

3,933 rows less 1,037 outside the selected tags, less four tied starts
each on 061b and 090a, leave 2,888 marks. No other label exclusions on
these tags. Group by the 14 dates in [the register](../../tools/encounters.csv).
Each date is one reused unit, irrespective of tags and reannotations.
A singleton stays in the table even though it contributes no edge.

| Tag | Marks | Blocks | Changes | Missing needed | Flips needed |
| --- | ---: | ---: | ---: | ---: | ---: |
| 106a | 105 | 9 | 35 | 0 | 0 |
| 114a | 1 | 1 | 0 | 0 | 0 |
| 119a | 95 | 8 | 18 | 3 | 1 |
| 061b | 1,266 | 71 | 561 | 100 | 45 |
| 078a | 182 | 14 | 91 | 23 | 9 |
| 085a | 427 | 30 | 226 | 62 | 27 |
| 090a | 329 | 29 | 130 | 13 | 7 |
| 091a | 119 | 13 | 68 | 34 | 11 |
| 097a | 44 | 3 | 23 | 5 | 2 |
| 100a | 47 | 6 | 28 | 18 | 6 |
| 103a | 134 | 21 | 46 | 4 | 2 |
| 115b | 45 | 2 | 14 | 4 | 2 |
| 133a | 52 | 9 | 18 | 3 | 1 |
| 134a | 42 | 5 | 20 | 7 | 3 |

**Correction on 27 December.** [@crimeacs](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8123120599)
found 108 in the 091a changes column. The correct count is 68 on 106
edges, as in [the original run](edits.txt). The total of 1,278 and
the thresholds are unchanged. [The new check](pair_check.py) rebuilds
every row's first three counts from S19A with the second reader.

106a starts below zero and 114a ties. Thresholds need not add.
Omitting a date leaves ranges 133–234 missing and 60–104 flips.
The three further joint deletions use linked views of 078/085/090,
091/097/119 and 100/114/133/134. Remaining components are single dates.
These are sensitivity ranges conditional on the ledger, with no
assumption of independent transitions.

## A different audit after review

[@lwroo](https://github.com/DenisSergeevitch/whales2human/pull/3974#issuecomment-8122594069)
proposed testing the **relation** between two roles, sampling with
replacement. Take fixed rosters, order, block lengths and proposed
labels. Within a block of n marks weight each adjacent pair by 1−2/n
and any other unordered pair by 2/n. Favour different roles if adjacent,
equal otherwise. A singleton supplies no pair. For S changes and counts
a,b the favourable mass equals

    (1−2/n) S + 2/n [(n−1)(n−2)/2 − (ab−S)]
    = (n−1)(n−2)/n + S − 2ab/n.

Across this panel the first term sums to H = 2347.495581. The proposed
favourable mass F is 2609.642382, checked directly pair by pair. Any
fixed true labels with nonpositive excess have at most H favourable
mass. Draw independently from the proposed favourable pairs in
proportion to weight. Require reliable verification on **every**
draw, including repeats. Stop without confirmation for any failure
or uncertainty. No retry. The probability of confirming such a null
table is at most (H/F)^m for m draws. It is bounded by .04642 at 29
draws, .05161 at 28 and .03379 at the proposed 32. This improves the
sufficient bound. It gives no lower bound on power or practical cost.
It cannot detect missed starts or establish interaction, and differs
from the deterministic proofs below.

Run `python3 -I experiments/switch-margin/pair_check.py PATH_TO_S19A_CSV`.
Only the original script needs the wider source directory for the
other comparisons.

## Exact minimization

Write S for changes and a,b for counts. Each of the n−1 edges under
a uniform permutation has probability 2ab/[n(n−1)] of unequal ends.
Subtract 2ab/n from S. Score empty and singleton blocks as zero.
The pooled variant instead gives this probability to each of the
2,667 edges using the totals for all 2,888 positions.

**Interior additions.** Inserting labels cannot reduce S. If both
labels occur, take any edge 0→1 and put all inserted zeros next to
the zero and ones next to the one. A 1→0 works in reverse. Every
composition is achievable with the original S. At fixed total n+m
take the feasible count of ones closest to half, since that maximizes
the product of the counts. In a constant block of length at least two,
introducing the absent label costs at least two changes. One contiguous
run of that label attains two. Compare with keeping the block constant,
score zero. The singleton has nowhere to insert.

**Flips or removals.** Read a block from left to right. For each
prefix, budget, number of ones and most recent retained bit (including
empty), keep a path with fewest changes. The retained length is fixed
by prefix and budget in either regime. Any continuation adds the same
changes for tied states, so throwing away worse paths is exact.
To allow a free swap, consume two eligible bits at once in reversed
order, applying edits after the swap. This prevents overlapping swaps.

For mixed errors, first make flips. Apply the insertion calculation
to every surviving state and every split of the common budget. For a
given flip count and S, the most balanced composition is at least as
good for every insertion budget. Its minimum attainable imbalance
after adding m is the larger of the new length's parity bit and the
old imbalance minus m. Keep constant blocks separate. At panel level
try each split of cost between the preceding blocks and the new block,
taking the least sum. This covers all allocations, including unused
blocks. [Code](bounds.py) scales by a common multiple of all possible
denominators. Only the printed scores use floating point.

## Shortest evidence under unknown completion

[Implementation](certificate.py). For a fixed message, any completion
has at least its changes. If the message is mixed, inserting duplicate
labels achieves this for any admissible totals as above. For an empty
or constant message, one change suffices if both labels must occur:
place the new kind at an end. If the totals are unknown, balance them
as far as possible subject to the message. Whenever a mixed completion
is possible its score with one change is nonpositive because
2ab/(a+b) ≥ 1 for positive integer counts. This choice is therefore
at least as damaging as a constant completion.

For fixed message length, number of ones and last bit, retain a
subsequence with **most** changes in each prefix. A longer prefix
allows taking or skipping its last bit. At the end the best guaranteed
score is the maximum over these states of the worst completion above.
Maximize the sum by allocation across blocks. Check that each proposed
message occurs in both the input and its least favourable completion.

**Independent formula given role totals.** At zero cost each mixed block
guarantees one change. Let D be the required *additional* number of
changes, the floor of the deficit plus one. A mixed block with S changes
can add at most S−1. Proving d additional changes there needs at least
d+2 labels. An alternating subsequence, one bit per successive run,
achieves this. Use the fewest blocks with combined capacity at least D,
taking the largest capacities first. The minimum is D plus twice the
number of blocks used. On this table 109 mixed blocks give D = 907 and
46 blocks suffice. The initial check used floor division before negating
a negative deficit. That introduced a one-label discrepancy. Correcting
the rounding in this check reconciled all panels without changing the
optimizer.

**Results.** With lengths only, the best guaranteed excess changes from
−0.202614 at 1,499 labels to +0.130719 at 1,500. With role totals it
changes from −0.853200 at 998 to +0.146800 at 999. Omitting any date
leaves about 50.9–53.4% and 34.1–35.2% of labels needed respectively.
The periodic control needs 12 of 20 either way. A shortest proof may
depend on exactly the labels that are hardest to verify. It addresses
a statement about order with independently known lengths. It provides
no estimate of review effort or any animal's response.
