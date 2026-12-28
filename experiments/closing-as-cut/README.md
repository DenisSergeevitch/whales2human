# T-2902 · Can a warning of the last two clicks locate the exact end?

[Result](../../theories/failed/closing-as-cut.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

From the repository root with Python 3.11+, download the [pinned S01 dialogue CSV](https://raw.githubusercontent.com/Project-CETI/sw-combinatoriality/7228c8eed2cc27ddd23b74c51aeccec9d762389e/data/sperm-whale-dialogues.csv) separately. The W01 loader verifies SHA-256 against the manifest.

```sh
python3 -I experiments/closing-as-cut/check.py INPUT/sperm-whale-dialogues.csv
```

Expect 43 vs 79 hits, then 46 vs 78 with masking. Row numbers start at 2. The test reuses the opening and duplicate filter in [closing.py](../closing.py).

[S01](../../SOURCES.md#s01-dominica-dialogues) · Sharma et al. (2024), Project CETI. Gero and the Dominica Sperm Whale Project collected and annotated the records. The identical Zenodo file is listed CC BY 4.0, separate repository table terms unclear. No raw input redistributed.
