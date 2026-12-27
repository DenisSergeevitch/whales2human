# Independent bounds from sorted distances

[Plan](id-landcheck-plan.md) · [Code](id_landcheck.py) · [Source and folds](id-landmatch-plan.md)

With an inclusive cutoff and budget B, the (B+1)th smallest substitute
distance is already forbidden. Only smaller correct distances qualify.
Conversely, to collect H correct winners requires accepting all
substitutes at or below the Hth correct distance. These bounds account
for ties without choosing a cutoff for deployment.

| Period | Metric | Queries | Correct without a gate | Budget | Maximum correct | Half target | Minimum substitutions for half |
|---|---|---:|---:|---:|---:|---:|---:|
| All | Bearing | 178 | 97 | 17 | 1 | 89 | 156 |
| All | Log range | 178 | 123 | 17 | 27 | 89 | 67 |
| Before 5 November | Bearing | 145 | 128 | 14 | 61 | 73 | 17 |
| Before 5 November | Log range | 145 | 100 | 14 | 21 | 73 | 59 |

At 15° the full period gives 25 correct, 58 wrong and 95 holds
(53.4%). Removing the partner gives 60 wrong and 118 holds (66.3%).
Restricting both fit and evaluation to before 5 November gives
125 correct, 17 wrong and three holds (2.1%). With partners removed,
68 assignments remain and 77 are withheld (53.1%). No single gate
satisfies both the half-correct target and the substitution budget.
This bound uses selected catalogue links and cannot verify identity.

Run `python3 -IB experiments/id_landcheck.py ../inputs/landers3512/table.csv.gz`.
The recount uses unit complex vectors and the pinned [#3512 table](https://github.com/abarsegov/whales2human/tree/a7cc155c5ab97f859d3a953fcb4e50cdaed01c11/experiments/two-landers)
by @abarsegov from [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive).
