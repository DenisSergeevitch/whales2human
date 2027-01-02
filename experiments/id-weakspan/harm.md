# Thirteen critical additions occur in one clip

[Protocol](harm-plan.md) · [Per-clip counts](harm.txt) · [#3645 inputs, software and ADEON credits](../weaker-arrivals/README.md)

A fresh waveform replay matched the six held clean counts, additions, restorations and interruptions and all [maximum disjoint counts](pack.txt). Removing one selected weak peak without replacement reduced the maximum by one for **14 of 92** recent-direction selections and **2 of 92** level selections. No deletion increased either clip's maximum. This does not exclude interrupted overlapping histories.

| Mixture | Selected per method | Shared selections | Critical recent | Critical level | Distinct critical |
|---|---:|---:|---:|---:|---:|
| 1 | 17 | 3 | 1 | 1 | 1 |
| 2 | 26 | 11 | 0 | 0 | 0 |
| 3 | 8 | 3 | 0 | 0 | 0 |
| 4 | 25 | 3 | 13 | 1 | 14 |
| 5 | 3 | 2 | 0 | 0 | 0 |
| 6 | 13 | 8 | 0 | 0 | 0 |

In mixture 1 the same addition on side B accounts for the entire one-history gain of both methods. In mixture 4 all 13 critical recent peaks affect side B, while the sole critical level peak affects A. Each deletion reruns the packing. Several additions can sustain the same history, so 13 single-deletion effects cannot be added. Against standard, recent retains a gain of two to three in mixture 4. Removing one candidate wherever selected leaves recent ahead of level by one to three there. The other five mixtures remain tied between methods under a common deletion.

Across 154 distinct candidates in the union, 15 affect at least one maximum. The test holds detection and selection fixed. No conclusion follows about alternate selections or independently supported animals.

Reproduce with the [held replay environment](../weaker-arrivals/README.md) from repository root. The script checks published input hashes and verifies each earliest-finish count by dynamic programming.

```sh
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -B experiments/id-weakspan/harm.py TABLES AUDIO > experiments/id-weakspan/harm.txt
```
