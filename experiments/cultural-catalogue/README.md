# T-4531 · Cultural transmission

2026-12-27 · @hey-dmitri with OpenAI Codex. Exploratory reuse; no discovery or progress change.

S01 S01 historical selected catalogue. 1,504 named eligible rows / 99 caller-days. Only 5 eligible focal-years on 3 years and 2 units with 11 newly catalogued type targets after history/comparison requirements. Global clan prior → blended same-unit prior log loss 2.2814 → 2.2372 nats (1.94% gain; gain interval −0.151 to +0.250). Other-unit decoy 2.2653. Under-supported. Earlier catalogue presence not equivalent to actual acquisition or hearing. Need repeated confirmed contact/time, named caller coverage across seasons.

## Sources and replay
S01 Project CETI / Dominica Sperm Whale Project. Sharma et al., 2024, [Contextual and combinatorial structure in sperm whale vocalisations](https://doi.org/10.1038/s41467-024-47221-8). Exact catalogue [DominicaCodas.csv at 7228c8e](https://github.com/Project-CETI/sw-combinatoriality/blob/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/DominicaCodas.csv). Data remain with original archive.

Inputs: DominicaCodas.csv. Original source terms apply; no source rows distributed. SHA-256 verified by the scorer for tabular data.

Python 3 + NumPy; put the exact inputs into an external folder D. Run from this directory:

```sh
python3 score.py "$D" > "$D/result.json"
python3 check.py "$D" "$D/result.json"
```

See [plan](plan.md), [results](result.json), and [independent check](check.json). The method check is computational, not biological replication. The original combined companion scripts were split by scientific question for publication without changing the model or gate.
