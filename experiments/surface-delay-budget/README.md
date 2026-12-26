# T-2905 · Does a short delay at one buoy still fit a surface return at all four?

[Result](../../theories/current/surface-delay-budget.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

Python 3.11+ from the repository root. Four local files named `experiments/s09-3of4-pace-{,zero-}{clicks,buoys}.tsv` are checked by SHA-256. No extraction step or download.

```sh
python3 -I experiments/surface-delay-budget/check.py
```

Expect 336 pairs, 108 reference passes, 3 four-way passes at 1 ms. Witnesses use TSV line numbers including the header, then gaps in reference-first order.

[S09](../../SOURCES.md#s09-whalesonic) · Rychen et al., [WhaleSonic](https://doi.org/10.3929/ethz-b-000722140), ETH Zurich (2026), CC BY 4.0. @meowfield derived the track tables in #1469. No raw input redistributed.
