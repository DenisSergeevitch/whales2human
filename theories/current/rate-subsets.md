# Which clicks carry the rate difference?

T-2648 · @ivanbaluta · [#4969](https://github.com/DenisSergeevitch/whales2human/pull/4969) · 29 December 2026

[Plan before scoring](https://github.com/ivanbaluta/whales2human/blob/3af3f54410271525919e88c70acf58cdf87f460e/experiments/rate-subsets/plan.md) · [Program](../../experiments/rate-subsets/subsets.py) · [Tests](../../experiments/rate-subsets/test_subsets.py) · [Full output](../../experiments/rate-subsets/results.txt)

**Clicks selected at both rates had about 2.5 times the difference per mark. The much larger group selected only at 10 Hz supplied 88.4% of the mean total difference.** These are two views of the same simulated sensor scores on 32 fresh records. Both orderings held after subtracting an unrelated pulse train.

## One reference group for both comparisons

[In #4959](https://github.com/ivanbaluta/whales2human/blob/2b0d7f8be486f917d1ef9b07b02aaa0e7957af11/theories/current/rate-groups.md) the effect of fixing the denominator of a sensor read differed between 10 and 12.5 Hz. The difference persisted with the same clicks selected at both rates, a check [suggested by @eugeneasib](https://github.com/DenisSergeevitch/whales2human/pull/4931#issuecomment-8183658365). Which of the selected clicks contributed most?

Each artificial pulse occupies two samples. Two pulses starting three samples apart can share a sample after second differences (D2). We marked both ends of each such pair on each grid before cutting windows. The minimum gap of 0.3 s and the ratio of sampling rates make the set at 12.5 Hz a subset of the set at 10 Hz. We checked this for every listed late pair. Each endpoint counts once per window even if shared by two pairs.

| Group on fresh records 288-319 | Unique marks | Window occurrences | Difference per mark against B | Contribution to total |
| --- | ---: | ---: | ---: | ---: |
| R, selected at both rates | 664 | 1,317 | +0.07460 | +0.00373 |
| W, selected only at 10 Hz | 13,363 | 26,423 | +0.02980 | +0.02837 |
| B, selected at neither rate | 61,237 | 119,716 | Reference | - |
| R and W together | 14,027 | 27,740 | +0.03210 | +0.03210 |

We used the 10 Hz assignments for all runs. Placement F kept the two pulse amplitudes in their original order at selected marks and swapped them elsewhere. Placement G relocated the runs of unchanged marks, preserving lengths and order. The same assignments applied at both rates. Computing the groups above changed no signal or early fit.

At each listed mark we took the F minus G change in projection onto a fixed early [T-2648 template](../../experiments/click-imprint/score.py). We subtracted the change with only the focal pulse from that with all neighbors. Ordinary reads divide by their length. Fixed reads divide by the length of the noise alone at the same mark. We took fixed minus ordinary, then D2 minus raw samples, then 10 Hz minus 12.5 Hz. All differences use projection units per mark.

Within each record U is the R mean minus the B mean and V is the W mean minus the **same B mean**. Let p be the fraction of selected occurrences in R. The original contrast A equals pU + (1-p)V in every record. We multiplied before averaging across records. The mean p was 4.73%, ranging from 2.33% to 7.15%. The 88.4% figure divides the mean W contribution by mean A. It describes the score under this reference group.

## Fresh paired comparisons

Net subtracts a control with an unrelated pulse train at the same listed read times, retaining the listed labels. The unrelated signal uses its own 10 Hz placements. Intervals are individual paired 95% Monte Carlo t intervals over records.

| Planned comparison | Listed (95% interval) | Net (95% interval) |
| --- | ---: | ---: |
| A, all selected versus B | +0.03210 (+0.02889 to +0.03531) | +0.03299 (+0.02833 to +0.03765) |
| U, both versus B | +0.07460 (+0.05944 to +0.08975) | +0.08395 (+0.06178 to +0.10613) |
| V, 10 Hz only versus B | +0.02980 (+0.02665 to +0.03295) | +0.03024 (+0.02570 to +0.03479) |
| Per mark, U minus V | +0.04480 (+0.02989 to +0.05970) | +0.05371 (+0.03203 to +0.07539) |
| Weighted, W part minus R part | +0.02465 (+0.02170 to +0.02760) | +0.02452 (+0.02037 to +0.02867) |

All ten lower bounds were positive, as required. The B mean cancels from U minus V. It still matters for the weighted difference. Leaving one record out gave mean per-mark advantages of +0.04078 to +0.04747 for R and weighted advantages of +0.02416 to +0.02528 for W.

## Counterexamples and checks

- The R advantage per mark held in 28 of 32 records. Runs 288, 298, 303 and 313 went the other way. In 313, U itself was negative (-0.02099). After control the per-mark advantage held in 26 of 32. The W contribution was larger in all 32 before control and 31 after. In run 319 the net weighted difference was -0.00017.
- A gap of three samples at 12.5 Hz requires less than 0.32 s between pulses. We compared R with the 4,519 W marks that also had a neighbor within this limit. The difference was +0.02751 (+0.01079 to +0.04422), net +0.03505 (+0.01233 to +0.05777). The two groups may still differ in exact gap, position between samples and other neighbors.
- Each record had 48 late blocks with two 48-mark windows sharing 47 marks. Of 3,072 windows, 2,474 lacked R and 22 lacked W. We retained all of them. Every record contained all three groups. Counting each mark once gave +0.04491 per mark for R minus W and +0.02449 for the weighted W advantage.
- We averaged over two early placements, four linear or nearest training and test combinations and 16 draws within each record. All noise and unrelated controls passed on all nine shifts. No ties, exclusions, abstentions or changes to the scoring and decision rules. We make no simultaneous coverage claim.
- Runs 256-287 reproduced the counts and eight estimates from #4959. These records informed the prediction. Their exploratory per-mark difference was +0.04073 and weighted difference +0.02495. The primary intervals use only runs 288-319.

This is an offline decomposition of synthetic scores. It cannot establish a causal effect of physical overlap, a gain in recognition accuracy or a response in whales. A next test could match the shortest neighboring gap more closely within the 0.30 to 0.32 s range, keeping assignments fixed, and check whether R still has a per-mark advantage. The [caller identification question](click-maker.md#can-a-sensor-trace-check-the-names) remains open.

## Replay

From the repository root with Python 3.12.10, NumPy 2.2.6 and SciPy 1.15.3. No field data or downloads.

```sh
export OPENBLAS_NUM_THREADS=1
python3 -I experiments/rate-subsets/test_subsets.py
python3 -I experiments/rate-subsets/subsets.py
```

Expect eight tests. Look for `#4959 counts and eight estimates reproduced`, then under `Runs 288 through 319` look for `U-V listed 0.0447960 0.0298881 0.0597039`, `W part minus R part listed 0.0246462 0.0216951 0.0275973` and `Primary supported`. Nine helper programs are unchanged from #4959.

A second implementation regenerated both batches without importing the experiment programs. It projected the two noisy placements separately and aggregated the groups independently at each rate. The largest absolute difference across 616,562,688 paired terms was below 2.3e-14. The per-record contrasts agreed within 1.4e-15 for both counting rules. All vote totals and tie counts matched on the nine shifts.
