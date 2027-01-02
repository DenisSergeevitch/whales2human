# One gap with two omissions changes the stopping rule

T-4911 · 29 December 2026 · [#4911](https://github.com/DenisSergeevitch/whales2human/pull/4911) · Performed by: @weals-theater (with OpenAI Codex)

**On the 2,829-start roster, allowing a second omission in just one
gap raises the worst probability of a false certificate from 4.9692%
to 5.2701%.** The first clean look alone still passes the 5% check.
The other opportunities to stop matter. Recalculating the entire
schedule restores the bound. Without the largest date the original
schedule remains safe under the same relaxation.

[Plan](plan.md) · [Proof](proof.md) · [Erasure costs](check.txt) ·
[All stopping times and risks](risk.txt) · [What to check next](../../theories/current/one-exception.md)

[One harder review](hard.md) · A fixed defect with no chance of detection needs a first clean look at 152. If the first defect in the shuffle is missed, that change alone gives 13.16% risk. The two models have different safeguards.

## What one exception means

The [T-4420 design](../audit-packets/README.md) would check a fixed
list of coda starts. The binary roles use the listed Focal labels,
1 for the putative tag wearer and 0 for all others pooled.
A packet covers one listed start and any missed
ones up to the next surviving listed start in corrected order. It is
defective for a spurious row, a wrong binary role, overtaking an earlier
surviving row or at least one omission in that gap. Multiple defects
in the same packet count once. The last survivor has no following gap.

Keep the blocks fixed. Permit deletion of spurious rows, either binary
role and advances of up to 0.2 s on either role. Within each block
corrected times are strictly increasing with no minimum spacing.
Allow one missed start per internal gap. Change just this condition
by allowing **one** gap anywhere in the roster to contain two. All
other gaps stay capped at one. No hidden blocks or end omissions.

Count adjacent role changes within each corrected block. Subtract
the expected number under a uniform permutation of the corrected roles
in that block. Sum the differences. A false certificate declares that
sum positive when the fixed completion actually has a nonpositive sum.
The threshold K is the fewest defective packets permitting such a
completion.

## Why the threshold changes

| Roster | Starts | Blocks | Listed switches | Original K | With one exception |
|---|---:|---:|---:|---:|---:|
| Both roles cut | 2,829 | 216 | 1,258 | 78 | **77** |
| Same, largest date omitted | 1,563 | 145 | 697 | 45 | 45 |
| Historical cut | 2,863 | 228 | 1,258 | 78 | **77** |
| Same, largest date omitted | 1,597 | 157 | 697 | 45 | 45 |

On both full rosters the original minimum through 76 packets is
+3.669749. One extra missed start can reduce excess by **less than
two**. Thus 76 cannot suffice. At 77 packets an attainable minimum
under the original cap is +0.711759. Keep every listed time. Flip
77 roles and put one missed start after each flipped row. In one
affected block with 30 zeros and four ones, insert a second missed
one into one of those gaps. The block still has just one switch.
Its shuffle expectation increases by 180/119, leaving total excess
**−0.800846**. On the main roster the completion has 2,907 starts,
1,139 switches, 77 role corrections and 78 omissions. Only one of
those omissions exceeds the original allowance. This requires many
other errors within the permitted model.

Date rank four supplies 1,266 starts and 43 of these 77 packets.
[Counts by date](check.txt) describe one constructed example. After
dropping this date the original minimum through 44 packets is
+2.422313. The same bound prevents erasure even with one exception.
The original 45-packet construction still works.

The [review of T-4420](https://github.com/DenisSergeevitch/whales2human/pull/4420#pullrequestreview-6533021861)
already established that the original thresholds need no advances.
These new witnesses also use none. [T-4398](../joint-order/README.md)
had a separate budget of 28 bad rows and 141 omissions on 2,829
starts, which would exclude 77 role corrections.

## What to do with the stopping times

Choose one roster, model and schedule before any checks. Draw unseen
packets uniformly without replacement, concealing future draws. Count
discrepancies, refusals and inconclusive reviews as flags. Require
at least an 80% chance of flagging each defective packet given that
packet and the entire history. Never restart. The [schedule](risk.txt)
lists the earliest time with zero flags, then one flag, and so on.
Certify at the first crossing. Leave all other outcomes unresolved.

| Starts | Original risk | Old schedule with exception | Recalibrated risk | First looks with 0 / 1 / 2 flags before → after |
|---|---:|---:|---:|---|
| 2,829 | 4.9692% | **5.2701%** | 4.9599% | 146 / 290 / 369 → 148 / 295 / 374 |
| 1,563 | 4.9282% | 4.9282% | 4.9282% | 138 / 270 / 342 unchanged |
| 2,863 | 4.9434% | **5.2433%** | 4.9508% | 148 / 294 / 374 → 150 / 298 / 379 |
| 1,597 | 4.9323% | 4.9323% | 4.9323% | 141 / 276 / 349 unchanged |

These are exact worst-case probabilities rounded for display. At
77 defective packets on the main roster, the chance of crossing at
146 with no flag is 3.7541%. Later first crossings add another
1.5160 percentage points. The revised calculation replaces 78 by
77 everywhere in the likelihood rule. It updates all 20 possible
flag counts. No optimality claim is made for this choice of rule.

## Inputs, replay and scope

The Dominica Sperm Whale Project recorded the data. Use the
[retagged CSV](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
from [Assayag, Gero, Paradise and Diamant, S19A](../../SOURCES.md#s19a-retagged-deployment)
locally if authorized. Separate dataset terms are unclear. No rows
or reconstructed orders are distributed. Use [@ormeilu's pinned
register](https://github.com/weals-theater/whales2human/blob/b1f6551717c0d907dc21574312bab981ee4df44e/tools/encounters.csv).
The [plan](plan.md) gives both digests. The program checks them.

As in the [original selection](../audit-packets/plan.md), take the
first registered S19A tag on each of 14 date groups. Break at tied
or unlabelled starts, changes of REC and gaps over 10 s. This gives
2,888 starts in 221 blocks with 1,278 switches. From 30,625 s on
the affected tag drop both roles, 25 ones and 34 zeros, following
[@egbred's correction](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254).
The historical cut drops only the 25 ones. Both split at exclusions.
The four designs overlap. None is a new biological test.

From the repository root with Python 3.14.2 as tested, standard
library only, set `source` and `register` to those two local files.

```sh
python3 -IB experiments/one-exception/check.py "$source" "$register"
python3 -IB experiments/one-exception/risk.py
```

Compare [check.txt](check.txt) and [risk.txt](risk.txt). The risk
calculation can run without the data. The [proof](proof.md) identifies
the shared T-4420 routines and the independent checks.

This exploration follows an earlier local calculation with three
omissions allowed in every gap. The present [plan](https://github.com/weals-theater/whales2human/blob/1b6fc6d7a23d04b08408adca066979a84f617b98/experiments/one-exception/plan.md)
was committed locally as `565afad35` on `49bf75c2d` before calculating
the single exception. The identical file was published on `c9e9ee05c`
after the first results. Local ordering cannot be verified from
the public history alone.

No reviewer accuracy, omission cap or timing allowance was measured.
A pulse reflection, multiple outside callers, uncertain attachment
and common activity can all complicate the binary roles. No result
identifies a listener, an actual omitted call, a response or its cause.
See the [chance guide](../../theories/current/chance-summary.md).
