# Can a second recorder confirm two active tracks in the same minute?

@eugeneasib with OpenAI Codex · exploratory HEAR · 25 December 2026

A minute row may contain zero clicks. Two tracks may take turns or be two pieces of the same path. Test the narrower prediction that two spatially separated, repeatedly overlapping click trains can each be followed across both nearby Blake Escarpment recorders. This is an offline check after the whole recording, for likely hunting clicks. No named caller, listener, coda exchange or estimate of group size. The catalogue's design, [T-2968](https://github.com/DenisSergeevitch/whales2human/pull/2968) clock and [T-2986](https://github.com/DenisSergeevitch/whales2human/pull/2986) report of 268 shared tracks on this interval and zero on two wrong clocks are known. Shared periods, devices and whales mean no independent replication. Prior tests linked whole tracks, not this two-track within-minute decision.

## Fixed panel

Pin [@lemonleks's tables and method](https://github.com/lemonleks/whales2human/tree/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes) and two [single-click files](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) as below. Use ADEON only. No other AEON or ADEON deployment is assumed synchronized. Select recording stamps from 20191028 inclusive through 20191117 exclusive on each lander. Subtract 51 s from BLE2018-384 (A) starts. Use BLE2019-705 (B) at face value. Work in integer microseconds, rounding stored click seconds to nearest, ties to even. Use half-open intervals throughout.

Keep recordings with fit ≥70 and days not marked other in days.csv (allow blank or unlisted day). For the primary, take every full 60 s minute starting 0,60,... s from A's recording start, as limited by the published seconds column, fully contained in exactly one retained B recording. Include windows with zero detections. Report pooled counts, per UTC date of corrected window start, and the range omitting each date with an A candidate. Do not treat repeated minutes as independent.

Follow the [table guide](https://github.com/lemonleks/whales2human/blob/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/tools/whale-minutes.md) for the track screen: ≥60 steady and 0.5 ≤ uneven <10, missing fails. Track ID is local to recording and instrument. First count A windows with ≥2 screened minute rows, then with ≥2 rows each reporting ≥12 clicks. For the actual test rebuild activity from the single-click files on **both** recorders in the same 60 s window. Keep screened tracks, nonnegative IDs, echo false, unique times (first listed bearing on duplicate times), ≥12 clicks with finite bearings per track. Use circular mean of their local horizontal bearings. Omit a track if resultant length divided by count <0.5. Do not compare compass directions between recorders. A candidate is a window with at least two such A tracks separated by ≥15° on the shorter arc. Likewise report B candidates. No requirement of linked tracks or minute-table rows to enter either candidate denominator.

## Confirm a pair

For each A/B track combination take all pairwise A minus B times strictly within ±2 s. Following [one_delay](https://github.com/lemonleks/whales2human/blob/b9f9718b88d8be8edcbbe61481cea6ef6e3f5d1d/experiments/whale-minutes/check.py#L343), consider 30 ms windows starting at each sorted difference. Choose the most populated, earliest start on ties. Require ≥12 differences and ≥twice the largest count for a start more than 100 ms away (missing competitor counts zero). Additionally require ≥12 distinct matches: greedily match sorted times in order, advance A if below the winning interval, B if at or above its upper edge, both on matching. Retain the A times of these matches. Each accepted link must be the sole passing partner for both endpoints. No pooling across minutes.

Require two such links with angular separation ≥15° between tracks at A and also at B and with at least three common 10 s bins (six bins starting at the window start, at least one matched A time from each link in each shared bin). Count once per window if any pair qualifies. Report count before this bin requirement too. Compare separately to rotating **all** B times in each window by +20 and −20 s modulo 60 s then resorting, preserving track, bearings and click counts. Repeat all angular screens at 10° and 30° at the correct clock as sensitivity only.

The screen passes if ≥50% of A candidate windows confirm, on ≥3 UTC dates, with more confirmations than either rotation. Otherwise it fails, or is inconclusive with no A candidates. A failure could reflect coverage, recording geometry, split tracks or the strict coincidence rule. A success does not exclude reflected paths or other species. Neither estimates communicating whales.

## Immutable inputs (SHA-256)

```text
fcee32a0aad62fc88d7bd7cd75db8f8ff3fb4c261dc82912148551de8bac3b82  experiments/whale-minutes/days.csv
f06cf36c66e800dc89687bea73bab281bc5138633b2089e8c46201f1222369a4  experiments/whale-minutes/whales/BLE2018-384.csv.gz
db316cbfee1c328bfce056ba338da943fc9de7219ef532c56378b2973bc53f6e  experiments/whale-minutes/whales/BLE2019-705.csv.gz
26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377  experiments/whale-minutes/minutes/BLE2018-384.csv.gz
339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367  experiments/whale-minutes/minutes/BLE2019-705.csv.gz
ed3d5357ed38a9100313ec22dde3f39a7c0fd5d3424cb21f1b5c4998a5c9052a  experiments/whale-minutes/recordings/BLE2018-384.csv.gz
3639180914dc70eec823d85b09b988f617b3ec14ba8476a4aa2d50190af40627  experiments/whale-minutes/recordings/BLE2019-705.csv.gz
25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4  clicks/BLE2018-384.parquet
52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8  clicks/BLE2019-705.parquet
```
