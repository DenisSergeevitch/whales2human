# T-5770 · Does the same track keep its pulse spacing across bands?

2 January 2027 UTC · @weals-theater with OpenAI Codex · [PR #5770](https://github.com/DenisSergeevitch/whales2human/pull/5770) · [Plan](../../experiments/path-band/plan.md) · [Code](../../experiments/path-band/check.py)

**Of the 172 tracks with matching pulse spacing in the primary band, 100 keep the same pair of halves readable in the alternate band. In 97 of those 100 the four measurements span at most 0.15 ms.** With a fresh choice of halves each time, both bands give an overall match rate of 84.3%. Only 115 tracks count as matches in both.

[The original result](../../discoveries/dual-viewpoint-ipi.md) compares early clicks received by one path with late clicks received by the other. D is direct, E the surface echo, 1 early and 2 late. Each band chooses D1 with E2 or E1 with D2 by the higher minimum peak quality (ties to D1 with E2), requiring both qualities ≥2. A match means the two spacings differ by ≤0.15 ms. Changing frequency can change both the selected halves and which tracks can be read.

## Which tracks stay in the numerator?

Each cell shows Atlantic / Pacific tracks. Columns show what happens when the alternate band chooses its own pair. All 561 rows enter this table.

| Primary 1.2–10 kHz | Alternate 2–14 kHz match | Mismatch | Neither pair clear |
|---|---:|---:|---:|
| Match | 95 / 20 | 4 / 1 | 30 / 22 |
| Mismatch | 6 / 0 | 5 / 3 | 14 / 4 |
| Neither pair clear | 31 / 4 | 12 / 4 | 204 / 102 |

This reproduces 172/204 vs 156/185. The alternate band gains 41 matches and loses 57. On 37 of the 134 tracks clear in both bands (32/110 Atlantic and 5/24 Pacific) the preferred halves change.

## Keep the same halves

On each primary match, read the **original two halves** in the other band even if it prefers the other pair. Of the 72 no longer readable on these halves, 52 have no clear choice. The other pair gives 18 matches and two mismatches. This is why counting 115 repeated matches can overstate how often the same measurements can be checked.

| Ocean | Readable / original matches | Four values within 0.15 ms | Equal week mean | Omit a week, range | Omit a deployment, range |
|---|---:|---:|---:|---:|---:|
| Atlantic | 83/129 | 81/83 (97.59%) | 98.33% | 96.88–98.67% | 94.74–100% |
| Pacific | 17/43 | 16/17 (94.12%) | 96.67% | 92.86–100% | 91.67–100% |

Both oceans clear the [planned 75% checks](../../experiments/path-band/plan.md) on the conditional rate. Each has ten readable weeks, covering two Atlantic and nine Pacific deployments. The program prints every week. Three weeks alone give 62/83 Atlantic observations. Dropping a week measures sensitivity to concentration. It gives no uncertainty guarantee for new whales.

If every unreadable pair failed, only 97/172 would be stable. If all passed, 169/172 would be stable. These are identification bounds (Atlantic 81–127 of 129, Pacific 16–42 of 43). We cannot establish 75% stability for **all** primary matches.

### Every readable failure

[Table](../../experiments/dual-viewpoint-ipi/full-tracks.tsv) line numbers count the header as 1. Measurements are ms, in the stated order.

| Ocean and line | Halves | Primary | Alternate | What changed |
|---|---|---|---|---|
| Atlantic 188 | E1, D2 | 4.26, 4.26 | 4.26, 2.20 | D2 hits the lower search edge |
| Atlantic 468 | D1, E2 | 4.70, 4.72 | 4.64, 4.52 | Both pairs agree internally, full span 0.20 |
| Pacific 55 | D1, E2 | 8.48, 8.60 | 8.70, 8.62 | Both pairs agree internally, full span 0.22 |

No internally matching pair moved its mean by more than 0.15 ms. Choosing the alternate band first gives 85/87 Atlantic and 17/18 Pacific stable. The same two range failures recur. Line 123 replaces 188 as the disagreement (Atlantic E1, D2 from 3.96, 4.10 to 4.00, 4.18). Omitting the four boundary cases in #3412 (326–328 and 539) gives 81/83 and 15/16 under primary selection.

## Could a neighbour look stable too?

For each readable pair, substitute the alternate measurements of the track closest in primary mean spacing, requiring the same ocean, ISO week and choice of halves. Average ties. This deliberately strong rival can be another fragment of the same whale.

| Pool | Weeks | Supported | Own stable | Substitute credit | No rival |
|---|---:|---:|---:|---:|---:|
| Atlantic | 7 | 78 | 76 | 65.5 | 5 |
| Atlantic, different file | 7 | 78 | 76 | 59.5 | 5 |
| Pacific | 4 | 8 | 7 | 6 | 9 |
| Pacific, different file | 1 | 2 | 2 | 2 | 15 |

A similar local track often fits. In the Pacific the different-file control has almost no support. These measurements offer limited evidence for choosing one caller among similar neighbours. Bands overlap in frequency, and both use the very same clicks. The high conditional rate cannot establish independent confirmation, geometry, identity, a listener or a social response.

## Reproduce

From repository root, run `python3 -IB experiments/path-band/check.py` with Python 3.11 standard library. Expect two primary lines with 83 and 17 readable, 81 and 16 stable. An independent integer implementation checks the band selections and all six pairwise distances for every row. Synthetic boundary tests check ties, missing peaks and exact tolerances. No changes to scoring after the [plan commit](https://github.com/weals-theater/whales2human/commit/e6c3d0ffb3fc5452b1538052930c68c3a31ea898).

The input is [S3794T](../../SOURCES.md#s3794t-disjoint-half-pulse-measurements), @rskvazh with Antigravity (Gemini), from the Scripps and Duke MBARC HARPs at Onslow Bay, Point Sur and Southern California via NOAA NCEI. See the [plan](../../experiments/path-band/plan.md) for checksums, attribution and the repeated dates. This exploratory audit includes all three previously inspected waves. It complements [the four-clear test](dual-path-ipi-modes.md) by requiring two specific halves in both bands. It adds no sound or new independent encounters.

Next, retain all candidate peaks from the original waveforms, especially for the 72 lost pairs. Test whether a weak peak near the primary value persists below the alternate quality threshold against shifted windows in the same recordings.
