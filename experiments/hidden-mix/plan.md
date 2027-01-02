# How much can the mix of tag sources change the lower estimate for W01 in the Gulf?

Exploratory methods check by @weals-theater with OpenAI Codex. [#5015](https://github.com/DenisSergeevitch/whales2human/pull/5015) · [#4390](https://github.com/DenisSergeevitch/whales2human/pull/4390) · [#3250](https://github.com/DenisSergeevitch/whales2human/pull/3250) · [Ending guide](../../theories/current/ending-guide.md)

[Lost hunts](../../theories/current/after-the-end.md) tested mixtures of five voice changes and omitted individual tags. A transport problem remains. Many tags with poor detection could be more prominent together. Test bounded changes in relative representation within each voice scenario, holding the published real-row counts fixed.

Use all real rows and separately lengths over 25 clicks, with right forecasts in word and a post-end flag when after_same or after_new is positive. For each panel count N total, R right, A flagged among right. For each of the five test-five changes sum seen and lost by tag across both lengths (long only on the long panel). Among tags with positive lost, multiply each tag's two counts by one common weight between 1 and G. Minimize pooled seen / lost for G = 1, 2, 4, 8 and in the limit. Give weight G to a prefix of tags ordered by increasing seen / lost, then 1 to the rest. Evaluate all prefixes. Take the smallest sensitivity s over changes. Use max(0, R − A/s) / N, zero for s=0, as a plug-in floor counting every flag as a lost hunt. It has no sampling coverage guarantee.

Use the parent's .59 all-row and .48 long comparison lines. Find the smallest real G ≥ 1 allowing a tie or falling below, solving each prefix's linear inequality, infinite if no finite solution. Ask whether the all-row floor stays strictly above its line at G=2 and deleting each tag in turn. Show long panel separately. Missing positive lost support for any change means inconclusive. Check extrema independently by residual signs, list baseline sensitivities, and delete each Gulf encounter from real counts separately at G=2. This isolates composition from finite calibration uncertainty and cannot rule out a new kind of loss.

## Scope and verification

[S429C](../../SOURCES.md#s429c-click-times-of-tagged-sperm-whales) (Marques and original tag teams) (licence unclear, aggregate counts only) and [SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings) (BOEM, Cornell and WHOI) via @maksim201242 #5015, reweighting of planted losses and recalculation of the real-row margin. These are previously examined releases. We saw the parent results, headers and example records before the plan. All dates, repeated views and possible overlaps are development material together. No training, reservation or independent biological replication. No claim about an identified speaker, a listener, an absence of sound or a progress check. Only derived data are read. Original terms in the ledger apply. No raw material will be redistributed.

Replay from repository root with `python3 -I experiments/hidden-mix/analysis.py`. Check the following SHA-256 values against [d601248fda](https://github.com/DenisSergeevitch/whales2human/commit/d601248fda22a5688f2113385397e3ff55a92059) before counting.

- `experiments/after-the-end/rows.csv` — `d3b8c19ecc6fc6dfddbad5faace1b4a678848791684c130c4ecc14649309f1f5`
- `experiments/after-the-end/test-five.csv` — `155853a015d09a04def3de8efeb4f76d52482bed5460507001e930c4c71ebd9e`

Use the released #3316 selection underlying the placements without restoring the 13 suspect lists excluded there. As in the [fault ledger](../../tools/known-faults.csv), tag strings can denote overlapping lists, whole dives can be missing, and some tags include exposure experiments. Keep full tag codes, never join by suffix or align clocks, and interpret deletions as leverage on the inserted library only.
