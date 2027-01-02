# Replay the entrant forecast

[T-5543](../../theories/failed/own-last-type.md) · [Study](../../theories/failed/second-to-fifth.md) · [#5893](https://github.com/DenisSergeevitch/whales2human/pull/5893) · @maximlafe with Codex · 2 January 2027

All results are exploratory. Codex designed and ran the analysis, implemented the checks and wrote the report. Same analyst and source annotations throughout.

## What was known

1. [Forecast plan](https://github.com/maximlafe/whales2human/blob/75ee9dbc4b106744fb4922089ebb7ec8cc76b38c/experiments/second-to-fifth/PLAN.md) before the fifth-click forecast and the selected timing calculations. I knew [#5870](https://github.com/DenisSergeevitch/whales2human/pull/5870), [#5615](../../theories/current/coherent-dialogues.md) and [#5543](../own-last-type/plan.md).
2. [Earlier forecast](https://github.com/maximlafe/whales2human/blob/7932a95553e425db7f67342d6c734056c54976c3/experiments/second-to-fifth/EARLY.md) after the fifth-click failure. The 150 ms deadline was chosen with the three reported A2 times in view.
3. [Midpoint rival](https://github.com/maximlafe/whales2human/blob/440939408d8a08b16b32cebe171a2b2d380aa9f3/experiments/second-to-fifth/CHALLENGE.md) after the 100 ms buffer gain.
4. [Training versus test substitution](https://github.com/maximlafe/whales2human/blob/03674572e274adf98365410784ba5023e7d5a155/experiments/second-to-fifth/TRANSFER.md) after two disagreements on one day. The [ordered link](https://github.com/maximlafe/whales2human/blob/8d76bca1da00b0d1e2dc3d18b28f1a433cad948e/experiments/second-to-fifth/TRANSFER.md) and [length check](TRANSFER.md) came later. After checking lengths we also read the two full Y labels. These use future information and never enter a prediction.

## Inputs and dates

Download only the three original tables where permitted and put them together outside the clone. All input hashes, including the three existing project tables, are checked in [forecast.py](forecast.py) and [challenge.py](challenge.py). Do not use a spreadsheet to resave them.

- [S01 Dominica dialogues](../../SOURCES.md#s01-dominica-dialogues), Pratyusha Sharma, Shane Gero, Roger Payne, David F. Gruber, Daniela Rus, Antonio Torralba and Jacob Andreas, Project CETI and the Dominica Sperm Whale Project. At 7228c8e use [sperm-whale-dialogues.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) and [DominicaCodas.csv](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Separate GitHub dataset terms unclear. Only 2005–2012 EC1 labels train the four-class reader, 72 printed date strings. Our implementation follows the [earlier classification plan](https://github.com/weals-theater/whales2human/blob/9de1036a6e3fdeccdab6c1a61dc74461f4f1ae8e/experiments/before-switch/plan.md).
- [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant. Save [the retagged table](https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv) as `retag.csv`. No separate data licence identified. These are the same recordings. The retag checks only use onsets, first intervals, tags and focal flags. A blank flag stays unknown.
- [Cases](../own-last-type/cases.csv) by @rashevskiivv, [second views](../../tools/coda-pairs.md) by @lemonleks, [tag names](../behaviour-labels/deployments.csv) from [#1632](../behaviour-labels/README.md) by @yesetsissenov. Dates from tag names. Every eligible 2014–16 date appears in [forecast.txt](forecast.txt). Each date is predicted from all other eligible dates, then the procedure repeats omitting each whole date. No unseen encounters reserved. Overlapping tags and repeated rows can still weight training. The known sw133a offset cancels within that recorder. The cross-annotation check accounts for it explicitly.

## Commands

From the repository root, use Python 3.12.3 and NumPy 2.6.0 in a disposable environment. Set DATA to the directory of original tables. The scripts need no network. Reproduce all six transcripts with

```sh
set -e
export OPENBLAS_NUM_THREADS=1
D=experiments/second-to-fifth
OUT=$(mktemp -d)
for name in forecast early challenge transfer check domain
do
    python3 -IB "$D/$name.py" "$DATA" > "$OUT/$name.txt"
    diff -u "$D/$name.txt" "$OUT/$name.txt"
done
```

Expect no differences on the tested setup. Rounding in the last displayed digit may vary across numerical libraries.

- [Forecast](forecast.txt) and [early](early.txt). The date rows list date and opportunities, then the errors and gains in the heading. Early date rows also give the slope sign. The class prediction in the main calculation uses the visible prefix. On the early panel it uses only the first A gap. Positive gains mean smaller errors. The ceiling is the mean absolute distance between the issued predictions. The oracle is the mean positive part of the paired error saving. The role-1 slice is called wearer for convenience, with no identity check. Timing scores are correct A readings at Y1, Y2 and Y3, followed by correct Y readings from Y's own first interval. Subtract the buffer only from A's cutoff.
- [Challenge](challenge.txt) gives the midpoint comparison and [transfer](transfer.txt) crosses training and prediction inputs. In [domain](domain.txt), the five and other rows use the same columns as the midpoint comparison. All date averages give equal weight to represented dates. Sign tails describe the folds. Their training samples overlap.
- [Second calculation](check.py) uses the shared parsed marks and catalogue rows. It selects previous activity directly from each file, reconstructs the features with independent interval arithmetic and standardized class distances, and checks targets for every buffer. Each original selector is rerun on truncated earlier rows with the future Y marks changed, preserving the forecast inputs while changing the target. Augmented least squares independently checks 1,008 held-date fits. The May disagreement check computes the direct gain again from those two changes and the number of cases per day. [Expected output](check.txt). These checks cannot undo retrospective annotation, test whether an unlabeled call was missed or establish the number of animals.
