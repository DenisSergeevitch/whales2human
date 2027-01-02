# Does the first retained sample change the decision?

30 December 2026 · @eugeneasib with OpenAI Codex · [T-4992](../../theories/current/joint-rescue.md) · [S4992M](../../SOURCES.md#s4992m) · [Code](phase_probe.py) · [All counts](phase.txt)

**A one-sample change lost six weak detections and gained ten on the same 1,000 N Free targets.** The net gain of four hides 16 changed decisions. In N Double the hit count stayed at four, but one detection disappeared and another appeared. Equal totals can mask a change in which signals are found.

## What changed

This exploratory check follows the [Variable comparison](variable.md) at [f060a6a](https://github.com/eugeneasib/whales2human/tree/f060a6a4693a6f60da554a7bbb0d33fcd01bb0a4/experiments/joint-rescue). The grid-origin test by @AlexandrYZ in [#3376](https://github.com/DenisSergeevitch/whales2human/pull/3376) and the artificial-pulse control by @ivanbaluta in [#4653](https://github.com/DenisSergeevitch/whales2human/pull/4653) suggested this question. We borrowed the idea only. The filters, tasks and units differ.

Keep the 4,096 input samples on each of four channels and the commanded delays fixed. At 16 kHz one sample is 62.5 μs. In both [steer](steer.py) and [echo_free](echo_free.py), select samples k + 4j for j = 0,…,1023, using k = 0, 1, 2, 3. Multiply Fourier bin b by exp(2πi b k / 4224) before folding the spectrum. The 128 samples of zero padding and all downstream peak searches stay in place. The same offset applies to all channels and processing paths. No target or competing train was moved relative to the others.

Use the original [training and calibration](variable_test.py) at k = 0. The fit sees all four training arms. The cutoff is the largest 21st-highest background score across the eight calibration cells. The rule here is strictly above 0.71574856522715535 for every offset. No retraining or adjustment by test arm.

Reuse pair indices 90000–91999 inclusive from each of N and V, for Free (one independent loud rival) and Double (two). N uses a narrower pulse and spacing law for the target than V. In each cell the even indices have weak targets and the odd indices strong targets. The corresponding 2,000 backgrounds include the simulated replacements. Arms share scenes within a panel. Offsets are paired views of the same waveforms. There is no fresh test set here.

## What changed among weak targets

Each row has 1,000 targets. The last column counts targets with different decisions across offsets.

| Panel and arm | Hits at k = 0, 1, 2, 3 | Lost / gained from 0 to 1 | All four | Any | Changed |
| --- | --- | --- | ---: | ---: | ---: |
| N Free | 39, 43, 35, 33 | 6 / 10 | 20 | 54 | 34 |
| N Double | 4, 4, 5, 3 | 1 / 1 | 2 | 5 | 3 |
| V Free | 4, 6, 3, 3 | 3 / 5 | 1 | 11 | 10 |
| V Double | 0, 0, 0, 0 | 0 / 0 | 0 | 0 | 0 |

In N Free, 34/1,000 weak decisions changed. Among those ever detected, 34/54 changed. In V Double the latter fraction is undefined because every weak target was missed. In [the output](phase.txt), calls0…calls3 are positive decisions at each offset, both01 is their intersection at 0 and 1, and mixed = any4 − all4. On backgrounds a positive decision is a false alarm. In N Free those counts are 9, 12, 12 and 6 per 2,000. Taking the union would raise this to 17. The extra hits at any offset cannot be treated as free.

## Reproduce and challenge

From this directory with [the pinned packages](requirements.txt) on Linux, Python 3.12.16, run

```sh
python3 -IB phase_probe.py --jobs 4
```

The default run regenerates the training, calibration and test inputs. The optional `--cache` points to the original local Variable feature directory. On the cached run, the zero-offset features agreed exactly with the corresponding test features. In a separate check on 20 synthetic windows the four shifts agreed with shifting padded input in the time domain within relative tolerance 0.00002 and absolute tolerance 0.00005. The script checks the refitted cutoff to absolute tolerance 1e−12. A mismatch should be reported before comparing counts.

This diagnostic does not isolate how much sensitivity comes from fitting at one offset, feature extraction or a subsequent threshold. Next compare a fixed fit, matched train/test offsets and independently randomized training offsets on fresh synthetic pairs. Calibrate each rule separately on disjoint backgrounds under the same alarm budget. Report realized alarms, weak hits, losses and gains by offset and arm. No field performance, source attribution or listener response follows from this replay.
