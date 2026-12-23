# Can the timing of A's third click improve B's error warning?

Exploratory follow-up by @astandrik with OpenAI Codex, 22 December 2026.
This is the first public plan. The local analysis, including the negative
results and alternate-view crossing below, is already known. No new data
are reserved. Keep this revision when adding the report.

## Question and prediction

At B's second marked click, forecast whether the next gap differs by
**more than 30 ms** from the median B gap of 15 other-date neighbours.
B is already calling. Keep [#88's eligibility](../third-click-plan.md),
15–600 ms horizon, local roles, prior B rhythm and timing context.
Abstain for missing or tied history, invalid gaps, short leads, possible
copies or insufficient training support. Count decisions before checking
whether B3 is scorable. The table cannot establish who heard whom.

As in [#156](../risk-plan.md), compare the absolute deviation of the
preceding other-role A gap from its peer median with the peer median
absolute deviation (MAD). Let x be the difference. A closer than usual
to its expected pace might reduce risk. Test an increasing adjustment
through zero and compare with [#932](../risk-bound-plan.md). The strongest
rivals are context calibration without the current A3, retrospective
pair selection and changes in which dates can be scored.

## Same recordings and score

Use only the [S01 dialogue table](../../SOURCES.md#s01-dominica-dialogues)
at 7228c8eed2cc27ddd23b74c51aeccec9d762389e. Keep each encounter's
views together. Never add alignments, retagged copies or sensor excerpts
as extra cases. All 13 dates have been used.

- Seven development dates, 509 cases. Use 2014-04-16, 04-24, 04-29 and
  2015-03-02, 03-19, 03-26, 03-31. Hold out each date from all learning,
  excluding each inner query's date again when building training rows.
- Freeze on these seven dates. Score 2015-04-01, 04-07, 04-10 and
  2016-04-24, 05-12, 05-13 using sw091b, sw097a, sw100b, sw115b,
  sw133b, sw134a as in #932. Keep the alternate a views of 091, 100
  and 133 as sensitivity checks only. Report empty dates explicitly.
- Average squared probability error within each date, then give dates
  equal weight. Compare to the same peers' miss fraction p. Retain the
  [development checks](../risk-plan.md) and [later checks](../risk-bound-plan.md).
  On the 133 main later cases require a gain of at least .005, wins on
  a majority of dates, lower loss than the constant and within-group
  flag rotations, and positive gain after every date omission. Require
  four dates and both outcomes. Missing support is inconclusive.

## Order of local work

1. Reproduce #932. Transfer [#346](../../theories/failed/forecast-limits.md)
   and [#804](../../theories/failed/cue-timing.md) to probabilities.
   Vary flags within recording and ordered role pair while keeping each
   target's peer table. Separate hindsight, release times and forecasts.
2. After the first gains, check nonlinear shapes, calibration, directions,
   reuse and reweighting. A later local plan added one step on either
   side of zero and relative scaling. Retain all 16 rules.
3. The step gave +.003156 on 133 but +.005321 on the alternate 74.
   After observing this contrast we froze it and examined all eight view
   choices, date and row influence, rotations, refits and a control using
   the 15 peers instead of the current A3. No view or rule is promoted
   on the basis of those outcomes.
4. For publication, independently verify the decision roster without B3,
   compare both views on shared dates and show exactly what the absent
   date would have to contribute for a six-date gain of .005. Check
   row losses, timing brackets and small exhaustive counterexamples.
   Preserve any failed check or changed conclusion.
