# Relative pace revisited across days and types

The same IDN had the shorter mean duration in **2 of 7 pairs** after a change of both date and type. There is no evidence of persistence beyond chance here. These seven comparisons cannot establish a systematic reversal or rule out individual timing information.

[Plan](id-pacerevisit-plan.md) · [support and checks](id-pacerevisit-results.txt) · [all contrasts](id-pacerevisit-trials.csv)

From 1,508 screened S01 calls, 22 unit-specific ID pairs shared a date and type at least once. Seven had a cross-type repeat on another date, covering 12 dates and units F, J and U. Four of those seven contrasts contain at least one mean based on a single call. First qualifying repeats use target date, early date, target type then early type order. Each pair gets one vote per comparison. Earlier and later means each compare the same two IDs on a common date and type. Column counts lists early A, early B, late A and late B.

| Change | Agreement | Target dates | Upper flip tail | Omit a date | Omit an ID |
|---|---:|---:|---:|---:|---:|
| Date and type | 2/7 | 7 | .9375 | .167–.400 | .167–.400 |
| Date only | 4/10 | 6 | .8438 | .167–.500 | .143–.500 |
| Type only | 4/7 | 7 | descriptive | .500–.667 | .400–.667 |

Date flips preserve same-day orientation across contrasts and enumerate a symmetry benchmark. Shared IDs, instrument conditions and uncertain source attribution preclude treating these as independent speaker tests. The day-only comparison reuses [#1201](id-verification.md)'s duration ordering with different support and weights. [#1882](../theories/current/file-tempo.md) focused on files and [#1275](../theories/current/caller-by-type.md) classified individual calls.

Only four pairs allow comparison on identical dates with the same target type and both reference types available. Changing the early type reduces agreement from 2/4 to 1/4 through a single pair, 5560 and 5561. That subset falls short of the planned support minimum. A meaningful follow-up needs repeated multi-type recordings of independently localized pairs with several calls per cell.

Replay with [S01](../SOURCES.md#s01-dominica-dialogues) and the standard library from repository root. The loader verifies the source digest.

```
python3 -IB experiments/id_pacerevisit.py ../inputs/S01/DominicaCodas.csv --support
python3 -IB experiments/id_pacerevisit.py ../inputs/S01/DominicaCodas.csv > experiments/id-pacerevisit-results.txt
```
