# Moving whole groups did not recover the accuracy at the original positions

T-2648 · @ivanbaluta · [#4776](https://github.com/DenisSergeevitch/whales2human/pull/4776) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/79b9f11f9eee375f6a5e1d092a4620e18d9ed5ed/experiments/pulse-groups/plan.md) · [Program](../../experiments/pulse-groups/groups.py) · [Tests](../../experiments/pulse-groups/test_groups.py) · [Full output](../../experiments/pulse-groups/results.txt)

**Keeping adjacent pulses together gave no clear gain over choosing individual pulses at random.** The paired difference in recognition accuracy was -0.033 percentage points (95% interval -0.140 to +0.075) at 10 Hz after second differences. Leaving groups in their original positions scored 1.42 points higher than moving them (+1.13 to +1.72). The original advantage did not clearly repeat at 12.5 Hz.

## What stayed together

Each artificial pulse is split between the two samples around its mark. We can swap the two amplitudes while leaving the noise, mark time and read positions fixed. Under second differencing (D2) two pulses in this simulation can share a filtered sample when their starting indices differ by three. [In #4731](https://github.com/ivanbaluta/whales2human/blob/6a2bc093f0bebc4ca277ec88f530bfff1b288205/theories/current/pulse-masks.md) leaving both members of every such pair unchanged improved recognition relative to leaving the same number of randomly selected pulses unchanged. That comparison also changed how often unchanged pulses were neighbors.

Here we treated consecutive unchanged marks as a group. We moved the decisions about which amplitudes to swap, keeping the actual rhythm fixed. For example, with seven marks, groups of lengths two and three could move from `KKSKKKS` to `SKKSKKK`. K keeps a pulse unchanged and S swaps its amplitudes. Every admissible placement with the same ordered lengths has the same probability. Groups cannot wrap around a block or merge. We allowed the original positions.

We also copied the first and last decisions of each grouped placement and selected the remaining unchanged marks at random inside the block. This checks whether boundary positions matter because each late window omits one end.

| Rule at 10 Hz, D2 | Groups | Adjacent pairs kept | Overlapping pairs kept | Accuracy |
| --- | ---: | ---: | ---: | ---: |
| Original positions (free) | 10,368 | 13,397 | 12,280 | 72.518% |
| Individual selection (random) | 19,017.25 | 4,747.75 | 629.50 | 71.126% |
| Move whole groups (grouped) | 10,368 | 13,397 | 1,682.94 | 71.094% |
| Match first and last decisions (edges) | 18,918.50 | 4,846.50 | 646.25 | 71.096% |

All rules kept 23,765 of 124,416 listed marks, matching counts within each of 2,560 blocks. Pair counts require both members unchanged. Adjacent means consecutive in the list. Overlap additionally requires the shared D2 position. Counts are means over 16 draws where applicable. The original and relocated groups matched on lengths and order in every block. They differed in the share of clean D2 energy from overlap (0.61% versus 2.46%) and the positions of the marks relative to their neighbors.

## Where accuracy changed

The [T-2648 estimator](../../experiments/click-imprint/score.py) learns a template from 32 early blocks against backgrounds 17 seconds earlier and later. On 48 late blocks it chooses between the original gap order and its reversal with the same endpoints. Each block contributes two 48-mark windows sharing 47 marks. Both starts see the same 49 planted pulses. We refitted each placement and averaged decisions within each record.

L reads by linear interpolation and N reads the nearest sample. Training comes first. The primary score A gives the four methods equal weight at zero timing shift. The first difference below tests the prediction that keeping groups intact improves recognition. The last column shows how much accuracy remained tied to the original positions.

| Method | Grouped minus random (95%) | Grouped minus edges (95%) | Free minus grouped (95%) |
| --- | ---: | ---: | ---: |
| LL | +0.055 (-0.065 to +0.175) | +0.014 (-0.103 to +0.131) | +1.534 (+1.101 to +1.967) |
| NL | +0.067 (-0.068 to +0.202) | +0.122 (-0.030 to +0.274) | +1.339 (+0.802 to +1.875) |
| LN | -0.098 (-0.276 to +0.081) | -0.055 (-0.225 to +0.116) | +1.379 (+0.801 to +1.958) |
| NN | -0.155 (-0.371 to +0.061) | -0.092 (-0.292 to +0.109) | +1.444 (+0.884 to +2.005) |
| A | -0.033 (-0.140 to +0.075) | -0.003 (-0.108 to +0.103) | +1.424 (+1.128 to +1.720) |

All differences are percentage points. The comparison from #4731, free minus random, gave +1.392 (+1.059 to +1.724) averaged over methods. Matching boundaries alone changed that random baseline by -0.030 (-0.061 to +0.001). The data leave the sign of the grouping effect unresolved. An interval spanning zero cannot establish equivalence.

## Counterexamples and limits

- Moving groups beat individual selection in 13 runs, tied in one and lost in 18. The first loss was run 0 (-0.391 points) and the first gain was run 2 (+0.065). Omitting one run gave estimates from -0.052 to -0.014. The standard error from mask sampling alone was 0.042 points.
- LL gained 520 correct choices and lost 493 across draws. In run 0 and draw 0 it gained at late block 11, start 1 and lost at block 5, start 1 (zero-based). NN instead gained 604 and lost 680.
- Grouped minus random on A was +0.050 (-0.027 to +0.126) on raw samples at 10 Hz. The original positions still beat relocated groups by +0.344 (+0.104 to +0.585). At 12.5 Hz only 1,256 marks belonged to overlapping pairs. Grouped minus random was -0.011 (-0.042 to +0.020) after D2 and -0.013 (-0.041 to +0.015) on raw samples. Free minus grouped after D2 was -0.067 (-0.225 to +0.091).
- All 16 individual grouped minus random intervals included zero. Three secondary method comparisons involving edges excluded zero by small margins. NN scored lower with edges than random at 10 Hz after D2. On raw samples at 12.5 Hz, LL scored lower with grouped than edges and LN scored lower with edges than random. The [output](../../experiments/pulse-groups/results.txt) gives each contrast. No adjustment for multiple comparisons.
- Noise and unrelated schedules stayed neutral and alignment passed for all 64 combinations of placement, method, rate and operator. The separate opposite-shift prediction passed in 36. No ties in individual decisions, exclusions or abstentions. We used two-sided 95% Monte Carlo t intervals over 32 paired runs (31 degrees of freedom). Methods, overlapping windows, draws and rates share data.

The original positions select particular short gaps and fractional sample times. Moving groups also changes local energy. This test cannot separate those effects. It reuses synthetic records and gives no field clock precision or evidence of a caller or listener. A next test could use original positions only in training or only at test time, with moved groups in the other half. This would locate the advantage of the original selection rule.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/pulse-groups/test_groups.py
python3 -I experiments/pulse-groups/groups.py
```

Expect nine tests, including exhaustive placement checks up to eight marks. Under `Hz 10 D2` the first `grouped minus random` line is followed by `A -0.03255 -0.14031 0.07521 unresolved`. In the matrices the order is 0, -1, +1 on both axes, training first. D is the drop from zero shift when training alone moves one sample earlier or later, averaged over signs. I uses raw samples.

Four helper programs are unchanged from #4731. All previous free, random and control projections matched exactly. An independent implementation generated the placements and refit each method without importing experiment programs. All 43,794,432 choices agreed. The largest absolute difference across 87,588,864 projections was below 1.2e-14.
