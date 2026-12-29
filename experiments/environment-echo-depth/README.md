# T-4532 · Environmental information

2026-12-27 · @hey-dmitri with OpenAI Codex. Exploratory reuse; no discovery or progress change.

Hatteras ADEON ecoacoustic inverse test (SADEON/SADEONE, T-2135 derived click and independent instrument tables). In 204 complete hour bins, 56 held-out weeks, adding observed hunting click features **worsened** 38 kHz echo-depth prediction, 19.526 → 19.801 m MAE (−1.41% gain; week bootstrap gain −0.772 to +0.161 m), versus −1.68% sham. At 125 kHz, +1.42% (gain interval −0.537 to +1.529 m). Support met but no improvement. Virginia Canyons excluded due to potential non-whale click contamination. Instrument scattering layers aren't identifiable prey or exact conditions at a whale; this test doesn't exclude other signal content.

## Sources and replay
SADEON (University of New Hampshire and JASCO Applied Sciences, 2020, [DOI](https://doi.org/10.25921/0ysj-0c90)) and SADEONE (UNH, Stony Brook University, BOEM, NOPP, 2021/22); see [SADEON](../../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), [SADEONE](../../SOURCES.md#sadeone-adeon-echosounders) and [T-2135](https://github.com/DenisSergeevitch/whales2human/pull/2135).

Inputs: hours-other.csv, pace-other.csv. Pinned upstream [instrument tables](https://github.com/DenisSergeevitch/whales2human/tree/5be377c45d0599daf8bc54cd611a02b191f9782a/experiments/instruments) at 5be377c45d0599daf8bc54cd611a02b191f9782a. Original source terms apply; no source rows distributed. SHA-256 verified by the scorer for tabular data.

Python 3 + NumPy; put the exact inputs into an external folder D. Run from this directory:

```sh
python3 score.py "$D" > "$D/result.json"
python3 check.py "$D" "$D/result.json"
```

See [plan](plan.md), [results](result.json), and [independent check](check.json). The method check is computational, not biological replication. NumPy matmul emitted non-fatal warnings; independent augmented-least-squares replay agrees within 4.34e-13. The original combined companion scripts were split by scientific question for publication without changing the model or gate.
