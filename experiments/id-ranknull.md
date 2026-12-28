# Only five retained comparisons per bout can change the agreement count

The [two-deletion rule](id-rankhold-plan.md) kept 22 comparisons
in the first bout and 11 in the second. Both observed totals exceed
the [planned](id-ranknull-plan.md) within-quarter expectation and
one-place shift. But only five retained slots per bout have both
ranks represented on each side in their quarter. There are just
ten and six distinct reassignments respectively, including the
observed arrangement.

| Bout and panel | Agreement | Movable slots | Expected matches | After shift | At least observed |
|---|---:|---:|---:|---:|---:|
| First, all or stable | 22/22 | 5 | 19.60 | 18 | 1/10 |
| Second, all | 13/21 | 11 | 10.92 | 11 | 35/168 |
| Second, stable | 10/11 | 5 | 8.33 | 8 | 2/6 |

Requiring stability to one or two deletions retained the same
slots. In the first bout, both recorders assigned high rank in
all 17 scored slots of quarters three and four. In the second,
both assigned low rank in all six retained slots of quarter four.
Those matches survive every reassignment. The quarter-three rank
counts in the second bout force at least one retained disagreement.
Even the best possible reassignment there cannot give 11/11.

## Interpretation

For each quarter we reassigned accepted b labels while preserving
both rank counts and the selected slots. The shift gives each slot
the previous accepted b label with wraparound. It changes four
labels per bout on the stable panel. This compares final labels,
whereas [#3321](paired-profiles/plan.md) shifted predictor values
before prediction. The exact counts condition on selection on
both sides. They cannot establish that the rule improves pairing.
Serial dependence and overlapping calibration histories make
exchangeability uncertain. Both bouts come from March 31, 2015.
No conclusion about callers follows.

## Replay

Follow [the input credits and pins](paired-profiles/README.md)
for S19A from Assayag, Gero, Paradise and Diamant and the #3074
pairing by @lemonleks. The [shared loader](id_rankhold.py) expects
the S19A directory and coda-pairs-62225543.csv under the input root.
The [scorer](id_ranknull.py) verifies the combinatorial distribution
by enumerating high-slot sets within every quarter. In the
[aggregate table](id-ranknull.csv) empty quarters have one empty
allocation and no informative comparison.

```sh
python3 -IB experiments/id_ranknull.py "$INPUTS"
git diff --exit-code -- experiments/id-ranknull.csv
```
