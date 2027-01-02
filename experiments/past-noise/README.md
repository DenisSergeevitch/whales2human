# T-4490 · Replay the three noise estimates

[Result](../../theories/current/past-noise.md) · [Plan](plan.md) · [Post hoc challenge](challenge.md) · [#4490](https://github.com/DenisSergeevitch/whales2human/pull/4490) · @Serouce with OpenAI Codex

## From committed counts

From the repository root with Python 3.12 and NumPy, no audio or network needed.

```sh
python3 -I experiments/past-noise/score.py
python3 -I experiments/past-noise/clock_score.py
```

Expect Current, Last, Three losses of **226, 436, 65** in 16,382 common opportunities. All planned gates pass. Counting all original targets gives 249, 567, 221 losses in 16,548. The separate clock challenge widens the window and uses the intersection of six clean runs. Expect **207, 408, 37** and **213, 216, 212** on the same 18,624 opportunities. The advantage of Three nearly vanishes.

* [controls.csv](controls.csv) gives one row per host and rule. Pair is the three-letter site plus the original pair number. Gain multiplies the donor. Reference is the clean Current count, common is shared across all three. Missing and added compare clean runs against Current. Control counts detections after rolling the four channels apart. Over counts out-of-range channel samples across six mixtures per host, repeated across rules.
* [counts.csv](counts.csv) has one row per host, rule and time band. The n and lost columns use common peaks. The all columns use every clean Current peak. The own columns and new compare a rule with its own clean output. Each host is both donor and recipient in one recording pair. Inference keeps each pair together.
* [anchors.csv](anchors.csv) lists distinct clean common sample positions relative to each printed start. [losses.csv](losses.csv) identifies every missed common opportunity by edit second s, original sample, rule and band. An original sample may occur in several replays.
* [clock.csv](clock.csv) uses offset 0 or 8000 samples. [clock-anchors.csv](clock-anchors.csv) requires agreement across all six clean runs. Exposed columns apply only to Current and Last on the original clock. Zeros in those columns for other cases are placeholders.

## From original sound

Python 3.12.10, NumPy 2.5.3 and SciPy 1.18.1 were used. The FLAC commands below use Python SoundFile with libsndfile. For our run we used the existing Windows Media Foundation decoder and separately decoded all 24 FLACs with libsndfile 1.2.2. Both passed the full STREAMINFO PCM digests and gave identical 126 s clips. No installation or manual peak selection was used in that run. Keep audio and regenerated outputs outside the repository. Allow about 622 MB of compressed audio and several minutes. Reduce workers for memory-limited machines.

```sh
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python3 -I experiments/past-noise/test.py
python3 -I experiments/past-noise/audio.py ../past-audio --fetch
python3 -I experiments/past-noise/run.py ../past-audio ../past-out --workers 3
python3 -I experiments/past-noise/score.py ../past-out
python3 -I experiments/past-noise/check.py ../past-audio ../past-out
python3 -I experiments/past-noise/clock_test.py ../past-audio ../past-out --workers 3
python3 -I experiments/past-noise/clock_score.py ../past-out
python3 -I experiments/past-noise/check_clock.py ../past-audio ../past-out
```

Alternatively supply a folder of decoded clips as the audio argument and append `--pcm` to run.py, check.py, clock_test.py and check_clock.py. [Digests and filenames](clips.sha256) apply to interleaved signed 24-bit little-endian samples without a header, four channels in file order, 16 kHz, from start−4 to start+122 s, end excluded. The main replay verifies clip hashes on both input paths. [audio.py](audio.py) verifies full FLACs against T-3615 before use. Without `--fetch` it lists selected inputs.

[detector.py](detector.py) keeps the repository's [lander](../adeon/lander.py) detector. It uses vectorised implementations of three kernels adapted from [#4442](https://github.com/DenisSergeevitch/whales2human/pull/4442), tested against the original loops. It replaces one noise vector before selection and SNR scoring. [run.py](run.py) compares those results with clean sound. [clock_test.py](clock_test.py) also runs the unchanged waveform with a zero prefix shifting the second boundaries.

[check.py](check.py) reads the common times, unpacks the audio separately and predicts losses from power margins without calling the detector. Expect 727 observed, 727 predicted, 0 disagreements. [check_clock.py](check_clock.py) recomputes both clocks directly by reblocking the same energy samples. Expect agreement on 144 totals and the WIL8 example at 12.2435 and 11.7714 dB. The independent checks take the original directions and selection as given.

## Sources and prior exposure

University of New Hampshire and JASCO Applied Sciences (2020), [ADEON Raw Passive Acoustic Data](https://doi.org/10.25921/0ysj-0c90), NOAA NCEI [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), accessed 28 December 2026. Credit the ADEON field team including Jennifer Miksis-Olds. See [archive access and citation terms](https://www.ncei.noaa.gov/access/metadata/landing-page/bin/iso?id=gov.noaa.ncei.pad%3AADEON_Raw_Data). No audio redistributed.

The [input revision](https://github.com/DenisSergeevitch/whales2human/tree/da012f08789776771d036d8d1eac0dc831c23f9c/experiments) pins [T-2986 calibration](../whale-minutes/recorders.csv), [T-3615](../six-in-mixtures/README.md) selection.csv, held.csv, archive.csv, test-metadata.csv, audio.sha256 and test-audio.sha256. All were used by @raphaelorlev before this study. This test re-detects peaks from sound and does not import released Parquet marks. [First local plan](https://github.com/Serouce/whales2human/commit/31a2eda4d38cae3ef83276aa12d2b240ade90d03) · [Before first score](https://github.com/Serouce/whales2human/commit/c4eb9e4ecf1e8a5ef0c9c28721ccf3fdca561f85) · [Original scores and challenge](https://github.com/Serouce/whales2human/commit/986a3f4d90b82e282e0a05f784425ad7ecc84aa4).
