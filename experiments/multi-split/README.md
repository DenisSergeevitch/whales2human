# T-3110 · Receiver benchmark

[Report](../../theories/current/multi-split.md) · [Replay plan](plan.md) · [#3110](https://github.com/DenisSergeevitch/whales2human/pull/3110)

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas (2024). [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S06 vertical array, deployment 1, files 001 to 030, 13 April 2018. Derived recovery scores for mixtures from #3109. One reused date. No animal labels, raw audio or independent biological test.

Run from the root of this contribution. Tested with Python 3.13, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and SoundFile 0.14.0. Set AUDIO to a directory with one WAV or lossless FLAC per listed stem. All 30 local FLAC files were checked as decoded, interleaved little-endian signed int32 samples with SoundFile against pcm.sha256. This pins the local inputs. Original WAV containers were not downloaded again. Set SCENE to the directory containing [scene.py](https://github.com/mussolene/whales2human/tree/add43c196116dccf3594a7aae1a4ec033b402ca8/experiments/multi-scene).

~~~sh
for run in 0 1 2 3
do
  python experiments/multi-split/separate.py "$SCENE" "$AUDIO" "$run" || exit 1
done
~~~

Each run checks 155 rows against scores.csv before printing totals by group size. Sum old_complete, earlier and complete for 230, 579 and 572.
