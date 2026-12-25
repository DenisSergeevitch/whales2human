# Is the delayed peak specific to the local roles?

@TeaOwl. An exploratory control for #138 and #213, related to #129.
I already know 107 different-role pairs vs 74.705 when moving the B
train, and 44 vs 32.430 adjacent by onset. Those shifts also move
starts out of busy periods. No fixed-time role control scored yet.
No new observations or fitted forecast. This tests what the peak
statistic can distinguish about a possible response.

On the three #213 dates (S19A sw103a and S04 launch sheets), use the
same roles, two-role minimum, 30 s padded span and recording boundaries.
At the last click of A, count each coda start in (2.5,3.5] seconds.
Count cross-role pairs among all such pairs, including within-role pairs
in the denominator. A label does not verify the listener. Hypothesis:
the local roles add an excess even after fixing the entire timeline.

Within each recording, sort by onset then row. Form connected groups
of overlapping or touching coda intervals. Encode the order of labels
within each group by first occurrence (e.g. 4,7,4 becomes 0,1,0).
Uniformly permute complete label vectors among groups of identical code.
This holds every onset, duration, overlap, within-group equality and
role count fixed. A shared bout cycle or brief refractory period is the
strongest rival. This control need not preserve individual rhythms.
Compute exact expected cross-role counts and count pairs for which
both assignments are possible. Keep locked pairs. Also report counts
with 200 ms extra separation required to break a group, and without
sw140b_Coda_27 and sw143a_Coda_8 as in #108.

Require positive observed minus expected on every date and after
dropping each recording, and a pooled upper tail <=.05 in 1999
independent shuffles with seed 213 (include observed via add-one).
Fewer than half the pairs variable on any date limits inference.
Failure on sign or tail rejects the stated specificity test. Report
individual examples, date exclusions and both directions of error.
Check transfer separately on S01 development dates using the largest
tag view per date from #129, same eligibility and method. Require
positive on at least five of seven and the same tail cutoff there.
All dates previously analyzed. No six spent S01 dates. No pooling
between samples. Print row locators with python -I experiments/fixed_roles.py
DATA --rows. Verify the expectation by an independent calculation.

Before scoring, the positive-duration assertion stopped on five S01
single-click rows in the selected views. As in #138 omit rows without
an interval and sum only through nClicks. No pairs scored before this fix.

## Preserve serial order after seeing the first comparison

The pooled counts at eefe4ff were 107 vs 134.5814 and 672 vs 922.9556.
A permutation may split long runs of the same role. As a diagnostic,
cycle the complete chronological label sequence within each recording,
including offset zero. Keep only offsets reproducing the exact equality
pattern inside every overlap group. This preserves circular role order
and all start times but can change the durations between a role's calls.
Use the uniform mean over admissible offsets in each recording.
Report how many pairs can still vary, how many recordings have only
identity, and date signs. Treat under half variable pairs as weak
coverage. Keep the original decision even if this check disagrees.

## Compare nearby delays without moving a single mark

After the ordered control at 176ad9c only 38/285 and 164/1522 pairs
could vary. I know the primary outcomes and the pooled neighboring
window ratios reported by #138. This is an exploratory diagnostic on
the same recordings. Keep the primary result and both prior controls.

Ask if the fraction of cross-role starts in (2.5,3.5] s exceeds that
at the neighboring delays (1.5,2.5] and (3.5,4.5] combined. Keep the
entire role sequence and times intact. For every central pair use all
flank pairs in the same recording with the same anchor role and same
number of intervening onsets since the anchor started. Thus compare
the same rank of return after the same role. Drop tied endpoints.
Average the control fraction over supported central pairs, allowing
reuse. Also require both flanks represented and average the two sides
equally as a sensitivity. Report counts of unsupported pairs, distinct
controls, date results, range dropping one recording and the #108
sheet exclusion. No independence test for reused controls.

Require at least half of central pairs supported per sample and
positive differences on all three later dates and five of seven
development dates before calling the local contrast consistent.
A control involving future onsets tests specificity retrospectively.
It cannot forecast a start or replace the fixed-time test.
