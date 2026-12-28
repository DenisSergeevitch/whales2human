# Equal block weights leave the shortfall intact

[Plan](balance-plan.md) · [Results](balance.csv) · [Source and credits](plan.md)

On 232 tracks in 104 blocks, joint retrieval issued 22 correct and 14 wrong picks. Hiding the reference produced 50 substitutes. Equal block weighting moves precision from 61.1% to 62.0%, coverage from 15.5% to 16.0% and substitutions from 21.6% to 21.2%.

Even with exactly one rival, only 18/28 picks were correct and 34/165 queries accepted the sole rival after removal. With more rivals these counts were 4/8 and 16/67. Two blocks contribute to both strata. Only four deployments contribute to the latter, so this comparison cannot isolate the effect of rival count.

Across 12 single deployment omissions, pooled equal-block precision spans 53.8–72.6%, coverage 14.6–19.3% and substitutions 13.4–28.6%. Neither ocean passes all targets under either weighting or any within-ocean omission. The Atlantic has just two deployments. Leaving one out gives 33.3% or 77.1% equal-block precision. The roster uses whole-track pace and the reference is track continuity. Shared recordings limit generalization to new encounters.

Replay with Python 3 on the pinned #3412 table. Counts are unweighted. Omission numbers index sorted (ocean, deployment) within the panel.

```sh
python3 -IB experiments/ipi-rivals/balance.py full-tracks.tsv > experiments/ipi-rivals/balance.csv
```
