# Reproduce the paired change-of-role check

[T-5765](https://github.com/DenisSergeevitch/whales2human/pull/5765) ·
@weals-theater with OpenAI Codex · [Result](../../theories/failed/turn-boundaries.md) ·
[Plan](plan.md) at [ae1e904](https://github.com/weals-theater/whales2human/commit/ae1e90460ce39bfb70af8b544b9f21d206083233). No scoring changes.

This follows the openly posted [#5595 benchmark](https://github.com/rashevskiivv/whales2human/blob/5c16abb9025a93bdb0839e6cba872cdc9db8e045/experiments/next-caller-form/plan.md)
by @rashevskiivv. The new test uses the same central call for the next
and the preceding change. It does not rerun the AUC models or rely on
merging the parent PR.

### Inputs

Gero and the Dominica Sperm Whale Project collected and originally
annotated the calls. Sharma, Gero and team curated the data.
[Sharma et al. 2024](https://doi.org/10.1038/s41467-024-47221-8), Project
CETI, [S01](../../SOURCES.md#s01-dominica-dialogues) for roles, time and
rhythm flags; [Assayag et al. 2026](https://doi.org/10.1080/09524622.2026.2684665)
[S19A](../../SOURCES.md#s19a-retagged-deployment) for Bout on the same
recordings. No new acoustic sample. All 13 dates have been used.
S01 article CC BY 4.0, no separate data-file licences assumed.
Keep the inputs outside the repository. Links only.

The guard uses @lemonleks [S3092L](../../SOURCES.md#s3092l-cross-tag-links),
@egbred [shared marks](../shared-click/README.md), @sergey-nechaev
[S5064R](../../SOURCES.md#s5064r-s19a-repair-list) and the
[S01 warnings](../../SOURCES.md#s01-dominica-dialogues).
[score.py](score.py) pins all six digests. Both readers verify the
external files before analysis. They extract only the literal integers
in the rhythm list, without unpickling.

### Commands

Python 3.12.16 standard library from the repository root. The CSV files
keep their original bytes. No manual matching.

```sh
D=$(mktemp -d)
a=https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data
b=https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset
curl -fsSL "$a/sperm-whale-dialogues.csv" -o "$D/dialogues.csv"
curl -fsSL "$a/rhythms.p" -o "$D/rhythms.p"
curl -fsSL "$b/dswp-2014-2016-retagged-maor-2025.csv" -o "$D/S19A.csv"
p=experiments/turn-boundaries
python3 -IB "$p/score.py" "$D" | diff -u "$p/result.txt" -
python3 -IB "$p/check.py" "$D" | diff -u "$p/recount.txt" -
```

Expected empty diffs. [score.py](score.py) compares neighboring labels
with exact rational times and weights. [check.py](check.py) rebuilds the
central calls independently with decimal times, identifies starts and ends
of runs, and sums every high–low pair with weight 1/group size. This
equals the planned weighted difference because each high call appears
once per low call and vice versa. It checks the primary and available
panels, including all contributing date deletions. Only one date carries
weight in each joined block here so omitting that day also checks the
joined deletion. The guard uses the first reader only.

Of 3,840 rows, 3,621 have a successor, 2,250 of them are in rhythm 2,
and 563 pass the long cutoff 1.27406955 s. Of the 563, 60 have no
predecessor, six cross a conversation boundary, and two have a tied
start. Among the remaining 495, 48 overlap only the predecessor, 147
only the successor, one both, leaving 299. The guard excludes a further
119 triples without bridging them. Empty stretches do not establish
silence. Dates without weight, examples and pooled comparisons are in
[result.txt](result.txt).
