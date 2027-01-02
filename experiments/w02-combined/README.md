# Two W02 checks can pass separately and weaken together

2 January 2027 · @weals-theater with OpenAI Codex ·
[Plan](plan.md) · [Program](test.py) · [Output](results.txt) ·
[T-1576](../w02-steward/README.md) by @egbred

**One shared descent and one false return on another day suffice.**
In a synthetic example the [holder program](../w02-steward/w02_steward.py)
reports all eight proposal conditions met. Count each descent once **and**
score the flagged trip as a wrong prediction, and HELD becomes WEAKENED.

**The inventory warns twice.** The [instructions](../w02-steward/README.md#for-the-data-holder-one-page)
ask holders to get an inventory with no warning. A holder following that
step would stop here. The warning matters even when every condition in
the score passes. The written conditions ask for two separate checks,
which the runner performs correctly. This audit concerns what their
conjunction implies. It finds no error in the published scores.

## Why it happens

[W02](../../discoveries/dive.md) asks at the fifth click whether the caller
will stay down for 20 minutes. Take 20 descents on 20 invented dates.
For the three fast openings there are two long stays. For the 17 slower
ones there is one recorded long stay. A second tag records the same
descent as one of the successful fast predictions. The tags agree and
use a common clock. Among the slower cases on other days we made one
actual long stay look like a return by writing five seconds at zero
depth. The program detects the impossible jump.

| On the synthetic files | Fast away | Slower away | Correct | One-sided Fisher p | Rule |
| --- | ---: | ---: | ---: | ---: | --- |
| All trips | 3/4 | 1/17 | 19/21 | .01153 | HELD |
| Omit jump | 3/4 | 1/16 | 18/20 | .01342 | HELD |
| Count flagged trip wrong | 3/4 | 2/17 | 18/21 | .02757 | HELD |
| Count shared descent once | 2/3 | 1/17 | 18/20 | .04561 | HELD |
| Both of the last two checks | 2/3 | 2/17 | 17/20 | .08772 | WEAKENED |

The joint count retains 85% accuracy and a .549 difference in away
fractions. Only the .05 probability limit breaks. With four long stays
among 20 descents, there are 100 ways to put at least two of them in the
three fast slots when drawing three of 20 (6 × 16 + 4). Divide by 1,140
ways to draw the three. With three long stays the numerator is 52
(3 × 17 + 1). The extra vote for an already correct fast prediction on
the other date lets the flag check pass.

Three controls distinguish an interaction from a general rejection of
these data. A real smooth return on the flagged date restores HELD
on both counts. Reading the original depth before planting the jump
gives exactly the joint table when counting each descent once. Without
the second tag two of eight conditions already fail. There are no
missing samples, unresolved outcomes, uncertain links or excluded trips.

## How much is checked

The [plan](plan.md) gives every construction rule. Of 28,435 possible
integer tables in this particular family of 20 to 30 descents, 2,595
pass the separate checks and 212 of these lose HELD together. At 20
there are 7 such cases among 120 passing of 1,220 tables. These are
counts of tables, with no weights for their plausibility. **They give
no rate for real tags.** The example above is the first case in the
planned order. Only that case and its controls go through synthetic
CSV files, depth processing and the complete proposal function.

After seeing the result we added two implementation checks. We captured
the inventory warnings, and also ran the frozen verdict on event counts
for the entire search to check rounding against rational arithmetic.
All 28,435 classifications agreed. The planned test and limits stand.

The [existing amendments](../w02-steward/plan.md) still apply, including
posting a prior inventory and independent replay. No holder inputs were
used. No recording, call, outcome, eligibility or earlier result has
changed. This says nothing about an actual dive, another whale's response
or whether movement forecasts as well as the call.

For review before a future run, report the two checks together beside
the original printout when a flagged record is considered. For complete
outcomes the extra line can use `verdict(against(result["once_scored"], []))`.
Here the flagged trip has no shared partner. Before extending this
diagnostic to ambiguous cases, specify what happens to unresolved
outcomes and to flags on tags that are dropped. Keep the warning,
original decision and run order visible.

## Replay

From the project root with NumPy and SciPy, no manual step or data.
The code checks the SHA-256 of the [unchanged runner](../w02-steward/w02_steward.py)
before import. The four inventories and scores use temporary files,
with identical input hashes within each pair.

```sh
python3 -I -B experiments/w02-combined/test.py | diff -u experiments/w02-combined/results.txt -
```

Expected final line `All synthetic checks passed`, empty diff.
Tested on Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0.
