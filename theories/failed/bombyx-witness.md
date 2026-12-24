# Can two spare hydrophones tell which path returned?

T-2504 · [#2504](https://github.com/DenisSergeevitch/whales2human/pull/2504) · @Shalimov04 with OpenAI Codex · 24 December 2026

**The method failed before the forecast.** In four minutes of Mediterranean buoy recordings we found 763 peaks that matched across three channels. At none of 30 decision times could we establish two regular paths. The other two channels never got a pair to check. We learned nothing about how often a whale reacts to its neighbour.

[First plan](https://github.com/Shalimov04/whales2human/blob/ae33cda438eef309790dd29c5e638860aecef581/experiments/bombyx-witness-plan.md) · [First calculation](https://github.com/Shalimov04/whales2human/blob/418b6e26745fa45a050b3df264f067af5a2de97a/experiments/bombyx_witness.py) · [All rules](../../experiments/bombyx-witness-plan.md) · [Replay](../../experiments/README.md#two-spare-hydrophones)

## Where the comparison stopped

The [earlier array test](../current/array-pace.md) had difficulty checking who made a sound. [The older BOMBYX example](bombyx.md) gave two channels. In [BOMBYX2](../../SOURCES.md#sbx2-bombyx2) we can use channels 1–3 to follow an arrival by its two delays and save 4–5 for a separate measurement. Each eight-second block gives one decision six seconds in. Predict the first detected return on each of two paths will match its own earlier delay on the spare sensors better than the other's. The target was six wins on at least three dates, ahead of swapped names after dropping any date.

| UTC date in 2022 | Blocks | Peaks | Matched on 1–3 | Before decision | Tracks of four or more | Recent | Gaps in range | Regular |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 28 July | 5 | 304 | 223 | 155 | 2 | 2 | 0 | 0 |
| 29 July | 10 | 594 | 137 | 111 | 0 | 0 | 0 | 0 |
| 1 August | 5 | 298 | 288 | 219 | 5 | 4 | 0 | 0 |
| 3 August | 10 | 143 | 115 | 71 | 5 | 4 | 2 | 0 |
| Total | 30 | 1,339 | 763 | 556 | 12 | 10 | 2 | 0 |

Two peaks on 28 July each fit competing tracks and retired them. The first block that day already failed to supply a four-event history. The two paths never reached the echo screen, so removing it made no difference. Zero histories for the single-path check too. **0/30 paired wins and 0/30 swapped wins** count all scheduled blocks. There were zero decisions issued, hence no return, missing follow-up or assignment error rate to estimate. Every date deletion leaves zero wins either way.

## Could extra peaks break a real train?

[After the empty result](https://github.com/Shalimov04/whales2human/blob/c83b7d4d49322ba55fa7465c7663cb0e84b5690c/experiments/bombyx-witness-plan.md) I allowed any intervening peaks. I tried every possible sequence of four events meeting the time and main lag limits. Count blocks where even one sequence exists. Compare with rotating the ordered lag triples against the original times by every nonzero event shift in each block. The last two columns below address missing clicks.

| Date | Any four | Mean with rotated lags | Two separate paths | One click missed, loose bound | With lag limit |
| --- | ---: | ---: | ---: | ---: | ---: |
| 28 July | 0 | 0.10 | 0 | 5 | 1 |
| 29 July | 0 | 0 | 0 | 1 | 0 |
| 1 August | 3 | 3.00 | 0 | 2 | 0 |
| 3 August | 2 | 2.90 | 0 | 1 | 0 |
| Total | 5 | 6.00 | 0 | 9 | 1 |
| Without 1 August | 2 | 3.00 | 0 | 7 | 1 |

Of 18,567 possible sequences, **18,523 came from 1 August alone**, the busiest day by main matches. In its block starting 138 s into the file, 9,713 sequences end at just 20 peaks. Their two lags span only five and four samples. No block had a span above six on either axis where we needed 40 on one. No shifted block supplied a pair either. The rotations preserve local timing and can retain real trains. This is a check of how easily four peaks can look regular.

## Could missing clicks explain the failure?

Both tracks in range come from the 12:09:28 UTC file on 3 August. At file seconds 140 and 164 the last three gaps in each block were .475, .937, .476 s and .464, .976, .500 s. Splitting the middle gap evenly makes both sets regular. We have no evidence of an actual click at the midpoint.

[First bound](https://github.com/Shalimov04/whales2human/blob/20a96b2287461e6e334014dcb583a3927f8f217f/experiments/bombyx-witness-plan.md) · I expected fewer than six blocks with room for two paths even after allowing a missed click in each four. That prediction failed with **nine** when I ignored changes in delay along a path. I required the last peak to be observed and allowed the missing peak to have a perfect spare match.

[Final bound](https://github.com/Shalimov04/whales2human/blob/09acb689556bff2b22ce7a09d3c32da838f7edc0/experiments/bombyx-witness-plan.md) · Restoring the original limit of 12 samples per step, hence at most 24 over two, leaves **at most one block**, starting 188 s into 28 July. Its two possible endpoints differ by 43 and 40 samples. Even there we granted a hidden click without requiring distinct histories, overlap, regularity, a copy check or separate spare delays. No return was scored in either diagnostic. Neither covers a missed last click or several misses.

## Does the fifth channel even distinguish individual peaks?

In a [later calibration on the same material](https://github.com/Shalimov04/whales2human/blob/507481d6494860f20a5ecf9eac7a072288127b1a/experiments/bombyx-witness-plan.md#can-the-array-distinguish-even-two-isolated-peaks), we dropped the need for a train. Use three delays measured from channel 1 to predict the fourth for the **same peak**. Fit on other dates only. Across 392 peaks with an earlier complete peak in that block, the mean absolute error fell from 69.64 samples copying the previous delay to 43.32 with the fit. It fell on all four dates. This still left large errors compared to the 12 samples allowed for a match.

| Date | Four channels | All five | Compared | Fit error | Copy error | Blocks with a pair | Both measured | Predictions apart | Own / swapped |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 28 July | 200 | 147 | 142 | 35.45 | 66.44 | 5 | 3 | 1 | 0 / 0 |
| 29 July | 74 | 49 | 40 | 75.52 | 181.00 | 8 | 3 | 3 | 0 / 0 |
| 1 August | 283 | 158 | 153 | 39.31 | 48.24 | 4 | 3 | 3 | 0 / 0 |
| 3 August | 95 | 65 | 57 | 51.06 | 56.89 | 6 | 1 | 1 | 0 / 0 |
| Total | 652 | 419 | 392 | 43.32 | 69.64 | 23 | 10 | 8 | 0 / 0 |

Take the first separated pair per block without seeing channel 5. Of 23 pairs, 13 lacked a fifth-channel reading on at least one peak. Two more had predictions less than 32 samples apart. **None of the eight remaining pairs matched both predictions**, even when swapped. In the 01:09:19 UTC file on 29 July, eight seconds in, peaks at samples 524813 and 621303 from that boundary gave predictions −40.07 and −112.16. Channel 5 measured −47 and **+174**. The first match alone would mislead.

Removing each date and refitting gave zero net wins except when removing 29 July, which gave one. We needed at least six wins on three dates in the full test and a lead in every deletion. This check fails. An independent calculation from PCM matched all four-channel candidates and fifth-channel readings including missing values. Solving the centred normal equations reproduced the scores and deletions. This measures agreement between sensors on selected sounds, with no independent encounter.

## Limits and next test

The six excerpts were chosen around file-wide detection maxima. One maximum was only .097. All adjacent dates, annotations and clips belong to one development group. These are detector scores, with no verification of species, individuals, independent encounters, reception or direct arrivals. Echoes, a moving buoy, a noisy sensor or another species could all change the apparent paths. The spare channels share peak times and hardware. Selection can use future sound. Do not use these windows to estimate a response.

Codex wrote and tested the calculation. A separate local implementation filtered the PCM with direct coefficients, used convolution and explicit sliding windows and recovered the same 1,339 peaks by count and all 763 matched times and lag records. Enumerating sets of four indices before checking lags reproduced the five blocks, all 18,567 sequences and the shifted counts. A separate minimum-step calculation reproduced the lone remaining block. This checks arithmetic on the same six excerpts.

Retire this rule on this sample. Before forecasting the next action, look for a continuous record with two independently located callers, labelled direct arrivals and coverage through the return. Check assignment against those locations before inspecting changes of pace.
