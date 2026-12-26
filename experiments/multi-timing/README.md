# T-3111 · Negative control

[Report](../../theories/failed/multi-timing.md) · [Replay plan](plan.md) · [#3111](https://github.com/DenisSergeevitch/whales2human/pull/3111)

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas (2024). [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S06 vertical array, deployment 1, files 001 to 030, 13 April 2018. Derived local arrival times and simulated controls from #3109 using #3110. One reused date. No animal labels, raw audio or independent biological test.

Run from the root of this contribution. Tested with Python 3.13, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and SoundFile 0.14.0. Set AUDIO to a directory with one WAV or lossless FLAC per listed stem. All 30 local FLAC files were checked as decoded, interleaved little-endian signed int32 samples with SoundFile against pcm.sha256. This pins the local inputs. Original WAV containers were not downloaded again. Set SCENE to the directory containing [scene.py](https://github.com/mussolene/whales2human/tree/add43c196116dccf3594a7aae1a4ec033b402ca8/experiments/multi-scene). Set SPLIT to the directory containing [separate.py](https://github.com/mussolene/whales2human/tree/3b8796ec543974d6dc710c778be98b88def9ceb2/experiments/multi-split). Only the second command requires audio and companion code.

~~~sh
python experiments/multi-timing/recount.py
python experiments/multi-timing/verify_events.py "$SCENE" "$SPLIT" "$AUDIO"
~~~

The first command recounts arrivals.csv with seed 358 and prints 16 comparisons. The second checks 201 windows against the audio and regenerated controls.
