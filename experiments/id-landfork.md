# Several competing delays often continue

[Plan](id-landfork-plan.md) · [Code](id_landfork.py) · [Daily counts](id-landfork.csv)

**44 of 60 queries with at least two evaluable alternatives had multiple continuations.** Of these 44, 41 had two and three had three. All 16 remaining fully evaluable queries had exactly one. The next 30 seconds therefore frequently sustain ambiguity. Shared clicks, reflected paths or duplicate directions could account for these cases. No count of distinct animals follows.

The first qualifying AMAR384 group per file pair yielded 71 queries on eight dates, each with a distinct recording on each side. All 145 candidate links were frozen before reading later clicks, each at its own early median delay. Of 129 with at least six later marks per side, 110 had six ordered matches within ±15 ms, versus three after shifting AMAR705 by +10 s and zero at −10 s. All three shifted passes were on October 28. Removing any one date left at least 66 original passes against at most three in either control. These are correlated hypotheses sharing a query.

| Evaluable alternatives | Queries | No continuation | One | Multiple |
|---|---:|---:|---:|---:|
| None | 5 | 5 | 0 | 0 |
| One | 6 | 3 | 3 | 0 |
| Two or more | 60 | 0 | 16 | 44 |
| Total | 71 | 8 | 19 | 44 |

In three of the 19 single continuations, the competitor had insufficient detections. In the CSV, `hits`, `plus` and `minus` count hypotheses passing the six-match test. Their suffixes count queries. The ordered one-to-one condition applies separately to each hypothesis. Different hypotheses can use the same AMAR384 clicks.

## Replay

Follow [#3139 input instructions and credits](id-bandnull-approach.md#reproduction) for the four pinned [ADEON tables](../SOURCES.md#sadeon-adeon-4-channel-bottom-lander-acoustic-archive). With Python 3.11, DuckDB 1.2.2 and NumPy 2.3.5 run

```sh
python3 -B experiments/id_landfork.py "$INPUTS"
```

The script writes daily counts beside itself and a local intermediate `fork.json` in the input directory. Its SHA-256 here was `452b313076c4aea445a39e56df2345b0715eba8deab730823da11c44af947db4`. The intermediate stores early counts, later series lengths and match counts per alternative. A separate local dynamic program maximizing ordered match count over both prefixes reproduced all 580 counts (early, late and two controls for each hypothesis) on the same assigned marks.
