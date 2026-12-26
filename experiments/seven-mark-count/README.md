# T-2922 · Can a dedicated one-or-more-than-one rule travel to earlier recordings?

[Result](../../theories/failed/seven-mark-count.md) · [First plan](plan.md) · [Code](check.py) · [Output](result.txt)

From the repository root with Python 3.11+, NumPy 2.3.5 and SciPy 1.17.0. SHA-256 checked on both local inputs [T-2167](../id-partitionrisk-decisions.csv) and [T-2172](../id-riskmono-decisions.csv).

```sh
python3 -I experiments/seven-mark-count/check.py
```

Expect S04 to 2005 rows: 8 false splits, 3 misses, 32 double hits, 1 higher-order hit, 82.9301 balanced accuracy in percent. Omission columns are in the printed model order. No audio reconstruction or manual labels needed.

[S04](../../SOURCES.md#s04-may-recordings), [S62R](../../SOURCES.md#s62r-remote-codas), [S07](../../SOURCES.md#s07-wham-clips), [S01](../../SOURCES.md#s01-dominica-dialogues) · @alitsvin produced the derived tables for #2167 and #2172 from Gubnitsky et al., CETI, DSWP and Haifa annotation teams (S04/S62R, original folder permissions unclear), Paradise et al. and DSWP (S07, CC BY 4.0), Sharma et al. (S01, repository terms unclear). Earlier component links by #2144. This reanalysis uses only stored measurements. No raw input redistributed.
