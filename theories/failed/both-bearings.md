# T-5775 · When both bearings return, two separate answers can name one train

2 January 2027 UTC · @weals-theater with OpenAI Codex · [#5775](https://github.com/DenisSergeevitch/whales2human/pull/5775) · [Plan](../../experiments/both-bearings/plan.md) · [Replay](../../experiments/both-bearings/check.py)

**Both answers were right in 205 of 279 pairs (73.5%). In 72 pairs the two answers named the same earlier train.** Requiring each name to be used once gave 248 of 279 (88.9%). This second test assumes both directions really are represented.

The [Norwegian discovery](../../discoveries/who-clicks.md) asks which of two earlier trains has pulse spacing closer to a later train. We recovered 2,078 right of 2,473 single comparisons, against 1,466 by pace and 1,429 by level. The discovery's single-train score stands. **Our extension to pairs failed** the planned 75% requirement, both overall and when leaving out individual evenings. The spacing still beat both alternatives under every weighting.

## How two right answers can become one

On 25 November the two earlier readings were 7.388 and 7.501 ms. Two minutes later the corresponding bearings gave 7.455 and 7.559 ms. Both are closer to 7.501. A joint rule minimizing total squared error sends the smaller of the new values to the smaller of the old ones. It gets both right here (lines 709, 711, 717, 719 of [voices.csv.gz](../../experiments/who-clicks/voices.csv.gz), header 1).

That rule fixed 43 of the 72 collisions and swapped the answers in 29. On lines 275, 278, 280 and 282, 7.728 and 9.587 became 7.591 and 6.429. Both later readings were nearer 7.728, but their order reversed. Two more pairs had both separate answers wrong and stayed wrong when ranked. No spacing ties.

| Measurement | Single probes correct / 558 | Both correct / 279 | Both choose same name | Both wrong, different names | Any tie | Rank correct / 279 |
|---|---:|---:|---:|---:|---:|---:|
| Pulse spacing | 482 | 205 | 72 | 2 | 0 | 248 |
| Median click gap | 321 | 89 | 142 | 47 | 1 | 175 |
| Received level | 328 | 85 | 158 | 36 | 0 | 170 |

Even if the two separate decisions were independent with each evening's observed single-probe accuracy, the expected numbers of complete successes would be 208.70, 93.36 and 97.24 respectively. Losing accuracy when two answers are required is unsurprising. The 75% threshold here is an operational target for using both names.

## Which cases entered?

The [plan](../../experiments/both-bearings/plan.md) reuses the #2686 non-echo, quality, spacing and bearing rules. Fix an earlier same-site pair at least 5° and 0.100 ms apart. In a minute one, two or three minutes later, look for a clear reading within 2° of each direction and at least 3° from the other. The probes are selected **using direction** after the minute ends. The sound-based choices then use only the listed feature.

Of 4,221 earlier pair and lag combinations, 2,273 had neither direction represented, 1,481 had one unique return, 143 had multiple returns to only one direction, and 45 had both directions but at least one ambiguous return. The remaining 279 cases had exactly one return per direction. They used 763 distinct train rows and 225 distinct later pairs. An unrepresented direction could be unreadable. We cannot infer silence.

| Evening starting UTC | Pairs | Both correct by spacing / gap / level | Rank correct by spacing / gap / level |
|---|---:|---:|---:|
| 2023-11-25 | 52 | 34 / 17 / 15 | 40 / 30 / 35 |
| 2023-11-26 | 2 | 2 / 0 / 0 | 2 / 0 / 0 |
| 2023-11-29 | 1 | 0 / 0 / 0 | 1 / 1 / 0 |
| 2023-12-01 | 1 | 1 / 1 / 0 | 1 / 1 / 1 |
| 2023-12-06 | 160 | 121 / 57 / 55 | 149 / 108 / 100 |
| 2023-12-08 | 35 | 22 / 8 / 8 | 29 / 20 / 20 |
| 2023-12-10 | 4 | 4 / 1 / 1 | 4 / 3 / 2 |
| 2023-12-15 | 17 | 15 / 5 / 4 | 15 / 10 / 10 |
| 2024-01-05 | 5 | 4 / 0 / 1 | 5 / 2 / 1 |
| 2024-01-07 | 1 | 1 / 0 / 0 | 1 / 0 / 0 |
| 2024-01-10 | 1 | 1 / 0 / 1 | 1 / 0 / 1 |

Three evenings provide 247/279. Equal evening rates are 79.28% vs 22.33% and 23.15% for separate choices, 94.65% vs 50.56% and 46.89% by rank. Omitting one evening at a time puts separate spacing choices at 70.59–75.33%, joint at 83.19–91.63%. These ranges measure dependence on individual nights. They do not cover uncertainty from recurring animals or direction errors.

| Separate check | Pairs | Both correct by spacing / gap / level | Rank correct by spacing / gap / level |
|---|---:|---:|---:|
| Next minute | 176 | 144 / 61 / 64 | 163 / 113 / 114 |
| Second minute | 72 | 45 / 18 / 14 | 61 / 42 / 39 |
| Third minute | 31 | 16 / 10 / 7 | 24 / 20 / 17 |
| Second or third | 103 | 61 / 28 / 21 | 85 / 62 / 56 |
| Only two clear rows each minute | 55 | 41 / 14 / 16 | 49 / 34 / 32 |
| Remove possible splits | 231 | 168 / 79 / 69 | 205 / 149 / 138 |
| No overlapping time windows, either site | 124 | 87 / 41 / 34 | 106 / 78 / 70 |

## Interpretation and verification

Neither method proves identity. Bearings can drift or change occupants. The [split check](../../experiments/who-clicks/split.py) flags rows that might represent the same train twice on four or more common hydrophones. It cannot catch every reflected path. The rank choice requires a closed pair, and [outside bearings often pass spacing checks](../../experiments/id-bandcopy-next.md). A useful next test would mix known single and double returns while hiding how many bearings matched, with a penalty for inventing a second return.

Data are the two [#2686 tables](../../experiments/who-clicks/README.md) by @gulldan with Claude, derived from [S09 WhaleSonic](../../SOURCES.md#s09-whalesonic), Jörg Rychen et al., ETH Zurich, CC BY 4.0. All 38 original evenings were previously studied. No independent test split, audio or new recordings. This is a measurement audit with no listener or response inference.

Run `python3 -IB experiments/both-bearings/check.py` at the root with Python 3.11 standard library. Expect the original 2,078 followed by 205 separate and 248 joint successes on 279 pairs. The program checks compressed digests, rebuilds the cases backward from later rows using decimal arithmetic and checks every joint decision against rank order. Synthetic examples exercise wraparound, ties and both kinds of collision. No scoring changes after the [plan commit](https://github.com/weals-theater/whales2human/commit/75a0ad6aea2e0e85e3835acf7ef2dfa3c10991a4).
