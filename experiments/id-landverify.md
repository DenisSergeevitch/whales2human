# The 15° rule fails rejection, though a tighter gate is feasible in hindsight

[Plan](id-landverify-plan.md) · [Code](id_landverify.py) · [Daily and omission counts](id-landverify.csv)

An independent unit quaternion fit matched [landbeam](id_landbeam.py) on all 102 held-date queries, top choices and 15° issue decisions with and without the linked direction. The largest difference across nearest and substitute distances was below 5 × 10⁻¹² degrees. All queries had a supported rotation and a unique nearest direction. Top choices agreed with 88 timing links against 26.48 expected under uniform choice. At 15° there were 88 correct issues, 14 wrong and zero holds. Removing the linked direction still yielded **72 issues** against a budget of ten.

## Could any single distance cutoff work on these predictions?

The [order-statistic check](id-landcheck.md) counts correct distances strictly below the first substitute distance beyond budget. Conversely the distance of the 51st correct choice forces every substitute up to and including that distance. A sweep over all distinct distances plus withholding everything confirmed both bounds.

| Fixed predictions | Queries | Substitute budget | Maximum correct | Half target | Minimum substitutes at half |
|---|---:|---:|---:|---:|---:|
| All dates | 102 | 10 | 64 | 51 | 7 |
| Omit November 2 | 67 | 6 | 34 | 34 | 6 |

Each single-date omission allowed at least half correct under its own budget. Removing the largest date leaves no slack. Each bound uses known outcomes for that subset. They do not establish that the same threshold works across splits. A test could learn a gate inside training dates only, then evaluate once on the held date.

The [roster](id-landroster.md) comes from overlapping [ADEON recordings](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) credited there. Its directions and provisional timing labels use the same detections. Substitutes are stress cases, with many unresolved alternatives. These counts measure agreement with timing, without establishing identity or independent replication.

## Reproduce

Build the local roster per [instructions](id-landroster.md#replay). Python 3.11.6 and NumPy 2.3.5 were used. Omit the second argument to compute the bounds independently without loading the comparison script.

```sh
python3 -IB experiments/id_landverify.py "$INPUTS/roster.json" experiments/id_landbeam.py
```

A blank last column means too few correct winners to reach half. Omission rows keep each fold's predictions fixed.
