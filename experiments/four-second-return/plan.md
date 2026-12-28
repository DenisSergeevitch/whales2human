# Does the last overlap help forecast a restart four seconds into a pause?

25 December 2026 · @weals-theater with OpenAI Codex · exploratory

[The closest result, #2992](https://github.com/weals-theater/whales2human/blob/d6b5d2acc589d83716062d88d2d338278d337733/theories/current/may-long-gaps.md)
selected a second **ending at** a known B return on exactly these dates.
Most of the difference at the longer endpoints involved overlaps. An
enduring tendency to join should help forecast a later B return from
an earlier overlap after accounting for both roles' pace. An effect
limited to the endpoint, overlap annotation or a busy interval need
not help this forecast. This is more stringent than asking whether
there is an A mark somewhere before a known B start. It uses no
acoustic feature of the future target coda.

We know the parent results, including the 335/102 observed returns
at or beyond 4 s, the six-second prior activity split and how much the
shared-click screen matters. The 4 s cut is borrowed from that report.
No scores for the new forecast have been examined. Same spent dates,
no confirmation, no reservation. See [joining](../../theories/current/joining-summary.md),
[T-865](../../theories/current/lead-placebo.md), the selection warning
in [#2884](https://github.com/DenisSergeevitch/whales2human/pull/2884),
and [#2914](https://github.com/DenisSergeevitch/whales2human/pull/2914)
on separating number of events from placement. We checked #1062 and
open submissions. Earlier [#429](https://github.com/DenisSergeevitch/whales2human/pull/429)
and [#300](https://github.com/DenisSergeevitch/whales2human/pull/300)
motivate a control before the proposed cue.

## Fixed opportunity

Use the same [early](../lead_placebo.py) and [May](../lead_placebo_may.py)
readers, dates, duplicates, blocks and intervals as in the
[parent plan](https://github.com/weals-theater/whales2human/blob/932ba6275288d57db93b85e8d7cd3eedd4acddd9/experiments/may-long-gaps/plan.md).
Here are the rules without requiring the parent code.

* S19A aab40e2. Unit = Tag. Role 1 is B, 0 pooled A, blank neither.
  Read TsTo and consecutive positive ICIs before a blank to min(nClicks−1,
  40) at 10⁻²² second resolution. Complete if count reached and ≤40.
  Block incomplete A from last known click through 7 s later. Group
  all tags on a day by modal S01 DominicaCodas.csv 7228c8e date per tag
  via codaNUM2018 (remove trailing .0 from S19A keys, replace / by -
  in dates, first seen on ties).
* S04. Each of the 27 [launch spreadsheets](../inputs.sha256) is a
  unit. After the header on tab one use count in A, role in B and
  numeric seconds from E onward on exact 2⁻⁶⁴ s ticks. Skip blank count
  or no marks. Clear the sheet's roles if any remaining role falls
  outside {0,1}. Complete if ≥2 marks and count reached exactly.
  Block incomplete rows from first to last plus 7 s. First six filename
  characters give tag. Both 140 tags share 20 May 2018. 143a is 23 May.
* Flag both rows on different tags of one day with ≥1 B if stated and
  available counts agree and corresponding gaps differ by ≤2 ms.
  Sort by start then source line per unit. Start a cluster if next start
  exceeds the running last click by >30 s using all rows. For each
  complete B from b through E exclude flagged, blocked E, flagged spans
  intersecting [E−60,E] or next B by E. Follow to earliest of E+60 s,
  last cluster click, next block or flagged start. Retain positive
  intervals. A return must be the next B, unflagged, in that cluster,
  by the limit. Stop at that start. Require the original 1,002 and 258
  intervals. Exclude ambiguous B origins (nonunique complete B end E).
* One decision per retained interval **strictly** longer than 4 s.
  At t=E+4 s predict any B return in (t,t+1]. A return later than t+1
  or a censored interval observed through t+1 scores zero. Shorter
  censored follow-up is unknown, excluded from fitting and scoring.
  Count exact ties at 4 and 5 s. Report missing follow-up. For each test
  set, bound gain by giving every unknown the better or worse outcome
  separately with fits fixed. These outcomes mean recorded starts only.
  No mirrored samples or next-neighbour requirement.

## Predictors and models

Use only a unit's marks through t, including marked A regardless of flags,
and no cross-recorder timing. Use the exact starts and observed click
prefixes. No post-t clicks or end-of-A duration. Input labels, completion
of B and duplicate screens are retrospective cohort information, not
evidence of identity available to a real listener. B is the nominal tag
role. Identity, propagation, clipping and actual hearing are unresolved.

* Baseline B predictors are log(1+x) of the duration E−b in seconds,
  B's click count on that coda, counts of B starts in (E−30,E−6] and
  (E−6,E], and elapsed seconds b minus the latest complete B end strictly
  before b capped at 30 (30 if absent), plus a flag for any prior row
  starting by E−30 in this unit.
* Full history H adds log(1+x) counts of A starts in (E−30,E−6],
  (E−6,E], (E,E+3] and (E+3,t], plus a flag for any A click in
  (E+3,t]. Include no future A marks to decide whether it is still active.
* Proposed X is one if an A row starts in (b−1,b] and contains a click
  in [b,E]. This indicates observed overlap at the **previous** B start.
  A concurrent start suffices. Negative control Z shifts both of these
  windows earlier by 1+(E−b) seconds, just before the original windows.
  No information after E enters X or Z. Count support separately.
* Fit B, H, H+X, H+Z and B+X. Logistic regression with an unpenalized
  intercept and penalty half the sum of squared slopes on the summed
  negative natural log likelihood, no scaling, no hyperparameter search.
  Use zero initial values. Require absolute gradient components <10⁻⁶.
  Leave each earlier date out in turn. Train once on all earlier dates
  for both May dates without refitting. Each scored opportunity has unit
  weight. Never learn on May. No tuning on test blocks.

## Decision and challenges

**One primary score**, mean log probability of the observed outcome
under H+X minus H. A positive timing contribution must reach +0.01 nat
per decision both on pooled earlier out-of-date predictions and on May,
be positive on each May day, exceed H+Z on both panels, and retain a
positive X slope fitted on all early dates. Require ≥10 X cases and
≥10 non-X cases in each panel and ≥3 of each on each May day. If
support fails, call the transfer inconclusive. If support is adequate
but the rule fails, retire this prediction. One percent geometric
probability gain is a scale for triage, not a significance threshold.
Show Brier loss reductions and mean predicted and observed rates,
B+X vs B and H vs B. These are correlated diagnostics, no additional
winning tests. No claim of independent confirmation or multiple p-values.

Report per-date and pooled hits, exposure counts and rates, delete one
earlier date at a time from the training set for May, delete one May
unit from evaluation, show each order of the first/second half of each
unit's chronological scored decisions (first floor(n/2), spent data).
Show the exact conditional log score change per case given the number
of returns per unit, preserving independent fitted odds within each
unit, dropping none. Sum products of odds over subsets of the observed
size by polynomial recursion. Uniform outcomes have zero placement gain.
This distinguishes a change in unit-level calibration from improved
placement. Check against exhaustive small examples.

Repeat primary scoring after excluding from X and Z only A rows with a
click within 1 ms of any B click, using **only** clicks of either role
through E. Separately require first unit start by E−30. Separately
exclude sw140b_Coda_27 and sw143a_Coda_8 before building, and add
sw140b_Coda_19, _21 and _26 only to duplicate flags in a separate
run from [sensor-shape](../sensor-shape.sha256). Check the same features
after truncating all lists of marks at t with cohort fixed. Check
the main comparison by independent code. Keep only aggregate output.

### What could this study detect?

This tests prospective ordering of archived labels on known opportunities.
Only two May dates exist. A date-level one-sided sign test has a best
possible tail of 1/4 there even if both gain. The 0.01 rule is a
descriptive falsifier. We cannot place a biological upper bound on
a missed listener effect. The decision is to run a timing audit only.
No new recordings, no change to the progress bar. Replay with
`python3 -I experiments/four-second-return/score.py DIR`.
