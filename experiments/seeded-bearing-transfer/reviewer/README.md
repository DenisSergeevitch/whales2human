# Independent replay

Run after the producer's replay has acquired pinned `source/`, `pins/selected.json`, `raw/` and full diagnostic `output/` in your own scratch `work/` (do not commit these files). This code is the independent reviewer's blind scorer and subsequent comparison adapters. Every locally derived detailed JSON and metadata list remains in temporary review scratch and is not included in the repository. Do not publish temporary derived candidate rows, event or alarm times, or local full-control measurement tables; only aggregate verification counts are committed. The native detector is the single pinned upstream function (Numba caching only disabled). No original audio is redistributed; the independent two-host check fetches the same two public NOAA files, verifies provider MD5 and length, reconstructs the arrays and removes those downloaded copies after decoding.

From the experiment directory, with producer work directory already prepared and pinned NumPy/SciPy/Numba/soundfile installed:

```sh
export WHALE_TRANSFER_WORK="$(cd work && pwd)" # replace work with your actual producer replay scratch
export WHALE_TRANSFER_REVIEW_DIR="$(mktemp -d)"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
python reviewer/manifest_months.py
python reviewer/verify_selected.py
python reviewer/independent.py BLE2019-705 AMAR705.20200209T031958Z
python reviewer/independent.py CHB2019-706 AMAR706.20200324T101634Z
python reviewer/compare.py > "$WHALE_TRANSFER_REVIEW_DIR/comparison.json"
python reviewer/full_controls.py > "$WHALE_TRANSFER_REVIEW_DIR/full-controls.txt"
```

Compare the readout counts with the committed `reviewer/comparison.json` (tolerance `1e-9` for contrasts and `1e-12` for candidate angles). All raw synthesis and row hashes matched in the tested software stack. Native raw metadata and floating-point reproducibility are not guarantees across alternate architectures; report actual differences. Full controls exits nonzero if any input SHA, geometry, gate or metrics differ.

Original private frozen scorer SHA256 `19b551e695958646ac1a184da9be3230b007a1fd0f9085e30d0ea6b6f4d4779f`. Portable copy differs only in import of `os` and resolution of two explicit environment paths. `manifest_months.py`, `compare.py` and `full_controls.py` similarly resolve environment paths; comparison adapter fixed list indexing after schema check, full controls adapter aligned min/max vs 5th/95th percentile. `verify_selected.py` combines independent earlier direct-object check and provider-list verification. See `REVIEW.md` for original counts, timing and limitations. No raw or event-level rows are committed.
