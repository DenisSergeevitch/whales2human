# The chronological assignment gain depends on one mixed-component comparison

[Plan d5e8b8d44](id-pcmswap-plan.md) · [Cells, supports and ties](id-pcmswap-cells.csv) · [Two weightings and omissions](id-pcmswap-summary.csv)

**Only two date pairs support pre-reference training.** Both start
February 3. The 5560/5727 comparison beats duration but loses every
eligible February 3 quartet when mixed original components are excluded.
The 5560/5561 comparison falls below duration even before exclusions.
No pair of dates shares both 5130 and another label.

| Dates in February | Supplied names | Logit credit | Duration credit | Without mixed components, logit / duration |
|---|---|---:|---:|---:|
| 3 and 7 |5560 / 5727|100%|68.40%|No support|
| 3 and 17 |5560 / 5561|53.41%|54.75%|50.43% / 55.27%|
| Equal mean | |76.70%|61.58%|50.43% / 55.27%|

For 5560/5727 there are 40 eligible component pairs on the first
date and 25 on the second. Both February 3 clips of 5727 come from
mixed components. For 5560/5561 support drops from 427 and 47 pairs
to 42 and 33. These combinations reuse clips. The table gives
expected credit for one draw per cell. Ties receive half credit.
The duration comparison tied in 50.4% and 45.4% of original draws.

## What the exchange controls

Supply one clip per name on each date, requiring distinct original
components within a day. Compare the sum of the two matching #2221
verifier logits with the crossed sum. Each reference and query
occurs once on both sides, cancelling any additive score preference.
Duration uses negative absolute difference in first-to-last detected
sample span. Names construct the challenge and score it. Neither date
enters training. The chronological model uses 127 earlier crops.
This closed two-choice task cannot establish anonymous retrieval or
absence detection.

Holding both dates out but allowing all other dates, including future
ones, gives ten cells over eight date pairs and four name pairs.
Equal name-pair means are 87.70% versus 69.17% duration. Equal
date-pair means are 85.54% versus 75.55%. Without mixed components
only seven cells over three name pairs remain, with 83.46% versus
78.44% by name pair and 78.74% versus 77.78% by date pair.
Excluding January 23 from those cells reverses the gain to −0.76
percentage points under both weightings. There is no stable advantage
over duration. A future check needs two common labels in separate
recordings across several independently corroborated dates.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). No independent
source or recipient attribution. Python 3.11.6, NumPy 2.4.6 and
scikit-learn 1.7.2. Use #2221 [inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and #2141 edges, #2144
anchors, #2215 witnesses and #2218 shortlist decisions under inputs.
The script checks cancellation after subtracting row and column means.
Nested enumeration of original components and their clips independently
reproduces all chronological credits within 1e-12.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmswap.py ../inputs ../research-id-runoff/experiments
git diff --exit-code -- 'experiments/id-pcmswap-*.csv'
```
