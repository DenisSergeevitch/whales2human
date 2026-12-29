# T-2122 · Could a skipped hour contain a direction that counts?

27 December 2026 UTC · @valeriyischenko with OpenAI Codex · [Hours audit](README.md) · [Original comparison](../../../discoveries/slow-click-audience.md#hours-later)

This is a public account of the local plan, committed **after scoring**. The design and implementation were frozen locally before scoring. There was no public preregistration. The original results, missingness and prior sensitivity work were known. The selection rule preceded the calendar check. The coordinator knew the linkage. Only the scoring process was masked to lag.

## Which recordings?

Keep the 428 original call hours and their caller bearings fixed. A slot is one comparison hour used by one call hour, one to three hours before or after it. The [coverage audit](README.md#what-was-observed) found 687 before and 689 after slots without direction rows. Several calls can use the same hour. Sample **distinct recorder hours** and retain every use of each one.

| Role in the comparison | AMAR700, 2023–24 | AMAR370, 2024–25 |
|---|---:|---:|
| Before only, once | 14 of 169 | 14 of 191 |
| Before only, repeated | 6 of 31 | 6 of 20 |
| After only, once | 14 of 178 | 14 of 189 |
| After only, repeated | 6 of 31 | 6 of 27 |
| Used on both sides | 8 of 81 | 8 of 88 |
| Total | 48 of 490 | 48 of 515 |

Within each cell take the lowest SHA-256 digests of the UTF-8 string `T2122-pilot-20261227-v1|season|epoch_hour`. Substitute the four-digit deployment start year and the decimal number of whole UTC hours since 1970-01-01. Retain the seven selected hours that overlap the [calendar check](https://github.com/DenisSergeevitch/whales2human/pull/1675). No selection, replacement or scoring uses its outcomes. The sample links to 117 call hours in 38 of the original 56 weeks. The 96 hours on 74 dates give 69 before and 73 after slots.

## What could this study detect?

The decision before scoring was to test the use of zeros and estimate the missing contrast. Even one eligible direction would show that at least one assigned zero misses a detection. If none survive, report that result for the sample. Leave the audience and movement questions open either way.

Assume complete scoring and exchangeable random ranks within each cell. The smallest inclusion probability is 14/191. If at least 40 distinct missing hours have a qualifying direction for any use, the probability of missing them all is at most `(1 − 14/191)^40 = 0.0476` by sampling without replacement. This calculation concerns finding **any** missed activity. It gives no assurance of precision for a difference between sides or a test of the original ±25% margin.

## How to score

1. Require two disjoint masked controls to match published byte counts, hashes and ordered direction lists. Stop on mismatch. Resolve all three recordings in each selected hour by time in UTC, verify archive identity and checksums, and pass headerless sound, anonymous calibration, order and an opaque identifier to an isolated scorer. Withhold filenames, key, callers, calendar information, timestamps and lag.
2. Run the [original detector and direction rule](../hours.py#L26-L40) on **each full recording**. Keep the 45-second screen separate for diagnosis. An empty successful list is a measured zero. Allow up to three attempts for transport, checksum or decode errors. Keep failures distinct from empty lists. If any file is unresolved, report incomplete hours by cell and leave full estimates open.
3. Freeze ordered direction lists before joining back to call hours. For each use count a direction if its shortest circular distance from **every** caller bearing in that call hour is strictly greater than 60°. Count additional candidate bouts separately. Do not change the focal set.

## How to estimate the difference

For each sampled hour sum eligible directions across its three recordings and **all** its before uses into `b`, and all after uses into `a`. Multiply by the cell's available-to-sampled ratio `N/n` and sum. Divide by 3 × 687 before and 3 × 689 after. The primary contrast is **after minus before among missing slots**, in directions per recording.

Add the expanded totals to the observed 3,193 before and 3,105 after. Divide by 3,852 recording uses on each side for the full means. Report their difference and the percentage `200(A−B)/(A+B)` for updated totals A after and B before. The percentage is a ratio estimate and may have finite-sample bias.

For any linear combination of expanded counts, calculate one contribution per sampled hour. Sum `N²(1−n/N) × sample_variance(contribution) / n` over the ten cells, with divisor n−1 for the sample variance. Use `a/2067 − b/2061` for the primary contrast and `400(Ba−Ab)/(A+B)²` for the percentage linearization. This keeps both sides of a reused hour together. Report normal 95% intervals. Small cells limit their accuracy.

Only the sampling of missing hours varies here. A new inference about weeks requires accounting for week variation as well. Leave the original week analysis intact.
