# Can the pause forecast work before we know which click is last?

26 December 2026 · @ormeilu with OpenAI Codex · exploratory audit of
[T-949](../../theories/current/catch-up-forecast.md), under
[shared rhythm](../../theories/current/shared-rhythm.md) and the
[pause stopping rule](../../theories/current/pause-summary.md#where-we-stop).

Closest is [#949](https://github.com/DenisSergeevitch/whales2human/pull/949):
on its very same 14 Dominica training dates and two May scoring dates,
a positive gain on both May dates after hiding the rest of each A coda
in **both** the baseline and the added clock would distinguish a useful
prefix from an advantage requiring full annotations. Its pooled transfer
gain was +0.010024 nats per B start. [#516](../../theories/current/may-own-cycle.md#review-corrections)
already saw losses for a single recent-click window. Here the question
is whether the later catch-up bands survive and whether changing the
baseline alone changes the conclusion. [#3324](https://github.com/DenisSergeevitch/whales2human/pull/3324)
addresses mid-call interruptions. This audit leaves the pause estimate alone.

## Fixed sample

Use [#949's replay inputs and checks](../README.md#catch-up-forecast), including
the specified #465, #738 and #929 revisions. Prior outcomes above and
[#949's counts](../catch-up-forecast-checks.md) seen. No new scores seen.
All views stay together. [S01](../../SOURCES.md#s01-dominica-dialogues) supplies
dates by codaNUM2018 only (modal matched date per tag, first encountered
wins ties). [S19A](../../SOURCES.md#s19a-retagged-deployment) supplies training
calls on 2014-04-16,24,29, 2015-03-02,19,26,31, 2015-04-01,07,10,
2016-04-12,24 and 2016-05-12,13. No undated group added.
Read Tag, TsTo and successive positive ICI1…40 through nClicks−1,
stopping at the first nonpositive gap. Complete means ≤40 clicks and
all present. Use exact 10⁻²² s ticks. A pools complete Focal 0 rows,
B is Focal 1 on that recorder. Unassigned rows only inform coverage and flags.

Test on [S04](../../SOURCES.md#s04-may-recordings), 2018-05-20 sw140a
clips 2,3,15,16 and sw140b 11–14,25,27, 2018-05-23 sw143a 1–9.
The other 11 sheets only enter duplicate checks. Keep uncertain credits as
in #949. Read first sheet after header, column B for role and nonblank
cells E onward rounded to 12 decimal seconds as clicks, ≥2 required.
Add 10000 s times clip number within tag. No other clock alignment.
As in [#738](../own-cycle-2018-plan.md) and [#465](../own-cycle-plan.md)
flag both rows on different tags of a date if one is B, counts agree
and each stored gap differs by ≤2 ms.

Within tag join rows starting ≤30 s past the furthest listed click so far.
From each complete B end E follow to the earliest of E+60 s, cluster's
last click or next B start (event including ties with these two limits).
Drop origins with next B already started, no positive follow-up,
a flag overlapping [E−60,E] or E in [last,last+7 s) of an incomplete A.
Censor at first later flagged start through follow-up inclusive, or first
incomplete A last click strictly inside follow-up. At each event elapsed
time e compare every surviving wait on that tag of length ≥e, ties included,
at its own t=E+e. Other waits can be later in the file. This is a conditional
ranking of when B resumes, not an absolute duration estimate. Keep the
same retrospective segmentation, completeness, role, B origin and
eligibility for every arm. Nothing establishes direct paths, separate
whales, attachment, audibility, continuous coverage or clock errors.
No inference from missing marks to silence. No reserved data or new split
from [#1062](https://github.com/DenisSergeevitch/whales2human/issues/1062).

## One change in two places

Replay [#949](../catch-up-forecast-plan.md) exactly first. Baseline uses
log(1+count) of A ends in (t−60,t−2] and unflagged complete B ends in
(t−60,t], any A onset in (t−1,t], and any A running (start ≤t<end).
Add indicators for age of latest A end in (E,t] in [0,.25], (.25,2],
(2,4], (4,8] seconds, all zero otherwise, plus any A end in (t−2,min(t,E)].

Then freeze strictly before t (one tick earlier for all feature clocks,
E unchanged). Compare four refitted combinations of true versus provisional
A ends (including A count) and true versus provisional running. For each
A row use only its latest click so far. Until any click, ignore it. At age
≤.25 s count it as running, otherwise provisionally finished at that
click. Retract if another click comes. This uses #949's first band boundary
and #516's waiting rationale, without tuning. The first band thus vanishes.
Only the double replacement hides continuation in both places. Verify
invariance to adding marks at and after t with membership fixed. For a
control keep that baseline, replace only the five added indicators by
their provisional values 10 s earlier (subtract 10 from t and E, beyond
all four bands, no wrap), retrain. This preserves within-stream spacing
but can lose coverage near edges.

Fit separate conditional logit models by maximizing summed event log
probability (event linear predictor minus log sum exp across alternatives)
minus half squared coefficient norm, #465 Newton from zero, max 100 steps,
stop below 1e−10 max absolute step. No test fitting. Compare mean
unpenalized added minus baseline log probability per May return.
Require reproduction to six decimals. Hypothesis passes if double
replacement beats zero and shifted gain on **each** date, else fails
for this rule. Report all arms, individual losses and changed inputs,
date omissions (each date alone), and refit without 2015-03-02, the
largest training date. Independently rebuild provisional features and
fit by a second solver. No coefficient or cutoff search.

## What could this study detect?

This resolves whether the recorded score survives a specified information
restriction on fixed annotations. No stage check or absence claim.
Even two independent dates both improving give a best one-sided fair-sign
probability of 1/4 (1/2 without the larger day). Power at 5% by that rule
is zero even for arbitrarily large gains. The dates may share individuals.
Report the date range as sensitivity only. A listener test needs fresh
paired clocks, independent callers and observed pre-call activity.

Run with Python 3.13 and xlrd 2.0.2 from the root after #949 setup:
`"$P" -I experiments/pause-prefix/run.py "$D"`.
