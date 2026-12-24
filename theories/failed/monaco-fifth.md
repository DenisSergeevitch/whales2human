# T-2585 · Shifting the fifth channel preserved the apparent matches

**Agreement can come from the first four channels alone.** Correcting their delays made four estimates involving channel five agree more often than using a neighbour's delays. But even after replacing the fifth channel with sound from another moment, agreement was just as common. Retire this as evidence that the fifth sensor heard the same pulse.

@Shalimov04 with OpenAI Codex · [#2585](https://github.com/DenisSergeevitch/whales2human/pull/2585) · [Replay](../../experiments/README.md#a-fifth-onecat-channel) · [S2585F](../../SOURCES.md#s2585f-onecat-channel-check)

## Which measurements are independent?

[Glotin, Thellier and colleagues](https://cian.lis-lab.fr/pub/OS1.pdf) describe localization with four hydrophones in §9. [#2550](https://github.com/DenisSergeevitch/whales2human/pull/2550) matched a display to the ONECAT time table. [#2581](https://github.com/DenisSergeevitch/whales2human/pull/2581) checked energy on the same five-channel recordings and failed to transfer track delays to S70. All results here use **one 14 January 2020 encounter**, including the later windows. Before this analysis we knew those results, mark counts and a dependency in the table. In 10,488 rows marked true from 15:00 to 17:00, subtracting pairs of the first three integer delays gives the other three exactly.

### Primary test

[Plan before extracting waveform lags](https://github.com/Shalimov04/whales2human/blob/113ee58a86104d85104d6c4e5005dd6b0de28b73/experiments/monaco-fifth-plan.md). On the first two one-minute windows, try every mapping of four table channels to five PCM channels and eight possible delay scales. The table best matched channels **1–4 in order**, at four PCM samples per table unit. This is an empirical conversion. The best map hit 685/996 pair delays within four samples versus 383 for the best alternative leaving out a different channel. At least four of six lags agreed for 115/166 training and 196/303 later marks. Both exceeded 60%. This neither verifies hardware wiring nor establishes that the original detection process ignored channel five.

Fit a linear prediction of channel 5 minus channel 1 lag using only the three delays relative to channel 1. Use all 166 training marks. The held comparison in the next three recordings requires another display label within one second. Compare plugging in that label's delays and using a constant training median of 121.5 samples. The other mark can come later. This checks whether two simultaneous directions are distinguishable. It cannot establish a sequence of calls.

| Recording | Marks with another label close by | Own delays | Other label | Constant |
| --- | ---: | ---: | ---: | ---: |
| 3 | 29 | 1034.00 | 1073.41 | 1044.88 |
| 4 | 131 | 1086.13 | 1093.13 | 1080.98 |
| 5 | 116 | 1000.27 | 1010.93 | 989.48 |
| All | 276 | **1044.57** | 1056.51 | **1038.73** |
| Only clear target peaks | 149 | 1034.85 | 1057.87 | 1028.49 |

Mean absolute error in samples at 384 kHz. Of 303 linked marks, 27 had no eligible neighbour. The model won 147 and lost 129 against the other label. It needed 20% improvement against both rivals. The constant won overall and after dropping any single file. Omitting Fanny reversed even the small gain against the other label. For Honore at 3453.76684 s after 15:00, the observed peak was −1721 samples. The model predicted +134, while using Marius gave −183. A competing peak was within 5% of the strongest there.

### Where the apparent evidence came from

[Added after the loss](https://github.com/Shalimov04/whales2human/blob/e60a770020cc1b50e99c4638b54a27a828f5662b/experiments/monaco-fifth-plan.md#after-the-primary-score). Measure the delays from channel five to each of the first four. Correct for the offsets among those four. Do at least three estimates then fall within eight samples? This happened **16/276** times using the current mark, zero with the other label and zero without correction. Of 179 marks also passing the mapping rule, 12 agreed.

A single loud pulse recorded at different times on the first four channels can pick out the same feature in a fifth snippet even if that snippet is unrelated. Correcting the first four delays would then align the estimates anyway.

### A control that breaks the fifth channel's timing

[Fixed before examining five later PCM ranges](https://github.com/Shalimov04/whales2human/blob/a74f86f234125ab989bfc34910f9b6d74dfdd58f/experiments/monaco-fifth-plan.md#can-unrelated-sound-on-the-fifth-channel-produce-the-same-agreement). Keep channels 1–4 and every correction fixed. Take channel five from up to 400 ms earlier or later. Of 389 linked marks, 314 had another label nearby.

| File | Eligible | Original | −400 ms | −200 | −100 | +100 | +200 | +400 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 6 | 77 | 6 | 7 | 6 | 2 | 2 | 5 | 6 |
| 7 | 44 | 1 | 2 | 1 | 5 | 3 | 4 | 3 |
| 8 | 32 | 1 | 0 | 2 | 6 | 1 | 5 | 0 |
| 9 | 112 | 4 | 2 | 8 | 1 | 6 | 6 | 8 |
| 10 | 49 | 1 | 2 | 1 | 3 | 2 | 2 | 5 |
| Total | 314 | 13 | 13 | 18 | 17 | 14 | 22 | 22 |

Other-label and zero corrections again gave zero. But the original sound scored **4.14% against 5.63% averaged across shifts**, missing both the 5% minimum and the required three-point lead. Every single-file omission left a deficit. No selected mark and its neighbour both passed. At 3675.00052 s the Fanny mark failed originally and passed at +200 ms.

A separate program using integer time buckets, direct correlation for the primary target, separate lag searches and explicit triples reproduced the mapping, all 276 estimates to printed precision and the later count table. This checks calculations, not biological replication. These windows cannot verify two listeners for [array pace](../current/array-pace.md). Seek an independently calibrated array or tagged animals before attributing a response.
