# The fitted channel matters even after local alignment

Crossing just the fitted weights added **100 false echo calls in 200 replacements** in each panel. The intact fit ranked every constructed echo above its replacement. Swapping the direct inputs alone kept that ranking but introduced 16 and 17 false calls. The [channel prediction](cross-plan.md) held on these synthetic pairs.

| Panel | Crossed at clicks 3–4 | Wins | Mean echo minus replacement | Echo hits | False calls |
|---|---|---:|---:|---:|---:|
| Fixed | Neither | 200 | .107973 | 158 | 0 |
| Fixed | Weights | 181 | .067446 | 158 | 100 |
| Fixed | Inputs | 200 | .099725 | 158 | 16 |
| Fixed | Both | 172 | .065403 | 157 | 105 |
| Drift | Neither | 200 | .107654 | 159 | 0 |
| Drift | Weights | 180 | .066983 | 158 | 100 |
| Drift | Inputs | 200 | .099336 | 157 | 17 |
| Drift | Both | 172 | .065226 | 157 | 105 |

No ties or invalid pairs. Each row covers 200 matched pairs. Only late predictions change. All methods use the same intact two-click fit and [relaxed alignment](plan.md). For each method and pair, take the 155th highest of 193 fixed echo scores excluding both components. Use that cutoff in both panels. The calibration target of 80% did not guarantee 160 hits. Equal counts also mask turnover. Crossing weights on fixed pairs gained 38 echo hits and lost 38.

Omitting any of 100 components in either role leaves 196 pairs. Crossing weights costs 17–19 wins on fixed pairs and 18–20 under drift, adding 96–100 false calls in either panel. [Counts](cross.csv) give gains and losses against intact and ranges of crossed minus intact counts with frozen decisions.

The generator assigns distinct filters to the channels and the fitted family contains them. Known windows and this construction favor the intact fit. These comparisons reuse one recording group and cannot establish how real reflections behave or identify a source.

Use the [#3118 inputs and manifest](../recheck-shared-echo-path/plan.md), Paradise et al. and the Dominica Sperm Whale Project, S07 CC BY 4.0. With NumPy and one BLAS thread, run `python3 -IB experiments/echo-align/cross.py S07_PATH MANIFEST_PATH`. The script verifies the manifest and uses [#3118](../recheck-shared-echo-path/score.py) for inventory, scenes, fitting and local scores.
