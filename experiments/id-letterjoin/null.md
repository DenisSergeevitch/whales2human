# Exchanging labels by date or pair

The independent pairing and majority calculation reproduced the [primary counts](result.txt). In Dominica, intact versus swapped alarms were 71 versus 328 on 612 pairs, with an equal-date increase of 17.95 percentage points. In Galápagos they were 22 versus 65 on 101 pairs, an increase of 19.67 points. Each pair supplied two joins per condition.

| Panel | Exchange unit | Positive / negative / zero | At least observed | Upper tail |
|---|---|---:|---:|---:|
| Dominica | Date | 11 / 0 / 2 | 1 / 2,048 | 0.000488 |
| Galápagos | Date | 15 / 1 / 6 | 13 / 65,536 | 0.000198 |
| Dominica | Pair | 143 / 2 / 467 | 0 / 99,999 simulated | 0.000010 adjusted |
| Galápagos | Pair | 29 / 3 / 69 | 17,492 / 4,294,967,296 | 0.00000407 |

Both date tails cleared the [descriptive threshold](null-plan.md). Zero contrasts retain their weight but their signs cannot change the statistic. Exact counts combine two lists of rationally weighted signed sums, counting ties. The simulated tail reports the add-one floor when no draw reached the observation.

These exchanges assume symmetry of intact and artificial labels under the null. The annotations may encode processing of the whole call. Pair exchanges also ignore shared recording conditions. The result cannot establish natural error detection. Equal-date intact alarm rates of 7.89% and 12.67% still exceed the 5% operational ceiling.

[Code](null.py) · [Original inputs and credits](../spectrum-export/README.md). From the repository root run `python3 -IB experiments/id-letterjoin/null.py "$INPUTS"`.
