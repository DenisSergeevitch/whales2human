# Rank diagnostic after the three calls

Do not change any threshold. Compare the rankings at the same
per-file suggestion counts as #1638 sparse timing with both gates.
Also select the top 30% of real queries in each transfer file (floor)
and score top choice on all. Use local methods only at the two latter
budgets. Assess the cost of the masked examples by refitting the
same full model on unmasked SAV trials only. No fitted BLE cutoffs.

## Replicate the offline ranking

After inspecting transfer ranks, freeze the full SAV model and
30% per-file floor. Evaluate multi-seed queries on all complete
blocks from #1570 BLE holdout and its #1152 replication, separately.
Exclude every BLE date used for the initial 20 pairs (including
October 28). Compare radius, level, spectrum and unmasked fit under
identical budgets. Apply each file's lowest retained full score to
its masked trials. Count a file without retained queries as silent.
Keep the same precision, recall and false-call goals. Flag missing
outsiders and fewer than three active dates as insufficient.
Do not promote this analysis to a live operating threshold.
