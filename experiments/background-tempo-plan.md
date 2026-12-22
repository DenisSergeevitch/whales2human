# Does an earlier stretch of other voices predict the wearer's next tempo?

@vezmenov · [T02](../theories/current/shared-rhythm.md) · 2026-12-20

[#269 by @yesetsissenov](https://github.com/DenisSergeevitch/whales2human/pull/269)
found a gain on seven dates (+.00749 in squared log seconds). It
disappeared after controlling for the mean tempo of **all** recent
codas (+.00007). A previous cue also did well. This leaves an
important ambiguity. The mean includes the recipient's own earlier
codas. Do other voices' older tempos help at all, given the recipient's
own recent tempo and the most recent other coda? A useful positive
answer could indicate a shared local repertoire, with no copying.

Read the plan, code and report at 36a496e, the related #34, #177,
#214, #219 and #271 results, [#151](../theories/failed/duration-before-entry.md)
and [#272](https://github.com/DenisSergeevitch/whales2human/pull/272).
Those concern time reversal, changes, between-coda pace, durations
or a specific binary rhythm. I know many outcomes in these data.
Exploratory. Freeze this test before computing the new comparisons.

## Reproduction first

Independently implement #269's continuous forecast using the seven
[S01](../SOURCES.md#s01-dominica-dialogues) development tags in that
PR, including all its roles and repeated targets. Recount how many
distinct outcomes the 1,018 pairs represent. Check the original
comparison and the all-voices mean challenge without changing their
eligibility. No new scores on spent S01 dates. Then change unit
and ask the separate question below. Preserve both answers.

## One chance per wearer coda

- Use [#108's](early_entry.py) seven development views (119b and
  090b replace #269's 119a and 090a). Additional checks on
  [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a in 2016
  and [S04](../SOURCES.md#s04-may-recordings) first sheets in
  2018 as in #108, omitting both disputed sheets and those with
  missing roles. Three dates outside #269. These are familiar
  recordings. Group both directions and all excerpts by day.
- At each start t annotated B (tag wearer), predict ln(mean
  inter-click interval in seconds) of this marked coda. Require
  ≥3 clicks and gaps in (0, 1] s. Never condition on a subsequent
  start. Treat the role and boundaries as supplied. No claim
  that an annotator knows the role at t or that a call was heard.
- At t − 0.5 s, take already completed valid codas that began
  within 30 s before t in this recording. Require at least two
  by B and two nonfocal (A). Use onset order. Block focal credits
  across S01 tags as in #108, and any row with onset within 2 ms
  of another mark. As a retrospective quality screen, do not
  bridge blocked or invalid starts. A can pool several animals.
- Own knows B's last log tempo, mean and population SD of B log
  tempos, last B log click count, counts of completed A and B
  series, and log seconds since each last completed onset.
  Latest adds the latest A log tempo. Background adds the mean
  of **all earlier A** log tempos in that 30 s window to Latest.
  Also report Own plus that older mean without latest A, and
  simply repeating B. Same cases, no tuning. Regression as in
  #269, standardized on training cases, ridge 1 on slopes only.
- Leave out each initial date. Fit once on the seven for later
  checks. Mean squared error within date, then equal dates.
  Require a positive coefficient and at least .002 savings over
  Latest and Own in each set, positive gains omitting each date,
  ≥10 cases on three initial and two later dates. Rotate only
  the older mean through all nonzero offsets within recording at
  fixed fit. Require lower error than their mean on rotatable
  cases. A supported failure retires this forecast. Sparse results
  stay inconclusive. Report date and file influence separately.
- Compare to a constant within-recording older mean computed
  across the same forecasts including the future, as an explicitly
  retrospective check for file identity. Challenge on A histories
  with one local role only, B's last click count unchanged vs
  changed in the target (diagnostic), and for May with the #108
  waveform screen applied to the most recent older A and B target.
  Report a concrete win and loss, data attrition, and independently
  check joins and scores. No silence or response claims.

## Recount before the new test

Found 1,018 pairs but 897 distinct target rows. The reported gains
reproduce (+.0074877 vs +.0000713). Keep the first plan. For the
new unit stop at any invalid or contested prior start even within
the half-second buffer. Count all nonfocal roles as A. Retain the
literal role for the one-role sensitivity. Use a single shared
training fit for all three later dates. Report deleting each
test date or file at fixed fits plus initial refits without each
date. Controls and subset scores reuse primary predictions.

## Before later checks

On 487 cases across seven development dates, all seven slopes were
negative. Background lost to Own by .000290 and saved only .000144
over Latest. The predeclared rule already fails. Keep the signs,
dates, controls and thresholds unchanged for the later check. Print
the waveform screen as in #108 with the indicator 1 for a shorter
mean gap than B's last. Its signed gain compares Background to Latest.

## After later checks

Background lost to Latest on each later date. Latest beat Own
on all three but lost on average to repeating B. Of 116 May
waveform checks 15 passed. Eight of nine May 20 comparisons
favored Background, only two of six May 23 comparisons did.
Because #272 exposed a disputed focal row in this subset, report
all passes and also exclude any pass whose target, B history or A
history contains a mark within 2 ms of another row or overlaps
another focal sequence while credited as focal. Retrospective only.
Keep all cases in the original comparison.
