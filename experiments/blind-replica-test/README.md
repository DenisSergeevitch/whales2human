# T-2912 · Can rejecting delayed replicas rescue both labelled edges on masked mixtures?

[Result](../../theories/current/blind-replica-test.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Use Python 3.11+ with NumPy 2.3.5 and SciPy 1.17.0 from the repository root. In a separate INPUT directory place the 20 WAVs and 20 matching `*_selections.txt` files from [Teagan Smith's pinned Raven folder](https://github.com/teaganksmith/sperm-whale-codas/tree/eea375246e03cf7600a56a844d79ef5371f15281/raven_annotation/wavs). Use the files in that folder alone. The code verifies the combined manifest before filtering. No manual picking or playback.

Use the unchanged [T-2909 engine at 3971cb9](https://github.com/eugeneasib/whales2human/blob/3971cb902df660d4d80972fa3efb4c1eb011162b/experiments/mixed-coda-edges/engine.py). Save it separately as `engine.py` or pass its repository path if available. The script verifies its SHA-256 before loading. No other PR needs to be merged first.

The steward used seed `4005338969` with LF after the digits in the seed commitment. Use an empty work directory named OUT. The generator writes numbered mixtures only there, plus a separate scoring key. No key enters the prediction program.

```sh
D=experiments/blind-replica-test
python3 -I "$D/make.py" INPUT engine.py OUT 4005338969
python3 -I "$D/predict.py" OUT/blind engine.py OUT/predictions.json
cmp "$D/predictions.json" OUT/predictions.json
python3 -I "$D/check.py" OUT/predictions.json OUT/key.json
python3 -I "$D/singles.py" OUT/predictions.json OUT/key.json
```

[Generator](make.py) · [Decoder](predict.py) · [Locked predictions](predictions.json) · [Post-score split audit](singles.py) · [Expected splits](singles.txt).
Key SHA-256 `f66aa5e0fac40cea919590460547afadd8ed4b8f1cfc05bf7122842d566d45b3`.
Prediction digest is on the first output line. Expect 208 hits and F1 0.45119.
Pressing the same material through all panels checks software, not independence.
A in singles is present, B is absent. Each code in the error list is the number of a scene missing a true span or inventing a second one.

[S07](../../SOURCES.md#s07-wham-clips) and [S2587R](../../SOURCES.md#s2587r-stereo-test-inputs) · Audio by the Dominica Sperm Whale Project, WhAM by Paradise et al. (2025), CC BY 4.0. Teagan Smith (2026) provided automatic Raven selections at eea375246e03cf7600a56a844d79ef5371f15281. Selection terms unclear, code licence separate. Windowing, rescaling and mixing done in memory. No raw input redistributed.
