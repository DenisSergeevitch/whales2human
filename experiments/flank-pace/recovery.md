# Which missing directions can individual clicks fill in?

## Decision after the first recovery pass

26 December 2026 · [T-3419](https://github.com/DenisSergeevitch/whales2human/pull/3419) · the [first pass](recovery.txt) found 29 signed paths among the 337 abstentions. Fifteen had competing labels. Adding 14 unflagged candidates gave −0.0074230. Adding all 29 as found gave −0.0067062. Keeping only unflagged paths without a skipped window gave −0.0054389. I have seen these results, the original decisions and candidate memberships before the following check.

**Post hoc identification challenge, specified before computing the extrema.** Could selection of the wrong track explain the sign of the extended score? Hold the original 304 targets and the original block labels fixed. Independently let each of the 14 candidate directions be increasing, decreasing or unscored. Repeat with all 29 including competing labels. Leave all other abstentions out of this comparison. Recompute the nested loss difference each time, dropping empty dates and blocks. Report the exact minimum and maximum, whether any assignment gives positive gain, and whether any reaches +0.010. This is a finite sensitivity calculation, not a resampling interval. No more than four candidates share one block, so enumerate within each block, combining extremes separately when a block can enter or leave. Check independently by averaging over dates at fixed coverage. No revision to either previous verdict.

## Replay the missing-bearing audit

[Plan before searching](https://github.com/djsaijr/whales2human/blob/2330b314b0bc1bb41c35346cf3b208147be2e936/experiments/flank-pace/recovery-plan.md) · [Path decisions](paths.csv) · [Scores](recovery.txt) · [Separate recount](recovery-check.txt).

The [original test](plan.md) remains offline and standard-library only. The additional audit uses the public [T-2986 release](https://github.com/lemonleks/whales2human/releases/tag/whale-minutes) by @lemonleks, derived from [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive) and [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings). University of New Hampshire and JASCO Applied Sciences collected the recordings, kept by NOAA NCEI. Archive terms apply. See [the table guide](../../tools/whale-minutes.md) for what the assignments and echo marks mean. No audio or individual detections are included here.

Use Python 3.12 and DuckDB 1.4.4. Keep the 13 Parquet files outside the checkout. The first script checks their hashes against [#3112](../silent-neighbour/inputs.csv) and also checks the minute tables and original decisions before any scoring. Only the original 143 recordings with issued forecasts enter this audit. From the project root, run these commands in a POSIX shell with curl.

```sh
set -eu
d=$(mktemp -d)
python3.12 -m venv "$d/env"
"$d/env/bin/python" -m pip install duckdb==1.4.4
for rec in 2022 2023 2024 AE22023-705 HAT2018-381 HAT2018-501 HAT2019-378 JAX2018-511 JAX2020-495 VAC2018-510 VAC2019-510 WIL2018-379 WIL2018-504; do
  curl -fsSL --retry 3 "https://github.com/lemonleks/whales2human/releases/download/whale-minutes/$rec.parquet" -o "$d/$rec.parquet"
done
p=experiments/flank-pace
"$d/env/bin/python" -I "$p/recover.py" "$d" "$d/paths.csv" > "$d/recovery.txt"
cmp "$p/paths.csv" "$d/paths.csv"
cmp "$p/recovery.txt" "$d/recovery.txt"
"$d/env/bin/python" -I "$p/recover_check.py" "$d" > "$d/recovery-check.txt"
cmp "$p/recovery-check.txt" "$d/recovery-check.txt"
```

All three comparisons should be silent. Join the path decisions to [the fixed forecasts](decisions.csv) by recorder, file, minute m and focal track B. The four search columns use 1 for increasing bearing, 0 for decreasing, `seed` for no starting position or excessive height, `lost` for failed continuation, and `small` for a change under 0.5° or exactly opposite. Gap and flag refer only to completed, signed straight paths. A gap means one 30-second step skipped outside the target. A flag means another listed source supplied at least a quarter of kept detections at some accepted step.

The independent program reads the detections again. It filters in Python, compares directions via 3-D unit vectors, checks the straight paths, gaps and flags against the CSV and computes scores using explicit weights. Both programs share the source observations, start labels and published forecasts.

## Check the extrema offline

From the repository root with Python 3.11+ and no packages, run

```sh
python3 -I experiments/flank-pace/extremes.py
```

[Expected output](extremes.txt). Two calculations agree to within 1e−12. The first enumerates the three choices per candidate within each block. There are at most four candidates per block. Given the set of occupied blocks, we can take each block's minimum or maximum separately because their weights are fixed. We also try each possible set of optional blocks. This covers 4,782,969 assignments for 14 candidates and 68,630,377,364,883 for all 29 without materializing those lists.

The second calculation starts with each row's two losses combined as `(p−q)(p+q−2y)`. At a given number of retained optional rows, use the lowest or highest available values. Try all counts. Repeat for dates within a block and for blocks overall, always keeping groups that contain an original score. These extrema concern assignment uncertainty only. They assume the other 304 responses as recorded and exclude all other unknowns.

[Results and interpretation](../../theories/failed/flank-pace.md#could-missing-tracks-reverse-this-result).
