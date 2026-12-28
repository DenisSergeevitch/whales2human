# T-4004 · Can one rhythm account for a whole run after a missed click?

27 December 2026 · Performed by: @weals-theater with OpenAI Codex · [PR #4004](https://github.com/DenisSergeevitch/whales2human/pull/4004)

**Every pair can fit while the whole run cannot.** On 4,805 Mediterranean
catalogue rows the joint test requires 58 more cuts than checking all
pairs. The result survives deleting any date. Reaching even that joint
minimum requires an omitted click in at least 1,744 rows.

A cut separates segments that can each share one timing pattern.
Allow any tempo and up to one missing internal click per row. Divide
each row's click positions by its own marked duration after setting
its start to zero. At the planned width, internal positions can move
by 2% of that duration and template clicks are at least 0.5% apart.
The ends are fixed. These are chosen tolerances, without acoustic
calibration. The catalogue may mix sources.

[Plan](plan.md) · [Proof and example](proof.md) · [Per-date results](results.txt)
· [Later budget plan](budget-plan.md) · [Budget results](budget.txt)
· [Open question](../../theories/current/common-shape.md)

## Why check a whole run?

In [T-3592](../../theories/failed/coda-transition-irreversibility.md)
@lebedevilya found that many neighbouring types differed by at most
one click. [T-2617](../../theories/failed/day-style.md) by @NikitaZhidkov
also left wrong counts open for adjacent lengths. Both observations
motivate a necessary test. Could the same pattern account for all
these marked intervals with some internal clicks left out? We use raw
intervals, without fitting or taking type labels as evidence. This
does not recompute the type associations or test the direction of a
sequence. The [choice guide](../../theories/current/coda-choice-summary.md)
describes other evidence on repetition.

On 31 July 2004, Mediterranean rows 24–28 pass every pair check. In
a pair with row 24, row 28 must omit one slot. In a pair with row 27,
it must omit another. [Here are the possible slots](proof.md).
This is a conflict in the annotation model even with the length held
fixed. A cut somewhere is necessary. Its location need not be unique.

## What the lists require

* **B** counts incompatible immediate neighbours. **P** is the fewest
  cuts such that every pair within each piece fits, allowing a new
  template and new assignments for each pair.
* **J** requires one common template and consistent assignments in each
  piece. **N** forbids all omissions. **E** forces one internal omission
  in every row. At most one and exactly one give different answers.

| Source at 2% | Neighbours | B | P | J | N | E | J−P | Dates with excess | J−P after omitting one date |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Mediterranean | 4,116 | 1,629 | 1,850 | 1,908 | 2,639 | 2,021 | 58 | 36/109 | 50–58 |
| Galápagos | 625 | 393 | 401 | 408 | 483 | 429 | 7 | 7/23 | 6–7 |
| Dominica | 747 | 129 | 141 | 144 | 210 | 162 | 3 | 2/13 | 1–3 |

The Mediterranean prediction held. The other lists are separate
exploratory checks. With widths of 1%, 2% and 5%, the extra cuts are
112, 58 and 79 in the Mediterranean, 10, 7 and 2 in Galápagos and
12, 3 and **zero** in Dominica. Two of the three extra cuts at 2%
in Dominica come from sw061b, one from sw133a. Dropping sw061b,
sw119a, sw090a and sw091a together leaves 61 versus 60 on 293
neighbours. The **difference** of minima need not shrink when both
minima shrink. Dependence within and across dates prevents treating
these comparisons as independent trials.

## What if the first or last click was missed?

Only for neighbours differing by one click, give the shorter row
a choice of **any** missing mark. Losing an endpoint changes the
normalization, so we solve for the unknown fraction of the full
duration that was retained. These are counts of rejected pairs at 2%.

| Source | One-click differences | Reject an internal miss | Reject even with either edge allowed |
| --- | ---: | ---: | ---: |
| Mediterranean | 922 | 739 | 320 |
| Galápagos | 162 | 134 | 68 |
| Dominica | 83 | 60 | 9 |

The last column is the subset that still cannot share a template.
Even this stricter obstruction could reflect a second error, multiple
callers, a stray mark, different within-call tempo or a row boundary.
An allowed fit leaves missing and genuinely different clicks
indistinguishable. A shared edge loss can be invisible at any sample
size under free tempo. [T-2698](../../theories/current/ending-sound.md)
shows both an internal and an end loss on one Dominica recording.
We cannot extend the joint totals to edge losses from this pair check.

## Later check on the price of a fit

After seeing the first two Mediterranean widths we recorded a
[second plan](budget-plan.md). At 2%, minimize the number of rows
charged a missing click among all partitions attaining J. Separately
cap the charged rows at 5% of each entire list, freely allocated.
The scenario follows [T-1554](../../theories/current/missed-click-slope.md)
by @yesetsissenov. We have no measured 5% rate here.

| Source | Minimum charged rows at J | Budget | Lower bound N−2 × budget | Exact cuts within budget | Rows charged at this minimum |
| --- | ---: | ---: | ---: | ---: | ---: |
| Mediterranean | 1,744/4,805 (36.3%) | 240 | 2,159 | 2,422 | 239 |
| Galápagos | 165/674 (24.5%) | 33 | 417 | 457 | 33 |
| Dominica | 209/1,005 (20.8%) | 50 | 110 | 176 | 49 |

The unrestricted fit saves 731 cuts in the Mediterranean compared with
the complete-mark rule. With that budget it saves 217. These are
required costs under one model. They do not estimate the actual number
of losses or how often a whale changed its rhythm.

## Inputs and coverage

All three tables have been studied before. Do not pool them. Dates
are omission units and may include several encounters. No missing
row establishes silence or a complete recording.

* [S782M](../../SOURCES.md#s782m-mediterranean-dialects), Hersh et al.
  (2026), Balearic and Hellenic survey teams, [OSF](https://osf.io/download/hvj6k/),
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/).
  Derived aggregate counts. From 5,291 rows remove the
  [33 second listings](../mediterranean-repeats/README.md), 49 on
  22 July 2005, 403 for contamination and one for intervals. Retain
  689 blocks including 131 singletons within dates and files.
* [S03](../../SOURCES.md#s03-galapagos-codas), Gašper Beguš (2026),
  [OSF](https://osf.io/download/tgn2u/), no separate dataset license
  identified. Of 687 rows remove 13 for intervals, retaining 49 blocks
  including two singletons. In both catalogues use consecutive numbers
  only. There is no assertion of recorded time order, even within a file.
* [S19A](../../SOURCES.md#s19a-retagged-deployment), Assayag, Gero,
  Paradise and Diamant (2026), fieldwork by the Dominica Sperm Whale
  Project, [table at aab40e2](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv).
  Terms unclear for the CSV. From 3,933 rows remove 1,037 outside the
  chosen tags, eight tied starts, 48 for intervals, 298 for shared marks
  and 1,537 other-role rows. Retain 258 blocks including 63 singletons.
  Times give the order on each chosen tag. Focal is a published role
  with [known errors](../../tools/known-faults.csv). No second tag,
  sensor clock, identity or listening inference enters the calculation.

## Replay

Python 3.11+ with the standard library. Get the three linked CSV files
outside the repository, in the order shown. Names in the commands
stand for their paths. Hashes in the [plan](plan.md) are checked
before scoring. No manual steps after download.

```sh
python3 -I experiments/common-shape/score.py
python3 -I experiments/common-shape/score.py S782M.csv S03.csv S19A.csv
python3 -I experiments/common-shape/budget.py S782M.csv S03.csv S19A.csv
```

The first command checks 8,775 synthetic triples and 450 edge spans.
The second prints [the report](results.txt) including date totals,
pair witnesses and every width. Example IDs in Dominica count CSV
lines starting at two. The [Boolean solver](shape.py) is checked by a
[second method](verify.py) on every block, using explicit placements
and dynamic programming. To speed this up after the initial runs we
merged equivalent interval sets. The scoring rules stayed fixed.
A separate Codex agent working from the plan independently recovered
the Mediterranean roster and B, P, J at each width. The third command
enumerates all cuts on 256 artificial blocks and prints [the budget
totals](budget.txt). See [source filters](sources.py),
[scoring](score.py) and [budget code](budget.py).
