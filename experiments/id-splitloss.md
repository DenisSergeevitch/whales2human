# Four reciprocal flags lost a close alternative before ranking

[Plan](id-splitloss-plan.md) · [Code](id_splitloss.py) · [Coverage](id-splitloss.csv) · [Flag outcomes](id-splitloss-flags.csv)

**94 of 98 reciprocal high flags kept every close alternative at both
ends.** Of the 29 with competition at either end, 27 were complete.
Seven of these 27 had separated paths under the full delay definition.
Missing lists and low exposure cannot explain those seven flags.

Of 5,270 clear trains, 2,563 lacked a decisive export at any receiver
in the site's table. No site-1 list was rejected for out-of-minute
marks. The [#3339](split-timing/score.txt) totals reproduce exactly:
695 potential edges, 183 missing timing lists, 39 more with insufficient
joint exposure and 473 scored. Among 1,194 endpoints with any close
alternative, 399 lost all, 23 dropped from multiple to one and 139 kept
multiple. These losses occur before ranking and limit the population
to which the high observed completeness applies.

| Retained options | Complete | Flags | Similar | Separated | Unresolved | Few receivers |
|---|---|---:|---:|---:|---:|---:|
| Either endpoint has multiple | Yes | 27 | 7 | 7 | 6 | 7 |
| Either endpoint has multiple | No | 2 | 1 | 1 | 0 | 0 |
| Both have one | Yes | 67 | 15 | 17 | 21 | 14 |
| Both have one | No | 2 | 0 | 1 | 1 | 0 |

Both partial competing flags lacked exposure on another edge on
December 6. The partial single-option flags on December 8 and 15
lacked exports. Omitting the anchor receiver in the delay comparison
left six similar and five separated among the 27 complete competing
flags, two unresolved and fourteen with too few receivers. The CSV
reports both definitions on identical flags, counting each unordered
pair once. A one-option focal train can have a multi-option partner,
so the two focal panels in [splitchoice](id-splitchoice-plan.md)
can overlap. The rows here are disjoint.

Completeness is conditional on the clear-train roster and IPI screen.
Absent exports do not show silence. Unobserved detections or shared
detector effects remain possible. Delay classes do not label animals.

## Replay

Follow [#3339 input credits](split-timing/README.md) for Jörg Rychen
et al.'s [S09 WhaleSonic](../SOURCES.md#s09-whalesonic), CC BY 4.0,
@gulldan's derived tables and @weals-theater's scoring modules.
The script verifies the four compressed inputs through anchor.py.
Use Python and NumPy from the repository root.

```sh
python3 -IB experiments/id_splitloss.py
```
