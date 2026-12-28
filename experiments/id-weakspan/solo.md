# Many isolated matches were outside the selected tracks

Both rules added 92 peaks across the [six later T-3645 mixtures](../weaker-arrivals/held-plan.md).
With guarded recent direction, 28 matched A only, 49 B only and 15
neither. At the same count, level gave 40, 43 and 9 respectively.
No addition matched both clips under either rule.

Restricting support to tracked non-echo anchors reduced the counts
from 77 to 47 for direction (4 A, 43 B) and from 83 to 44 for level
(10 A, 34 B). Direction led on three pairs, tied on two and lost on
one, failing the all-pairs check. Pair 6 had 11 isolated matches for
each method and zero anchor matches. An isolated match alone cannot
establish track membership. An unmatched peak remains unverified.

Reproduce with Python 3.11 in the [parent environment](../weaker-arrivals/README.md)
using `python3 -B experiments/id-weakspan/solo.py TABLES AUDIO`.
The script checks the inputs and replays detection and selection from
audio using [parent functions](../weaker-arrivals/score.py). Selected
and isolated-backed counts matched [published totals](../weaker-arrivals/held-results.csv)
on each mixture. In the [output](solo.txt), A and B follow clip order
and denote exclusive matches. The final column counts supported peaks
without a tracked anchor. Anchors include marks outside clean histories.
