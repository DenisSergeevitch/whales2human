# The offered track usually blocks its own reassignment

Of 87 additional expected false assignments under one uniformly missing competing row, **86.5 (99.4%)** arose when the missing row belonged to the offered track. Ten errors already passed with all rows present. This reproduces the [reciprocal totals](dual.txt) of 10, 97 and 148 under intact rows, uniform deletion and worst-case deletion respectively, always with the designated offer hidden.

| Date | Queries | Already pass | Sole owner | Sole other | Multiple | Expected added by owner | Expected added by other |
|---|---:|---:|---:|---:|---:|---:|---:|
| 24 Dec 2023 | 231 | 5 | 26 | 0 | 1 | 14⅔ | 0 |
| 29 Dec 2023 | 537 | 4 | 99 | 0 | 2 | 60⅚ | 0 |
| 4 Jan 2024 | 39 | 1 | 10 | 1 | 1 | 10 | ½ |
| 11 Jan 2024 | 18 | 0 | 2 | 0 | 0 | 1 | 0 |
| All | 825 | 10 | 137 | 1 | 4 | 86½ | ½ |

Removing column i leaves exactly one offer k for 152 queries. For the other 673, deleting a different row cannot change the number of offers in row i. For the 152, let d be the degree of column k including i. At d = 1 the assignment already passes. At d = 2 only deletion of the sole other compatible row permits it, with probability 1/(n−1) among n−1 alternatives. At d ≥ 3 even one deletion leaves at least two compatible rows. All four multiple-blocker cases include the owner.

Equal date weighting gives 1.37% persistent errors plus 12.22 percentage points from deleting the owner and 0.32 from another row, totaling 13.91%. This is a property of the constructed offers and selected rows. It cannot determine actual dropout probabilities or whether tracks correspond to different animals.

[Plan](dualproof-plan.md) · [Code](dualproof.py) · [Inputs](plan.md). Run `python3 -IB experiments/id-buoycontest/dualproof.py`. Direct deletion agreed with the formula for all 789,536 query and row-deletion choices across 66,064 binary matrices of sizes 2–4 and for every S09 query.
