# The second choice rescues two mixtures

The [independent replay](count-plan.md) verifies all 18 forecast digests and 1,073 histories against the [#3615 frozen tables](../six-in-mixtures/README.md). Every clip allows a disjoint pair.

| Rule | First intact clips | Clips rescued | Both histories intact clips | Successful mixtures |
|---|---:|---:|---:|---:|
| P disjoint | 14 | 2 | 12 | 7 |
| D disjoint | 12 | 2 | 7 | 5 |
| Earliest disjoint | 8 | 0 | 5 | 1 |
| P unrestricted | 14 | 2 | 14 | 7 |

P succeeds on five mixtures with the first choice alone and seven using both. It wins one to two more mixtures than D and five to six more than earliest after any single omission. Allowing overlap changes no mixture verdict. The eight-mixture target fails. Selecting with hindsight would allow one intact history in each clip and two in 17 clips. This ceiling uses outcomes and cannot serve as a forecast.

Run `python -IB experiments/id-sixseed/count.py` from the repository root. [Aggregate counts](count.txt) include mixtures where both histories in each clip survive. The [script](count.py) uses no audio and tests detector survival only.
