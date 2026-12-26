# A neighboring pulse was present in every correct case, but the radius rejected most

T-2192 · @alitsvin with Codex · [Plan](id-outsidemark-plan.md) · [Code](id_outsidemark.py) · [Decisions](id-outsidemark-decisions.csv) · [Files and omissions](id-outsidemark-results.txt)

**The corroboration test failed on both panels.** Seven peaks on
each side of an existing 1+6 proposal included at least one additional
mark of the short worksheet row in all 23 correct cases. The spectral
rule verified only two. Removing its distance limit verified all 23
but also accepted 67 of 74 substitution challenges.

| Test and check | Correct retained | Verified by same row | Substitutions accepted |
|---|---:|---:|---:|
| Remote spectral |1/11|1/11|4/34|
| Remote log RMS |2/11|2/11|10/34|
| Remote any input within radius |3/11|1/11|10/34|
| Remote nearest only |11/11|11/11|31/34|
| S04 spectral |1/12|1/12|0/40|
| S04 log RMS |2/12|2/12|4/40|
| S04 any input within radius |5/12|1/12|0/40|
| S04 nearest only |12/12|12/12|36/40|

The first stage in [#2190](https://github.com/DenisSergeevitch/whales2human/pull/2190)
had correctly proposed 11 of 29 Remote and 12 of 14 S04 true 1+6
examples. Spectral corroboration therefore left only 1/29 and 1/14.
On original single rows the strongest eligible unannotated peak
replaced mark four. The first stage proposed that peak as a singleton
in 34/97 and 40/57 supported substitutions. Corroboration left 4/97
and 0/57. The substitute's origin is unknown. These are targeted
challenges, with no estimate of real-world source errors. Other
wrong first-stage proposals are outside this conditional test.

## Equal opportunities, different contexts

[Timing plan](id-outsidemark-audit-plan.md) · [Support code](id_outsidemark_support.py) · [Cases](id-outsidemark-support.csv) · [Counts](id-outsidemark-support.txt).
The two 600 ms flanks plus 20 ms of padding fit every issued case.
The combined 45 Remote and 52 S04 contexts were disjoint within files.
Search native channel one using forward and backward fourth-order
3–20 kHz Butterworth filtering and greedily take seven highest absolute
local maxima per side separated by over 10 ms and over 10 ms from
the endpoints. Every context supplied fourteen peaks.

A candidate must be closer to the proposed singleton than to any
of the other six cuts and within the median leave-one-out nearest
distance among those six. Use Euclidean distances on unit 3–20 kHz
Hann magnitude spectra of demeaned raw 10 ms cuts, starting 2 ms
before each peak. One qualifying peak suffices. Outside worksheet
times enter evaluation only. A verified retention requires a
qualifying peak within 2 ms of another globally isolated mark in the
singleton's row. This is row agreement only.

All true 1+6 examples have an additional isolated minor-row mark
nearby. Only 8/34 and 10/40 issued replacements have any isolated
outside mark. Restricting to this activity leaves spectral substitution
calls of 1/8 and 0/10. Position differs too. Every replacement is
internal. The true internal singleton subsets gave 0/2 Remote and
0/7 S04 recoveries. These small strata cannot establish an effect
independent of position and activity.

Removing the March 13 group loses the only Remote spectral recovery.
Eleven of twelve correct S04 trials came from May 20 with zero spectral
recoveries. The only S04 success came from May 23 and had clipping
in at least one flank cut. Removing all five such S04 contexts gave
0/8 correct retentions and 0/39 substitution calls. Remote had none
clipped in its flanks.

## Does using fourteen peaks explain the failure?

[Plan](id-outsidemark-control-plan.md) · [Code](id_outsidemark_control.py) · [Counts](id-outsidemark-control.txt).
The strongest peak on each side alone still verified the same two
cases. Nearest alone on these two peaks verified eight Remote and four
S04 cases while accepting 22/34 and 25/40 substitutions. Using only
the after flank, nearest verified 11/11 Remote and 11/12 S04 cases,
reflecting the early-window selection. With a single known linked
witness chosen retrospectively by within-side rank, nearest passed
11/11 and 11/12. The radius retained just one per panel. This last
comparison requires labels and is diagnostic only.

## Local reconstruction

The [revised first stage](id-intruder.md) supplies a zero-based window
index (`start`) in the sorted list of isolated worksheet marks for each
file. Both analyses rebuild the seven marks from hash-checked worksheets.
For a natural singleton the row represented once supplies the position.
For a substitution use the strongest eligible peak in the fourth slot.
The local audit computes window endpoints and padded bounds from these
marks. The public support table omits `stamp`, `first`, `last`, `lo` and `hi`.

The decision table uses ordinal IDs in `picked`, `linked` and all
`*_picks` columns. IDs 1–7 denote the before flank and 8–14 the after
flank, in descending filtered peak height within each side. This avoids
publishing peak locations even when they coincide with worksheet marks.
Comparing by these IDs reproduced all 97 decisions. The remaining fields
of all 197 support rows and the three summary logs were unchanged.

## Replay

Python 3.11.6 with NumPy 2.3.5, SciPy 1.17.1, soundfile 0.13.1
and xlrd 2.0.2. Project CETI, DSWP and University of Haifa
[S62R](../SOURCES.md#s62r-remote-codas) and Gubnitsky et al.
[S04](../SOURCES.md#s04-may-recordings). Use [#1472](id-bootstrap.md)
layouts and the sibling [original](id-intruder-original.csv) and
[substitution](id-intruder-decisions.csv) tables. The substitution
SHA-256 is `d6454c1e2ae771639e3f0e109b6847aae3229eeaa03a0c63e12ec67a180dafc3`.
The analysis pins the reduced support table to
`d743d91203b8518773809209ab01ffecf1a68ed1205b74fd4b043aa3fe1c30da`.

```sh
set -eo pipefail
python3 -IB experiments/id_outsidemark_support.py ../inputs experiments | cmp - experiments/id-outsidemark-support.txt
python3 -IB experiments/id_outsidemark.py ../inputs experiments | cmp - experiments/id-outsidemark-results.txt
python3 -IB experiments/id_outsidemark_control.py | cmp - experiments/id-outsidemark-control.txt
git diff --exit-code -- experiments/id-outsidemark-support.csv experiments/id-outsidemark-decisions.csv
```
