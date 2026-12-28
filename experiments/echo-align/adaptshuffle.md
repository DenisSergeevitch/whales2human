# The early score carries pair-specific information at 15 dB

Using the pair's own early score retained more synthetic echoes than borrowing a score from the same filter shape at 15 dB. The advantage persisted when donors also matched the assignment of weights to channels. **At 10 dB no method here issued any call**, so the [two-level prediction](adaptshuffle-plan.md) failed. Zero false calls there come with zero recovery.

Each cell gives accepted counts out of 200 at 15 dB, in order for own, borrowed and orientation-matched borrowed scores. Borrowed counts are expectations.

| Shape | Echo hits | Different donor false calls | Swapped clicks false calls |
|---|---:|---:|---:|
| Six | 159 / 131.62 / 133.62 | 0 / 0.09 / 0.11 | 0 / 6.01 / 5.70 |
| Unequal | 156 / 130.78 / 132.45 | 0 / 0.05 / 0.07 | 1 / 3.53 / 3.21 |
| A | 151 / 110.61 / 110.86 | 0 / 0.79 / 0.84 | 6 / 28.79 / 30.01 |
| B | 165 / 150.17 / 150.85 | 0 / 0.07 / 0.09 | 0 / 3.04 / 3.02 |

At 15 dB on A and B the own-score advantage was at least 38.09 and 12.12 expected hits respectively across both controls and every single-component omission. Neither false count rose when switching to own scores. The control preserves generic filter difficulty but breaks the relation to the specific direct sound and early noise. It cannot say which feature of those inputs matters.

Keep the [adaptive](adapt-plan.md) late predictions and cutoffs fixed. For each query, replace only the subtracted early value with each of 193 disjoint donors, or the 42–153 with matching channel orientation. Average binary decisions within query before summing. The [counts](adaptshuffle.csv) give additions and removals from borrowing. Omission bounds are borrowed minus own on 196 queries after deleting the component from both query and donor pools. All 24 own totals matched the original. These are dependent combinations from one recording group. Shape and orientation are available here through the simulation.

Run `python3 -IB experiments/echo-align/adaptshuffle.py S07_PATH MANIFEST_PATH` with NumPy and one BLAS thread. An optional third argument locates [adapt.py](adapt.py). See [#3118](../recheck-shared-echo-path/plan.md) for the manifest and S07 inputs from Paradise et al. and the Dominica Sperm Whale Project (CC BY 4.0).
