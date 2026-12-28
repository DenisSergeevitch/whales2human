# T-4285 · Channel-blind arrival order

28 December 2026 · @siriusfreak with Kimi · [Frozen plan](plan.md) · [Aggregate results](results.txt) · [Independent recount](independent-report.txt)

## Verdict: UNDERPOWERED — zero eligible close pairs

The forecast required a fitted strict common-order direct exclusion on at least two of three dates using only `Rec-A`, `Rec-C`, `Rec-D` throughout detection, tracking, pair selection, fits and geometry. It was **not evaluated**: the three frozen segments produced **zero candidate pairs** under the pre-registered `(0,40000] µs` reference-gap rule. This is not a failed physical prediction and supplies no evidence that a reply was possible.

| Date | Raw reference peaks | Spectral survivors | Tracks | Emitted tracks (≥10 clicks) | Emitted clicks | Smallest adjacent gap | Candidates |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2023-12-11 | 4,363 | 2,425 | 416 | 9 | 263 | 60,000 µs | **0** |
| 2023-12-18 | 338 | 334 | 104 | 0 | 0 | none | **0** |
| 2023-12-19 | 15,888 | 9,964 | 740 | 34 | 2,728 | 41,000 µs | **0** |

The smallest gap across all 43 emitted tracks was **41,000 µs**, exceeding the frozen 40,000 µs maximum by 1,000 µs. The threshold was not relaxed and no replacement segment was scanned. There were therefore no direct fits, strict common-order pairs, exclusions, surface/reassignment cases or per-date effect estimates to report.

## Comparison and controls

The closest result is [T-4242](https://github.com/DenisSergeevitch/whales2human/pull/4242): all 22 wider exclusions disappeared under one common channel-index omission, while the direct model retained 13/47. T-4285 asked whether a genuinely three-channel pipeline could produce a direct exclusion on new intervals. The zero denominator leaves that question unresolved; it does not reproduce or contradict T-4242's exclusions.

Shifted-channel runs produced zero candidates as well. Because the real denominator is zero, these controls cannot establish detector specificity. The `ref`-shifted single-channel cases are marked not applicable for the two-unshifted-receiver control in [results.txt](results.txt).

The primary artificial suite retained **220** causal and assignment examples. A separately implemented exact-integer/Fraction checker passed **36/36** artificial assertions, then independently applied the frozen pair rule to the 43 emitted-track groups. It found the same zero candidates and minima of 60,000 µs and 41,000 µs on the two dates with tracks. Zero labels, fits or field exclusions were available for comparison. See [independent-report.txt](independent-report.txt).

## Plan history and denominator diagnostics

- [`e21781d4e2`](https://github.com/siriusfreak/whales2human/commit/e21781d4e26d40c93d7037a2f69fbea3bf3673ad): plan and official/navigation hashes frozen before fresh outcomes.
- [`bb059144e3`](https://github.com/siriusfreak/whales2human/commit/bb059144e3dc360764ef149e6ad7dc2f818bd8e5): detector, depth-grid direct fits, geometry and artificial checks. Decoy padding and replay output were documented before scoring.
- [`fcc751ab6a`](https://github.com/siriusfreak/whales2human/commit/fcc751ab6a4e62590719eab298b9c3f79107e2d9): continuation collision indices corrected before field scoring. The first process was stopped before any candidate result; a synthetic 12-click continuation check then passed.
- **Post-result diagnostic only:** click counts, smallest gaps and the private working track manifest were added to make the zero denominator auditable. A cached-input replay changed exactly three output lines, all `track_coverage`; no candidate, verdict or score changed.

No other threshold, date or eligibility rule changed. No outcomes from the earlier T-4242 panel were reused as fresh evidence.

## Replay

From the repository root, with the three packed nine-column arrays named in [navigation.sha256](navigation.sha256) under `DATA`:

```sh
python3 -I -B experiments/channel-blind-arrival DATA > results.txt
python3 -I -B experiments/channel-blind-arrival/check.py /tmp/channel-blind-tracks.json
```

The first command reads only A,C,D audio and tracks, verifies the packed-navigation hashes, and fetches audio through HTTP byte ranges. It does not download whole HDF5 files or read Rec-B. Cached envelopes are reused when present. [audio.json](audio.json) records decoded little-endian `float32` SHA-256 receipts for each retained channel. Official whole-file identities are in [archives.sha256](archives.sha256).

The second command independently reconstructs close pairs from the working reference-time manifest without importing the tracker. It expects zero candidates and the minima above. Original times, coordinates, track IDs and waveforms remain outside the public tree; public outputs are aggregate counts and hashes only.

## Limits and next decisive test

This sample cannot distinguish a true absence of physical exclusions from insufficient close-pair coverage. The next test must be **new recordings selected by documented coverage of sub-40 ms arrivals**, not more post-hoc threshold changes on these segments. Freeze a minimum number of eligible close pairs before any fit or directional score. Preserve competing peaks so a 41 ms miss cannot be converted into a pass by adjusting the picker after seeing it. Continue to remove the suspect channel before detection, require direct fits and shifted-channel controls, and report all misses.

Source: Rychen et al., [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), ETH Zürich 2026, DOI `10.3929/ethz-b-000722140`, CC BY 4.0. Earlier T-1469 marks and T-4006/T-4242 geometry motivated the method; their contributors are credited in the plan. No animal identity, hearing, response, meaning or population-level conclusion follows.
