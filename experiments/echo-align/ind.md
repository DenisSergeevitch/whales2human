# Independent replay finds a calibration miss

The [planned check](ind-plan.md) fails the recovery requirement on both panels. Aligned predictions outrank every replacement. The calibrated threshold accepts only 158/200 fixed echoes (79%) and 159/200 drifting echoes (79.5%), below 160. Neither panel accepts a replacement with this rule.

| Method | Fixed wins | Hits | False | Drift wins | Hits | False |
|---|---:|---:|---:|---:|---:|---:|
| Aligned filter |200|158|0|200|159|0|
| Relaxed |198|157|84|197|159|84|
| Signed filter |200|159|0|50|0|0|
| Reversed filtered inputs |192|159|22|193|160|24|

Each column has 200 opportunities. No ties or abstentions occurred. Each of 100 component omissions retains 196 pairs. Aligned drift wins exceed relaxed by 2–3 and reversed by 5–7 in every omission. Fixed gains are 1–2 and 6–8 respectively. [Ranges](ind.csv) hold decisions fixed. Gain means aligned credit minus the row method's credit.

Run `python3 -IB experiments/echo-align/ind.py INPUT MANIFEST` with NumPy and [#3118 inputs](../recheck-shared-echo-path/plan.md). The [script](ind.py) verifies the manifest and reuses @SeiOkami's inventory and synthetic scene construction. All 219 [S07](../../SOURCES.md#s07-wham-clips) clips from Paradise et al. and the Dominica Sperm Whale Project (CC BY 4.0) passed their hashes. The 150 overlap components supplied 100 donors. Augmented least squares fits the ridge model. Explicit shifted arrays include both extreme lags. Each target threshold uses the 39th smallest of 193 fixed echo scores excluding both components. The same threshold applies in drift. All scenes reuse one date and known windows. This replay cannot estimate natural echo detection rates.
