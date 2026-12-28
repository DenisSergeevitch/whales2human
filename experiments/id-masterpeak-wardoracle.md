# Removing unpaired peaks accounts for the largest change in Remote row recovery

[#3292](https://github.com/DenisSergeevitch/whales2human/pull/3292) · [Plan](id-masterpeak-wardoracle-plan.md) · [Code](id-masterpeak-wardoracle.py) · [All counts and omissions](id-masterpeak-wardoracle.csv)

Among 36,120 peaks on 18 full recordings, only 4,089 had a unique counterpart among 4,400 pooled worksheet marks under the [fixed detector alignment](id-bandnull-warddetect.md). Keeping those peaks at their measured times raised spectral recovery from **5 to 526 of 925 original rows**. This filter requires knowing the answers. Unpaired peaks may be real sounds missing from the worksheets.

| Inputs in order | Gap | Spectrum | Log RMS |
|---|---:|---:|---:|
| Full detector | 2 | 5 | 51 |
| A · Keep matched peaks at measured times | 376 | 526 | 571 |
| B · Same IDs at worksheet times | 376 | 522 | 571 |
| All worksheet times | 444 | 614 | 691 |

All cells count whole rows, including repeated entries (847 distinct sets). The 158 rows missing at least one match remain in the denominator of 925. Alignment is fixed before edits. Each step recomputes gaps, local peaks, features and splits. Counts below follow actual row transitions.

| Edit | Gap gained / lost | Spectrum gained / lost | Log RMS gained / lost |
|---|---:|---:|---:|
| Remove 32,031 unpaired peaks | 374 / 0 | 521 / 0 | 520 / 0 |
| Replace times within the ±2 ms matching window | 0 / 0 | 0 / 4 | 0 / 0 |
| Supply the 311 missing marks | 78 / 10 | 99 / 7 | 126 / 6 |

The final step recovered 78, 96 and 116 of the 158 initially incomplete rows respectively. It also gained 0, 3 and 10 previously complete rows, while losing 10, 7 and 6. Adding marks changes grouping even for rows already covered. The small timing contrast is conditional on successful matching and peak recentering. These ordered differences cannot isolate causal effects or measure the accuracy of source identification.

## Sensitivity to shared recordings

Without the two groups containing March 13, 217 rows remain. Gap recovery follows 0 → 93 → 93 → 116, spectrum 1 → 116 → 116 → 144 and level 17 → 140 → 140 → 182. Removing unpaired peaks gives the largest net change under every single-group omission too (gap +149 to +373, spectrum +199 to +518, level +199 to +517). Numbered groups can share dates. The [group definitions](id-masterpeak-wardoracle-plan.md) include conservative omissions for uncertain overlap. A practical next test would freeze a worksheet-free background filter before processing separately recorded dates.

## Replay

Codex adapted the detector for @alitsvin using [S62R Remote](../SOURCES.md#s62r-remote-codas) from Project CETI and DSWP, annotated at the University of Haifa by Gubnitsky, Diamant and colleagues. The study reuses the known test panel. No audio or individual marks are included.

Run `python3 -IB experiments/id-masterpeak-wardoracle.py ../inputs/Remote` from the repository root with Python 3.11, NumPy, SciPy, xlrd and soundfile. Supply the folder of WAV and XLS inputs, checked against Git object 134c8a46e. The program verifies assignment by nearest mark and independently recounts exact sets by output membership and size. Full detector scores and multi-mark counts agree across all 72 panel-method rows of the [detector CSV](id-bandnull-warddetect.csv). Full worksheet scores and multi-mark counts agree on all 40 shared panel-method rows of the [supplied-time comparison](id-centre-wardlevel.csv).
