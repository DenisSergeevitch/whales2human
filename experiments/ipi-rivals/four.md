# Agreement across bands leaves only 15 decisions

This [post hoc comparison](four-plan.md) uses both cross-path tests in each band. Requiring both bands to select the same unique candidate gives 10 correct among 15 decisions. A unique intersection of all four inequalities adds four correct and four wrong. After reference removal the latter rule issues seven additional false choices.

| Rule | Atlantic correct / wrong / removal | Pacific correct / wrong / removal | Pooled coverage | Pooled after excluding both #3556 files, correct / wrong / removal |
|---|---:|---:|---:|---:|
| Primary | 13 / 9 / 42 | 9 / 5 / 8 | 15.5% | 21 / 12 / 46 |
| Alternate | 20 / 12 / 46 | 2 / 2 / 3 | 15.5% | 20 / 12 / 43 |
| Agreement | 8 / 4 / 25 | 2 / 1 / 3 | 6.5% | 9 / 4 / 25 |
| Intersection | 12 / 7 / 32 | 2 / 2 / 3 | 9.9% | 13 / 8 / 31 |

The equal primary and alternate totals hide opposite changes by ocean. Agreement covers 12/181 Atlantic and 3/51 Pacific tracks. Removing the [two replay files](../ipi-bandlimit/README.md) leaves 169 and 40 tracks respectively. Both remaining Pacific agreement decisions are correct but cover just 5%. No rule meets all criteria. The bands share marks and track labels. Agreement cannot verify caller identity.

Run `python -IB experiments/ipi-rivals/four.py full-tracks.tsv` with [@rskvazh's pinned #3412 table](plan.md). [All counts and rates](four.csv) use the same pace roster before and after hiding each reference.
