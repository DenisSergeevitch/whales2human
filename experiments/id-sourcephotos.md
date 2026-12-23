# The latest earlier photo day loses every singleton hit

[Plan a213dca92](id-sourcephotos-plan.md) · [Sessions](id-sourcephotos-decisions.csv) · [Summary](id-sourcephotos-summary.csv) · [Permutations](id-sourcephotos-permutations.csv) · [Deletions](id-sourcephotos-censor.csv)

The 128+ panel's four correct singleton cues rely on retaining all four returning labels in the daily photo rosters. Replacing the list with the most recent earlier photographed day retains **none** of those four. Despite a similar total gallery size, this yields two false singleton cues, one for an excluded return and one for a return missing an eligible earlier reference. This gate cannot be carried forward as a reliable predictor.

| Valid IPIs | Gate | Historical names summed over sessions | Covered returns retained | Correct singletons | Wrong singletons (first appearances) | Empty / multiple |
|---|---|---:|---:|---:|---:|---:|
|128+|No gate|76|4/4|3|3 (2)|5 / 1|
|128+|Same day|17|4/4|4|0 (0)|8 / 0|
|128+|Earlier|18|0/4|0|2 (0)|10 / 0|
|16+|No gate|134|6/6|3|3 (2)|6 / 7|
|16+|Same day|25|6/6|5|2 (2)|11 / 1|
|16+|Earlier|31|1/6|0|4 (2)|14 / 1|

There are 7 and 12 first appearances respectively, plus one return without enough historical pulses. The true label appears in same-day photos for all 12 and 19 queries, versus 2 and 5 on previous photo days. No-gate visibility in the CSV denotes unrestricted admission. The eligibility test uses the first 16 IPIs and a fixed inclusive 0.10 ms radius against strictly earlier references. Multiple names count as abstentions. In the 16+ photo gate, three false entries include one in a multiple list.

## Joint date reassignment

Assign rosters across all 3, 7 and 3 dates within 2014, 2015 and 2016, counting all assignments even when a panel has no query on some dates. The exact 181,440 possibilities preserve shared field days. No true label enters reassignment.

* 128+ meets or exceeds four hits with zero wrong in 6,912 assignments (3.81%). Only 13,824 retain every covered return. **Every one of those 13,824 yields four hits**, half with one error. The mean historical list size summed across sessions is 20.57 overall and 19.96 with all returns retained. The overall mean is 2.10 hits, 1.29 errors including 0.29 on first appearances.
* 16+ meets or exceeds five hits with at most two wrong in 3,168 assignments (1.75%). Among 1,728 retaining all six covered returns, 1,440 do so. Mean total gallery sizes are 35.24 and 32.83 respectively. Overall means are 2.38 hits and 2.90 errors including 1.48 on first appearances.

These conditional counts describe the mechanism after the fact. Field days are dependent, and selection of tagged subjects can itself make their presence in photographs unusually likely. This comparison cannot establish caller identity or a population error rate.

## One missing ID per day

Of 62 day-ID deletions at 128+, four remove a correct cue (5151 twice, 5759 and 5987 once each). None creates a false singleton. Of 78 at 16+, five remove a correct cue and two remove a wrong one. On 2016-05-13 censoring 5979 converts ambiguity to a hit and censoring 5981 converts it to a false singleton. Missing photographs cannot demonstrate absence.

## Replay

Use the S1663B Pix workbook in inputs/independentset, sourcefrontier 06b48be80 and sourcebalance 2e664ce56. Script checks all input hashes and replays gate membership counts before evaluating controls. Python with NumPy and openpyxl.

```sh
../inputs/env/bin/python -IB experiments/id_sourcephotos.py ../inputs ../research-id-sourcefrontier/experiments/id-sourcefrontier-distances.csv ../research-id-sourcebalance/experiments/id-sourcebalance-sessions.csv
```
