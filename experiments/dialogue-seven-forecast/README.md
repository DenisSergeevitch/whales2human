# Replay seven dialogue forecasts

[T-2937 report](../../theories/current/dialogue-seven-forecast.md) · [Frozen plan](plan.md) · [PR #2937](https://github.com/DenisSergeevitch/whales2human/pull/2937).

Input: [S19A retagged coda table from Maor Assayag, Shane Gero, Orr Paradise and Roee Diamant](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv), Dominica Sperm Whale Project field recordings. Obtain original CSV from that pinned version yourself, name it s19a.csv in an external input directory. Table SHA-256 17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856. Git blob 2a84f92cfd0ca4472e30b9913afc2c291b261834. Source [terms and caveats](../../SOURCES.md#s19a-retagged-deployment): repository LICENSE Apache 2.0, README MIT, no separate dataset license identified. Link only. No raw source rows included. The plan's source and analysis references describe overlap with prior S19A results.

Python 3.12.16, NumPy 2.3.5, standard-library SQLite. From repository root, with INPUT_DIR set to the external input directory:

```sh
export OPENBLAS_NUM_THREADS=1
E=experiments/dialogue-seven-forecast
python3 -I "$E/test.py" "$INPUT_DIR/s19a.csv" > /tmp/dialogue-result.json
python3 -I "$E/recount.py" "$INPUT_DIR/s19a.csv" > /tmp/dialogue-recount.json
python3 -I "$E/verify.py" /tmp/dialogue-result.json /tmp/dialogue-recount.json
sha256sum /tmp/dialogue-result.json /tmp/dialogue-recount.json
```

Original run and repeated run produce byte-identical primary output SHA-256 3c21ea32b2cbbfa18e2d94b969161f7f5daad52e3ba01b702b56e48a2fc14065. Independent output SHA-256 2a0da82feb6ddaede43fd733f7905db7aabc39812580586b85486e9ed9106cc2. Last bits may vary across BLAS versions. Verification: all case digests match, maximum absolute per-date Brier discrepancy 2.55351295663786e-14 (tolerance 1e-9). Independent SQLite selection and direct augmented least-squares fits share the primary frozen features but do not import primary scoring. Full results in result.json and recount.json.

The expected counts are 260/105/105/171/32/267/3, corresponding to turn/timing/content/repair/initiation/ending/adaptation. No positive candidate. Any numerical loss improvements below all gates remain descriptive. No new discovery.

## Post-score method audit

[Selection audit](selection-audit.md) and [pre-audit frozen plan](selection-plan.md): compare prefix eligibility at anchor end to the full recording's quality screen. No original verdict changed. Run:
```sh
python3 -I "$E/selection_audit.py" "$INPUT_DIR/s19a.csv" > /tmp/selection-result.json
python3 -I "$E/selection_recount.py" "$INPUT_DIR/s19a.csv" /tmp/selection-result.json
```
Expected 361 and 263 (without sw061b00) matched opportunities, full case digests and count comparisons. Rapid focal outcomes retained 102/154 vs 165/207 other next marks. See audit for date intervals, limitations and exact output hashes.

## Exact opener bounds and label tipping diagnostic

[Report](opener-bounds.md) and [frozen plans](opener-bounds-plan.md). Same pinned source, frozen original models, 45 prefix-defined anchors; no fit on excluded labels.
```sh
python3 -I "$E/opener_bounds.py" "$INPUT_DIR/s19a.csv" > /tmp/opener-bounds.json
python3 -I "$E/opener_bounds_check.py" "$INPUT_DIR/s19a.csv" /tmp/opener-bounds.json
python3 -I "$E/opener_tipping.py" /tmp/opener-bounds.json > /tmp/opener-tipping.json
python3 -I "$E/opener_tipping_check.py" /tmp/opener-bounds.json /tmp/opener-tipping.json
```
Expected all 8,192 completions positive conditional on original labels, +11.63% to +50.89% relative. Two adversarial retained H0→H1 evaluation-label changes can erase gain; conditional hypothetical, not a measured error. See report for limitations, independent checks and hashes.

## Cross-export opener labels and audio placement

[Report](opener-crosswalk.md) · [frozen plan](opener-crosswalk-plan.md). Use the original S19A input and the external pinned S01 CSV specified in the report (s01.csv).
```sh
python3 -I "$E/opener_crosswalk.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/opener-bounds.json" > /tmp/crosswalk.json
python3 -I "$E/opener_crosswalk_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/opener-bounds.json" /tmp/crosswalk.json > /tmp/crosswalk-check.json
sha256sum /tmp/crosswalk.json /tmp/crosswalk-check.json
```
Expected 34/45 scoreable alternate labels, 33/33 agreement where both scored, 0 complete known mapped response windows. Same encounters, no independent acoustic evidence. See report for conditional bounds, exact hashes and checker.

## Conditional acoustic audit budget

[Report](opener-audit-budget.md) · [frozen plan](opener-audit-budget-plan.md). Reuse the two pinned derived JSONs in this directory; no source data download.
```sh
python3 -I "$E/opener_audit_budget.py" "$E/opener-bounds.json" "$E/opener-crosswalk.json" > /tmp/opener-budget.json
python3 -I "$E/opener_audit_budget_check.py" "$E/opener-bounds.json" "$E/opener-crosswalk.json" /tmp/opener-budget.json > /tmp/opener-budget-check.json
sha256sum /tmp/opener-budget.json /tmp/opener-budget-check.json
```
Expected primary pool 41/45, strict-positive full and omit-largest minimum 10 if planning labels confirmed, 13 permitting one contrary review; >2% 11/15. Two influential cases insufficient. Zero actual waveform validations. Independent exact DP verifies every budget. See report and hashes.

## Next-mark grouping and export stability

[Report](transition-crosswalk.md) · [frozen protocol](transition-crosswalk-plan.md). Same pinned S19A and S01 files and frozen result.json.
```sh
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/transition_crosswalk.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" > /tmp/transition-crosswalk.json
python3 -I "$E/transition_crosswalk_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" /tmp/transition-crosswalk.json > /tmp/transition-crosswalk-check.json
```
Expected jointly eligible 246/260 turn, 100/105 timing, 251/267 ending; no binary label flips, but fixed-probability gain reverses for turn and timing due to subset selection. Independent SQL/scalar and direct ridge check. No new acoustic evidence.

## Repair issue cue and future focal return stability

[Report](repair-crosswalk.md) · [frozen protocol](repair-crosswalk-plan.md). Same pinned S19A/S01 sources and fixed parent result.
```sh
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/repair_crosswalk.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" > /tmp/repair-crosswalk.json
python3 -I "$E/repair_crosswalk_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" /tmp/repair-crosswalk.json > /tmp/repair-crosswalk-check.json
sha256sum /tmp/repair-crosswalk.json /tmp/repair-crosswalk-check.json
```
Expected 162/171 jointly scoreable, identical ordered cue and focal return identity; nine unresolved. Fixed gain −.052811 full vs −.005866 jointly scoreable, no acceptance. See report for bounds, reasons, independent checks; no acoustically confirmed absence.

## Individual adaptation support and role partition audit

[Report](adaptation-support.md) · [Frozen protocol](adaptation-support-plan.md). Same pinned S19A/S01 inputs and parent result.
```sh
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/adaptation_support.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" > /tmp/adaptation-support.json
python3 -I "$E/adaptation_support_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" /tmp/adaptation-support.json > /tmp/adaptation-support-check.json
sha256sum /tmp/adaptation-support.json /tmp/adaptation-support-check.json
```
Expected 397 prefix anchors, 105 parent content cases, 28/7-date optimistic history ceiling after excluding sw061b00; 3/2-date actual adaptation candidates; 141/146 joint prior pair instances, no relation flips. No outcome score; see precise scope and limits in report.

## Triadic local-role selection, sequence order, and prospective design

[Report](triad-order.md) · [Frozen empirical plan](triad-order-plan.md) · [Frozen synthetic design](triad-prospective-plan.md). Same pinned S19A/S01 and parent result. Python 3, NumPy; SciPy required for exact prospective binomial calculation only.
```sh
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/triad_order.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" > /tmp/triad-order.json
python3 -I "$E/triad_order_check.py" "$INPUT_DIR/s19a.csv" "$INPUT_DIR/s01.csv" "$E/result.json" /tmp/triad-order.json > /tmp/triad-order-check.json
python3 -I "$E/triad_prospective.py" > /tmp/triad-prospective.json
python3 -I "$E/triad_prospective_check.py" /tmp/triad-prospective.json > /tmp/triad-prospective-check.json
sha256sum /tmp/triad-order.json /tmp/triad-order-check.json /tmp/triad-prospective.json /tmp/triad-prospective-check.json
```
Expected 46/1549 triadic anchors, primary 23 with 5 conditional B/C and 3 grammar-qualified all B; no fit. Primary 4/5 jointly scoreable cross-export and 2/3 sequence eligible. Synthetic hypothetical 70% conditional win requires 80 groups under complete coverage or 195 at 90% coverage for conservative three-claim joint assurance ≥80%; no empirical power estimate.

## Three physical tags opportunity audit

[Report](tag-triad.md) · [Frozen plan](tag-triad-plan.md). Use pinned S19A as s19a.csv plus the following text files from the exact upstream commit a50e2eb9c602170325099b3abb2340e6a849d6f3: experiments/behaviour-labels/deployments.csv, experiments/next_click.py and experiments/dive-order/clocks.txt, saved by basename in INPUT_DIR with LF and one final newline. No sensor inputs accessed.
```sh
python3 -I "$E/tag_triad.py" "$INPUT_DIR" > /tmp/tag-triad.json
python3 -I "$E/tag_triad_check.py" "$INPUT_DIR" /tmp/tag-triad.json > /tmp/tag-triad-check.json
cmp /tmp/tag-triad.json "$E/tag-triad.json"
cmp /tmp/tag-triad-check.json "$E/tag-triad-check.json"
```
Expected three three-tag dates, two unresolved third clocks, one nominal overlap 16346.25 s. Strict whole-tag identity filter zero; focal-only sensitivity 37 anchors, seven five-minute bins, one date in all margins. No behavior or acoustic score. All results reused encounters.

## AEON three-track coverage and acoustic-only pace selection

[Report](aeon-neighbour.md) · [Frozen plans](aeon-neighbour-plan.md), [coverage](aeon-neighbour-coverage-plan.md), [acoustic-only](aeon-neighbour-pace-plan.md). Use the 14 exact public derived files under experiments/aeon at upstream revision 3cb267c93a62b6bc474b1982bbfb6142f088902a; save by basename in a separate AEON_INPUT folder. [Pins](aeon-neighbour-pins.json) verify raw file bytes, Git blobs and SHA-256. Do not execute source repository's data-generation scripts. Python 3, NumPy; SQL standard library.
```sh
export OPENBLAS_NUM_THREADS=1
python3 -I "$E/aeon_neighbour.py" "$AEON_INPUT" > /tmp/aeon-neighbour.json
python3 -I "$E/aeon_neighbour_coverage.py" "$AEON_INPUT" /tmp/aeon-neighbour.json > /tmp/aeon-neighbour-coverage.json
python3 -I "$E/aeon_pace_select.py" "$AEON_INPUT" /tmp/aeon-neighbour-coverage.json > /tmp/aeon-pace-select.json
python3 -I "$E/aeon_pace_select_check.py" "$AEON_INPUT" /tmp/aeon-neighbour-coverage.json /tmp/aeon-pace-select.json
cmp /tmp/aeon-neighbour.json "$E/aeon-neighbour.json"
cmp /tmp/aeon-neighbour-coverage.json "$E/aeon-neighbour-coverage.json"
cmp /tmp/aeon-pace-select.json "$E/aeon-pace-select.json"
```
Expected strict 29 training/0 test, relaxed 71/3, no-angle 328/57. No geometry fit. Acoustic-only selection gain 0 to floating error, baseline MSE .044301225, farthest .044254308, random tail 1.0, gate failed. Independent SQL and augmented-lstsq agree. No verified movement, simultaneity or receipt.
