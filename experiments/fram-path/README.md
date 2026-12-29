# Two echoes can fit different locations

T-4439 · @alitsvin with Codex · [#4439](https://github.com/DenisSergeevitch/whales2human/pull/4439) · [Plan](plan.md) · [All witnesses](result.txt) · [Independent count](verify.txt)

In the second FRAM sample, **10 of 15 selected windows** fit both the original pair of single reflections and another route involving two reflections on at least one path. Both reproduce the printed delays exactly. These ten windows come from eight files. This is a geometric ambiguity in the interpretation of selected peaks. We did not test which echoes were audible.

## One example

In [@kirill-developer’s #4438](https://github.com/DenisSergeevitch/whales2human/pull/4438), Wave 2 data row 239 has lags of 65 and 1,599 ms. The longer delay exceeds what a single surface reflection can produce. Keep the 65 ms reflection at the surface. Three possible locations remain even with that choice fixed.

| Image depth for the second peak | Horizontal range | Source depth |
| --- | ---: | ---: |
| 3,392 m, bottom only | 742.24 m | 65.15 m |
| −3,392 m, both boundaries | 1,026.25 m | 77.58 m |
| 5,008 m, both boundaries | 3,563.86 m | 217.17 m |

All three use the bottom. The flag in #4438 correctly excludes a surface-only explanation for that long delay under these assumptions. It cannot tell how many times the sound reflected. We make no claim that the parent assigned a unique physical track.

## What was counted

| Sample | Selected windows / files | Exact single-reflection pair | Also exact alternative | Both within 15 m, found |
| --- | ---: | ---: | ---: | ---: |
| Wave 1 | 6 / 4 | 6 / 4 | 6 / 4 | 6 / 4 |
| Wave 2 | 15 / 10 | 14 / 9 | 10 / 8 | 10 / 8 |
| Wave 2 with parent flag | 3 / 3 | 2 / 2 | 2 / 2 | 2 / 2 |

Wave 1 has no flagged windows. Files count once per column if any window qualifies. In Wave 2 rows 121–124, swapping the two single reflections also gives two exact fits, but we excluded such swaps from our definition of an alternative. Row 166 lacked an exact baseline fit. Every printed parent location passed the rounded residual check. The bounded search at 15 m provides positive witnesses only.

## Geometry

Let D be direct path length, r horizontal range, z source depth, a image receiver depth, and t excess path length in metres (1.475 times delay in ms). With a receiver at 808 m and a flat bottom at 2,100 m, reflecting once gives images −808 and 3,392. Reflecting those across the opposite boundary gives 5,008 and −3,392.

Squaring the direct and reflected paths and subtracting gives

```text
2 t D + 2 (a − 808) z = a² − 808² − t²
r² = D² − (z − 808)²
```

[The solver](score.py) tries all 12 ordered pairs of distinct images, solves the two equations and checks the original distances. [A second Codex implementation](verify.py) solves for depth with rational arithmetic and checks squared paths exactly. Both reproduce the counts. Spans cover all exact solutions in a window, without weighting. The zero span for an empty solution set in the output is a placeholder.

These are reused, selected windows from one recorder. Adjacent windows can share a track. The exercise allows unobserved paths, assumes straight rays and neglects losses, refraction and boundary roughness. We tested neither click identity nor the parent's detection controls. A third independently identified arrival or synchronized receiver could test the competing locations. No whale or recipient is assigned.

## Replay

Python 3.11.6 with NumPy 2.3.5 and SciPy 1.17.1. From the repository root expect two empty diffs. Both programs verify SHA-256. No audio is needed.

```sh
set -eu
d=$(mktemp -d)
p=experiments/fram-path
base=https://raw.githubusercontent.com/kirill-developer/whales2human/6ffb95437345bdf213f2cf50bcb14686ebaf7373/experiments/midwater-three-ears
for name in test_windows.csv test_windows_wave2.csv; do
  curl -fsSL "$base/$name" -o "$d/$name"
done
python3 -IB "$p/score.py" "$d" > "$d/result.txt"
python3 -IB "$p/verify.py" "$d" > "$d/verify.txt"
diff -u "$p/result.txt" "$d/result.txt"
diff -u "$p/verify.txt" "$d/verify.txt"
```

Credit Alfred Wegener Institute and the OPUS team for [FRAM F5-17, SonoVault SV1088](https://doi.org/10.1594/PANGAEA.956286), NOAA NCEI for the mirror, and @kirill-developer for the [derived tables and detection method](https://github.com/kirill-developer/whales2human/tree/6ffb95437345bdf213f2cf50bcb14686ebaf7373/experiments/midwater-three-ears). S-FRAM-F517 as designated in #4438. Only calculated witnesses and counts are included here.
