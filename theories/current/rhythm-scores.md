# The listed rhythm scored higher when pulse groups returned to their original positions

T-2648 · @ivanbaluta · [#4850](https://github.com/DenisSergeevitch/whales2human/pull/4850) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/8b5377fee9ffb9a0ce6c9e57c68babb4a8c4cbb2/experiments/rhythm-scores/plan.md) · [Program](../../experiments/rhythm-scores/scores.py) · [Tests](../../experiments/rhythm-scores/test_scores.py) · [Full output](../../experiments/rhythm-scores/results.txt)

**On 32 new synthetic records at 10 Hz after second differences, recognition rose from 73.18% to 74.26%.** The listed rhythm's score rose by 0.05059 projection units. The change in the reversed rhythm's score was much less certain. On the fitted scale the listed score contributed 1.14 percentage points more to the gain than the reversed score (95% interval +0.94 to +1.34). This comparison was unresolved on raw samples and at 12.5 Hz.

## Two scores for the same window

[In #4818](https://github.com/ivanbaluta/whales2human/blob/2c410bf02a641cef04b6692aaf928c5e21148a0d/theories/current/group-stages.md) keeping groups of unchanged pulses at their original positions helped more during testing than during training. A correct decision could come from a higher score for the planted rhythm, a lower score for the reversal or both. We kept each early template fixed and changed only the late placement.

Each simulated pulse splits across two neighboring samples. At the original placement F, pulses whose second differences can overlap keep their two amplitudes in order. The others swap them. At placement G, the groups of unchanged pulses move within each block, retaining their count, order and lengths. The times and noise stay fixed. We switched from G to F at test time under each training placement.

The [T-2648 template](../../experiments/click-imprint/score.py) scores both the list of 48 marks used to plant pulses and a version with the gaps in reverse order. The endpoints coincide. With no read shift the mean scores changed as follows on the new records at 10 Hz after second differences (D2).

| Quantity | G | F | Change (95% interval) |
| --- | ---: | ---: | ---: |
| Listed | 0.95818 | 1.00877 | +0.05059 (+0.04661 to +0.05458) |
| Reversed | 0.04777 | 0.04759 | -0.00017 (-0.00284 to +0.00249) |
| Listed minus reversed | | | +0.05076 (+0.04597 to +0.05555) |
| Midpoint | | | +0.02521 (+0.02281 to +0.02761) |

## Which score changed the choice?

We replaced the two scores one at a time in both orders. For example, starting from G, replacing only the listed score gave 74.305% correct. Replacing only the reversed score gave 73.165%. These two comparisons mix scores from different signals. Only the starting and ending choices can be observed on a single signal.

| Contribution to accuracy | Replaced first | Replaced second | Average |
| --- | ---: | ---: | ---: |
| Listed U | +1.124 (+0.996 to +1.251) | +1.097 (+0.954 to +1.240) | +1.110 (+0.984 to +1.237) |
| Reversed W | -0.017 (-0.130 to +0.095) | -0.044 (-0.194 to +0.106) | -0.031 (-0.153 to +0.092) |

All changes in accuracy are in percentage points. U + W was the actual gain of +1.080 (+0.934 to +1.225). The interaction, the change in either contribution when replaced second, was -0.027 (-0.125 to +0.072). The interval for W allows both signs.

The planned contrast **U - W was +1.141 (+0.938 to +1.343)**. It was positive in all 32 records. Omitting one record at a time gave +1.103 to +1.173. It was +1.152 with F training and +1.130 with G training. Across read methods it ranged from +0.670 with two nearest reads to +1.599 with two linear reads.

### What the score scale changes

Subtracting the contribution of the two common endpoints from each pair left every real margin unchanged within rounding and every real choice identical. U - W remained positive at +1.037 (+0.842 to +1.231). U was +1.058 and W changed sign to +0.021 (-0.099 to +0.142). This check retains the pulses and removes only the two terms in the average.

A different offset can erase the whole difference in contributions. Center each pair on its own midpoint. With margin m the two centered scores are m/2 and -m/2. Both mixed margins then equal (mF + mG)/2. The real decisions stay fixed and U - W is exactly zero. The split describes this fitted score scale.

## Counterexamples and controls

- With F training there were 3,003 improved choices and 929 losses. The first loss was run 32, linear training and test, draw 2, late block 42, start 0. With G training there were 3,075 gains and 904 losses. The first loss was run 32, both reads linear, draw 1, block 9, start 1. Indices start at zero. These counts repeat shared windows.
- With unrelated pulses the primary contrast was +0.034 (-0.122 to +0.190). Subtracting it gave +1.107 (+0.855 to +1.358). Noise alone gave zero. All nine natural controls per placement and read method stayed within the planned bounds for each batch, operator and rate. The unrelated mixed choices passed on both scales. No ties.
- On fresh raw samples at 10 Hz both contributions were positive, +0.161 and +0.151. At 12.5 Hz D2 the actual accuracy change was slightly negative. No diagnostic replaced the planned comparison.

| Fresh records | Actual change | U - W |
| --- | ---: | ---: |
| 10 Hz D2 | +1.080 (+0.934 to +1.225) | +1.141 (+0.938 to +1.343) |
| 10 Hz raw | +0.312 (+0.124 to +0.499) | +0.010 (-0.185 to +0.205) |
| 12.5 Hz D2 | -0.098 (-0.188 to -0.008) | -0.062 (-0.140 to +0.016) |
| 12.5 Hz raw | -0.036 (-0.092 to +0.020) | -0.063 (-0.144 to +0.018) |

The earlier 32 records reproduced all four #4818 testing gains (+1.03836, +0.05773, -0.04781 and -0.04069 in table order). Their exploratory U - W was +1.049 (+0.870 to +1.228) at 10 Hz D2. At 12.5 Hz D2 it was -0.130 (-0.215 to -0.046), without a clear gain or separation from the unrelated control.

## Scope

Each paired 95% Monte Carlo t interval uses 32 independent simulated records in one batch. Runs 0-31 were for replay and 32-63 for the new test. We averaged 96 decisions from 48 late blocks, 16 matched placements, four read methods and two training placements within each record. The two starts share 47 marks. Rates share schedules. No exclusions, changes to the plan or multiplicity adjustment. Intervals spanning zero leave differences unresolved.

This offline simulation gives no evidence about caller identity, field timing or how whales respond. Moving the groups changes which short gaps and fractional sample positions keep their original pulses. A next test could split the listed score change into terms at the two members of each overlapping pair and at other marks, counting a shared member once. That would locate the gain within the window while keeping the same template and real decisions.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No recordings or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/rhythm-scores/test_scores.py
python3 -I experiments/rhythm-scores/scores.py
```

Expect nine tests. Under `Hz 10 D2 first 32`, `scale native`, `early average`, look for `difference 1.14085 0.93841 1.34329`. In CFF, CFG, CGF and CGG the letters select the listed and reversed score sources, respectively. The early template is specified separately. U0 and W0 replace a score first, U1 and W1 second. The output gives both orders and their intervals on both scales for each early placement. I denotes raw samples. D compares zero shift with the average of the two one-sample training shifts.

Six helper programs are unchanged from #4818. All earlier projections matched the prior run exactly. A separate implementation regenerated both batches without importing the experiment programs. Across 4,866,048 triples of listed, reversed and endpoint projections at zero shift, the largest absolute discrepancy was below 9e-15. All real and mixed choices agreed at zero shift on both scales. Vote totals and tie counts agreed for all nine shifts.
