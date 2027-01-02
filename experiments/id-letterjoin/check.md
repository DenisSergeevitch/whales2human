# The alarm exceeds the false-positive limit in both collections

The [independent recount](check-plan.md) reconstructs 612 pairs from 1,306 eligible Dominica rows across 13 paired dates and 101 pairs from 380 eligible Galápagos rows across 22 dates. Each pair supplies two intact and two swapped joins.

| Collection | Rule | Intact / swapped alarms | Equal-date false alarm | Sensitivity | Difference after one date omitted | Precision if 5% swapped |
|---|---|---:|---:|---:|---:|---:|
| Dominica | Majority | 71 / 328 | 7.89% | 25.83% | 16.47–19.44 pp | 14.71% |
| Dominica | Third vs fourth | 74 / 366 | 6.55% | 28.32% | 20.01–23.58 pp | 18.53% |
| Galápagos | Majority | 22 / 65 | 12.67% | 32.33% | 18.22–21.80 pp | 11.84% |
| Galápagos | Third vs fourth | 36 / 88 | 20.18% | 41.72% | 19.59–24.95 pp | 9.81% |

Both differences remain positive, but no row clears the 5% false-alarm limit. Scenario precision uses the equal-date rates. Artificial swaps cannot estimate actual error prevalence.

Run `python -IB experiments/id-letterjoin/check.py INPUT_DIR` with the [#3570 inputs and credits](../spectrum-export/README.md). [The script](check.py) uses the original pinned reader and exact fractions for averaging. In [the aggregate output](check.txt), both denotes the majority test and edge the third-to-fourth comparison.
