# T-3871: Replay the S09 next-click phase forecast

[Result](../../theories/current/s09-click-phase-forecast.md) · [Frozen plan](plan.md), commit `22cedec293f22ddfce5bf3be7469afc52861104e` · [PR #3871](https://github.com/DenisSergeevitch/whales2human/pull/3871) · @hey-dmitri with OpenAI Codex.

No sound download, no raw click trains redistributed. Inputs are the four derived tables in upstream already, from T-2686 (credit @gulldan), [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), archive: Rychen et al., ETH Zurich, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Use original inputs from upstream commit `f017944801e886ce85b791d781ba0bb95876771e`; check [checksums](inputs.sha256).

| File | Git blob |
|---|---|
| voices.csv.gz | dbb821927644c7638fd52527e1ef38337896d21c |
| delays.csv.gz | ceee0328e2bf43faf061d6db8a3a75e8696d4db7 |
| decisive-A.csv.gz | fefb485d21be32cee4c1a861667a7e7093494938 |
| decisive-B.csv.gz | 558d556017299a17f1a86241f616d6b1043c50d4 |

From the repository root with Python 3 and NumPy (recorded version in result.json), extract those four files outside the checkout:

```sh
E=experiments/s09-click-phase-forecast
D=$(mktemp -d)
ROOT=$(pwd)
for f in voices delays decisive-A decisive-B; do
  git show f017944801e886ce85b791d781ba0bb95876771e:experiments/who-clicks/"$f".csv.gz > "$D/$f.csv.gz"
done
(cd "$D" && sha256sum -c "$ROOT/$E/inputs.sha256")
python3 -I "$E/score.py" "$D" > "$D/result.json"
python3 -I "$E/recount.py" "$D" "$D/result.json"
```

Expect primary 105 anchors, 40 pair-minutes, 5 nights; 223.841964 → 228.547828 ms; gain −4.705864 ms; verdict UNDER_SUPPORTED. Receiver-reversed, time-reversed, stricter detector and shuffle controls are in [result.json](result.json). [recount.json](recount.json) enumerates independently with scalar bisect, checks each night's anchor count and reproduces the two forecasts with augmented least squares, no shared scorer. Max night loss discrepancy 4.32e-12 ms. Small numerical differences across BLAS versions are expected; no manual labels or threshold changes.

The eligibility flow is conditional on the retrospective T-2686 train extraction; the decisive table was selected for source assignment, not a random sample of click timing. No absent detection is interpreted as absence of clicking, and no direct-path emission ordering or receiver movement is established.
