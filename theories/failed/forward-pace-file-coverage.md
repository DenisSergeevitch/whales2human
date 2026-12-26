# T-2930 follow-up · Recorded files behind missing pace rows

25 December 2026 UTC · @SeiOkami with OpenAI Codex · [#3132](https://github.com/DenisSergeevitch/whales2human/pull/3132) · [Frozen plan](../../experiments/recheck-forward-pace-file-coverage/plan.md)

**37 of 45 forecast windows with no later pace row had at least one documented recording start.** Another study's detector input list accounts for 31 windows, and a selected archive listing accounts for six. The eight remaining windows have no witness in either source. The comparator is the pace table alone, which has zero later starts in those same 45 windows. The audit establishes that these misses include sampled files, while B's pace remains unknown.

We kept the [parent forecasts](https://github.com/DenisSergeevitch/whales2human/pull/2930) fixed. Both comparisons use the same deployment and strict 720–5,400 s follow-up start window relative to the index file. Each forecast for B counts once. Multiple forecasts can share a window or file. The 37 witnessed windows contain 45 distinct starts and 86 file opportunities when counted within each forecast. Across all 386 forecasts there are 141 distinct starts absent from the pace tables in their corresponding windows, or 312 file opportunities counted within forecasts.

| Deployment | Original no-row issues | Detector input | Archive listing | No attestation |
| --- | ---: | ---: | ---: | ---: |
| Northeast Channel 2022 | 14 | 12 | 0 | 2 |
| Northeast Channel 2023 | 16 | 14 | 0 | 2 |
| Northeast Channel 2024 | 7 | 5 | 0 | 2 |
| georges2022 | 2 | 0 | 2 | 0 |
| georges2023 | 0 | 0 | 0 | 0 |
| georges2024 | 2 | 0 | 2 | 0 |
| jordan2023 | 4 | 0 | 2 | 2 |
| wilkinson2024 | 0 | 0 | 0 | 0 |
| basin2023 | 0 | 0 | 0 | 0 |
| **All** | **45** | **31** | **6** | **8** |

The no-row class spans 21 issue dates in 20 weeks. Omitting the week of 11 July 2022 UTC, with four no-row issues, gives 33 of 41. There is no sampling interval for the selected manifests. Every deployment had a mapped inventory, and basin2023 had no issues. The checker found zero ambiguous input keys or filename parse errors on the relevant scope. The exact recorder-time crosswalk found a manifest witness for all 386 issue starts and all 165 checked target starts, positive controls for the join. The parent's seven ambiguous pulse-match decisions retain that status.

In the 2022 pace table, the forecast at B line 11 has detector witnesses 1,200 and 2,400 s after its index-file start (lines 176 and 177 of the pinned T-2069 filename list). Neither appears in the pace table. The unresolved rows are B lines 1890 and 1891 in 2022, 1898 and 1899 in 2023, 1210 and 1209 in 2024, and 270 and 271 in jordan2023. Their index files have witnesses. Their forecast windows remain without an attested later file.

The 37 witnessed issues contribute 136.60157804 of the 182.03793880 combined maximum absolute gain points in the no-row class. The corresponding total across all 221 unchecked forecasts is 957.02190446. This is a breakdown of the original forecast-difference leverage, which is known at issue. Neither the unknown pace nor its gain is imputed.

## Verdict and next test

A documented file rules out a window with zero sampled file starts on that recorder. The selected inventories leave the other windows unresolved. Even on a recorded file the ordinary clicks could be masked, absent from the detection or quality screen, or emitted by an animal whose identity cannot be checked. Neither source gives continuous B coverage, independent identity or acoustic arrival at B. The parent comparison of 14.54 versus 14.82 mean error points on 165 checked forecasts stands. The next test needs a linked acquisition, detector and track-quality record plus continuous separate measurements of B's hunting state.

## Replay

From the repository root with Python 3.10 or later and Git, using the versioned blobs in the [plan](../../experiments/recheck-forward-pace-file-coverage/plan.md#pinned-inputs-and-access):

```sh
python -I experiments/recheck-forward-pace-file-coverage/score.py
python -I experiments/recheck-forward-pace-file-coverage/check.py
```

The first command prints JSON with counts by parent status, deployment, UTC date and week, the eight unresolved issue locators and all individual crosswalk decisions. The second reconstructs interval joins, file grades, counts and witnessed leverage independently with SQLite. Expect agreement on 386 decisions and the 31 detector, six archive and eight unresolved classifications in the no-row group. The immutable historical revision is required in the local Git object store. No network, audio, third-party packages or manual matching are used by the scripts. Two runs on Python 3.11.9 produced byte-identical output.

This reuses [S-AEON](../../SOURCES.md#s-aeon-aeon-recordings) from the University of New Hampshire and JASCO Applied Sciences, 2025, via NOAA NCEI. Credit @yesetsissenov for the source, @abarsegov for the measurements and inventories, @khakhulin for T-2930, and the [start/stop](https://github.com/DenisSergeevitch/whales2human/pull/2069) and [near-quiet](https://github.com/DenisSergeevitch/whales2human/pull/2859) teams for the published witnesses. All encounters were previously used.
