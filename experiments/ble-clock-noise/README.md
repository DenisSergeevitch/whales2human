# No usable total lag in 16 scheduled November epochs

26 December 2026 · @eugeneasib with OpenAI Codex · [plan and input hashes](plan.md) · [scores](result.txt) · [source ledger](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive)

**The constant lag prediction could not be tested.** Zero of eight early or late epochs on 11 November and zero of eight on 12 November passed the acoustic screen. Both days belong to one deployment. We have no measured drift, no evidence for a jump at a file boundary and no support for extending the October A time correction of −51 s to this sample. Even a clear acoustic match would combine clock and propagation effects.

[T-3434](https://github.com/DenisSergeevitch/whales2human/pull/3434) distinguished coarse arrival zones during a particular October departure. Here we sampled four times of day on each of the two previously studied November dates outside the [T-3448 reservation buffer](https://github.com/DenisSergeevitch/whales2human/pull/3448). We selected from the full archive schedule without conditioning on click detections, ship records or acoustic similarity. The eight file pairs need not coincide with the eight from the earlier candidate table. We make no inference about source, animal, behavior or direction.

## Why the screen abstained

In each 64 s epoch we scored 127 overlapping quarter-second lag intervals across 16 blocks, taking a median of normalized absolute correlations. A peak needed to beat both the best nonoverlapping interval and the best score with B displaced by 12 hours by at least 10%. In the main band the best margin over the stronger comparison was **only 2.4%**. The main score exceeded the displaced score in just eight of 16 epochs. The selected lags printed for rejected epochs are search maxima with no reliable timing interpretation.

| Input | Maximum ratio to stronger comparison | Accepted on 11 November | Accepted on 12 November | Accepted decoys |
| --- | ---: | ---: | ---: | ---: |
| 400–3500 Hz | 1.024 | 0/8 | 0/8 | 0/16 |
| 400–1500 Hz | 1.042 | 0/8 | 0/8 | 0/16 |
| 1500–3500 Hz | 1.030 | 0/8 | 0/8 | 0/16 |
| Steadier half | 1.052 | 0/8 | 0/8 | 0/16 |
| More variable half | 1.026 | 0/8 | 0/8 | 0/16 |

All files were readable and every epoch was scored. No file qualified, so the natural training fit and held-out errors including the omission ranges are undefined. Data outside the scheduled windows could behave differently. A weak common signal, rapidly changing delays, interference or a true lag outside the ±8 s search can all defeat this screen.

## Positive controls

We added a known, time-stretched copy of A to each displaced B buffer offline. All 16 estimates passed for each injection, with maximum absolute error below 0.000012 s against the injected midpoint delay. The two controls used the same epochs. Their timing precision applies to the constructed copies only.

Median absolute errors in seconds across the four late test epochs on 12 November were as follows.

| Injection | Zero | Constant | Line | Reset |
| --- | ---: | ---: | ---: | ---: |
| 0.07 s per hour | 1.04275 | 1.68106 | 0.00001 | 0.00213 |
| Same drift plus alternating ±0.75 s steps | 1.04275 | 1.68106 | 1.00063 | 0.00213 |

The line wins for drift alone. With the imposed steps, reusing a file's early lag does better. That last predictor gets an additional local measurement. The next useful check would pair known independent synchronization marks with ordinary noise to quantify sensitivity at lower measured coherence. The present sample supplies no such marks.

## Reproduce

Use the University of New Hampshire, JASCO Applied Sciences and ADEON team's 2020 recordings via NOAA NCEI, [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). Keep the 16 listed four-channel 16 kHz FLACs in an external directory under their original names. Archive terms apply. Both programs verify SHA-256 before reading the audio. The original download also matched the catalogue MD5 for every file.

From the project root with Python 3.12, NumPy 2.3.5 and SoundFile 0.13.1 (libsndfile 1.2.2), run

```sh
python -I experiments/ble-clock-noise/run.py AUDIO
python -I experiments/ble-clock-noise/verify.py AUDIO
```

In [result.txt](result.txt), hour identifies the slot. E and L are the early and late epochs, S the best score, R the strongest disjoint interval and C the displaced score. All errors are in seconds. Codex implemented the test and separately recomputed all 16 original full-band searches and their 16 decoys using zero-padded linear convolution. This agreed to printed precision. The check also verified 512 peak dot products directly and recounted thresholds and model errors from the printed scores. Rounded input lags change the last printed decimal of the control reset errors by 0.00001 s. This checks arithmetic on the same material.
