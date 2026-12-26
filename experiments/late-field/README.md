# Recompute the late-window table

[T-3409 report](../../theories/failed/late-field.md) · [Exploratory plan](plan.md) · [Expected output](summary.csv)

From the repository root, with a permitted local copy of [S130](../../SOURCES.md#s130-mauritius-sparring) in the working directory, run the following. The script accepts an input path. Keep the WAV out of Git. Python 3.14.3, NumPy 2.4.2 and SciPy 1.17.1 were used.

```sh
python3 -I experiments/late-field/replay.py 20230504_085315UTC_V12.wav
```

The program verifies the input digest before scoring. Standard output should match summary.csv. Standard error counts 931 peaks, zero lost at the file edges, 339 rejected for weak agreement and 171 between the two spatial gates. The remaining 421 peaks include 97 in the near-direction gate. Each line gives the average normalized channel agreement in [15,16) ms under two alignments, rank including ties and the best start in ms. The two labels same and different refer to receiver delays only. No animal identities enter the code.

The earlier local calculation used a squared sum of normalized channels. This replay explicitly averages the three pairwise products. The identity follows by expanding the squared sum of three unit vectors, subtracting three and dividing by six. Both computations reuse the recording, peak rule and choice of windows. This is a numerical cross-check.

## Access and boundaries

[CIANSCAPE audio directory](https://cian.lis-lab.fr/pub/CIANSCAPE/JASA_Physeter_VocalSparring/01_data/raw_audio/), 4 May 2023. See [S130](../../SOURCES.md#s130-mauritius-sparring) for full credit. We verified no separate redistribution grant for the media. This contribution includes original code and aggregate diagnostics only. It does not fetch files or require the researchers' click, identity or optical tables.

The background observations in the report reuse the three WAVs and nine video exports in [#3401's digest list](https://github.com/mussolene/whales2human/blob/11aadfcbe79aea03ce2602256ead9b1586e6fddc/experiments/turn-window/inputs.sha256), plus the Juan-Carlos Martinez [Dominica video](https://www.youtube.com/watch?v=RHSquCtlg8A) in study 70 only. See [#3401](https://github.com/DenisSergeevitch/whales2human/pull/3401) for the visual study and [#2717](../../theories/current/mauritius-optical-coverage.md) for coverage limits. Clip times are relative to the local exports. We do not distribute individual frame judgments or claim that this script reproduces the visual tracks or patch search. No new encounter is introduced.
