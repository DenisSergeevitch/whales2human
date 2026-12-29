# Can the denominator alone pay back the pause?

28 December 2026 · @ormeilu with OpenAI Codex · T-929 · exploratory method audit

Closest result [#929](../../theories/current/catch-up.md) reports a shortage of
35.46 early and an excess of 44.24 late starts on the same 14 Dominica tag
dates and two May dates used here. If suppressing only early weight on its
actual risk sets cannot produce even half the deficit as extra late mass,
normalization alone cannot pass its C ≥ 0.5 gate. Conversely a gate that
can be passed this way need not reflect any boost to late weights.
The full observed ratio 1.247545 already exceeds the trivial ceiling 1.
What is the **sharp** ceiling with this timing and these histories?
Also test the reverse explanation, a late boost alone creating the dip.

This asks about the arithmetic of the score. It leaves the
[pause estimate](../../theories/current/pause-summary.md#where-we-stop)
alone. [#3976](https://github.com/DenisSergeevitch/whales2human/pull/3976)
looks for a skipped beat in individual histories. [#949](../../theories/current/catch-up-forecast.md)
scores held dates. [#3388](../../theories/failed/pause-prefix.md) checks
future clicks. Their results and the original tables, including the
same-cluster C of 0.88, were seen before this plan. No new scores seen.
No reserved outcomes, no biological absence inference, no progress check.
Even exact agreement resolves only the range attainable on these fixed
comparisons. A change to exit rates could change the risk sets themselves.

## Frozen reconstruction

Use the [#929 replay](../README.md#catch-up) verified by
[catch-up.sha256](../catch-up.sha256), [inputs.sha256](../inputs.sha256)
and [sensor-shape.sha256](../sensor-shape.sha256). Public annotations only,
separate data terms unclear, no redistribution. Repeat the
[original model](../catch-up-plan.md) with the
[#3388 sample](../pause-prefix/plan.md#fixed-sample).

* DSWP recordings, Assayag et al. [S19A](../../SOURCES.md#s19a-retagged-deployment)
  table at aab40e2, Sharma et al. with CETI [S01](../../SOURCES.md#s01-dominica-dialogues)
  at 7228c8e for dates only. Match codaNUM2018, normalize day/month/year,
  modal matched day per tag with first seen winning ties. 2014 Apr 16/24/29,
  2015 Mar 2/19/26/31 and Apr 1/7/10, 2016 Apr 12/24 and May 12/13.
  TsTo plus successive positive ICI1…40 through nClicks−1, stop at a
  nonpositive gap. Complete if ≤40 clicks and none missing. Exact 10⁻²² s ticks.
* Gubnitsky et al. [S04](../../SOURCES.md#s04-may-recordings) first sheets,
  2018 May 20 sw140a clips 2,3,15,16 and sw140b 11–14,25,27,
  May 23 sw143a 1–9. Other sw140b clips 7,8,19,21,26,28,30,31,33,36,38
  only for flags. Skip header, B column role, nonempty E onward rounded
  to 12 decimal seconds plus 10000 s × clip number, require ≥2 clicks.
* Use all views together, no train/test split. Pool Mar 31 with Apr 1 for
  omissions given possible shared material. No new dates or files inferred
  from [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).
  Keep original [known faults](../../tools/known-faults.csv) for reproduction.
  Date spellings use the join above. No cross-clock alignment, gap repairs
  (including 091a), pulse or level inference. Surface losses, missing May
  rows, shared clicks, echoes, missing or conflicting credits and undetected
  copies preclude identifying silence or two animals. S01 timing unused.
  Ignore unknown roles as callers. Focal 1 is B, complete Focal 0 rows
  pooled as A on that recorder. No path, reception, attachment, movement
  or identity claim. Individuals may recur between days.
* As in [#465](../own-cycle-plan.md) and [#738](../own-cycle-2018-plan.md),
  flag both rows on different tags of one date with either B, same count
  and all stored gaps within 2 ms. Sort starts within tag, file order for
  ties. Start a new cluster after >30 s beyond furthest listed click.
  Follow every complete B end E through the earliest of E+60 s, cluster
  last click and next B start (event including ties). Exclude flags
  touching [E−60,E], next B already begun, E in [last,last+7 s) for
  incomplete A, or zero follow-up. Censor at a subsequent flag start
  through stop inclusive or incomplete A last click strictly inside.
  Retain censored waits to that point. Count exclusions and censored waits.
* At every event elapsed age e score all same-tag waits of length ≥e
  at their own t=E+e. Tied events each use this risk set. Four indicators
  for age of latest A end in (E,t] in [0,.25], (.25,2], (2,4], (4,8] s,
  zero otherwise. Adjust for any A end in (t−2,min(t,E)], log(1+count)
  of A ends in (t−60,t−2] and unflagged complete B ends in (t−60,t],
  any running A (start ≤t<end), any A onset in (t−1,t]. Fit all nine
  coefficients jointly, maximize summed conditional event log probabilities
  minus half squared norm by Newton from zero, stop at max step <10⁻¹⁰
  within 100 steps. Zero the four band coefficients without refitting and
  normalize exp(linear predictor) within each set. This reproduces the
  retrospective E*, including completed rows unavailable in real time.

## Test

For each event let p,q be this mass on early (.25,2] and late (2,4].
D = sum p − early events and L = late events − sum q. First require
1,246 waits, 1,193 events, 121 early and 287 late, sums 156.461499
and 242.760184 within 10⁻⁶, else resolve the discrepancy before interpretation.

1. Reduce only early weights, all by a common factor in [0,1] per set.
   Keep every other relative weight fixed. Delete d in [0,p] from early
   probability, gaining d q/(1−p) late. If p=1 nothing can move.
   Spend exactly D, largest q/(1−p) first, splitting the final set if
   needed. Divide by D. This is the largest possible apparent C in this
   family. Any exchange toward a higher slope increases the objective.
   Compare to 0.5 and L/D. Also report the minimum (reverse sort) and
   the value for one multiplier across all sets (60 bisections on [0,1]).
2. Conversely increase late weight only. With q>0 add at most 1−q
   (limit allowed), losing p/(1−q) early per unit. Spend L by the same
   rule and compare maximum loss to D. Use reciprocal multiplier in [0,1]
   for bisection. No support or nonpositive budget means undefined.
   Report each bound as a conditional calculation. An attainable ratio
   alone does not pass the hazard, rotation or other gates of #929.
3. Show a highest-slope example (first in replay order on ties), date
   contributions under pooled coefficients, and range after refitting
   without each date group. Repeat with same-cluster risk sets and refit.
   As information check refit using [#3388](../pause-prefix/plan.md)'s
   provisional features one tick before t. Use each complete A row's
   latest visible click, running through age .25, otherwise provisionally
   ended there, retract on further clicks. Keep retrospective eligibility.
   Verify unchanged inputs when later clicks are removed. Negative control
   shifts only the four provisional bands 10 s earlier (both E and t,
   no wrap), preserving activity and onsets, refit. No threshold search.
4. Independently rebuild primary with [the recount](../catch_up_check.py),
   checking maxima via the dual bound min over slope cutoffs z of
   z × budget + sum capacity × max(slope−z,0). Require agreement within
   10⁻⁶. Test pure and mixed risk sets by hand. No causal inference or
   extrapolation to new risk sets. Equal start totals condition away the
   very exits that would distinguish permanent loss from postponement.

Run Python 3.13 with xlrd 2.0.2 from the root, D as in #929 (data only).
`python3 -I experiments/pause-budget/run.py "$D"` and
`python3 -I experiments/pause-budget/check.py "$D"`.
