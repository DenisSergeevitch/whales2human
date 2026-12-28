# T-2909 · Can stereo templates recover both spans in overlapping click sequences?

[Result](../../theories/failed/mixed-coda-edges.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Use Python 3.11+ with NumPy 2.3.5 and SciPy 1.17.0 from the repository root. In a separate INPUT directory place the 20 WAVs and 20 matching `*_selections.txt` files from [Teagan Smith's pinned Raven folder](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs). Use the files in that folder alone. The code verifies the combined manifest before filtering. No manual picking or playback.

```sh
python3 -I experiments/mixed-coda-edges/check.py INPUT
```

[Engine](engine.py) · Expect 14 files, 91 pairs and 10 vs 11 joint hits in interruptions. Pair flags follow lexical combinations of the printed files. A single matched peak can serve only one planted center.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · Audio by the Dominica Sperm Whale Project, WhAM by Paradise et al. (2025), CC BY 4.0. Teagan Smith (2026) provided automatic Raven selections at eea375246e03cf7600a56a844d79ef5371f15281. Selection terms unclear, code licence separate. Windowing, rescaling and mixing done in memory. No raw input redistributed.
