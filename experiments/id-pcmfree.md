# An unfitted pulse profile loses its advantage on two of three clean date pairs

[Plan 52ba1da9f](id-pcmfree-plan.md) · [Counts and scores](id-pcmfree-cells.csv) · [Averages, date and name omissions](id-pcmfree-summary.csv)

**Eight date pairs can be compared without earlier training data.**
Requiring the same valid type on all four clips leaves five pairs.
Removing mixed original components as well leaves three, all 5560
versus 5561 on 1+1+3. Average profile credit is 59.96% versus
55.83% for duration. The gain fails the planned date omissions.

| Same type, no mixed components | Quartets | Cosine credit | Duration credit |
|---|---:|---:|---:|
| January 23 to February 3 |320|60.63%|65.00%|
| January 23 to February 17 |80|76.25%|52.50%|
| February 3 to February 17 |100|43.00%|50.00%|

All February 17 comparisons here reuse one 5561 clip. Holding out
January 23 leaves 43% and holding out February 17 leaves 60.63%,
both below duration. Removing either name leaves no strict comparison.
Different original audio components need not be independent.

## Coverage before matching

| Test clips | Date pairs / name pairs | Equal names, cosine / duration | Equal dates, cosine / duration |
|---|---:|---:|---:|
| All |8 / 4|88.23% / 69.17%|86.11% / 75.55%|
| Same click count |8 / 4|87.90% / 66.67%|85.70% / 72.15%|
| Same valid type |5 / 3|87.42% / 56.68%|81.83% / 59.71%|
| No mixed components |7 / 3|83.75% / 78.44%|79.11% / 77.78%|
| Also same count |5 / 3|84.93% / 73.03%|72.87% / 65.74%|
| Also same valid type |3 / 1|59.96% / 55.83%|59.96% / 55.83%|

With mixed components retained all four same-type cells involving
5727 score 100%. Omitting that name leaves 62.27% versus 53.09%.
No 5130 comparison has another common name on both dates.

## Interpretation and replay

The single fixed similarity is the cosine between individually
mean-centered 30-bin [autocorrelation profiles](id-pulse.md) in
the 2–5 ms band. The two correct similarities are summed and compared
with the crossed sum, with half credit for ties. Confirmed support
and all control scores match pcmswaptype. Dot products of differences
independently recover 194, 61 and 43 correct strict assignments.
The descriptor can reflect echoes and channel conditions. The
[earlier band check](id-pulse.md) also found similar performance
at longer lags. The catalogue supplies the closed two-name challenge.
Neither physical authorship nor inter-pulse mechanism is established.
A new test would need independent recordings with both labels on
the same type across several dates.

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Python 3.11.6,
NumPy 2.4.6, #2141 edges, #2144 anchors, #1754 local features and
pcmswaptype 760339547 cells for support and baseline verification only.

```sh
python3 -IB experiments/id_pcmfree.py ../inputs experiments/id-pcmswaptype-cells.csv
git diff --exit-code -- 'experiments/id-pcmfree-*.csv'
```
