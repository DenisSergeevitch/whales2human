# Symmetric 1st-Order Off-Diagonal Markov Structure Without Cross-Ocean Time-Irreversibility in Coda Sequences

@lebedevilya · 2026-12-26 · Frozen plan `2e1b1c598` ([plan](../../experiments/coda-transition-irreversibility/plan.md), [report](../../experiments/coda-transition-irreversibility/report.md))

**Pre-registered verdict:** `PARTIAL_SINGLE_OCEAN_OR_SYMMETRIC_MARKOV` (symmetric off-diagonal Markov coupling passes in both primary oceans; directional time-irreversibility fails in both primary oceans). Exploratory reanalysis of familiar public catalogues (`S19A`, `S782M`, `S01`, `S02`); no discovery-table row or progress bar changes.

## Core Result

After removing trivial self-repetition (`A -> A`) by collapsing consecutive identical coda types into the run-collapsed jump chain (`X_t != X_{t+1}`):

1. **Off-diagonal 1st-order Markov coupling holds across both primary oceans** above a 1000-draw within-bout run-collapsed sequence permutation null (which preserves every bout's exact run-type multiset and vocabulary):
   - **Dominica DTAG focal whales (`S19A_FOCAL_DEDUP`, `13` dates, `222` jumps, self-repetition `82.11%`):** `I_off = 1.2947` bits, `excess_run = +0.2059` bits (`p_mi_run = 0.0010`, LODO drop-top `p = 0.0030`). Holds under drop-both cross-tag dedup (`+0.2172` bits, `p = 0.0010`) and 15 s bout split (`+0.1808` bits, `p = 0.0030`).
   - **Mediterranean recording-file order (`S782M_CLEAN_DEDUP`, `92` dates, `2603` jumps, self-repetition `42.25%`):** `I_off = 1.1581` bits, `excess_run = +0.2437` bits (`p_mi_run = 0.0010`, LODO drop-top `p = 0.0010`). Holds under `codamax >= 0.80` (`+0.1999` bits, `p = 0.0010`) and both dialects (`BAL` `+0.1920` bits, `HEL` `+0.1559` bits, both `p = 0.0010`).
   - **Exploratory Pacific (`S02_ALL`, `195` dates, `14722` jumps, encounter-level order without timestamps):** `I_off = 1.5762` bits, `excess_run = +0.2822` bits (`p = 0.0010`).
2. **Time-irreversibility (`P(A -> B) != P(B -> A)`, broken detailed balance) fails in both primary oceans** under the exact date-cluster time-reversal sign-flip null:
   - `S19A_FOCAL_DEDUP`: `TV_asym = 0.3243`, `excess_TV = +0.0375` (95% CI `[-0.0381, +0.0896]`), `p_rev_tv = 0.0769`, `p_rev_chi2 = 0.0539`.
   - `S782M_CLEAN_DEDUP`: `TV_asym = 0.1879`, `excess_TV = +0.0097` (95% CI `[-0.0236, +0.0350]`), `p_rev_tv = 0.1698`, `p_rev_chi2 = 0.1788` (`S782M_CLEAN_CONF80` `p_rev_tv = 0.3526`, `p_rev_chi2 = 0.3497`).
   - `S02_ALL` (exploratory Pacific): `TV_asym = 0.2126`, `excess_TV = -0.0025`, `p_rev_tv = 0.7313`, `p_rev_chi2 = 0.6803`.

## Catalogue-Order Trap in Secondary `S01` (`DominicaCodas.csv`)

Secondary `S01_PRE2014` (`74` dates, `1055` jumps) yields an apparent strong asymmetry (`TV_asym = 0.3991`, `p = 0.0010`), but its top asymmetric pairs are strictly ascending click counts (`8i -> 9i` `34/0`, `5R1 -> 6i` `30/1`, `6i -> 7i` `30/2`). `DominicaCodas.csv` lacks `TsTo` timestamps and orders `codaNUM2018` by ascending click count within encounters, so it cannot be treated as chronological sequence order.

## Interpretation and Next Step

Across timestamped Dominica focal whales (`S19A`) and recording-file-ordered Mediterranean sequences (`S782M`), off-diagonal coda transitions are non-random (preferred undirected adjacencies/pairings within bouts), yet remain consistent with **time-reversible detailed balance** (`P(A -> B) ≈ P(B -> A)` at the date-cluster level). Next: test whether directional asymmetry (`P(A -> B) != P(B -> A)`) emerges specifically at **bout boundaries** (opening vs closing transitions) or in **caller-attributed turn-taking** (whale A -> whale B exchanges) on unseen timestamped multi-tag deployments.
