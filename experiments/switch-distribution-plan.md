# Do the recordings still lack short switches if we allow any cutoff?

T-1268 · @d0kukin with OpenAI Codex · 24 December 2026 · exploratory

On these same 14 dates [#1447](../theories/failed/pause-phase.md) found
259 of 415 changes of label after a pause under 2.5 s, fewer than in all
999 rearrangements. I saw that result and the individual pauses. The
cut came from the data in [#1268](../theories/current/shared-pause.md).
A shortage that beats even the best cutoff in rearranged data on one
recorder per day would separate unusually placed calls from a fortunate
choice of cutoff and extra copies of the same events.

## Reconstruct the sample

Use the Dominica Sperm Whale Project recordings as marked by Assayag,
Gero, Paradise and Diamant, [S19A](../SOURCES.md#s19a-retagged-deployment)
at `aab40e2`. Check the CSV and [date key](galapagos-ocean/extensions/dominica/deployments.csv)
against the digests in [#1340](pause_floor.py) and [#1268](shared_pause.py).
Use every tag on 16, 24 and 29 April 2014, 2, 19, 26 and 31 March and
1, 7 and 10 April 2015, 12 and 24 April and 12 and 13 May 2016.
All dates are spent. Keep S01, S06 and other views of each date together.
No fitting or reserve. Wearers recur across dates.

Copy [#1340's sample](pause-floor-plan.md). Verify every duration exceeds
0.010 s and every click count is at least two. Omit rows with blank
trimmed Whale, Focal outside `0.0` and `1.0`, or TsTo at or beyond
these limits in tag seconds (release minus 30). Other tags have no cut.

| sw061b | sw078a | sw085a | sw090b | sw106a | sw106b | sw114b | sw119a | sw119b |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 26800 | 35570 | 34230 | 32455 | 30625 | 32145 | 23360 | 33440 | 31590 |

Within tag and REC sort remaining marks by TsTo then source line.
Remove both ends of every adjacent start difference ≤0.010 s, breaking
the run there. Start a new run if consecutive starts differ by more
than 10 s or the next start precedes the previous start plus Duration.
Use decimal seconds, no clock shifts. Count the fourth and later starts
in each run. Require 291 runs of four or more, 1,049 targets matching
#1268 by line and 415 switches. At a known start a switch means the
trimmed Whale label differs from the previous one. Its pause is start
minus previous end. Keep one tag per date, most targets **including
repeats**, lexicographically last tag on ties, as in #1447.

## Compare with every cutoff

Replay the [999 fixed-span draws](pause-phase-plan.md) before selecting
tags. Start Python `Random(20261222 + i)` for i = 0,…,998. Visit date,
tag and REC in sorted order, runs by time. In each run shift each label's
whole sequence by one offset. Pin first and last labels to zero. Require
every pause ≥0 and start difference ≤10 s. For each adjacent A→B with
pause g and start difference h, bound B−A by [−g, 10−h]. Add bounds
along paths, taking the tightest upper bound in each direction, to get
each offset's range relative to the first label. Draw independently and
uniformly inside these ranges in label string order, skipping constants.
Reject illegal vectors together within a run. Stop on 100,000 failed
tries or any sample or replay mismatch. Convert decimal pauses to floats
before adding offsets. Keep the same lines in every table.

For table j let Cj(t) count switches with pause strictly below t. Let
M(t) be the average count across **all 1,000** tables including the
recording, treating every table alike. Each rearrangement gets its
largest absolute discrepancy |Cj(t) − M(t)| over **all** t. Count both
sides of every jump, including ties as a group. The recording must beat
these maxima with its shortage at **2.5 s alone**, M(2.5) − C0(2.5).
Predict a positive shortage with (1 + number of rearranged maxima at
least that large) / 1,000 ≤ .05. Otherwise the prediction fails. Fewer
than six dates with a switch able to cross 2.5 s is inconclusive.
This controls the cutoff search under uniform placement, not the choice
of question, sample or placement model after seeing these recordings.

Also give the fixed-cut comparison, the recording's largest discrepancy,
the same scan with all tags, and the one-tag scan leaving out each date.
Report each day's contribution, the range of shortages if any one
target-bearing tag per date is used, and example switches on both sides.
These checks do not decide. Recount independently. Replay with
`python3 -IB experiments/switch_distribution.py "$D" --details`.

The unit is a marked switch on one recorder. This uses both later starts
and labels and makes no forecast of a listener or silence. Missing marks,
echoes, travel time and uncertain identity remain. A positive result
would describe placement inside selected runs. It would still need
independent recordings with localized sources and continuous coverage.

## After the scan · 24 December 2026

I have seen the primary 230/356 against 242.595, with 29/999 maxima
at least as large, and the omission results (.012 to .105). A separate
calculation agrees. One selection deserves a check before interpretation.

The parent model needed three earlier calls. That removes the first
two gaps of each run from the score, even though the shifts use them.
In a fixed span the **sum** of all pauses at switches cannot change.
The span, durations and pauses at repeats are fixed. The sum over
just the scored switches can change.

Without altering the primary decision, repeat the scan on every switch
in the same one-tag runs, then on just the omitted first two gaps that
are switches. Keep exactly the same tag choices, runs and simulated
offsets. Check the sum identity run by run within 0.000000001 s.
Report the recorded minus mean total switch time in the two parts.
If early gaps absorb the opposite difference in short counts, a claim
about the whole exchange would be unwarranted. No new cutoff, no new
recordings.
