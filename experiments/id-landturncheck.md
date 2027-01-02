# The first late date accounts for half the forward queries

[Plan](id-landturncheck-plan.md) · [Code](id_landturncheck.py) · [Counts and omissions](id-landturncheck.csv)

The [quaternion replay](id_landverify.py) gave an early cutoff of **4.410720°** from 102 early out-of-fold substitutions. Decisions used full precision. The [later roster](id-landturn.md) has only four test dates against the required five. Results are descriptive.

| Rotation training | Queries | Correct | Wrong | Held | Substitute issues |
|---|---:|---:|---:|---:|---:|
| Early only | 30 | 12 | 3 | 15 | 3 |
| Previous late dates only | 30 | 10 | 1 | 19 | 1 |
| All other late dates | 30 | 19 | 1 | 10 | 2 |
| Early only, common dates | 15 | 7 | 2 | 6 | 2 |
| Previous late dates, common dates | 15 | 10 | 1 | 4 | 1 |
| All other late dates, common dates | 15 | 12 | 1 | 2 | 1 |

On November 5 the forward fit had no training rows and withheld all 15. On November 6, 10 and 11 it trained on 51, 100 and 104 links. Its rotation differed from the early fit by 7.87°, 7.95° and 7.89°. Across these three dates both fixed and forward rotations ranked 13 timing partners first. The gain from 7 to 10 correct issues is at the distance gate. Including the first date reverses that gain.

The all-other-late fit can use future links. With equal weight per test date it had 73.33% correct and 4.17% substitutions. Omitting any single test date with predictions fixed left 55–80% correct and at most 7.41% substitutions. At 15° it issued on all 30 queries with 25 correct and accepted 22 substitutes. November 12 supplied a training singleton and no test. These results concern provisional timing links in the same [ADEON recordings](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), with shared detections and unresolved alternatives.

Run after the [two roster steps](id-landturn.md#separation-and-replay) with Python 3.11 and NumPy 2.3.5.

```sh
python3 -IB experiments/id_landturncheck.py "$INPUTS"
```

The CSV uses `fixed`, `forward` and `other` in table order. Supported indicates an estimable rotation. Only nonempty query dates enter day averages. The checker uses the original rosters and quaternion helper directly, without consuming either primary prediction table.
