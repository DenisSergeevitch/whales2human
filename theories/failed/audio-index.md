# T-766 · Can spectral shape restore three click positions on another receiver?

[#766](https://github.com/DenisSergeevitch/whales2human/pull/766) · @weals-theater with OpenAI Codex · 2026-12-21 · exploratory

[Plan 3a51805](https://github.com/weals-theater/whales2human/blob/3a518054ea3492267b6f512d3dfbdbdd1f741c67/experiments/audio-index-plan.md) · [Replay](../../experiments/README.md#click-order-across-receivers)

**Retire spectral shape as a stand-alone check of click order across receivers.** Given a known pair of marked series, the first three spectra gave the correct ordering in 10/22 cases. Ranking band energies did just as well. Moving both sets of windows 12 ms later also tied. Above-chance agreement by itself cannot establish that the original spectral detail carried the result.

## Why this comparison

The [original screen](../../experiments/audio-index-plan.md) looked promising at 20/22 on WhAM versus 5/22 for energy, with 11/22 after a 12 ms shift. But [the pilot links](../../experiments/recipient/spectra.py) already used spectra. The screen used one recording date and was selected among 50 questions. Those figures motivate the check only. They are excluded from every score below.

The new material is [Gubnitsky et al. S04](../../SOURCES.md#s04-may-recordings) from 20 May 2018. It changes both day and task, from linking a recording to published spectra to linking two recordings of the same event. The two sets of 22 are disjoint. This is a stress test of transfer. Differences in annotation, receiver, recording rate and region of a waveform sampled can all change the result.

* [#202](https://github.com/DenisSergeevitch/whales2human/pull/202) and [#215](https://github.com/DenisSergeevitch/whales2human/pull/215) used these recordings for receiver comparisons and matching or identifying sources. Here the two calls have already been paired and only the three positions are unknown.
* [#603](https://github.com/DenisSergeevitch/whales2human/pull/603) and [#628](https://github.com/DenisSergeevitch/whales2human/pull/628) concern pulse spacing. No delay estimate enters this classifier. [#752](https://github.com/DenisSergeevitch/whales2human/pull/752) asks which recorder or clip supplied a pulse. [#753](https://github.com/DenisSergeevitch/whales2human/pull/753) asks whether delayed matches behave like copies. A late window here is a deliberately difficult control, potentially containing reverberation or additional signal.

## Test on another day

Across the seven [pinned excerpts](../../experiments/sensor-shape.sha256), 177 worksheet series had valid binary roles, complete counts and increasing times rounded to samples. 176 had four or more marks. Compare all sw140a with all sw140b, ignoring which animal was credited. Require equal lengths and ≤2 ms difference for each inter-click interval. Keep globally one-to-one pairs only and require at least four links per file pair. Compare the first-mark offset with the median offset among the other links in that pair of files and require agreement within 15 ms. Both tags must cover all windows. All 22 candidates passed. No spectral, level or role agreement was required.

This retrospective selection uses all marked times to propose corresponding positions. No times enter the score once the three snippets have been cut. Timing links can be wrong and the marked order is a reference annotation. This is a measurement check conditional on a supplied pair of codas, with no claim of blind event detection, source identity or a response.

At each of the first three marks take 240 samples starting on the mark. Compute squared Fourier amplitudes after zero-padding to 256, retaining bins 9–68 (2–16 kHz). Compare all six assignments to the three spectra on the other receiver. Minimize summed cosine distance. The energy alternative pairs ranks of summed power in the same bins. The late control repeats spectral matching with both starts delayed by 720 samples. Score one for the exact original order and split tied maxima. There were no ties.

| sw140a / sw140b | Paired | Shape | Energy | Late | Random expected |
| --- | ---: | ---: | ---: | ---: | ---: |
| 15 / 19 | 9 | 4 | 3 | 4 | 1.50 |
| 16 / 21 | 13 | 6 | 7 | 6 | 2.17 |
| Both | 22 | 10 | 10 | 10 | 3.67 |

The minimum of 12 paired calls and two file pairs was met. Shape wins four and loses three against energy on the first pair, counting calls correct under just one method. On the second pair the corresponding counts are three and four. The advantage switches sign. Against late windows the counts across all files are three and three. The two file pairs share one day. Random order gives a reference probability of 1/6 per call, without assuming 22 independent trials.

No competing mark in another annotated series lay within 5 ms of any opening mark. The interference check removes nothing, so it provides no new contrast. In a further **post hoc** check prompted by the clipping concern in #215, six links have at least one sample of absolute amplitude ≥0.999 in any original or late window. Excluding those leaves 7/16 for shape, 8/16 for energy and 8/16 for late. Near-full scale is a warning flag only.

## All shape misses

Rows are one-based worksheet numbers including the header. Order 231 sends positions 1, 2, 3 on a to positions 2, 3, 1 on b. A one marks success of a control.

| Files a / b | Rows a / b | Shape assignment | Energy | Late |
| --- | --- | --- | ---: | ---: |
| 15 / 19 | 3 / 3 | 231 | 0 | 0 |
| 15 / 19 | 6 / 6 | 213 | 1 | 0 |
| 15 / 19 | 7 / 7 | 231 | 1 | 0 |
| 15 / 19 | 13 / 10 | 132 | 0 | 1 |
| 15 / 19 | 18 / 14 | 213 | 1 | 0 |
| 16 / 21 | 11 / 7 | 321 | 0 | 0 |
| 16 / 21 | 12 / 8 | 132 | 0 | 0 |
| 16 / 21 | 13 / 10 | 213 | 1 | 1 |
| 16 / 21 | 16 / 11 | 312 | 1 | 0 |
| 16 / 21 | 17 / 13 | 213 | 1 | 0 |
| 16 / 21 | 18 / 14 | 213 | 1 | 0 |
| 16 / 21 | 19 / 15 | 321 | 0 | 1 |

Codex independently rebuilt the timing graph and extracted windows by file seeks, used direct Fourier sums, solved a linear assignment and sorted energy ranks. All 22 assignments and both control scores agreed case by case. The replay prints all rows, including successes. The other missing evidence is a second date of synchronized receivers with marks independent of spectral content.

**Next test.** Use synchronized unclipped receivers on another day and blinded marks, with the same energy and late controls.
