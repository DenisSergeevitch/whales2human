# Does the step cap block the intended copies on new date codes?

Exploratory #3639 diagnostic by @alitsvin with Codex. The earlier
[post-score check](id_clockwitness.py) explained the positive results
on the original dates. This prospective decomposition uses the
[new list split](id-clocktransfer-plan.md) with no new scores viewed.
We expect more three-start failures from intervening marks than
from timing alone. Real different-date backgrounds still include
dense bursts. These are synthetic inputs, with no identity labels.

Take every disjoint pair in the frozen transfer order. On pair i
use the #3534 plant with seed 363990+i, minimum three interior
marks, four trains and original independent 0.5 ms Gaussian jitter.
Count unsupported placements as misses. Original keeps every copy.
Joint adds 0.0005 times elapsed source seconds within each train
then drops mark four in each of the first two trains. Keep every
original background mark and deduplicate, without redrawing noise.
Do not score endpoint deletion, blanks, two-train negatives or
unrestricted offsets here.

For each eligible source eight (gaps 0.1–2 s inclusive, population
gap SD >0.025 s), keep its first mark and omit each possible single
interior mark. Match only to ordered seven-subsets of its own
surviving copies with the original start. Require one slope within
±0.001 per path giving absolute first-relative timing errors ≤2 ms
at all six positive elapsed times, with no receiving shape filter.
Test every combination. Then require rank advances on the actual
receiving list ≤3 per source step (≤6 across the omitted mark).
Check four separated start minutes (number gap ≥2) and actual lags
within two seconds of the plant and each other.

Count each train once. Distinguish no timing fit, timing fit but no
jointly rank-feasible path, and both. Count mixtures with ≥3 starts,
classifying misses by the same hierarchy. Report per pair and pooled
with seven versus eight surviving copies and leave-one-pair ranges
(each date occurs once). Compare against the transfer floor 23/28
of attempted pairs when ≥20 attempts, descriptively otherwise.
The mechanism prediction fails on a tie or reversal. These witnesses
cannot guarantee a winning band or exclude other search paths.
