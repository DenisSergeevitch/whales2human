# Do two buzz marks predict smaller vertical displacement?

@alitsvin with Codex, exploratory T01 follow-up. I read the [single donor
test](../theories/failed/buzz-depth.md) including its count of 36 double
positives and examples, and the [activity comparison](../theories/failed/trio-effort.md).
No raw rows or scores for this rule seen. One reused encounter, no fitting.

On [S23](../SOURCES.md#s23-norway-sonar-states) sw05_199a/b/c with
[S95T](../SOURCES.md#s95t-norway-deployment-clocks) offsets as in #100,
take every recipient B minute start t at depth ≥50 m with continuous
depth from t−120 to t+60 s. Require both other tags' minute bins ending
in (t−120,t−60] including both edges. Count marked feeding buzz bins.
We cannot verify paths, receipt or simultaneous clicks.

Predict absolute depth change over the next minute. Baseline is the
median of B's last two absolute minute changes and the mean of the two
donors' absolute minute changes. This represents shared dive phase and
B's momentum. If both donors buzzed reduce it by 25%, otherwise leave
unchanged. Shared prey and ordinary regression toward smaller changes
could mimic this. Compare the same reduction after exactly one mark.
Check B when its last change magnitude did not already fall.

Require ≥20 double positives across ≥2 recipients or call inconclusive.
Retire if pooled mean absolute error on double positives fails to fall
by ≥1 m or gain fails to exceed single-mark gain. Require positive gain
after dropping each occupied clock hour, in the non-slowing subset and
above the mean gain after rotating double flags by every nonzero offset
among marked opportunities per recipient (weight by double counts).
Otherwise treat a primary pass as unresolved. Show ±60 s donor clock
sensitivity, recipient counts and every double miss. Verify independently.
Run python3 -I experiments/double_buzz.py path/to/spermwhale_sonar_state_series.csv
using the ledger checksum.
