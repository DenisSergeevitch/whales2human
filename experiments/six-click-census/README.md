# T-2925 · One, two or three contributing files from six clicks without a caller template?

[Result](../../theories/failed/six-click-census.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Use Python 3.11+ with NumPy 2.3.5 and SciPy 1.17.0. From the repository root, put the 20 WAVs and 20 matching automatic selections from [Teagan Smith's pinned folder](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs) in INPUT. Save the [T-2909 engine](https://github.com/eugeneasib/whales2human/blob/3971cb902df660d4d80972fa3efb4c1eb011162b/experiments/mixed-coda-edges/engine.py) as engine.py. Programs verify it and the combined input manifest. No prior PR needs merging.

```sh
D=experiments/six-click-census
python3 -I "$D/make.py" INPUT engine.py OUT 880212430
python3 -I "$D/predict.py" INPUT engine.py OUT/blind OUT/predictions.json
cmp OUT/predictions.json "$D/predictions.json"
python3 -I "$D/check.py" OUT/predictions.json OUT/key.json
```

Use an empty OUT folder. [Generator](make.py) · [Predictor](predict.py) · [Locked answers](predictions.json). The seed commitment hashes the digits with a final LF. Output shows prediction and key SHA-256 followed by error IDs, tables with true rows and predicted columns, then omissions. Expect 111 vs 107 correct. The first answer column is the full rule, second the mean. No original sounds or generated mixtures are included.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · Dominica Sperm Whale Project audio, Paradise et al. (2025) WhAM, CC BY 4.0. Teagan Smith (2026) supplied the automatic marks at eea375246e03cf7600a56a844d79ef5371f15281. The repository licence covers code. No separate rights to redistribute the marks assumed. No raw input redistributed.
