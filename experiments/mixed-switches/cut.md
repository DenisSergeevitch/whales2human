# A changed sign when the smaller panel is rebudgeted

T-4142 · 28 December 2026 · Performed by: @weals-theater with OpenAI Codex

**Without the largest date, the proportional-budget test now
leaves +1.697 excess role changes after ending the affected record
for both roles.** With only the 25 disputed assignments excluded
the minimum is still negative, −0.103. With all dates it remains
negative in either case. Every interior erasure threshold still
lies strictly below the line joining the single-fault thresholds.

[Original results](README.md) · [Calculation](cut.py) · [All numbers](cut.txt)

## What changes

[@egbred's correction to #4389](https://github.com/DenisSergeevitch/whales2human/pull/4389#issuecomment-8140812254)
withdraws the advice to retain calls assigned to the other role.
Keep the [original selection](plan.md#fixed-panel-and-error-units).
The unique affected recording has 50 ones, with 25 ones and 34
zeros from 30,625 s inclusive. Either exclude those 25 ones alone,
or end this record before the cutoff for both roles. Split at
each excluded row. Retain the same largest original date. No
comparison joins across an exclusion. After each selection, keep
that new set of blocks fixed. Allow omissions at block ends and
interiors as before. This cutoff is a sensitivity choice.

Take E = floor(listed starts / 100) and M = floor(listed starts / 20).
The first two threshold columns below allow only one fault type.
The next gives the first erasing M at the indicated row budget E.
The last gives the lowest attainable excess at the listed E and M.

| Dates and exclusion | Starts | Blocks | E | M | Only bad rows | Only omissions | First erasing M at E | Minimum |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| All, original | 2,888 | 221 | 28 | 144 | 104 | 211 | 135 | −10.204 |
| All, 25 ones | 2,863 | 228 | 28 | 143 | 103 | 211 | 135 | −9.606 |
| All, both roles | 2,829 | 216 | 28 | 141 | 103 | 212 | 135 | −6.743 |
| Largest out, original | 1,622 | 150 | 16 | 81 | 60 | 120 | 77 | −4.320 |
| Largest out, 25 ones | 1,597 | 157 | 15 | 79 | 59 | 120 | 79 | −0.103 |
| Largest out, both roles | 1,563 | 145 | 15 | 78 | 59 | 121 | 80 | +1.697 |

**Check the budgets separately.** With the largest date out,
holding the original 16 and 81 fixed still gives −4.002 after
the full cut. At 16 and 78 it gives −0.859. At 15 and 79 the full
cut leaves +0.639, while the partial cut permits −0.103. The
listed excess is identical after either cut, but a different set
of block ends is available for inserting missed starts. Both
the repaired roster and the allowed number of bad rows matter.
The original full-panel comparison at fixed 28 and 144 still gives
−9.943 after the full cut.

Two implementations check all unrestricted erasure boundaries on
the selected blocks. They use opposite rounding directions and
different counts for the changed bits. All signs separate before
rounding for display. In both cut variants the interior thresholds
fall below linear interpolation at all 102 budgets for all dates
and all 58 budgets without the largest date. The original prediction
of a positive minimum on the full panel still fails.

## One omission per original slot

On the fully cut roster of 2,829 starts with all dates there are
3,045 slots including both ends in each block. Under the [unit
cap](minimum.md), the first erasing omission counts move from 322
to **324** at E=0 and from 218 to **219** at E=28. Keep the same
thousandth grid, independent selection of each row with probability
x and each slot with y, and the same conditional escape bound q
for an occupied slot. Check the whole unit-cap boundary.

| q | Previous x,y | Worst risk there | Minimum-cost x,y now | Expected checks | Worst risk now |
|---:|---|---:|---|---:|---:|
| 1/4 | .032, .013 | .04754736 | .032, .013 | 130.113 | .04754736 |
| 1/2 | .031, .020 | .04950437 | .032, .019 | 148.383 | .04994345 |

The old designs still satisfy 5%. At q=1/2 the new minimum saves
0.216 expected checks on this roster. The program rules out each
cheaper grid cost and each tie with smaller x. It says nothing
about optimality under another sampling scheme. No reviewer
calibration, omitted event or individual caller is established.

## Replay

From the repository root with Python 3.12 and NumPy 2.3.5, set
`csv` to the unmodified [S19A input](plan.md#fixed-panel-and-error-units).
The code checks its digest and the original encounter register.
Credit Assayag, Gero, Paradise and Diamant via the Dominica Sperm
Whale Project and @ormeilu for the register. Field-table terms
unclear. No rows redistributed.

```sh
python3 -IB experiments/mixed-switches/cut.py "$csv" tools/encounters.csv
```

A local sensitivity plan preceded the full cut. The [original
results](bounds.txt) and revised sample sizes were known.
A further local plan after the full-cut boundaries added the
partial cut, old budgets and reviewer comparisons. Both are
exploratory checks. The account was written after the calculations.
