# Among 60 recordings, the one stereo file is consistent with one signal

@eugeneasib with OpenAI Codex · exploratory instrument audit · [Plan before scoring](https://github.com/eugeneasib/whales2human/blob/7e67dc248a73884cfc136bbe336d5434d846ed13/experiments/stereo-copy/plan.md) · [Program](audit.py) · [Output](result.txt) · [Independent checks](verify.py) · [Check output](verify.txt)

**All 27 May files and 32 CETI23 files are mono.** The remaining file, CETI22-027, has two channels. All 156 test marks favored the same one-sample offset as the 249 test background windows. Treat each of the 60 files as providing one supported view for this channel audit. File counts do not establish independent encounters. The result concerns the specific pinned releases.

The [earlier audit](../id-bandnull-remote.md) found a one-sample delay throughout CETI22-027. Its [nearby pulse comparison](../id-bandstereo-remote.md) used an alignment assessed on the same recording. Here we counted the entire two-source inventory and estimated a short linear filter on a background subset before testing later pulses and background. No additional stereo file was available to test transfer of that result.

**The joint control prediction abstains.** I included channel 2 of the first S06 file as a negative control and overlooked a [published warning in T-1218](../vertical-line-checks.md) that it was empty. The independent check found exactly zero nonzero samples there. All 17 training, 37 background test and 40 high-energy windows for that pair failed the energy requirement. I retained the abstention and added a separate channel 1–3 comparison *after* scoring. This comparison does not count towards the decision.

## What a background filter predicts

Fit a 21-tap filter to background in the first third of the common recording and apply it unchanged to the last two thirds. Residuals below are median squared error divided by target energy per 10 ms window, in percent. “Local” multiplies the fixed prediction by a least-squares scalar fitted on that same test window, so it measures similarity of shape only. Agreement is the percentage of pulse windows whose strongest normalized lag in ±10 samples matches the most common background test lag. [All cut and scoring rules](plan.md#before-comparison).

| Two channels or views | Train / test background / test pulses | Fixed background | Fixed pulses | Local background | Local pulses | Lag agreement |
|---|---:|---:|---:|---:|---:|---:|
| CETI22-027 | 107 / 249 / 156 | 20.47 | 0.68 | 0.036 | 0.085 | 100% |
| May tags 15 and 19 | 52 / 102 / 89 | 0.060 | 239.24 | 0.031 | 78.07 | 7.87% |
| May tags 16 and 21 | 39 / 73 / 51 | 0.023 | 894.36 | 0.012 | 98.83 | 3.92% |
| S06 channels 1 and 5 | 17 / 37 / 40 | 100.19 | 98.79 | 94.90 | 57.60 | 32.50% |
| S06 channels 1 and 3, exploratory | 17 / 37 / 40 | 95.95 | 124.93 | 57.56 | 31.93 | 42.50% |

For the stereo file, target Track 1 is best reconstructed using the following sample of MixL, so Track 1 leads by one sample at 96 kHz. A fixed gain failed on background. The local shape threshold of 1% residual energy on both tests and 95% lag agreement passed. Independent calibration and routing documents would be needed to distinguish a derived mix from another closely aligned input. Neither the names nor this correlation prove the hardware arrangement.

The separate May views in [T-187](../third-pulse-views.md) show why high background similarity alone is insufficient. They align only approximately. Our cuts use all later first-tag marks including potential misses on the other tag. We did not align each waveform independently or identify a direct path. Several most frequent lags reached our search boundary. The much wider propagation delays on a physical array fall outside the intent of this short-filter screen. S06 high-energy times may include recording artifacts. They are not identified calls.

All eight constructed copies passed the shape and lag screen. Fixed filters passed on the four constant-gain copies and failed on the four with changing gain, including the two quantized examples. Offsets were −2 samples for gain-only copies and −3 for the filtered copies. These controls illustrate the consequence of varying gain. They cannot estimate error rates for arbitrary unobserved equipment.

## Reproduction

Make an external directory D for the files below, using their original basenames. The inventory uses the 60 pairs in the first three linked manifests. The fourth adds two synchronized May files and sheets only for controls. The same 60 files supplied single-channel data in the masking experiment. No raw files, individual marks or signal cuts are redistributed.

- [S04](../../SOURCES.md#s04-may-recordings), Gubnitsky, Mevorach, Gero, Gruber and Diamant (2025), DSWP, Project CETI, Haifa annotators and field crews. [Worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) and [FLACs](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) from 20 and 23 May 2018, S04 in [inputs.sha256](../inputs.sha256) and [may-audio.sha256](../may-audio.sha256).
- [S62R](../../SOURCES.md#s62r-remote-codas), Project CETI, DSWP and the University of Haifa team, CETI22 and CETI23 [WAVs](https://drive.google.com/drive/folders/1RIA6S_0DYRkJsUUiu6bs8XOVEV4TL_Ha) and [sheets](https://drive.google.com/drive/folders/1NJU28rnhKiCd9mpvk9QwfXN3_TN_geH9) as Remote in [paired-opening.sha256](../paired-opening.sha256). The extra May pairs use [third-pulse-views.sha256](../third-pulse-views.sha256). No separate license identified for either set of Drive folders. All annotations read with [T-1132's reader](../s04_biff.py).
- [S06](../../SOURCES.md#s06-depth-and-posture), Ellen Jacobs, Shane Gero, Chloe Malinka, Pernille Tønnesen, Kristian Beedholm, Stacy DeRuiter and Peter Teglberg Madsen, [The active space of sperm whale codas](https://doi.org/10.1242/jeb.246442), [2024 data v2](https://doi.org/10.17632/msvscjgtfp.2), CC BY 4.0. The first [pinned](../vertical.sha256) WAV from the 13 April 2018 array, reused for aggregate residuals and nonzero counts. One minute of one deployment.

Use Python 3.12 and a POSIX shell in the repository root. The following retrieves the array file separately.

```sh
set -eu
: "${D:?point D to May and Remote inputs}"
d=$(mktemp -d)
p=experiments/stereo-copy
f=$(awk 'NR==1{print $2}' experiments/vertical.sha256)
curl -fsSL https://elsevier.digitalcommonsdata.com/public-files/datasets/msvscjgtfp/files/c3c1955b-c25f-4a7a-825a-575ae3d59c2f/file_downloaded -o "$d/$f"
python3 -m venv "$d/env"
"$d/env/bin/python" -m pip install numpy==2.3.5 soundfile==0.13.1
"$d/env/bin/python" -I "$p/audit.py" "$D" "$d" > "$d/out"
"$d/env/bin/python" -I "$p/verify.py" "$D" "$d" > "$d/check"
diff -u "$p/result.txt" "$d/out"
diff -u "$p/verify.txt" "$d/check"
```

Codex implemented the audit and counted channels separately using FLAC STREAMINFO and Python's WAV reader. The second implementation solved an augmented least-squares system for CETI22-027, then checked the lag and residuals with explicit index matrices. It reproduced the inventory, all four stereo medians and all 405 test lags. Further receiver work needs documented microphone routing and physically separated recordings with independent timing.
