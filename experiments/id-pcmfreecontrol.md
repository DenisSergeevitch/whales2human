# The 2–5 ms advantage over adjacent lags changes sign across dates

[Plan 219b6e57b](id-pcmfreecontrol-plan.md) · [Paired cells](id-pcmfreecontrol-cells.csv) · [Averages and omissions](id-pcmfreecontrol-summary.csv) · [Checks](id-pcmfreecontrol-results.txt)

**No stable specificity for 2–5 ms.** Across seven strict same-type
comparisons on five date pairs, equal weighting of date pairs gives
81.83% for the original band and 81.88% at 5–8 ms. Equal weighting
of the three name pairs gives 87.42% and 86.43%. Both bands are
strong on comparisons involving 5727, including 100% in both on
February 3–7. All supported quartets use 1+1+3.

## Excluding mixed components

Only 5560/5561 remains. The average advantage of 9.19 percentage
points comes from January 23 to February 17. Both other comparisons
favor the adjacent band. All February 17 draws share one 5561 clip.

| Dates in 2005 | Quartets | 2–5 ms | 5–8 ms | Duration |
|---|---:|---:|---:|---:|
| January 23 to February 3 |320|60.63%|65.31%|65.00%|
| January 23 to February 17 |80|76.25%|35.00%|52.50%|
| February 3 to February 17 |100|43.00%|52.00%|50.00%|
| Equal mean | |59.96%|50.77%|55.83%|

These are expected credits over overlapping draws, each comparing
the sum of two correct cosine similarities with the crossed sum.
Each date supplies two clips from different original #2141 components.
The catalogue supplies the diagnostic identities. This cannot identify
the physical source of a peak or validate a caller assignment.

## Audio and replay

Rebuilt profiles from all 1,275 marks across 231 clips after verifying
the #1519 digest of 362 S07 WAVs. The largest absolute deviation from
#1754's 30 original bins was 1.67e-16. All ten supported original
credits reproduced within 1e-12 before the control was scored.
The adjacent band uses identical 441-sample windows, absolute
energy-normalized autocorrelation, averaging, bin maxima and centered
cosines. Lag 352 still leaves 89 overlapping samples. Longer lags
have less overlap and may capture multiples of shorter delays.
The earlier [#1399 band check](id-pulse.md#exploratory-follow-ups-after-the-primary-report)
used supervised classification with timing. This comparison uses
the unfitted quartet score. Dot products of profile differences
independently reproduce 209, 28 and 52 adjacent-band wins after
excluding mixed components.

Credit Paradise et al., DSWP and Sharma et al. for S07 and S01
[Sources](../SOURCES.md). Python 3.11.6 with NumPy 2.4.6. Use
pcmfree 20798006e, #2141 edges, #2144 anchors, #1754 local features
and the 362 WAVs in the S07 folder under inputs.

```sh
python3 -IB experiments/id_pcmfreecontrol.py ../inputs experiments/id-pcmfree-cells.csv | cmp - experiments/id-pcmfreecontrol-results.txt
git diff --exit-code -- 'experiments/id-pcmfreecontrol-*.csv'
```
