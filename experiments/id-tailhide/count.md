# The roster clears the numerical screen only with proxy labels

[Plan](count-plan.md) · [Counts](count.txt) · [T-2858 evidence](../../theories/current/tag-names.md)

Among 24 tags on 12 dates, four lack nonzero Focal votes in [S19A](../../SOURCES.md#s19a-retagged-deployment). The other 20 each have one distinct voting ID, with no tied or zero modes. All 20 appear in [S1645B](../../SOURCES.md#s1645b-dominica-sighting-records) dive photographs. Repeated votes can encode the same catalogue decision.

| Stage | Tags / dates | One clock | Two clocks |
|---|---:|---:|---:|
| All deployments | 24 / 12 | 17 / 9 | 7 / 3 |
| Proxy with ≥3 tail bouts | 18 / 12 | 13 / 9 | 5 / 3 |
| Proxy and ≥1 rival each with ≥3 bouts | 16 / 10 | 11 / 7 | 5 / 3 |
| Any two such candidates ignoring votes | 21 / 10 | 14 / 7 | 7 / 3 |

Clock columns group dates by the alternatives allowed in [second.py](../tag-names/second.py). The workbook does not identify a camera per shot. Printed bouts may include the same lift photographed on different clocks, as T-2858 documented. Counts ignore clock feasibility, wear and the holdout split.

**No prospective score.** The 16 eligible proxies do not supply the required eight independently confirmed attachments on five dates. The deployment table gives wear intervals without a named attachment field. S19A supplies catalogue roles and the photographic roster supplies sightings used by the proposed predictor. T-2858 documents a co-diving adult fitting a calf's tag. Independent deployment records linking each tag to a verified individual, separate from the fitted dive images, are needed to establish support.

Run from repository root with Python 3 and openpyxl. The script checks the inputs and verifies the bout counts against the earlier grouping function.

```sh
python3 -IB experiments/id-tailhide/count.py photo.xlsx retagged.csv > experiments/id-tailhide/count.txt
```
