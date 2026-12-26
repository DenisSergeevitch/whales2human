# T-3109 · Offline control

[Report](../../theories/current/multi-scene.md) · [Replay plan](plan.md) · [#3109](https://github.com/DenisSergeevitch/whales2human/pull/3109)

Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, The active space of sperm whale codas (2024). [S06 v2](https://doi.org/10.17632/msvscjgtfp.2), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). S06 vertical array, deployment 1, files 001 to 030, 13 April 2018. Derived peak offsets and background selections for independent mixtures. One reused date. No animal labels, raw audio or independent biological test.

Run from the root of this contribution. Tested with Python 3.13, NumPy 2.5.5, pandas 3.1.2, SciPy 1.18.1 and SoundFile 0.14.0. Set AUDIO to a directory with one WAV or lossless FLAC per listed stem. All 30 local FLAC files were checked as decoded, interleaved little-endian signed int32 samples with SoundFile against pcm.sha256. This pins the local inputs. Original WAV containers were not downloaded again.

~~~sh
python experiments/multi-scene/scene.py "$AUDIO"
~~~

Expect family totals of 9370, 9397, 9257 and 9372. The optional school generator is exercised by #3111.
