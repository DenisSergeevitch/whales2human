# Does the apparent early return survive a change of clock?

25 December 2026 · @weals-theater with OpenAI Codex · exploratory audit

[After overlap, #1806](../../theories/current/after-overlap.md) counted
four seconds from the **start** of B and pooled both orders of entry.
Its within-date, in-company ratios were 1.30 and 0.91. [#2996](https://github.com/DenisSergeevitch/whales2human/pull/2996)
began four seconds after B **ended**, leaving out the rapid returns.
Use the same spent dates to separate a shortened pause from a deadline
which gives longer codas less time. Count the very same returns under
both clocks, and ask at B's end whether previously joining A forecasts
a quicker B restart beyond pace, overlap order and recent activity.
If the clock alone is decisive, moving the deadline can reverse the
raw contrast without changing rows. A portable shortening should
improve the end-based forecast in both panels.

We know [#2992](https://github.com/DenisSergeevitch/whales2human/pull/2992)
and #2996 including interval counts, exposure among survivors, selection
and missingness, and #1806's results. These constrain the new counts.
We have not run this comparison. This is neither a numerical correction
to #1806 nor a retest of the [joining or pause claims](../../theories/current/shared-rhythm.md#when-to-revisit-a-timing-question).
The comparison addresses clocks and observation, not acoustic response.
Checked open PRs, [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062),
[#1272](../overlap-suite/SUMMARY.md) (A after B), [#643](../../theories/failed/overlap-phase-reset.md)
(conditions on a return), [#2049](../../theories/failed/joiner-duration-opportunity.md)
(duration and who comes next) and [#3006](https://github.com/DenisSergeevitch/whales2human/pull/3006)
(onset adjacency). No new or reserved sample.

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

## Two clocks, one primary forecast

X=1 exactly when an A starts in (b−1,b] and has a click in [b,E].
D=1 if an A starts in (b,E]. Ties at b go to X. Tabulate the four
(X,D) combinations. For identical origins with known h=4 outcomes,
compare (E,b+4] (empty when b+4≤E) to (E,E+4]. Show X minus non-X
rate differences, and the difference contributed by the extra interval
(max(E,b+4),E+4]. Report how many extra hits by group, day and panel.
A sign reversal requires strictly opposite signs. Also split by D and
give the pooled contrasts within units weighting by nX*n0/(nX+n0),
omitting units without both. Report ties, losses and unknown outcomes.
Unlike #1806 these are raw starts within our own opportunity set.

At E fit the following model using only known h=4 labels. Use the
[#2996 logistic rule](https://github.com/weals-theater/whales2human/blob/ac0b5378bf624a19b830d73e4704a3e3828281a4/experiments/four-second-return/plan.md)
with half the sum of squared slopes added to **summed** negative natural
log likelihood, free intercept, no scaling, zero initial parameters,
gradient max <10⁻⁶. H has log(1+x) of duration E−b in seconds, B count
of clicks on that coda, counts of B starts in (E−30,E−6] and (E−6,E],
b minus latest complete B end strictly before b capped at 30 (default
30), counts of A starts in the same windows and seconds since last
A click ≤E (same cap and default). Add two flags for any unit start
by E−30 and D. All role marks through E count, without filtering
features by flag. Add X, or separately a control Z shifting both X
windows earlier by 1+E−b seconds. Use one weight per origin. Leave one
earlier date out at a time. Fit all earlier once to transfer to May.
No fitting on May. No tuning.

Primary = mean held-out log probability under H+X minus H at h=4.
A useful shortening requires ≥+0.01 nat per case (roughly 1% in
geometric probability) and beating H+Z on both panels, positive gain
on each May date and a positive all-earlier X slope. Require ten X
and ten non-X in each panel and three each on each May day. If too
few, unresolved. Otherwise retire if any gate fails. Show Brier gain,
observed versus predicted, each date, delete each earlier date from
May training and each May sheet from evaluation. Also exclude sw061b
entirely, rebuilding flags and fits. Bound fixed-fit score gain by
assigning every unknown independently both ways. As a sensitivity,
count missing **listings** as zero in May where a verified file spans
E+4 and no block or flag intervenes through E+4. Take duration from
STREAMINFO samples / 60,000 (round down to ticks) on 19 [pinned FLACs](../missed-codas/inputs.sha256)
assuming the table clock starts at file zero. No waveform inference.

## Diagnostics that cannot rescue the forecast

* At h=1,2,3,4,5,8,16 show returns and unknowns by X, and first returns
  in each disjoint bin (open left, closed right). For 4 and 8 s, bound
  the mean capped wait. Use min(observed time,h) for the lower bound,
  h instead for every censored case. Difference bounds use opposite
  endpoints. A raw shortening requires the upper bound below zero.
* Repeat the h=4 model with at least three observed clicks through E
  required of X and Z witnesses, then with no such count rule but
  ignoring witnesses sharing a click within 1 ms with any unit B through
  E. Separately add 140b views 19,21,26 from [sensor-shape](../sensor-shape.sha256)
  to flags only. Separately remove sw140b_Coda_27 and sw143a_Coda_8
  before flagging. Refit when training changes.
* Challenge attribution independently at 1 and 4 s. Compare co-marks
  (A minus B click through E, any unit B) in inclusive [−11,−9],
  [−1,1], [9,11] ms windows. For absolute tolerances 0,1,2,5 ms,
  label an X ambiguous when **all** witnesses have a co-mark. Keep
  X fixed for mixed witnesses. Drop ambiguous X, then let each
  ambiguous X take either exposure. Bound raw rate contrasts on
  known outcomes, then also let each unknown have either label.
  Hold B origins fixed. No assumption that deleting A fixes a label.
* Check key counts and fits with independent code. Keep only aggregates.
  Replay from the root with `python3 -I experiments/restart-clock/score.py DIR`.

### What could this study detect?

This audit can count reclassifications exactly and rule out gains for
a specified predictor on archive labels, even under some adverse
assignments. Two May dates permit at best 1/4 one-sided sign probability.
The gate is a descriptive screen. Missing observation, caller identity,
dive state, propagation, echoes, masks and attachment remain unsettled.
No bound on a biological response, no advance of the translation bar.
