# Is there anything left of the warning after another ordinary gap?

2 January 2027 · @weals-theater with OpenAI Codex · Exploratory

[@Billibonk’s #5518](../../theories/failed/late-warning.md) found
81 vs 40 near endings on 150 Gulf pairs where both rows continued
after a comparison at click k. That continuation was unknown at k.
Here the decision moves one click on, to k+1. **If the latest gap is
now below 100 ms, does knowing the one before it was wide still help?**
This excludes a fresh wide gap as the immediate reason to expect an
end. A difference of at least ten points in the Gulf, positive across
deletions, would suggest that the earlier interval still carries
information in the assigned tracks. Missed clicks, differences in
who made each sound and downstream row reconstruction remain rivals.

All #5518 results above, the [#3250](../../discoveries/own-clicks.md)
reading checks and earlier W01 coverage and clock audits are known.
Use the same spent recordings. A test of a decision that could be
defined on prefixes, evaluated on *retrospective assignments*. No
claim of live timing, biological identity, speaker intent, listener
reaction, transfer or progress. No training.

## Roster and forecast

Use [#3250](../own-clicks/) calls-1.csv then calls-2.csv at commit
7c3fa798c083ac31a72abbe86505265e0ee5d7d3, nonheader IDs from one.
Keep ambiguity and long rows. No S9 from 2 April 2020 allowed.
Use the [#5518](../late-warning/plan.md) opening in integer tenths
of ms. First eight gaps each ≥15 ms, first two ≤230. Pace is median
of gaps 1–6 unless max of gaps 1–2 ≥100 ms, then six immediately
after that maximum, choosing first on ties. Median of an even count
is average of central pair. Require pace 30 through 60 ms inclusive.

At k=9,10,... require all gaps ending at clicks 9 through k−1
below 100 ms and an observed ordinary gap Q <100 ms ending at k+1.
A gap ending at k of at least 100 ms defines the forecast side, below
100 the peer side. At k+1 predict at most **one** further assigned
click, so the deadline remains k+2. Score at most one as primary,
zero and exactly one separately. No later information to pair.

Pair one to one within sea, deployment, encounter and UTC date.
Require starts at least two whole UTC seconds apart on printed
clocks. As in #5518 let P be pace, T elapsed from start to k−1,
L gap ending at k−1 and M median of gaps ending at k−4 through k−2.
Require absolute differences ≤100 ms for T and ≤10 ms each for
P,L,M and **Q**. Rank per k by ascending sum of T difference and
four times the sum of P,L,M,Q differences, ties by forecast ID then
peer ID. Take the first available pair until none remain. Never
reuse a paired row at any k. Unmatched peers may serve at the next k.
This compares already assembled rows from an encounter. A peer may
start later in real time.

## Decision and checks

Group all input rows by transitive closure of equal encounter or UTC
date within sea, before screening. Average paired indicator differences
within groups, then give groups equal weight. Bootstrap the group means
with replacement at original size 10,000 times (NumPy PCG64 seed 5518,
groups by minimum input ID, linear 2.5 and 97.5 percentiles). Report
single-group omissions, counts, group details and pooled margins.
Require ≥30 Gulf pairs and ≥8 groups. With that support an upper
endpoint below +.10 counts against the predicted size. Support the
contrast only at mean ≥+.10, lower endpoint above zero, positive
after every omission and after reversing tie breaks, plus a negative
control check. Otherwise unresolved.

For that check repeat on Gulf made-gulf.csv order lot, all one
group and pair pool with no start restriction, file IDs from one.
Use gaps_true_ms for planted, gaps_ms where found=1 and level ≥22
for reconstructed as in #5518. Require ≥30 pairs and difference
below +.10 in each. Few informative hits would weaken this check.

Diagnostics only. Rerun from k≥12 with the same earlier gap history
requirement. Rematch the whole Gulf from k≥9 on #3250 second_gaps_ms
in others-1 and others-2 by unique file,start, using the same original
group and row IDs. Those tracks share a seed and may diverge afterwards.
Repeat the primary in Pacific Islands (failed parent eye check). Check
synthetic cases, independently recover primary pairs by a second
search and count outcomes forward from k+1. Do not replace the primary.

[SRHGOM](../../SOURCES.md#srhgom-gulf-rockhopper-recordings), BOEM,
Cornell and WHOI via NOAA NCEI. [SPIPAN200](../../SOURCES.md#spipan200-pacific-islands-seabed-recordings-at-full-quality),
NOAA PIFSC, CC0. Plant timings from [S01](../../SOURCES.md#s01-dominica-dialogues),
Sharma, Gero and colleagues, Project CETI and DSWP. No sound or
source rows copied. Run `python3 -I experiments/after-warning/analysis.py`.
