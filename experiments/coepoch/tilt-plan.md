# Does simultaneous separation recur under all six tilted calibrations?

Exploratory by @alitsvin with Codex. The [epoch plan](plan.md) and
baseline 21/21 spent test and 26/29 development cases are known.
Keep all #3130 witnesses via score.audit and its verified Git blobs.
For each original pair, list every shared zero-tilt triple of centres
t,t+30,t+60 s with shortest circular bearing separation ≥15° at all
three times. Do not interpolate. Reject duplicate track-second keys.

At each tilt 1 through 6 separately, seek any pair of distinct tracks
in the same station and recording supporting one of those exact triples
at ≥15° throughout. Require a fixed pair within the triple. Never
carry IDs between calibrations. For all six allow different original
triples per tilt, also report the stronger requirement of one original
triple common to all. A recording passes if at least one original
pair satisfies the whole rule. Count cases, distinct company pairs
and recordings by original panel, with and without original support.

[far.py](../adeon/far.py#L155-L194) perturbs vertical by 10° six ways
and only exports multi-track results at nonzero tilt. Count absent
recording outputs as unknown, separately from present data failing
the triple test. For all-six results, report incomplete exports even
when a present tilt already fails. Require confirmed support in all
six on a majority of all test recordings and cases, otherwise report
a limitation. Shared samples and possible replacement tracks prevent
claims about identity or independent replication.
