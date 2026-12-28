# Odd and even assignments agree more than expected only on some panels

[Plan e24dd60c8](id-pcmfreesplit-plan.md) · [Cell frequencies](id-pcmfreesplit-cells.csv) · [Weighted summaries and omissions](id-pcmfreesplit-summary.csv) · [Unmixed outcome counts](id-pcmfreesplit-check.txt)

**Agreement is sensitive to which marks remain.** On the three
unmixed 5560/5561 date pairs, both halves gave the same decision
60.29% of the time versus 53.74% expected under independence.
After limiting the analysis to marks with clear background cuts
in pcmfreebackground, agreement was 44.44% versus 51.27% expected.
Each retained list was split afresh. Filtering changes membership,
parity and quartet support together.

| Equal date-pair means | Issued / expected | Wrong / withheld, all draws | Precision | Whole-profile precision at equal volume |
|---|---:|---:|---:|---:|
| All marks |81.48% / 76.36%|10.47% / 18.52%|87.15%|86.84%|
| All marks, unmixed |60.29% / 53.74%|17.13% / 39.71%|71.60%|64.20%|
| Background-screened marks |80.73% / 76.32%|11.45% / 19.27%|85.81%|85.59%|
| Screened, unmixed |44.44% / 51.27%|10.78% / 55.56%|75.75%|69.00%|

With mixed components retained, equal weighting of name pairs gives
91.68% precision versus 91.62% at matched volume on all marks.
Excluding February 17 reverses the advantage to 92.87% versus
93.34%. Removing 5560/5561 leaves essentially zero excess agreement.
No stable advantage passed the planned checks.

## Unmixed comparisons

| Dates | All-mark correct / wrong / withheld | Agreement / expected | Screened correct / wrong / withheld | Agreement / expected |
|---|---:|---:|---:|---:|
| Jan 23 to Feb 3 |116 / 62 / 142|55.63% / 51.33%|30 / 6 / 24|60% / 55.28%|
| Jan 23 to Feb 17 |49 / 8 / 23|71.25% / 61.81%|3 / 1 / 16|20% / 50%|
| Feb 3 to Feb 17 |32 / 22 / 46|54% / 48.08%|27 / 13 / 35|53.33% / 48.53%|

Each half independently supplies a 2–5 ms autocorrelation profile
for each clip, using disjoint 441-sample cuts. Whole-list scores
reproduce the previous strict results. For a fixed name and date pair,
expected agreement is the product of the two success rates plus
the product of the two error rates. Only matching nonzero decisions
issue. The control selects the same draw mass by absolute full
assignment margin. Rates average masses before dividing. Raw counts
above reuse clips. All February 17 comparisons share a single 5561
clip in these unmixed panels. Disjoint cuts still share conditions,
and repeated errors need not imply a common physical caller.

## Replay

S07 boat recordings joined to S01 catalogue labels, credit Paradise
et al., DSWP and Sharma et al. [Sources](../SOURCES.md). Python
3.11.6 with NumPy 2.4.6. Use #2141 edges, #2144 anchors, the 362
mono WAVs under S07, pcmfree 20798006e and pcmfreebackground
122889ec8. The script checks expectation via sign moments and
independently enumerates the joint outcomes in unmixed cells.

```sh
python3 -IB experiments/id_pcmfreesplit.py ../inputs experiments/id-pcmfree-cells.csv experiments | cmp - experiments/id-pcmfreesplit-check.txt
git diff --exit-code -- 'experiments/id-pcmfreesplit-*.csv'
```
