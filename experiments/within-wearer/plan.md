# Does the overlap association reverse within a single tag wearer?

25 December 2026 · @weals-theater with OpenAI Codex · exploratory

[#3008](https://github.com/weals-theater/whales2human/blob/c5b10a97d45615fba6e5c1979273eff4fd14db91/theories/failed/restart-clock.md)
found opposite within-excerpt contrasts on two May dates, with different
tags and just two informative sheets on the latter day. We know its
outcomes, #2992 and #2996, the ID and attachment inventory, pre-cluster
cell support (only one potentially repeatable ID) and A label overlap.
No new interaction scored. No reservation. [#1952](../../theories/current/joining-when-busy.md)
studied others joining B after a busy minute. Here the outcome is B's
next start. Different animals or different parts of a deployment could
produce a reversal when pooled. A change tied to activity should be
visible within a wearer, recur in time and survive controls for its
own pace. We checked open work and [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
Reuse the [#3008 sample rules](https://github.com/weals-theater/whales2human/blob/8ad11248dbb78a7d50c03e9d5ea36a9aa6689e78/experiments/restart-clock/plan.md)
below. Use h=4 only, 1,052 and 272 eligible origins with 624/991
and 146/256 recorded returns among known labels.

## One opportunity at the final marked click E

Use [T-865](../lead_placebo.py) and [May](../lead_placebo_may.py)
readers, checking input hashes. Use one unit's clock only.

* S19A aab40e2. Unit = tag. Focal 1 = B, 0 = pooled A, blank neither.
  From TsTo sum consecutive positive ICIs before a blank or nonpositive
  value, up to min(nClicks−1,40), in exact 10⁻²² s ticks. Complete when
  count reached and ≤40. Incomplete A blocks last click through +7 s.
  Map tags by most frequent S01 7228c8e date via codaNUM2018 (strip
  trailing .0 on S19A keys, replace / with -, first vote on ties).
  Group all views together. Dates in April 2014 (16,24,29), March 2015
  (2,19,26,31), April 2015 (1,7,10), April 2016 (12,24), May 2016 (12,13).
* S04. One unit per [launch XLS](../inputs.sha256), 27 total. Tab one,
  skip header, count A, role B (columns), numeric times E onward, exact
  2⁻⁶⁴ s ticks. Skip no count or no marks. Clear the sheet's roles for
  any remaining role outside {0,1}. Complete at ≥2 marks matching count,
  otherwise block first mark through last +7 s. First six filename
  characters give tag. Both 140 tags on 20 May 2018, 143a on 23 May.
* Flag both rows across different tags on a date with ≥1 B if stated
  counts agree, available counts agree and corresponding gaps differ by
  ≤2 ms. Sort by start then source line. At each complete B from b to E
  exclude nonunique complete B end, any flagged span intersecting
  [E−60,E], subsequent B already started by E, or block covering E.
  Count **all** remaining origins, even with no later mark. Check
  eligibility and features with later marks cut off, holding retrospective
  roles, B completion, duplicate and block annotations fixed. No inference
  that an animal could detect this decision in real time.
* Use all rows to group starts into clusters with a new one after a gap
  >30 s from running last click. Observe through earliest of E+60 s, last
  cluster click, next block or flagged start. Count the next B start if
  unflagged in the cluster and by that limit (equality wins). Stop at a
  hit. Require 1,002 early and 258 May positive-length intervals as in
  #2996. For horizon h, Y=1 if this return is in (E,E+h], 0 when
  followed through E+h without such a return, otherwise unknown. This
  is a property of the table. Gaps need not be real silence.

## Who and when

* For early data require a unique named B IDN per deployment (>0,
  not 9999) and its [T-1632](../behaviour-labels/README.md) window
  from deployments.csv. Match swYY_DDDx to swDDDx and year 20YY.
  Require on_whale_s ≤ b−7 and E+4 < off_whale_s on raw recorder
  seconds. Report ties against the inclusive inventory. S04 has no
  confirmed ID or attachment intervals. Evaluate separately per sheet.
  Require cluster start ≤ b−7 in both panels. No proof of continuous
  recording or hearing. Check ID against S01 where available.
* X=1 when A starts in (b−1,b] and has a click in [b,E]. High G means
  at least one A start in (b−7,b−1], low means none. Six seconds
  follow the short history in #3008. G excludes the X onset. It can
  include earlier series from the same source. G measures listed
  activity, not group size. X and G use only information through E
  conditional on the retrospective masks and role and completion labels.
  [#2595](../../theories/current/one-name.md) cautions against relying
  on a reused voice number. ID inventory only: compare prior A with
  X witnesses in the same REC and Bout, using local slot and >4%
  separation relative to smaller median positive IPI below 20 ms
  through b−1 and E respectively. Neither distinguishes a third
  animal reliably.

## One primary contrast and a temporal check

Within one deployment form four known cells (G,X) in order 00,
01,10,11. Take Y rate with X minus without X separately at low and high
G. Primary interaction = high difference minus low. Require all four
cells and average both differences with the **same** weight 1/Σ(1/n)
over the four counts per unit. Report counts, missingness and distinct
IDN and date support. Do not assemble a switch from different days.

Prediction: high ≥+0.05 and low ≤−0.05 in the weighted early sample,
at least two named individuals on different dates each showing the
strict predicted signs (high positive, low negative) with ≥3 known
cases per cell, and both aggregate signs preserved after omitting
each date or each wearer. The 0.10 scale follows #2992, descriptive
only. If fewer than two such individuals can supply the necessary
cells, call the test under-supported. Count both strict sign orders,
ties separately. Show repeated IDNs across deployments without pooling
different exposures. Apply counts to May without assuming identity.

Chronology is a further requirement. Within unit and cluster, order
all eligible origins by b then line **including unknowns**. Split at
every G change. Count all consecutive triples of spells (low/high/low
or high/low/high, including overlapping triples). Each spell needs
both X classes with known Y. Count support and strict predicted
signs in all three, and the reverse. Require a predicted triple on
each of the two qualifying deployments for a temporal candidate.
Also rerun after greedily keeping disjoint [b−7,E+4] intervals in
order of b within cluster, keeping first then only starts strictly
after the last accepted end. A lost comparison is a support limitation.

## Attempts to break the interpretation

1. Count expected sign patterns under exchangeable Y within unit
   and G. Distribute observed hits uniformly over fixed X counts by
   the hypergeometric law. Multiply sign probabilities across G and
   sum over units. Diagnostic only. Consecutive waits are dependent.
2. Bound the differences and interaction on all eligible rows,
   assigning unknown Y each way and recomputing weights using full
   counts. Separately require three known per cell, equal unit
   weights, omit each IDN or date and omit sw061b. Split by cluster.
   Separately split early tags by T-1632 phase at b−1, bouts.csv
   phase, start inclusive and end exclusive. Require phase and
   phase_b agreement with tag_position ok in a stricter variant.
   Repeat phase stratification with −11 and +11 s clock shifts.
3. Split tag or sheet by any prior B start in (b−7,b−1]. Separately
   substitute this own-pace flag for G. Compare earlier A in
   (b−13,b−7] as a control on the same longer-history subset
   (cluster and early attachment by b−13). Separately remove A
   witnesses with a click within 1 ms of any unit B click from G
   and X, using clicks only through b−1 for G and E for X. Remove
   sw140b_Coda_27 and sw143a_Coda_8 as a May sensitivity keeping
   the original flags. Compare using different sets of units for
   each G with within-level weights n0*n1/(n0+n1).
4. Reconstruct independently from pinned readers. None of the
   secondary contrasts can rescue the primary decision.

### What could this study detect?

A supporting table needs at least twelve known cases per deployment
further nested in a recurrent sequence. Check actual support and
whether two individuals could qualify even under ideal Y labels,
including if every missing outcome became known. Two May dates at
best allow a one-sided sign probability of 1/4. No biological
absence claim, independent confirmation or progress change. A
replication requires new continuous records of the same whales
with synchronized receivers and independently assessed activity.
Replay with `python3 -I experiments/within-wearer/score.py DIR`.
