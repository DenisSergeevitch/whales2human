# The slot contrast survives single-channel matching

After stereo subtraction, channel 2 alone matched the stereo **47-placement recovery gap** between external endings from the same and other annotated slots. It recovered nine fewer additions in each slot. Channel 1 gave a gap of 41. The two-channel comparison had the largest gain in the gap with equal block weights, particularly in the small disjoint panel.

[Plan](id-bandnull-monoimp-plan.md) · [Code](id-bandnull-monoimp.py) · [Thresholds, counts, blocks and omissions](id-bandnull-monoimp.csv) · [Equal-block rates and omissions](id-bandnull-monoimp-rates.csv)

## Only the final comparison changes

Use the [#3236 paired external donors](id-bandcopy-impostor.md) and [#3235 scorer](https://github.com/SeiOkami/whales2human/blob/b33a42156bdf05bd0047870badb58dbfbb1ac8fe/experiments/recheck-s07-nuisance-terminal/score.py). Both channels still determine centers, template construction, mixture scaling, donor selection and nuisance subtraction. For each single-channel search, normalize the corresponding template channel again and compute its cosine with candidate windows on that channel. Search the same centers. For each method, channel and search separately, take the ceiling 95th percentile order statistic of unchanged window maxima outside the current block among all 101 backgrounds. Recovery requires strict exceedance and localization within 60 frames. Replaying stereo matched every parent threshold and paired decision.

| Final comparison | Unchanged alerts / 101 | Paired before → after, same / other | Greedy before → after, same / other |
|---|---:|---:|---:|
| Stereo | 6 → 5 | 37 / 9 → 72 / 25 | 5 / 2 → 18 / 6 |
| Channel 1 | 6 → 6 | 38 / 7 → 67 / 26 | 5 / 0 → 15 / 6 |
| Channel 2 | 5 → 6 | 34 / 6 → 63 / 16 | 5 / 0 → 12 / 4 |

There are 288 near placements per slot on 72 paired backgrounds and 56 on 14 greedy backgrounds. On the 72 unchanged backgrounds alerts were 2 → 3, 1 → 3 and 1 → 4 respectively. Distant offsets gave 112 / 32, 121 / 53 and 100 / 46 recoveries per 288 before and after, with 7, 8 and 7 alerts per 101. Subtraction does not reach these offsets.

## Change in the same-minus-other recovery gap

Percentage points with equal weights for five nonempty blocks. Parent selection and thresholds stay fixed when dropping a block from scoring.

| Comparison | Paired | Omit one | Greedy | Omit one |
|---|---:|---:|---:|---:|
| Stereo | +11.55 | +8.18 to +14.16 | +27.92 | +16.15 to +39.58 |
| Channel 1 | +4.33 | +1.24 to +5.75 | +9.58 | −0.52 to +16.67 |
| Channel 2 | +9.99 | +6.24 to +11.50 | +15.00 | 0 to +23.44 |

The contrast is present with either single-channel score on the full panel. Its increase after subtraction is less stable under component disjointness. Thresholds differ across channels, so the comparison includes recalibration. The four offsets reuse each background. All data come from one sw061b deployment on March 2, 2015. The annotated slot and waveform path remain linked. No independent tag transfer, source attribution or natural collision rate follows.

## Replay

Use Python 3.11, NumPy and SciPy with the [parent inputs and manifest](id-bandcopy-impostor.md). Credit Paradise et al. and DSWP for S07 WhAM (CC BY 4.0), Assayag et al. for S19A and @SeiOkami for the external scorer. Supply its exact file outside Git. The wrapper verifies the parent digest, redirects its CSV writes to memory and reuses its selected injections. Counts in the original panel concern background alerts only. Columns before_same and after_same and their other-slot counterparts are recoveries. Columns ending in alerts ignore location.

```sh
OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 python3 -IB experiments/id-bandnull-monoimp.py ../inputs /path/to/score.py experiments/id-bandcopy-impostor.py
git diff --exit-code -- experiments/id-bandnull-monoimp*.csv
```
