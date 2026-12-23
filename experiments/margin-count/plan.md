# T02 · Do excess peaks come from outside the target coda?

2026-12-22 · @aaomelchenko with Codex. Exploratory S07 measurement
check, one used encounter (sw061b, 2015-03-02). #748 and #1011 informed
the crop convention. A local pilot on 1258 and ten separate clips found
three overcounts in ten. Keep all those clips out. No audio from the
remaining panel inspected for this analysis before this plan.

Use S01 and experiments/recipient/wham.csv at f34a81a77. Sort by start
then numeric clip. Exclude group 1258 and spans overlapping that clip.
Require numeric timing_anchor pointing to sw061b, >=5 clicks, start within
2 ms of indexed start + 0.5 s. Greedily keep one per group and disjoint
spans. Exclude prior clips 1260 1263 1266 1269 1272 1339 1342 1414 1398
1418, take all remaining. No replacements. Verify S07 manifest.

On each channel separately take 0.2 ms sums of squared first differences,
greedy strongest first with 15 ms inclusive suppression and >=1% of max.
Compare all selected peaks (H) to keeping only centers between 0.498 s
and file length minus 0.498 s inclusive (F, allows 2 ms mark error).
No new peak search. Primary success: both channels have exactly S01
target count. Guard: both also match every target click relative to the
first within 2 ms. Show both scores, paired wins/losses, counts per clip,
remaining overcounts and marked other starts. Need >=15 complete clips
and no missing files. Require >=2 net extra count successes and no
decline in guard successes. Otherwise fail, insufficient data inconclusive.
A single date cannot establish generalization. Crop boundaries are
annotation-derived information unavailable in continuous audio.
