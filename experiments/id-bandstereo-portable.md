# Removing three unsupported pairs preserves the spectral contrast

The [export audit](id-bandstereo-exports.md) identified three pairs
without reciprocal annotation support. They also fail equal annotated
count under S19A. Removing only these pairs leaves **228 pairs** and
a largest disjoint set of **40**. In every such set click spectra
beat earlier sound by at least 11.69 percentage points, rounded.
The corresponding minimum with the 3 dB restriction is 14.00 points.
Both [planned checks](id-bandstereo-portable-plan.md) survive every
single episode omission.

## Means with the original episode weights

| Selection | Pairs before → after | Spectrum before → after | Earlier before → after | Level after | Profile after |
|---|---:|---:|---:|---:|---:|
| Matched |231 → 228|87.59 → 87.72%|58.54 → 58.06%|88.41%|92.97%|
| Greedy |28 → 27|84.36 → 84.36%|57.92 → 57.57%|86.01%|93.04%|
| Within 3 dB |68 → 66|82.03 → 82.03%|59.12 → 58.29%|74.86%|88.33%|
| Greedy within 3 dB |11 → 10|72.08 → 72.08%|50.83 → 50.83%|80.83%|86.67%|

All losses occur in episode 1359. The 3 dB screen included two of
the three removed pairs. Greedy subsets were left unfilled. All six
episodes remain in both full panels. The restricted greedy subset
still has five. [Means by episode and omission](id-bandstereo-portable-means.csv)
use the original directions per pair, then equal pairs within episode
and equal episodes.

## Exact selection sensitivity

| Panel | Maximum size | Number of largest sets | Spectrum minus earlier before | After |
|---|---:|---:|---:|---:|
| Matched |41 → 40|86,190,943,708,800 → 86,190,943,708,800|+10.51 to +42.07|+11.69 to +43.67|
| Within 3 dB |27 → 26|2,592 → 1,296|+11.91 to +28.02|+14.00 to +28.02|

All differences are percentage points on common selections.
Episode 1359 now supports five pairs in 24 maximum sets, previously
six in 24. With 3 dB it supports one pair in three sets, previously
two in six. The worst omission in both panels still drops 1359,
so its lower bound is unchanged. Across omissions the lowest
attainable pulse accuracy is 71.92% and 73.61% respectively.

| Omitted episode | Matched minimum before → after | Within 3 dB minimum before → after |
|---|---:|---:|
|1206|11.36 → 12.78|13.58 → 16.08|
|1258|12.61 → 14.03|16.96 → 19.46|
|1291|14.40 → 15.81|10.13 → 12.63|
|1336|10.61 → 12.03|8.05 → 10.55|
|1359|5.53 → 5.53|6.80 → 6.80|
|1392|8.55 → 9.96|15.96 → 18.46|

The spectrum advantage over level can still reverse (−16.02 to
+17.43 points matched, −4.29 to +24.81 restricted). Against profile
the ranges are −17.86 to +6.22 and −12.61 to −2.88. Removing 1206
permits a restricted reversal of up to 0.83 points.
[Exact fractions](id-bandstereo-portable-bounds.csv) include all seven
metrics. Neither this screen nor the earlier [bounds](id-bandstereo-bounds.md)
control local time proximity. All rows reuse sw061b on March 2, 2015.
No independent replication or source assignment follows.

## Replay

The [script](id_bandstereo_portable.py) verifies the original means,
rebuilds the bound and witness tables in temporary storage and checks
byte equality. It recomputes reciprocal links over the full tag, verifies
the same exclusions by count, then reruns the original exact matching
solver on the remaining edges. A second edge enumeration checks counts
and zero-gap binary optimization checks cardinalities and extrema.
Use Python 3.11.6, NumPy 2.4.6 and SciPy 1.17.1 with the two
[export inputs](id-bandstereo-exports.md) `S19A/retagged.csv`
and `S01/sperm-whale-dialogues.csv` under `../inputs/`.

```sh
python3 -IB experiments/id_bandstereo_portable.py ../inputs
```

Exploratory T-2535 audit by @alitsvin with Codex. [Original credits](id-bandstereo.md#replay)
cover DSWP, Sharma et al., Paradise et al. and Assayag et al. for S01,
S07 and S19A. No new audio or labels.
