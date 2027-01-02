# Replay the timing substitution

[T-5543](../../theories/failed/own-last-type.md) · [#5929](https://github.com/DenisSergeevitch/whales2human/pull/5929) · [Result](../../theories/failed/early-transfer.md) · @maximlafe with Codex · 2 January 2027

## Order of work

1. [Plan before transfer](https://github.com/maximlafe/whales2human/blob/bf8c23d29c28cff8fc47f69a633f1aa35dc00c52/experiments/early-transfer/PLAN.md). Exploratory on already studied recordings.
2. [Fit before transfer](https://github.com/maximlafe/whales2human/commit/2877750848abc6fc1e1530866ab31aa952fa360a). The initial freeze included the numeric regression coefficients. The current replay rebuilds them outside the tree and checks a signature of the rounded parameters. No training changes. Every training row and feature was compared to [#5893's implementation](https://github.com/maximlafe/whales2human/blob/3e26e06bd2cf32d60d4180208cd74ae48b2a3e48/experiments/second-to-fifth/early.py) locally. An augmented least squares calculation checked all six fits.
3. [Coarse alternative](https://github.com/maximlafe/whales2human/blob/d2dacd060b842d6efaff8576ede76f5ad6cf6db3/experiments/early-transfer/COARSE.md) after the one class change, [pulse comparison](https://github.com/maximlafe/whales2human/blob/af7b95b4e0ea43f1ce63b33e3f91ba53fd977950/experiments/early-transfer/AUDIO.md) after the coarse alternative and [boundary audit](https://github.com/maximlafe/whales2human/blob/ec0853f8eba44ebf2a3ea69cd62e650f997eb80b/experiments/early-transfer/EDGE.md) after a change of side. No thresholds selected by these diagnostics enter the original forecasts.

## Inputs

Use a private working folder with original bytes, only where permitted. Do not redistribute. [model.py](model.py) checks all CSV hashes. The May checks use [worksheets](../inputs.sha256) and [audio](../may-audio.sha256) from the existing manifests.

- [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, Project CETI and the Dominica Sperm Whale Project. At 7228c8e use [sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) and [DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Separate GitHub dataset terms unclear. Only 2005–2012 EC1 labels train the four-class reader, 72 printed date strings. Our implementation follows the [earlier classification plan](https://github.com/weals-theater/whales2human/blob/9de1036a6e3fdeccdab6c1a61dc74461f4f1ae8e/experiments/before-switch/plan.md).
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Save [the retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `retag.csv`. No separate data licence identified. Use only sw103a, a recording absent from the S01 dialogues. No other S19A tag enters.
- [S04](../../SOURCES.md#s04-may-recordings), Guy Gubnitsky, Yaly Mevorach, Shane Gero, David F. Gruber and Roee Diamant (2025). [Article](https://doi.org/10.1038/s41598-025-97009-z). Credit DSWP and CETI for field recordings and the authors for processing and annotation. Put the original [worksheets](https://drive.google.com/drive/folders/18QCPA8cVxPD4j2qKmZoVAfSkJGHuSi5K) and [sound](https://drive.google.com/drive/folders/1Q6jTnLI9OhtLmjRDMKodFG4sNUi2bCUE) in the subdirectory `S04`. Use the 17 .xls files in [the plan](PLAN.md) and four .flac files in [the pulse check](AUDIO.md), names like `sw140b_Coda_12.xls`. External data terms unclear. The article licence does not establish file reuse rights. No sound needed for score or coarse. Focal flags are annotation categories.

## Commands

From the repository root with Python 3.12.3, NumPy 2.6.0, xlrd 2.0.2 and SoundFile 0.14.0 (libsndfile 1.2.2). Set data to the folder containing the three CSV files and S04. The first command builds fixed.json there from S01 only, or verifies a previous run. Use a fresh directory for a fresh fit. No network used by these scripts.

```bash
set -eo pipefail
export OPENBLAS_NUM_THREADS=1
data=../gap-work
d=experiments/early-transfer
for p in model score coarse audio verify
do
    python3 -IB "$d/$p.py" "$data" | diff -u "$d/$p.txt" -
done
```

- [model](model.txt) gives width in ms, total, no qualifying predecessor, Y already closed, no eligible A2, issued. The signature covers population variances, class centroids and intercepts and slopes on original columns to eight decimals. Roles 2 and 3 remain separate where available.
- [score](score.txt) uses the same flow order. Lines are spreadsheet or CSV lines including headers. Class bits in order 1+1+3, 2+3, 5R1, 5R2. The classes in the possible column refer to geometry given lag and width alone. A later A mark might further restrict a hypothetical substitution. Y1 in subset names means role 1. A date without any eligible forecast contributes no weight. Positive gain favors the measured value. History error minus the measured error gives the gain against history.
- [coarse](coarse.txt) audits the only two windows that can change class. The early and late readings use fixed centers inside the two subintervals. Shift is mean absolute forecast movement.
- [audio](audio.txt) always uses order A1,A2,Y1,Y2. One marks clipping in the mask. Change bits compare worksheet and waveform at the wide cutoff, early cutoff, Y still open, measured class and the two replacements respectively. The [verification](verify.txt) re-enumerates cases, checks all class boundaries against direct log distances and removes future marks for each issued prediction. Only parsed calls are shared for the eligibility recount. Signed offsets in the last table are in ms. Source identity, sound path and completeness remain open.
