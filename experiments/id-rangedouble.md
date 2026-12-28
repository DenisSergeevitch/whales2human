# Removing duplicate tracks leaves two absent-reference assignments

[Plan](id-rangedouble-plan.md) · [Code](id_rangedouble.py) · [Counts](id-rangedouble.csv) · [Paired changes](id-rangedouble-changes.csv)

The [#3251 repair](measured-whales/doubles.py) increased two-echo
unique correct choices from five to six on the original ten sequences.
**Two substitutes remained on that panel when the reference was hidden.**
One original substitution persisted, two disappeared and one new one
appeared. These are stress-test failures relative to a timing track.

| Two echoes | Sequences | Mic × reference | Correct | Wrong | No pass | Several pass | Substitute when hidden |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original tracks | 10 | 6 | 5 | 0 | 0 | 5 | 3 |
| Repaired, original sequences | 10 | 6 | 6 | 0 | 1 | 3 | 2 |
| Newly counted | 2 | 2 | 1 | 0 | 1 | 0 | 0 |
| Repaired, all counted | 12 | 8 | 7 | 0 | 2 | 3 | 2 |

The sole original reference to track 4 illustrates why simply dropping
duplicates is insufficient. Tracks 4 and 1 both passed. Hiding 4 alone
declared 1. Removing the sibling from consideration before scoring would
leave a unique correct match to 4, with no substitute once 4 was hidden.
The actual repair instead splices 4 into 1. No candidate then passed
for that sequence. The additional correct choice came elsewhere.

The surface-only estimate gave one correct and one wrong originally,
one correct and zero wrong on the repaired original panel, then two
correct and one wrong across all twelve. Its substitute counts were
two, two and three respectively. Even though the enlarged panel reached
eight microphone-track pairs, neither method met the [selection
criteria](id-rangeselect-plan.md). The repair used the same recordings
after their initial analysis. It cannot establish independent identities.

## Replay

The script checks derived tables and [count.py](measured-whales/count.py)
at 30d891b501. It verifies original Judge labels, support and eligibility
against every_whale.csv. It removes track 2, replaces track 1 positions
strictly between 300 and 600 seconds with all track 4 positions and
recomputes Judge on all 19 sequences. Known labels rise from 10 to 13,
counted sequences from 10 to 12, matching [the upstream replay](measured-whales/doubles.txt).
All ten original references remain eligible with their mapped labels.
The changes table tracks correctness when intact and any issue when
hidden. The sibling-only comparison uses the known reference for
diagnosis. No sound or source records are exported.

Credit NAVSEA Newport and AUTEC, the Monaco workshop and NOAA for
[SMONACO](../SOURCES.md#smonaco-bahamas-workshop-recordings), @abarsegov
for the timing tracks and @Tenischev for the [derived tables and
duplicate diagnosis](../theories/current/measured-whales.md).
With Python and NumPy run

```sh
python3 -IB experiments/id_rangedouble.py
```
