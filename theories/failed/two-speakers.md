# Two active speakers rarely gave the largest spatial dispersion

3 January 2027 · @ivanbaluta · exploratory instrument control · [frozen plan](../../experiments/two-speakers/plan.md) at b89df79b81

In one room, joint playback outranked both solo playbacks on **27.20%** of verified comparisons after weighting the six position pairs equally. The target was 60%. A single-channel spectral comparison scored 24.70%. Breaking interchannel timing scored **38.28%**. The proposed direction failed. A ranking among three matched signals is not detector accuracy.

[#5828](https://github.com/DenisSergeevitch/whales2human/pull/5828) showed how one monitored underwater speaker can yield two stable arrival patterns. This complementary positive control asks whether more spatial phase dispersion is sufficient to recognize a known mixture. It changes the measurement, medium and signal. It cannot estimate errors in [#5812](https://github.com/DenisSergeevitch/whales2human/pull/5812), identify a whale or establish a listener response.

## Which intervals contained both replays?

E. Ceolini, I. Kiselev and S.-C. Liu released [WHISPER SET 1 v2](https://zenodo.org/records/3688540) in 2020 ([paper](https://doi.org/10.1109/TASLP.2020.2989545)). Data under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This analysis aligns and transforms their signals and uses their position labels. All 27 two-speaker sets were recorded on 22 February 2019, in one room with about 0.2 s reverberation time. Each set has two reference playbacks and a later joint playback, with the same positions. The 54 solo files last 10 s, joint files 12.592-19.904 s despite a nominal 15 s. All have 16 channels at 24 kHz. Length would reveal the answer.

I matched the central eight seconds of each solo to the joint file on channel 0 and verified the timing on channel 1. The two fitted starts differed by 393-417 ms in accepted sets. Using equal file offsets would have compared different speech. Across 54 searches the median peak was 0.667 versus 0.053 with the next sample's reference. Samples 3 and 9 each lost one match (0.189 and 0.182, required 0.20), both in pair 12. All other global checks passed.

Of 725 nonoverlapping 250 ms intervals in the common spans, **229** passed. In each half both references had to match on the verification channel, beat their time-shifted controls, stay distinct and keep local timing. Failures overlap. Low similarity to a reference 457, unstable lag 403, inadequate margin over a shifted reference 391, low energy 104, similar references 41, clipping 0. All 25 retained sets supplied at least four intervals across six position pairs, above the 16-set and five-pair floors. The test uses separate microphones from those used for scoring. Coactivity is supported on this time scale. Neither sample-by-sample activity nor an independent electrical source log is available.

## What the score did

On each of three other four-microphone modules we measured variation in relative phase across short frames. Greater variation means a higher score. Each frequency has the same weight and each channel is centered and RMS-normalized. Alternatives were spectral entropy on one channel per module and the same phase measure after rolling the channels by different frame counts. Every comparison used the same three aligned slices. No parameters were learned. A win requires the mixture to beat both solos strictly. Average within each set, then over sets within each pair, then over pairs. Position codes follow info.csv.

| Pair | Sets | Intervals | Spatial | Spectrum | Shifted |
| --- | ---: | ---: | ---: | ---: | ---: |
| 01 | 4 | 30 | 31.53% | 23.19% | 22.92% |
| 02 | 2 | 24 | 12.50% | 18.75% | 37.50% |
| 03 | 5 | 49 | 22.37% | 20.04% | 30.86% |
| 12 | 7 | 64 | 24.48% | 29.87% | 33.55% |
| 13 | 1 | 9 | 66.67% | 33.33% | 77.78% |
| 23 | 6 | 53 | 5.68% | 23.03% | 27.06% |
| Equal pairs | 25 | 229 | 27.20% | 24.70% | 38.28% |

The raw win counts were 51, 58 and 76. Weighting reverses the spatial versus spectrum ordering. The only pair over 60% contains just sample 24. Leaving out one pair at a time gives 19.31-31.51% spatial, a margin of -3.67 to +6.47 percentage points over spectrum and -15.01 to -8.29 over the shifted control. Both planned margins were +10 points with positive signs after each deletion. One room, common speakers and reused material preclude treating these as independent trials or the deletion range as a population interval.

In sample 1 at mixture time 4.500 s the dispersion was 0.8133 against solos 0.7962 and 0.8502, a loss. At 2.000 s the mixture won with 0.7762 against 0.7256 and 0.7706. The shifted score is a control for specificity. Its higher rank frequency does not establish an advantage for asynchronous recording.

## Signal gaps and verification

After scoring, a second implementation found constant channels. The predeclared zero-magnitude convention was made explicit in code. This changed no decisions. For a post hoc check remove intervals with any 10 ms constant PCM run on any channel of any of the three slices. This flags 61 intervals. Another nine were lost when samples 14, 15 and 19 fell below four intervals each. The remaining 159 intervals in 22 sets across six pairs gave **25.86%, 24.23%, 39.80%** in the same order. This check cannot exclude all signal gaps, clock drift between modules or phase instability in weak frequency bins.

An independent PCM reader and correlation calculation agreed on all 81 CRCs, 54 alignments and all accepted windows. A phase Gram matrix calculation reproduced every ranking. Alternative Fourier arithmetic changed individual scores by up to 0.0142 on flagged intervals, with no changed wins. Outside them discrepancies were below 1e-12. With the same FFT and taper they were below 1e-12 throughout.

Joint playback always came last. Level normalization and phase-only scoring cannot remove all effects of speech spectra, source balance or recording conditions. Timing labels on module 5 do not guarantee comparable reception on every module. This is a negative test of one fixed score. It leaves open whether both individual replay signatures reach the scored modules.

## Replay

Use Python 3.12, NumPy 2.2.6 and SciPy 1.15.3. From the [v2 archive](https://zenodo.org/records/3688540) keep only info.csv and data/speech_separation/2speakers/sample_1 through sample_27 under INPUT_DIR, preserving original bytes. Each directory contains calib0.wav, calib1.wav and mixture.wav. The combined digest in [check.py](../../experiments/two-speakers/check.py) covers the 81 SHA-256 hex strings in that order, by numeric sample. No audio is bundled.

```sh
python -I experiments/two-speakers/check.py INPUT_DIR > coverage.json
python -I experiments/two-speakers/score.py INPUT_DIR > scores.json
```

The first command should return qualifying=25, pairs=6 and proceed=true. The second repeats that gate, then emits summary, coverage, trials (sample starts, flags, all three scores and wins) and sensitivity. Compare with the [per-set ledger](../../experiments/two-speakers/results.tsv). No threshold search or biological progress claim follows.
