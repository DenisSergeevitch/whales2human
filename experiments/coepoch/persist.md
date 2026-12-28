# The signed order holds, the doubled requirements do not

[Plan](persist-plan.md) · [Code](persist.py) · [Counts and week omissions](persist.csv)

All **nine distinct test pairs** support a one-minute run at 15°,
accounting for 21 shared-control cases across five groups. Requiring
the same signed order throughout a qualifying run removed no case
at any setting. This does not imply constant order over a recording.

| Minimum angle and span | Test cases /21 | Test pairs /9 | Development cases /29 | Development pairs /14 |
|---|---:|---:|---:|---:|
| 15°, 60 s | 21 | 9 | 26 | 12 |
| 15°, 120 s | 12 | 6 | 18 | 7 |
| 30°, 60 s | 9 | 5 | 22 | 9 |
| 30°, 120 s | 4 | 3 | 16 | 5 |

Only six test pairs had five consecutive shared samples. All six
passed at 15°, three passed at 30°. The remaining three pairs lacked
the required duration of common samples. At 30° for two minutes,
two groups contributed. Leaving out one affected test recorder-week
at a time gave 10.5–40.0% of cases and 14.3–50.0% of pairs.
The planned majority failed. Repeated controls weight some pairs
more heavily. Neither short overlap nor signed separation resolves
whether tracks represent distinct animals.

Follow [#3130 inputs and credits](../recheck-company-identity/plan.md)
for S-AEON recordings by UNH and JASCO archived at NOAA NCEI and
@abarsegov's derived tables. The replay uses @SeiOkami's pinned
Git blob reader and audit. From the repository root with the pinned
history available run `python3 -IB experiments/coepoch/persist.py`.
The original 407 edges, 274 appearances and 57 test weeks reproduced.
An independent signed timestamp-set check agreed on every pair.
