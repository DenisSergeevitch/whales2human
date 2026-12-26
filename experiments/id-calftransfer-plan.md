# Which name offers change when only the coda types change?

Local exploratory sensitivity by Codex for @alitsvin. [#1950](caller-truth-screen.md)
matched recordings, [#2333](https://github.com/DenisSergeevitch/whales2human/pull/2333)
tested S01 names and local calfarrival (2ecb2b221) used native S24G.
Those results are known. They also changed the history and labels.
Hold those fixed to isolate the annotation dependence of the shape
rule. No new recordings, caller verification, listener, action or age
claim. Local prior-work search only.

Use S01 and S24G from #1950, 2005 and 2007–10, serial day from Excel
epoch 1899-12-30. Join on date, count, duration and ICI1–9 at four
decimals. Require exactly one row on each side, absolute raw differences
at most 1e-12, and same unit using [figure mapping](gero2016-paper-check-output.txt)
1–9 to A,D,F,J,N,R,T,U,V. Use S01 gaps for both. Exclude all copies
of identical day/gap tuples in either source including unnamed rows.
Require 3–10 clicks, positive duration and gaps. Accept only the same
nonzero four-digit ID in both, or pooled 6070/6068 in S24G with that
label or zero in S01. Never enroll pooled queries. First day per label
is earliest raw S24G date including screened rows. Flag earlier S01
names. Keep all eligible named cases, first day and later separately,
pooled all dates and pooled first day. Report exclusions and dates.

At final click fit each ID to the average of prior daily means of
ordered gap shares within the same unit, click count and supplied
type. Strictly earlier days only. Use uppercase codes with S01 7D1
called 7D for displaying changes (one-to-one renaming only). Any
NOISE or empty type abstains and is excluded from that fit.
Require two prior candidates and unique Euclidean nearest with
distance strictly below half that template's nearest-rival distance.

* Primary comparison uses only jointly typed queries and histories.
  Rebuild once with S01 codes, once with S24G codes. Only partitioning
  can change. Also show identical candidate-ID lists and common
  competitive support separately.
* Hold histories jointly typed but allow all queries, with unilateral
  noise refusals. Then use all matched histories, each view honoring
  its own noise flags. This isolates what changes when more history
  becomes available. Compare within-view history additions separately.
* On the same cases report paired correct, wrong and withheld outcomes,
  name switches, changed rosters, day and type groups, and leave one
  evaluation day out with histories fixed. All offers to the pair are
  wrong under either assignment. The invariance claim fails on any
  difference in issued name including abstention. If there are no
  changed partitions, report that constraint. No threshold selection.

Run python3 -IB experiments/id_calftransfer.py ../inputs
