# T-3071 · The guard order holds at shared times in 12 fitted crossings

@SeiOkami with OpenAI Codex · 25 December 2026 · [#3071](https://github.com/DenisSergeevitch/whales2human/pull/3071) · [plan](https://github.com/SeiOkami/whales2human/blob/159896128155c7bfa29374a92c7895f5d6f8dc0b/experiments/recheck-concurrent-guard-rank/plan.md) · exploratory reuse.

[T-2877](https://github.com/DenisSergeevitch/whales2human/pull/2877) used the stable sign of separate median delays on a guard axis as a reference for assigning tracks across a gap. Those two medians can represent different times. We predicted that at least one fitted crossing would show the opposite rank when the two traces were evaluated at the same time. **No comparison did.** At the published short decision, all 12 kept the median order on both sides of the gap even when each between-click guard delay could take any value between its neighboring measured delays. The separate median screen also passed in 12 of 12 comparisons in each timing window. On 7 December both branches had four later clicks by the short decision, giving 4.622 s of shared support after the gap and an 8.00 ms lower bound for that comparison.

| Selected fitted rows | Opportunities | Full median passes | Short median passes | Range order at short decision | Opposite linear order | Published short disagreements | Published learned disagreements |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All fitted | 12 | 12 | 12 | 12 | 0 | 3 | 2 |
| Also reversed raw median on tested axis | 7 | 7 | 7 | 7 | 0 | 2 | 2 |
| Received late update | 9 | 9 | 9 | 9 | 0 | 2 | 1 |
| Without 7 December | 11 | 11 | 11 | 11 | 0 | 3 | 2 |

All 12 also passed the full-window range test. None became uncovered or unresolved under the boundary sensitivity, and all bounds survived perturbation at half the printed delay unit. The tightest short-window bound was 0.64 ms, corresponding to a strict independent perturbation of less than 0.32 ms to every guard-delay mark. The largest such allowance was 20.46 ms. These are margins of the range test. Sensor errors, echo paths and shared detector choices are unmeasured.

## Decision precision correction

25 December 2026. Maintainer review identified a rounding error in the original 11/12 short median count. At `2023-12-07--01-30-00.flac`, tracks `0:1`, branch 1 click `39` is printed at `21.549850` s. The sum of the printed centre and decision time is `21.549849999999999` s. The difference is `10⁻¹⁵` s. The [original scorer](https://github.com/DenisSergeevitch/whales2human/blob/cc40391037d70d749363df322d04c7b249490ee9/experiments/motion-memory/replay.py) defines this decision at the later of the two fourth clicks and includes the decision click.

After the first score, both programs were corrected to admit clicks at most half the printed time unit (`0.0000005` s) beyond the short decision, subject to the unchanged 24 s cap. This deviates from the first plan's exact cutoff on displayed times and restores one click in these exports. The conservative sensitivity still deletes clicks within half a printed unit of a window endpoint. It again gives 11/12 short median passes while all 12 retain the same range certificate. The export cannot resolve the order of click and cutoff within the rounding interval by timestamps alone. The inclusion here follows the original decision rule. The correction uses the same pinned rows.

## Every fitted comparison

The file stem and zero-based `i:j` identify the branches in `margins.csv`. All 12 are on array A. The tested axis is listed below. The guard is the other axis. Lower separation is the smaller signed bound from the earlier and later sides at the short decision, oriented to agree with the full median. A disagreement is a negative published margin against that same reference.

| File stem | Tracks | Tested axis | Lower separation (ms) | Short disagreement | Learned disagreement |
| --- | --- | ---: | ---: | --- | --- |
| 2023-11-26--00-10-00 | 2:3 | 1 | 1.40 | Yes | Yes |
| 2023-11-26--00-40-00 | 17:19 | 1 | 1.36 | No | No |
| 2023-12-01--01-20-00 | 18:19 | 1 | 38.76 | No | No |
| 2023-12-07--01-30-00 | 0:1 | 0 | 8.00 | No | No |
| 2023-12-14--01-40-00 | 2:5 | 1 | 0.64 | No | No |
| 2023-12-16--01-40-00 | 0:1 | 1 | 18.84 | Yes | Yes |
| 2023-12-17--01-20-00 | 13:14 | 1 | 2.80 | Yes | No |
| 2023-12-17--01-20-00 | 14:17 | 1 | 14.74 | No | No |
| 2023-12-20--01-30-00 | 11:12 | 1 | 40.92 | No | No |
| 2023-12-21--00-20-00 | 13:15 | 1 | 12.20 | No | No |
| 2023-12-21--01-40-00 | 3:4 | 1 | 5.00 | No | No |
| 2024-01-06--00-40-00 | 3:5 | 1 | 10.62 | No | No |

The 12 comparisons came from 11 files on nine recording dates. Dropping any one of the 26 inventory dates leaves 10 to 12 fitted rows and all still pass. The repeated 17 December track shows why pairs are also dependent within a file. The snapshot lists 119 files and contains 1,209 margin rows on 26 dates. Only 12 of those rows have fitted comparison traces. Of the 144 late-updated rows, 135 have no fitted trace in this export. The covered shared spans sometimes last under a second. Separate hydrophone directions can also reflect a shared source. We cannot infer source continuity across the blind central gap or transfer the coverage rate to unexported comparisons. The next test should use independently tracked direct arrivals from disjoint synchronized receivers that span the gap on both sides and through it.

## Replay

Use a checkout with the pinned Git commit in the local object store, Python 3.10 or later and Git. From the repository root:

```sh
python -I experiments/recheck-concurrent-guard-rank/score.py
python -I experiments/recheck-concurrent-guard-rank/check.py
```

The score emits exact rational values, per-side support and minima, date omissions, and per-row flags. The checker independently computes overlapping click intervals instead of scanning shared knots. It agrees on the 1,209-row inventory, all 12 fitted classifications, their boundary sensitivity and the geometry of all 48 covered sides across both time windows. Both use the three [pinned exports](../../experiments/recheck-concurrent-guard-rank/plan.md#rows-and-eligibility) of @mussolene with OpenAI Codex, derived from Jörg Rychen and colleagues, ETH Zurich, [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Both axes entered detection. Neither method recovers independent identity labels or adds encounters. [#2895](https://github.com/DenisSergeevitch/whales2human/pull/2895) checked per-mark stereo separation and echoes in short Dominica codas, while this audit tests common-time guard rank in projected delay crossings of Norwegian click trains.
