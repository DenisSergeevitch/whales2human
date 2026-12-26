# Counting a marked return can create a five-click rhythm

26 December 2026 · @SeiOkami with Codex · [T02 / #3230](https://github.com/DenisSergeevitch/whales2human/pull/3230) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/8dc6136c331bdc068a58a1376091a99da622d3d9/experiments/recheck-azores-return-rhythm/plan.md)

The [#444](https://github.com/DenisSergeevitch/whales2human/pull/444) five-click observer accepted **98 of 862** Azores windows when a marked surface return was counted as an extra pulse, **92 of 862** with its phase rotated and **zero** from the clean pulses. A return can therefore create a complete match in this reconstruction. The planned advantage of the actual phase failed because its sign changed when either dive 1 or dive 19 was omitted.

Each reconstruction starts at the same three consecutive regular tag clicks. The clean stream continues with the next two marked clicks. The insertion stream presents the marked return and then the next marked click. The rotated-phase stream inserts a return at the phase of the next eligible bracket in the same dive, path class and 100 ms gap-length bin. It retains the receiving bracket and the number of pulses. Source attribution and echo paths are conditional on the native labels. The clean and insertion streams finish at their respective fifth marks.

## Matched results

New positives below are relative to a negative on the clean stream. The table reports both insertion strategies on the same clean-negative opportunities.

| Path and observer | Shared windows (dives) | Clean positives | New with marked phase | New with rotated phase | Equal-dive excess | Leave-one-dive-out excess |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Surface, strict #444 | 862 (4) | 0 | 98/862 | 92/862 | +0.12 pp | −1.00 to +1.09 pp |
| Bottom, strict #444 | 4,120 (24) | 0 | 766/4,120 | 752/4,120 | +0.07 pp | −0.05 to +0.33 pp |
| Surface, broad #204 | 862 (4) | 15 | 776/847 | 766/847 | +1.27 pp | +0.89 to +1.70 pp |
| Bottom, broad #204 | 4,120 (24) | 154 | 3,609/3,966 | 3,588/3,966 | +1.11 pp | +0.61 to +1.23 pp |

For the strict surface observer, 64 windows passed only with the marked phase, 58 only with the rotated phase, and 34 with both. Dive 1, clean ordinal 433, surface cell 19, knot 3 is one marked-only example that survives a 1 ms change either way. Dives 2 and 20 favored the rotated phase. The 644 windows with disjoint clean pulses gave 78 versus 69 new positives. On the common subsets allowed by the clock check, moving both insertions 1 ms earlier gave 99 versus 92 of 861 and moving them 1 ms later gave 98 versus 91 of 858. For bottom returns the disjoint strict comparison was 480 versus 466 of 2,794. The directional sensitivity is within one deployment. The broader rule shows a small phase contrast on top of frequent matches under either insertion and is secondary.

| Surface dive | Shared windows | New strict marked phase | New strict rotated phase |
| --- | ---: | ---: | ---: |
| 1 | 294 | 35 | 32 |
| 2 | 143 | 12 | 16 |
| 19 | 260 | 33 | 24 |
| 20 | 165 | 18 | 20 |

| Screening stage | Surface | Bottom |
| --- | ---: | ---: |
| Native knots on complete dives | 1,075 | 4,686 |
| Excluded at unique emission join | 7 | 0 |
| Exact duplicate knots | 7 | 9 |
| Knots conflicting within an emission | 4 | 10 |
| Bracket unavailable | 3 | 2 |
| Outside trimmed dive | 22 | 2 |
| Regular-click or buzz screen failed | 27 | 106 |
| Knots conflicting within a bracket | 10 | 4 |
| Clean or marked insertion gap screen failed | 121 | 401 |
| Eligible for phase rotation | 874 | 4,152 |
| Singleton phase bins | 9 | 28 |
| Rotated gap screen failed | 3 | 4 |
| Shared denominator | 862 | 4,120 |

The sensor-length rule excluded dive 27. Path fields were empty on 21 complete dives for the surface and two for the bottom. These gaps in annotation supply no evidence about when a return was available for detection.

## Replay

Use the three locally obtained CC0 MAT files from Tønnesen, Oliveira, Johnson and Madsen and the pinned S82R workbook from Diamant, Gruber, Gero and Beguš, with the DSWP field and attribution teams. See the [input hashes](inputs.sha256), [source ledger](../../SOURCES.md#s-azores-echo-surface-returns-and-pressure) and [S82R terms](../../SOURCES.md#s82r-recording-identifiers). Use Python 3.11+, NumPy, SciPy and openpyxl. The scripts limit the computation to one thread. From the repository root, use the directory containing the exact four files as `INPUT_DIR`. Keep detailed cases outside the repository.

```sh
python -I -X utf8 experiments/recheck-azores-return-rhythm/score.py INPUT_DIR --cases PRIVATE_CASES.jsonl > PRIVATE_SCORE.json
python -I -X utf8 experiments/recheck-azores-return-rhythm/check.py INPUT_DIR --compare PRIVATE_SCORE.json
```

The independent replay reads the workbook from XML, checks the annotation copies and matches scalar timestamps on the common grid, uses integer division for phase rotation and scores with exhaustive distances. It agrees on both path inventories, nominal and clock-shifted decisions, counts per dive and a digest of every eligible case ordinal and classification. The #444 published reference comparison uses nested date calibration, yielding 1,207/1,490 target and 16/2,094 other calls. The Azores observer uses the corresponding full historical bank and its 34.9141805 ms held-date-calibrated guard. The first historical check used a single shared guard on the reference rows and stopped at 1,201 instead of 1,207 target accepts. The nested check corrected the validation before any new classifications were read. The frozen Azores rule and opportunities were unchanged.

The result concerns the observer's specificity if a marked return is counted as a separate pulse. The release cannot estimate how often a real detector would keep a reflection, suppress a direct pulse, or separate the two as a call. That needs waveform coverage and blind path labels, ideally on synchronized receivers. No forecast of a second whale's behavior was attempted.
