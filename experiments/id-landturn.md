# Later BLE lists cover four test dates

[Plan](id-landturn-plan.md) · [Code](id_landturn.py) · [Daily counts](id-landturn.csv)

From November 5 onward the [same roster rules](id-landroster-plan.md) yield **30 test pairs on four dates**. November 5 and 6 supply 15 and 10 tests. November 10 and 11 supply two and three. November 12 contributes a single training link without an alternative. November 8 and 9 have covered minutes without links. The four dates fall short of the [five-date criterion](id-landbeam-plan.md) for a standalone test.

| Group set | Total | No timing edge | Edge but ambiguous | Unique both ways |
|---|---:|---:|---:|---:|
| AMAR384 | 481 | 144 | 223 | 114 |
| AMAR705 | 555 | 204 | 237 | 114 |
| AMAR705 alternatives in tests | 130 | 43 | 67 | 20 |

An edge to a candidate with multiple partners counts as ambiguous. Of 114 mutually unique links, 110 have at least two AMAR705 candidates. Taking the first eligible query per recording pair leaves 30 distinct files on each side. Of 130 alternatives, 110 lack a unique timing partner. The timing labels and directions reuse detections and cannot establish individual identity.

## Separation and replay

The early and later periods cover 426 and 147 complete minutes from 142 and 49 recordings per instrument. Among minutes with links these counts are 233 and 71 minutes from 114 and 32 recordings per instrument. No corrected minute intervals overlap across periods and no recording stamp repeats across periods on either recorder. No linked later file spans two corrected dates. This checks timestamps and file keys only. Both samples reuse the BLE deployments and upstream processing from [#3139](id-bandnull-approach.md). Daily minutes match [its coverage](id-bandnull-approach.csv).

Follow the [early replay and data credits](id-landroster.md#replay) for [SADEON](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive), including the early JSON. Then run

```sh
python3 -B experiments/id_landturn.py "$INPUTS"
```

The script reads the early JSON and writes only the later local intermediate `turn.json` in that directory, plus the daily CSV beside the script. Its JSON SHA-256 here was `cbce16e7164b0169431c9a2c152483bf52cd6b94eb894cead94cf78066ee8504`. Rebuilding with the default early period in memory reproduced the original early JSON byte for byte.
