# Can a regional repertoire tell us when another whale will start?

@Waland2 with OpenAI Codex · 21 December 2026 · exploratory

[Shared rhythm](../theories/current/shared-rhythm.md) · [B's own clock](../theories/failed/recipient-clock.md)
· [#274](https://github.com/DenisSergeevitch/whales2human/pull/274)
· [#204](../theories/failed/regional-rhythm.md) · [#366](../theories/failed/local-turn.md)

## Decision before scoring

When two openings have similar pace, the expected remainder of a coda
may still differ between repertoires. If B times its return to the
ending it can anticipate from A's first three clicks, each extra
100 ms of expected sound should shift its next start 100 ms later,
after calibration on other days. The rival is an ongoing B cycle and
shared activity. A regional dictionary might forecast A very well
without telling us anything useful about B.

I read the source ledger, earlier results (including timing, identity
calls, duplicate credits and the EC2 day) and PRs. I inspected headers,
tag and catalogue membership, years, sample counts, sensor field names
and shapes. No new end or return comparison yet. These are reused
observations. No independent biological replication is available here.

1. Learn three dictionaries from [S01](../SOURCES.md#s01-dominica-dialogues)
   catalogue EC1 and EC2 in 2005–12 and [S02](../SOURCES.md#s02-pacific-codas)
   Pacific through 2012, pooled there. Given the first two gaps of A,
   take the 31 nearest rows by Euclidean distance in log gaps, breaking
   ties by file order. Use their median seconds **after click three**
   through the last click or click ten, whichever comes first (common
   field limit). Require ≥3 clicks, first two gaps ≥15 ms, and positive
   stored intervals through that limit. Three clicks alone give zero.
   No future click, eventual length or type of A enters the lookup.
2. On the [seven development dates](README.md#which-recordings-count)
   use 106a, 114b, 119b, 061b, 078a, 085a, 090b. Test one whole date
   at a time, train on the others. Freeze before replay on the six
   already spent EC1 dates (091b, 097a, 100b, 115b, 133b, 134a), fit
   only on the seven. Use EC1 as local throughout. Separately show all
   three forecasts on 103a (EC2 context, one day only). No date-specific
   selection of the best clock. Compare only these preset references.
3. Within each [S19A](../SOURCES.md#s19a-retagged-deployment) recording,
   start from a focal B. Take only the immediate next onset as potential
   nonfocal A. At its third marked arrival t on B's tag, require B's
   start within 20 s, two A gaps ≥15 ms and no tied or intervening start.
   Do not retry a rejected opportunity. Reject an ongoing B or a B click
   in the last 100 ms. Target the first **new marked B start** in the
   same recording, conditional on a delay in (0.1, 6] s. Count unknown,
   earlier and later cases separately. Never skip a doubtful B. No
   silence inference. A can pool animals. Marks, tag assignment, call
   boundaries and coverage are retrospective. Propagation to the ear
   and hearing are unknown.
4. Use focal flags consistent with role 1. As in #366, recover truncated
   061b sections from S01 starts. Block disputed B credits before view
   selection (same date, different tags, both wearer, equal count ≥4,
   all gaps within 2 ms, in either table). Veto invalid or disputed
   histories, anchors and targets, competing marks within 2 ms of any
   A prefix click or target onset, and a possible echo of the preceding
   B (onsets within 1 s and both opening gaps within 2 ms). Check
   [S06](../SOURCES.md#s06-depth-and-posture) coverage and T-37 release
   buffers where available. Use only sensor samples through t.
5. Predict seconds from t using ridge regression, intercept free of
   penalty, training z scores, penalty 0.1 on squared slopes against
   mean squared loss. Use B age, last mark age, previous B interval,
   its latest count and span, both roles' starts in 20 s, A's two gaps,
   depth and pitch and their two-second changes. Use zero and a missing
   flag for a missing previous interval. For each dictionary train on
   delay **minus** estimated remainder and add that estimate back at
   prediction. This allows each rule the same calibration and tests
   what differs after accounting for pace. Clip forecasts to [0.1, 6].
6. Primary score is history minus local mean absolute error in ms,
   averaging within each date first, then equally over scored dates.
   Report hits (closer), ties and misses, every row pair and exclusion
   counts. Check that local also predicts A's own capped remainder better
   than Pacific. Test whether EC2 or Pacific works just as well for B.
   Rotate the local correction (unclipped difference from history)
   within recordings, 999 draws, seed 6301. Report add-one upper tail.
   Refit dropping each development date. Show sensitivity to the largest
   day, >300 ms lead and no intervening starts before B. Bound what any
   common strength from zero to full could save, in hindsight only.
7. Require ≥60 scored returns and ≥4 dates with ≥3 each in development,
   ≥12 returns on ≥2 dates in spent replay. A nonpositive saving in
   either adequately supported set retires the one-for-one forecast.
   Candidate only if both sets save ≥10 ms, a majority of dates
   improve in each, local beats both substitutes for B and Pacific for
   A in each, rotation tails ≤.05 and development savings survive
   every date omission. Otherwise inconclusive. A failed calibration
   for A limits any inference about B. Scores concern recorded timing.
   They cannot establish a dialect difference in behaviour or causation.

## Verification

Run `python3 -I experiments/dialect_clock.py "$D"` for development,
then add `--replay` for the frozen comparisons. Use unmodified files
under the names in [inputs.sha256](inputs.sha256) (S19A as `retag.csv`)
and [the extra S06 manifest](recipient/inputs.sha256). Keep all inputs
and generated case tables outside the checkout. Independently rebuild
the key counts, dictionary forecasts and scores. Preserve any deviations
or failed versions here. A decisive next test would use new dates in
both clans with preassigned groups and independently localized callers.

## Implementation decisions before reading scores · T-611

After [the plan](https://github.com/Waland2/whales2human/commit/2a566752255e9ea0bfa5418f7059f688d9d3398f)
I checked role and recording metadata. All 157 rows on 133b lack a
focal flag, so it contributes no anchors. Do not substitute 133a.
Keep the more detailed 100b recording keys. Split only the truncated
061b key, matching within 0.1 ms. In the S01 catalogue, matched
`codaNUM2018` keys agree with the preset clan context on each date.
That is an archive label, not a field identification of either whale.

- Take starts in [t−20 s, t], including A, for counts and B's previous
  interval. Reject invalid histories, an ambiguous start of the prior B
  and an earlier B still in progress. History uses the last B's marks
  through t. Check finite sensors from two seconds before t through
  target onset, with the last sample at or before each endpoint.
- Add sensitivity checks grouping all development appearances of one
  wearer together, and restricting to A also marked focal on another
  tag that day (unique match, ≥4 clicks, equal count, gaps within 2 ms,
  no dual credit). Use this only to assess attribution after scoring.
- Use independent uniform circular offsets for each recording, including
  zero. Compare forecasts on the same observed cases. Also report the
  maximum saving if all answers exactly matched the updated forecasts,
  to check whether a 10 ms gain was reachable with the frozen predictions.
  Check on synthetic data that a planted delay can be detected.

## First decision and challenges before the spent replay

[First scorer](https://github.com/Waland2/whales2human/commit/d228905d8c2136ea9323ae6348a6807847a81aa4)
on S01, S02, S19A and S06. On 147 of 848 development anchors the
EC1 ending offset raised equal-date return MAE from 1341.36 to
1351.23 ms. Two of seven dates improved. Every date-deletion refit
lost (6.21 to 36.45 ms). Pooled saving was +4.65 ms. EC1 forecast A's
own capped remainder with 77.41 ms error versus 310.77 for Pacific.
Only two A cues had a unique matching focal view. Retire the offset.
See the [report](../theories/failed/dialect-clock.md) for the flow.

Keep every selection and forecast unchanged. Three diagnostics after
development, before any replay scores, will help interpret the failure.

1. Does matching the opening even help time A beyond the historical
   EC1 median remainder, or simply predicting two more gaps at the
   opening pace? Check both and count returns before A's capped end.
2. Compare the B models with the median wait in training and continuing
   the last B interval minus elapsed time (training median if missing).
   How much does giving the model the actual capped end help? This
   last comparison deliberately uses future information. It is a
   retrospective check only and need not bound prediction performance.
3. Do the eligible dates and observed noise give enough resolution?
   Add the predicted EC1 remainder to each measured wait and refit
   both clocks on these artificial delays. Center that increment on
   the historical EC1 median, clip artificial waits into [0.1, 6] and
   keep the original eligible rows. This stress test superimposes
   a one-for-one effect on any existing dependence. It measures
   sensitivity in this sample, not power or an extra experiment.

No search for a new cutoff or winner. Use the original rule unchanged
on the spent days and show all outcomes on the separate EC2 day.

## Stronger comparison found in development

The [diagnostics](https://github.com/Waland2/whales2human/commit/8ac57fa6d9f07147bd3dcf8e44935d844fd091ba)
gave 110.37 ms for the constant A remainder and 361.86 for two
more average gaps. B preceded the capped end on 13/147 returns.
Giving away the actual ending cost 1377.89 ms. The planted delay
on observed data still lost (1332.19 → 1339.97 ms), so this test may
miss relevant effects. The clean synthetic fixture did recover one.

The simple B cycle at 922.35 ms beat both the training median
(1326.94) and the history model. Before replay, add one sensitivity
comparison. Carry the **identical** EC1 correction (before clipping)
over to the unbounded cycle estimate, then clip both and show MAE,
with and without the median fallback cases. Report how many dates
have an observed previous B interval. This does not replace the
primary test. No strength or timing parameters change.

## Freeze for replay

The [cycle check](https://github.com/Waland2/whales2human/commit/3fd0031b6faee01d2a2618b588f6fc0c3901e318)
gave 922.35 → 932.68 ms. Without fallback (127 returns, seven dates)
it gave 901.37 → 912.54 ms. Independent reconstruction from successive
wearer starts with decimal times and augmented least squares matched
all 147 triples, waits, ending estimates and return forecasts to
0.000001 ms. Use this scorer unchanged for the six spent dates and
the single EC2 context. No further fitting on these dates.

## Replay decision and source audit

[Replay freeze](https://github.com/Waland2/whales2human/commit/b57b6dd9eeedb7504911a440ae8064e86f2c1cd4).
On 38/148 EC1 replay anchors the EC1 rule lost on all five dates
with scores (1322.05 → 1337.30 ms). EC2 supplied one case on 103a.
All dates are now used. Independent reconstruction verified 186 rows.
Keep the retirement. No re-selection, new model or new candidate.

After seeing the results, check whether source uncertainty could hide
an advantage. Audit the fixed predictions, with no refitting.

- Following the cautions in [#71](../theories/current/voice-marker.md)
  and [#403](../theories/failed/size-reply.md), require ≥3 valid pulse
  intervals per coda. Compare medians on the tag's sample grid.
  Keep the two B medians within 0.10 ms and A more than 0.10 ms from
  each. These full-call measurements only check label plausibility.
- For each cue with a matching focal view, look on that same second
  recorder for **both** B marks as nonfocal calls. Require a unique
  full gap match per row (same count ≥4, each gap within 2 ms) in
  the same recording with both onset lags relative to A within 100 ms
  of those on B's tag. Report the row locators even on disagreement.
  Compare [the two-recorder check](../theories/failed/next-role-agreement.md).
- Calculate leave-one-date ranges on the fixed forecasts, including
  the replay. Separate these omissions from development refits.

## Which calls have direct catalogue support?

After the pulse check, I counted the scored calls with an S01 key.
The only incoming EC1-context calls without a catalogue match are the
nine development and one replay calls beyond the ten-click limit.
There are 135 and 36 triples with all three keys. Three replay triples
also contain a wearer call too short for the four-click duplicate
screen. No forecast, gate or date is available for new validation.

As a final post hoc audit, report A and B errors with the original
forecasts and weights recomputed over the retained dates and returns.
Require **all three** keys to match the intended date and clan.
Separately require both B calls to have at least four clicks. In each
check, show the number of dates and the saving from EC1 versus history.
The EC2 example remains descriptive. No fitting or model selection.

## Decision after the audits

The pulse restriction gave −8.69 and −10.63 ms. For exchanges with
all three catalogue keys the [audit](https://github.com/Waland2/whales2human/commit/37da169b3a575291acda409696c27dca31b7416d)
gave **+2.33** and **−15.96 ms**. The early sign is sensitive to
missing keys. The later loss persists on every date. Requiring both
B calls long enough for the duplicate screen kept the development
score and lost 12.21 ms later. Keep all original cases and the
[negative result](../theories/failed/dialect-clock.md). A different
response rule would need a fresh plan and independent recordings.

## Quality check after writing the report

The final input review turned up two unusually short or long intervals
that the planned tests do not remove. S19A row 3415 includes a 3.9 μs
third gap. S01 dialogue row 3514 adds a 6.95 s last gap to the cue
in S19A row 3608. The primary analysis uses S19A gaps. Comparing
same-tag starts within 0.1 ms across releases showed different counts
on five distinct calls in six early triples and none in the later set.
The separate EC2 date has no S01 dialogue coverage.

Keep the primary results. For transparency, list the disagreements
and summarize the same frozen errors on triples with unique S01
matches, same local roles and counts and all gaps within 2 ms. Do not
substitute intervals or refit. This checks three selected rows, not
entire histories or the original audio.
