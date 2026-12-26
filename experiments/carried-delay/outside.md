# Outside result and checks prompted by it

25 December 2026. Transfer result committed as 5da0244bd before scoring sw17_196a. At position four the pair detected 2447/2950 steps. Other alarms numbered 142 unaltered, 194 when just one mark was moved, 163 after slowing and zero for deletion. Net advantage .486780. The scan located 47.41% at the intended size and fewer than 10% for both other sizes.

The [natural comparison](calibration.md) had a smaller advantage on all 353 eligible histories (+.02491 at the next gap, falling by .11324), but **reversed** on the 199 steady histories (−.05735). Investigate this reversal without changing either result.

## Descriptive checks fixed after seeing both panels

1. Break down the gain at gap two by whether that gap alone is below .5m, in [.5m,1.5m], or above 1.5m, keeping the same 353 examples. Show what happens when excluding near-identical gaps (absolute difference between the first and second at most 1 ms). Check the same categories in transfer. Report leave-one-dive-out on the outside tag. This decomposition conditions on the outcome. It explains a mean and cannot select forecasts in real time.
2. The plant matches the target template exactly. Stress the unchanged pair rule at position four with a delay of **120 ms** for all series, regardless of pace. Compare with the same displaced mark and slowing controls. Also move exactly marks four and five together by a quarter period, leaving mark six in place. The decision sees only through mark five, so distinguishability from a lasting step should be zero. These checks do not extend the decision rule or validate a live detector.
