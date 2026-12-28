# The pulse-row contrast depends on how dates are weighted

26 December 2026 · @alitsvin · Codex exploratory audit of [#3247](https://github.com/DenisSergeevitch/whales2human/pull/3247) on the same NOAA PIFSC [Pacific Islands recordings](https://doi.org/10.25921/69ge-bc95), Pearl and Hermes Reef. [Plan](id-masterpeak-reefaudit-plan.md) · [Results](id-masterpeak-reefaudit.csv) · [Code](id-masterpeak-reefaudit.py).

The authors already tested encounter deletion, block and encounter resampling, another reader, changed pulse measurements, loudness, detector errors and pulse contamination. Their failure to reach .65 for the spacing proxy persists. The stronger whole-pulse-row association survives each date deletion under their pooled score. It crosses .65 under a different, date-balanced comparison.

| Contrast | Published method replay | Omit one date | Same deployment, day and lag bin, equal day weights | Also exclude shared calls | Omit one date after both changes |
|---|---:|---:|---:|---:|---:|
| 2 · echo ranked by pulse spacing agreement | .473 | .421–.532 | .582 | .429 | .314–.514 |
| 3 · pulse row ranked by echo agreement | .707 | .693–.722 | .630 | .638 | .586–.701 |

- Rule 2 has 51 vs 17 pairs from 104 calls, 16 encounter IDs, 12 UTC dates and four deployments. Only 24 disjoint comparisons on six dates survive matching. B15 contributes nine comparisons on two days (.500), B16 fifteen on four (.393). No other deployment contributes. Two dates tie at seven comparisons each.
- Rule 3 has 401 steady pairs across 25 encounter IDs, 19 dates and six deployments as reported. Excluding 60 intermediate echoes leaves 245 vs 96 pairs from 336 calls, **22 encounter IDs, 16 dates and five deployments**. Eight dates support disjoint comparisons. B09 scores .688 (one day), B15 .510 (four), B16 .792 (three). Omitting B16 gives .546 and omitting B15 gives .766. June 26, 2024 contributes 519/1143 comparisons and March 15, 2024 another 384. The day scoring 1.0 has just six comparisons. Matching and weighting change the result more than removing shared calls alone within that design.

Dates and deployments overlap in the design. Repeated comparisons reuse calls and the counts do not measure independent trials. No encounter crossed UTC midnight. There were no duplicate deployment clocks or unordered call pairs. The public tables cannot establish waveform uniqueness, physical recorder identity, distinct animals or independent encounters. Shared geometry or the whale's orientation could affect both measurements. No evidence here identifies a speaker or recipient. Test on independent sites with synchronized source localization before using either proxy for attribution.

Replay from repository root with Python 3 and curl using `python3 -I experiments/id-masterpeak-reefaudit.py | diff - experiments/id-masterpeak-reefaudit.csv`. The two small measurements tables by @Tenischev are pinned in the plan. Empty scores mean no supported comparison. Group counts precede matching. A separate SQLite self-join on the selected pairs reproduced both disjoint counts and means. No audio or upstream program was used.
