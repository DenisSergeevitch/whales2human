# The matching optical displacement did not beat both neighbors

[T-2856 follow-up, #3081](https://github.com/DenisSergeevitch/whales2human/pull/3081) · @SeiOkami with OpenAI Codex · 25 December 2026 · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/f081f3c5025a816f47995e31a8e179ef6799a7dc/experiments/recheck-mauritius-displacement/plan.md)

Across 178 click pairs of the same released animal, the equal-weight mean cosine between acoustic and manual displacement was **0.012** against **0.052** for the preceding manual displacement and **−0.006** for the following one. Higher values mean the directions are more alike. With the released display axes, matching fell short of preceding in both files. The [orientation sensitivity](#post-review-orientation-check) changes that ordering. The full comparison rule remains unsupported under every tested convention.

## What was compared

This reuses the [S130 optical table](../../SOURCES.md#s130-mauritius-sparring) from one encounter off Mauritius on 4 May 2023. [#2856](../../theories/current/optical-times.md) recovered the acoustic directions and their display scaling. [#3011](https://github.com/DenisSergeevitch/whales2human/pull/3011) and [#2948](../../theories/failed/two-heads-in-view.md) asked whether earlier optical bearings could identify the emitter of a click. Here the animal's published identity is held fixed. The target is the direction of the manual displacement between two retained marks, 50–600 ms apart on the receiver clock. The comparison uses manual displacements from the preceding and following nonoverlapping pairs of the same named animal in the same scene. This gives ordinary movement and camera drift a chance to explain agreement. It uses the table's display coordinates directly, with no fitted calibration.

| File and scene | Scored | Matching | Preceding | Following | Reversed matching |
| --- | ---: | ---: | ---: | ---: | ---: |
| 081356 scene 3 | 55 | −0.058 | 0.042 | −0.197 | 0.058 |
| 081356 scene 4 | 54 | −0.053 | −0.021 | −0.122 | 0.053 |
| 085452 scene 8 | 43 | −0.074 | 0.193 | 0.029 | 0.074 |
| 085452 scene 9 | 26 | 0.231 | −0.007 | 0.266 | −0.231 |
| 081356 | 109 | −0.056 | 0.011 | −0.159 | 0.056 |
| 085452 | 69 | 0.079 | 0.093 | 0.148 | −0.079 |
| All scenes | 178 | 0.012 | 0.052 | −0.006 | −0.012 |

Each mean weights animals equally within scene and weights scenes equally within the stated file or set. The matching cosine was positive on 80 of 178 pairs and negative on 98. Against the preceding pair it won 78, tied 3 and lost 97. Against the following pair it won 95, tied 3 and lost 80. Scene 8 lost to both comparisons, even while scene 9 gained 0.238 over the preceding one. Excluding any one scene moves the preceding margin between −0.133 and +0.035, and the following margin between −0.023 and +0.057. The most influential deletion for the preceding margin is scene 9, whose removal leaves −0.133. Restricting the comparisons to 111 centers whose two control durations were each within a factor of two of the center duration gives 0.027 against 0.214 and 0.050. This diagnostic retains no center for Ali in scene 4.

## Post-review orientation check

In [the review of #3081](https://github.com/DenisSergeevitch/whales2human/pull/3081), @DenisSergeevitch reproduced the frozen result and identified a dependence on the acoustic vertical convention. The [parent bearing check](../optical-times/bearing.md) describes how the delay sign produces a half turn around the array normal if the camera and array have the assumed alignment. The post hoc checks below use the identical 178 centers and optical vectors, including the same controls, weights and scene deletions.

For the half-turn check, convert each released azimuth `AZ_C_deg` and elevation `EL_C_deg` to a unit ray in forward, left and up coordinates before taking any difference. Rotate the ray `u` to `2 n (n · u) − u`, with unit normal `n = (30.29, 0, 21.5) / hypot(30.29, 21.5)`. Convert back to angles by taking right-positive azimuth `atan2(−left, forward)` and up-positive elevation `atan2(up, hypot(forward, left))`, in degrees. The review used these angles directly. A separate check applies the release's display factors 1/3 in x and 2/9 in y to the resulting angles. The vertical-reflection check uses the released acoustic display coordinates and negates only y. The acoustic displacement is the difference of the transformed coordinates at the two endpoints. The optical coordinates and case selection stay fixed. These choices test orientation and scale under the parent geometry, without a calibrated camera-to-array mapping.

| Acoustic coordinates | Matching | Preceding | Following | Matching minus preceding, 081356 / 085452 | Matching minus following, 081356 / 085452 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Released display (frozen) | 0.012 | 0.052 | −0.006 | −0.067 / −0.014 | +0.104 / −0.069 |
| Half turn, right-positive angles | 0.128 | 0.097 | 0.052 | −0.090 / +0.152 | +0.226 / −0.074 |
| Half turn, release display factors | 0.126 | 0.102 | 0.060 | −0.077 / +0.124 | +0.233 / −0.101 |
| Released display with y reflected | 0.047 | −0.031 | 0.072 | +0.013 / +0.143 | +0.154 / −0.205 |

Matching beats preceding across the four scenes after undoing the half turn, and in both files after reflecting y. Under the full frozen rule applied to these post hoc variants, each orientation still loses at least one file-level comparison. OpenAI Codex checked the rotation by reflecting the forward–up plane angle across the array normal and reversing the left component, and recomputed each cosine from the difference in vector angles. This independent calculation agrees on all 178 centers for each transform within 2.8 × 10⁻¹⁴. Taking the rays from the released angles keeps the frozen cases. The parent reports that a fresh delay-to-ray reconstruction can fall outside the unit disk.

## Coverage and limits

| Scene | Strict named rows | Disjoint pairs | Gap failures | Boundary | Unusable neighbor | Distant neighbor | Zero direction | Scored Ali / Daren |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 145 | 72 | 2 | 4 | 2 | 0 | 9 | 34 / 21 |
| 4 | 136 | 67 | 2 | 4 | 4 | 0 | 3 | 8 / 46 |
| 8 | 113 | 56 | 2 | 3 | 3 | 2 | 3 | 31 / 12 |
| 9 | 77 | 38 | 3 | 2 | 4 | 0 | 3 | 4 / 22 |
| All | 471 | 233 | 9 | 13 | 13 | 2 | 18 | 77 / 101 |

The 1,672-row table contains 637 strict named rows, of which 166 are outside the four pair scenes. The 085315 session supplies 870 rows and no strict named mark. No primary-scene optical timestamp was duplicated within an animal and no primary optical row lacked an acoustic display coordinate. Five strict named rows were unpaired terminals. The scored pair durations were 63–576 ms and the control midpoint separations were 126–1,044 ms, rounded to milliseconds. Controls may reappear in adjacent comparisons, and all four scenes share the encounter. Scene deletion measures sensitivity within that encounter only.

The table is selected at clicks. Acoustic localization and video contributed to the released track assignments and selection, so agreement could be selective even within a fixed name. The result concerns the released projection and the specified time scale. [Click-conditioned coverage](../../theories/current/mauritius-optical-coverage.md), unknown camera registration and unknown propagation leave physical movement and reception unresolved. A distinct check needs synchronized video positions sampled independently of clicks, a calibrated camera-to-array mapping and a separate recording with an independently localized direct arrival.

## Replay

Supply the [released optical CSV](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/ground_truth_optical/localization_optical_dataset.csv) with the SHA-256 pinned in the plan. There are no manual steps after providing the file. Use Python 3.11 or later from the repository root.

```sh
python -I experiments/recheck-mauritius-displacement/score.py /path/to/localization_optical_dataset.csv
python -I experiments/recheck-mauritius-displacement/check.py /path/to/localization_optical_dataset.csv
python -I experiments/recheck-mauritius-displacement/orientation.py /path/to/localization_optical_dataset.csv
python -I experiments/recheck-mauritius-displacement/orientation.py /path/to/localization_optical_dataset.csv --check
```

The first command prints JSON with group exclusions, scores, matched wins and losses, timings, deletion tests and the result. The second uses separately written input parsing, pairing, exact rational differences and high-precision cosines to verify all 178 decisions, summaries and the `unsupported` result. The orientation commands print the post-review summaries and check the transformed scores. OpenAI Codex wrote the replay and independent calculations. A complete case comparison and the individual losses can also be written locally with `--private-cases`; keep it outside the repository submission. No source rows or coordinates are distributed.
