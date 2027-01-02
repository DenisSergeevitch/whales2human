# T-2910 · Does one sample of channel skew hurt grouping before peaks disappear?

[Result](../../theories/failed/clock-or-masking.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Use Python 3.11+ with NumPy 2.3.5 and SciPy 1.17.0 from the repository root. In a separate INPUT directory place the 20 WAVs and 20 matching `*_selections.txt` files from [Teagan Smith's pinned Raven folder](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs). Use the files in that folder alone. The code verifies the combined manifest before filtering. No manual picking or playback.

Use the unchanged [T-2909 engine at 3971cb9](https://github.com/eugeneasib/whales2human/blob/3971cb902df660d4d80972fa3efb4c1eb011162b/experiments/mixed-coda-edges/engine.py). Save it separately as `engine.py` or pass its repository path if available. The script verifies its SHA-256 before loading. No other PR needs to be merged first.

```sh
python3 -I experiments/clock-or-masking/check.py INPUT engine.py
```

Expect 91 pairs with 1,209 planted centers. Stereo clean, skew1 and echo1440 give 43, 48 and 3 labelled hits respectively. Skew and echo suffixes are samples. F1 is computed over 182 planted spans and all proposals.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · Audio by the Dominica Sperm Whale Project, WhAM by Paradise et al. (2025), CC BY 4.0. Teagan Smith (2026) provided automatic Raven selections at eea375246e03cf7600a56a844d79ef5371f15281. Selection terms unclear, code licence separate. Windowing, rescaling and mixing done in memory. No raw input redistributed.
