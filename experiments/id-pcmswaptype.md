# Matching all four coda types removes the chronological advantage

[Plan e9b5a6cb5](id-pcmswaptype-plan.md) · [Support, scores and ties](id-pcmswaptype-cells.csv) · [Macro averages and omissions](id-pcmswaptype-summary.csv)

**Only 1+1+3 supports a common valid type across both names and
both dates.** In chronological tests on this type the verifier
tied duration on 5560/5727 and lost on 5560/5561. Type alone and
click count alone necessarily tie every strict assignment for
50% credit. These are expectations over reused draws.

| Earlier-only training, equal name pairs | Logit | Duration | Type | Count |
|---|---:|---:|---:|---:|
| Unrestricted |76.70%|61.58%|58.40%|50%|
| Equal click count |74.54%|58.38%|55.81%|50%|
| Equal count and type |69.65%|75.55%|50%|50%|
| Strict, mixed components excluded |43.00%|50.00%|50%|50%|

Both chronological comparisons use a February 3 reference. Equal
date-pair means are identical here. On February 7, 5560/5727 retains
440 equal-count draws and 96 strict draws. Both logit and duration
order every strict draw correctly. Both February 3 clips of 5727
are in mixed components, leaving zero strict draws after exclusion.

On February 17, 5560/5561 retains 17,045 equal-count draws but
only 1,639 strict draws, with 8.17% of original draw mass. Logits
correctly order 644 (39.29%). Duration earns 51.10%, tying in 97.80%.
Excluding mixed components leaves 100 strict draws, all sharing a
single February 17 clip of 5561. The model orders 43 correctly and
duration always ties. The counts do not represent independent trials.

## Separate retrospective fits

Training on all other dates, potentially including later observations,
retains seven strict cells across five date pairs and three name pairs
from ten original cells. Equal name-pair means give 81.56% logit and
56.68% duration. Equal date-pair means give 74.44% and 59.71%.
Excluding mixed components leaves three date pairs, all 5560/5561,
with 51.10% versus 55.83% under either weighting. There is no stable
advantage over duration. An independent comparison would need more
same-type examples of both labels on separate recording days.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). The labels
supply the two-by-two challenge. They cannot verify emitters. Use
pcmswap 20561ef46, #2221 [inputs at 72e6cb5dc](https://github.com/alitsvin/whales2human/blob/72e6cb5dc720b636fbfd242a615eecc3fb029f7b/experiments/id-runoffmask.md) and #2141 edges, #2144 anchors,
#2215 witnesses and #2218 shortlists under inputs. Python 3.11.6,
NumPy 2.4.6 and scikit-learn 1.7.2. The script rechecks every
unrestricted logit and duration credit against pcmswap. An independent
nested enumeration verifies strict chronological counts and wins.

```sh
export OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
python3 -IB experiments/id_pcmswaptype.py ../inputs ../research-id-runoff/experiments experiments/id-pcmswap-cells.csv
git diff --exit-code -- 'experiments/id-pcmswaptype-*.csv'
```
