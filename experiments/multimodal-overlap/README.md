# T-4530 · Multimodal communication

2026-12-27 · @hey-dmitri with OpenAI Codex. Exploratory reuse; no discovery or progress change.

35 audiovisually annotated windows from T-3401 (Dominica upload and Mauritius S130); 29 have complete visual features, 26 projected overlap and three nonoverlap. Matching identical A/B prior-motion labels yields 16 D pairs, 1 M pair, rank-fraction 56.25% and 0% (equal-group 28.125%, shuffle p=.68); same at 25 and 80 ms peak spacing. Under-supported, only two camera groups, unvalidated projection labels and no physical-contact ground truth. Seek synchronized visual event annotations (contact, threat, nursing, approach) separate from audio selection.

## Sources and replay
[T-3401](https://github.com/DenisSergeevitch/whales2human/pull/3401) annotations ([Juan-Carlos Martinez Dominica upload](https://www.youtube.com/watch?v=RHSquCtlg8A) (filming date and latency unverified; terms unclear) and [S130 Mauritius audiovisual diarization](https://arxiv.org/abs/2609.12593), Lara Berkenbaum, Hervé Glotin, François Sarano, Walter M. X. Zimmer, Véronique Sarano, Olivier Adam and Pascale Giraudet; field/video teams Longitude 181, Un Océan De Vie and Label Bleu Productions); see [S3401D](../../SOURCES.md#s3401d-dominica-surface-video) and [S130](../../SOURCES.md#s130-mauritius-sparring).

Inputs: anchors.csv. Pinned upstream [turn-window table](https://github.com/DenisSergeevitch/whales2human/tree/5be377c45d0599daf8bc54cd611a02b191f9782a/experiments/turn-window) at 5be377c45d0599daf8bc54cd611a02b191f9782a. Original source terms apply; no source rows distributed. SHA-256 verified by the scorer for tabular data.

Python 3 + NumPy; put the exact inputs into an external folder D. Run from this directory:

```sh
python3 score.py "$D" > "$D/result.json"
python3 check.py "$D" "$D/result.json"
```

See [plan](plan.md), [results](result.json), and [independent check](check.json). The method check is computational, not biological replication. The original combined companion scripts were split by scientific question for publication without changing the model or gate.
