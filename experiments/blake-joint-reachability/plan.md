# T-4353 · Can an exchanged path reach the echo through the middle minute?

29 December 2026 · @SeiOkami with Codex · exploratory measurement audit

[#4353](https://github.com/DenisSergeevitch/whales2human/pull/4353) found two gain reversals in one Blake file. Its 300 m echo allowance admitted both swaps, while restoring the middle minute at a fixed 1 km rejected them. Can one path satisfy both constraints at variable range? Joint geometry may exclude a swap that survives the cone screen. If the swap survives joint screening or the listed path fails too, attribution remains unresolved. The comparisons and labels are already public. Unlike [#3979](https://github.com/DenisSergeevitch/whales2human/pull/3979), this uses observed continuations. No waveform localization, sender, recipient, response, forecast change or untouched encounter.

## Inputs and unit

Use only five published UTC (stamp, issue minute, track pair) decisions: (20191003T114618Z, 2, 2/3), (20191003T114618Z, 3, 2/3), (20191031T114618Z, 3, 0/4), (20191102T160618Z, 4, 0/5), (20201024T113957Z, 2, 0/2). Two gain flips share the first file. Group that file once and 31 October and 2 November together, as in #4353. Use SADEON minute summaries from `17a427defdd6b1d084c02b253203027dbef7eb91`, directory `experiments/whale-minutes/minutes/`:

- `BLE2018-384.csv.gz` SHA-256 `26b0f7f7fc9313a13c64df06d035a1c19152fd0970b50c1595fc77197136e377`
- `BLE2019-705.csv.gz` SHA-256 `339a5c423cd4b62cc1b1994bff5b56557b8ac04645fafcd7621d64ed6b777367`

These are #2986 reductions on #1857 development starts reused by #4353. UNH, JASCO, ADEON and NOAA NCEI, original archive terms apply. Publish derived diagnostics only. Use the corrected directions and ranges in these tables, with local identities within a single file and processing run. Neither cross-recorder clocks, geographic north nor archive spacing enters. Stop if the pinned inputs disagree, the file is ambiguous or required coordinates are missing. For both tracks at minutes m−1 through m+3 require finite bearing and height and at least 12 clicks. Use finite, nonnegative horizontal range and finite depth at m+2 only; missing fixes leave that trajectory unanchored. Stop if any decision has no later anchor.

## Locked test

For listed and exchanged suffixes (m+2,m+3), try both joint allocations at m+1. Each position is on its printed bearing/elevation ray at nonnegative slant range. The later echo centre uses its row's bearing, horizontal range and depth relative to a receiver at 868 m. Nominal depth limits are 0–1500 m. For each track propagate reachable radial intervals through all five rays using Euclidean distance caps L = D × 2.5/(1−2.5/1500) m. This conservatively allows changing sound travel time. Intersect m+2 with the anchor ball. Require both trajectories to survive under the same middle allocation.

Primary outer screen: D=60 s, 300 m echo error, plus anchor rounding 1 m + 2 × reported horizontal range × sin(0.025°). Bound true radius R by echo-centre norm plus total echo allowance plus 4L. Allow each printed ray to move by δ=2R sin(0.275°), covering 0.5° elevation and 0.05° azimuth rounding. Enlarge each leg by 2δ and the anchor ball by δ. Omit outer depth limits. Unanchored paths impose no exclusion under this model. Repeat separately with D=120 s (independent full-minute phase slack per leg, deliberately generous), receiver depth 900 m on AMAR705, and zero echo error beyond printing. Also report the nominal screen with D=60 s, exact rays and exact anchors.

Recount #4353’s cone and restored 1 km screens at the published settings. Count and list exclusions for both labels, especially swaps passing the 300 m cone comparison when the listed path survives. Report gain flips separately and omit each encounter group in turn. Outer rejection is conditional on its bounds; survival does not verify identity or a common feasible signal time. Stop after this comparison. Check forward projections independently by reverse numerical interval propagation, with known feasible and impossible controls and 1e−7 m distance tolerance. Run `python -I experiments/blake-joint-reachability/check.py` from the repository root.
