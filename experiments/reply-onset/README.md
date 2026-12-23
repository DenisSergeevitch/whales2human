# Replay T02 selective opening match

[Evidence](../../theories/failed/reply-onset.md) · [Frozen rule](plan.md)
· @Oyshoboy with Codex (design, implementation, scoring and separate recount).

Use [S19A](../../SOURCES.md#s19a-retagged-deployment), Maor Assayag,
Shane Gero, Orr Paradise and Roee Diamant (2026), [Exploring statistical
relations between coda sequences of Dominica sperm whale pairs](https://doi.org/10.1080/09524622.2026.2684665).
Dominica Sperm Whale Project field data, authors’ retagged table.
Repository Apache 2.0, dataset terms unclear. No data bundled.
The script checks SHA-256
`17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856`.
No manual decisions. From repository root with Python 3.12.8, NumPy 2.0.1
and SciPy 1.18.0 run

```sh
D=$(mktemp -d)
curl -fsSL https://raw.githubusercontent.com/MaorAssayag/coda-sequences-relations-and-prediction/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv -o "$D/input.csv"
python3 -I experiments/reply-onset/score.py "$D/input.csv" --details > "$D/results"
grep -v '^case' "$D/results"
python3 -I experiments/reply-onset/check.py "$D/input.csv" "$D/results"
python3 -I experiments/reply-onset/score.py "$D/input.csv" --wearer
python3 -I experiments/reply-onset/score.py "$D/input.csv" --complete
```

Expect means .22927732 .22311279 .22150210 and checker counts 308 143 136.
Case columns give tag, A row, older and latest B rows, response rows or dash,
label, cue, three probabilities and three error flags in history, cue,
rotation order. CSV header is row 1. The separate decimal calculation
checks histories, cues, response rows, odds updates and gain from printed
probabilities. It does not repeat eligibility selection or model fitting.

Times use 0.1 microsecond ticks, without assuming this physical precision.
Reconstruct clicks from TsTo and ICI columns. For the 54-click B row only
40 gaps exist. Use Duration for its end and available marks for collisions.
Use the last start within REC as the administrative follow-up boundary.
Cyclic shifts use scored rows only. Training uses other dates' eligible
rows with equal window weights. The later six S01 dates and sw103a were
left out throughout. These are the [development dates](../README.md#which-recordings-count).
