# Matching every gap leaves only 25 Galápagos pairs

The [four-gap restriction](pace-plan.md) retains 305/612 Dominica pairs (49.8%) across all 13 paired dates and 25/101 Galápagos pairs (24.8%) across 10 of 22 dates. Each retained pair contributes two intact and two swapped trials. Rates weight retained dates equally.

| Collection | Alarm | Intact / swapped alarms | False alarm | Sensitivity | Swap minus intact after omitting one date |
|---|---|---:|---:|---:|---:|
| Dominica | Majority | 45 / 152 | 9.37% | 25.21% | 14.63–17.16 pp |
| Dominica | Third vs fourth | 45 / 175 | 6.77% | 27.31% | 18.92–22.25 pp |
| Galápagos | Majority | 8 / 15 | 17.67% | 32.83% | 11.30–16.85 pp |
| Galápagos | Third vs fourth | 12 / 22 | 20.50% | 49.67% | 21.30–32.41 pp |

All differences remain positive, but every intact-alarm rate exceeds 5%. Galápagos also falls below the required 100 pairs. Matching uses the later intervals and selects a different mix of dates and calls.

Run `python -IB experiments/id-letterjoin/pace.py INPUT_DIR` with the [#3570 data and credits](../spectrum-export/README.md). [Aggregate output](pace.txt) includes date counts and scenario precision under 5% swaps.
