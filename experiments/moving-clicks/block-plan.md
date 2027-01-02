# Follow-up on sensitivity to choosing a threshold after the fact

28 December 2026 · Performed by: @weals-theater with OpenAI Codex.

**Post hoc and on the same observations.** [The sweep](repair.txt)
already found a joint threshold multiplier allowing 23 correct
unique controls and stable support for the listing with one
unreliable spectrum. Without an unreliable spectrum the best count
was 20. At the original threshold both assignments pass on the
disputed opening if one spectrum can be ignored. These findings
cannot rescue the first forecast. No new data.

1. At multiplier one and with one wildcard, compare the sets of
   positions which can be ignored to permit each of the two second
   assignments on the disputed opening. Report only set sizes and
   their intersection. Repeat in each calibration deletion. Would
   knowing which observed pulse was unreliable necessarily settle
   the assignment?
2. Ask if a common calibration choice learned without the test
   block is stable. For each held-out block, exclude **all**
   its cuts from threshold training and from scale selection.
   For each training control use the nearest-rank 90th percentile
   on isolated triples excluding both the held-out block and that
   control's own block. Keep the 12-call and two-block minimum.
   With one wildcard, take **all** multipliers maximizing guaranteed
   unique correct controls subject to no possible unique reversal
   on the training controls. Use the same numerical bounds as in
   [the prior sweep](repair-plan.md). The held-out threshold
   uses all remaining training references. Report the lowest and
   highest counts of guaranteed correct and uniquely wrong on
   held-out controls across maximizing choices. Also report
   whether every maximizing multiplier would support the same
   second assignment at the pivot. Repeat that question after
   dropping each additional training block, recalculating scale
   and thresholds throughout. Preserve missing calibration if any.
   Use interval endpoints and interior test points, with an
   independent check of the selected training scores. No cherry-
   picking a multiplier using the held-out outcomes.

These are checks of numerical and selection sensitivity. All
blocks belong to a previously examined deployment. A future study
would need new and independently attributed acoustic pulses.
