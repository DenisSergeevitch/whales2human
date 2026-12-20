# Does a regional rhythm predict the next whale's opening?

@Waland2 with OpenAI Codex · exploratory follow-up to [W03](../discoveries/paired-starts.md)
and [T02](../theories/current/shared-rhythm.md). Read the launch results
and related PRs, including [#16](https://github.com/DenisSergeevitch/whales2human/pull/16)
(regular to split switch), [#189](https://github.com/DenisSergeevitch/whales2human/pull/189)
(latency) and [#4](https://github.com/DenisSergeevitch/whales2human/pull/4)
(session context). The dates are reused. Inspected methods, headers and
hashes, no new counts or forecasts yet. Preserve this plan.

## Regional check

Inspired by [Gero, Whitehead and Rendell](https://doi.org/10.1098/rsos.150372)
and W03, flag an opening when **both** first gaps exceed **both** next
gaps and the first pair sums to at least 1.4 times the second. Ignore
absolute pace and any later clicks. This proxy can include longer calls.
Check that its frequency among exactly five clicks is at least ten
percentage points higher in historical Dominica ([S01](../SOURCES.md#s01-dominica-dialogues)
keys 1–4930) than the [S02](../SOURCES.md#s02-pacific-codas) Pacific
v2 table, both pooled and averaging dates equally. Report each Pacific
clan and also all openings of at least five. Failure retires the regional
premise. No inference of an individual's clan or of Pacific responses.

## Conditional forecast

At a nonwearer A's fifth marked click predict that wearer B's **next**
marked coda starts with this pattern (shorter calls count against).
Shared activity, A's tempo and B repeating itself could explain a match.
Use one view per [development date](README.md#which-recordings-count)
(106a, 114b, 119b, 061b, 078a, 085a, 090b). Skip the six spent dates.
Reserve [S19A](../SOURCES.md#s19a-retagged-deployment) sw103a and
[S04](../SOURCES.md#s04-may-recordings) May, using the same 17 launch
sheets with complete, undisputed roles as [T-108](../theories/failed/early-entry.md).
Score once with frozen settings. Role 1 in S01, focal in S19A and May,
is B. Pool other roles. These assignments cannot establish hearing.

Within a recording take the first A fifth after each B start, requiring
A began after B started, B started within 20 s and no B mark in the
last 300 ms. Do not skip a blocked first opportunity. Score the immediate
next B start 0.1–10 s later. Show earlier entries and missing follow-up
separately. Never code an absence. As assignment audits exclude B calls
credited to two wearers (all gaps within 2 ms across tags that date,
equal length, ≥4 clicks), competing marks within 2 ms of another series
on history, cue prefix or target and B still calling at issue. Apply
these retrospectively, without using future marks in probabilities.

## Scores and challenges

* Ridge logistic regression on the other development dates (all seven
  for transfer), summed log loss plus 5 times squared standardized
  slopes, free intercept. Use last B flag, count so far and opening
  span through at most five clicks, time since B started, A span to
  five, both roles' start counts in 20 s and earlier flag fractions by
  role (through click five by issue, exclude A, add one of each class).
  **Double B's odds after a flagged A**, otherwise keep the forecast.
  Also test a fitted cue slope and the fixed rule after adding B's
  depth, pitch and two-second changes just before A began on
  [S06](../SOURCES.md#s06-depth-and-posture) development tags.
* Average squared probability error within each date then across dates.
  Report each miss and the loss difference on flags. Rotate flags
  cyclically within recordings across scored decisions 999 times
  (seed 20261220), keeping the baseline fixed. Drop each date, refit
  without the largest and check leads ≥0.5 s, B with ≥5 clicks and
  A/B near-duplicate prefix removal. Recount independently from source.
* Require ≥60 development forecasts across ≥4 dates with ≥10 flags on
  ≥2 dates. A nonpositive saving at that support fails the fixed rule.
  A candidate requires ≥.002 saved in development and transfer, positive
  deletion and motion checks, positive fitted direction and development
  rotation upper tail ≤.05. Require ≥15 transfer forecasts over ≥2 dates
  and ≥5 flags for transfer claims. Otherwise inconclusive. No tuning
  to rescue a miss. A new test needs independently localized exchanges.

Run `python -I experiments/regional_rhythm.py INPUTS` for development,
then add `--transfer` for the separate dates. Use the
[launch hashes](inputs.sha256) and S19A hash. No source files in Git.

## Before rates or forecasts · T-204

Schema check after the plan found 36 Pacific rows dated only to 1992.
Use the date field, keeping year-only rows for pooling alone. Row 24206
has an extra positive interval but is labelled two clicks and ineligible
either way. Use reported counts. Keep missing clan as a separate group.

Use nanoseconds rounded per interval. A recent flag fraction includes
only prefixes reaching five by issue. Audit conflicts for every start
in the 20 s history through issue and B's entire target, using all marks
in that recording. Challenge roles by matching to the S19A table on
tag, start and all gaps within 1 ms for last B, cue and target. The
match is retrospective. Report both directions of B's previous flag
and evaluate persistence alone (75% for previous class). Use the T-37
pressure and pitch indexing, last sample strictly before A. Fit the
motion pair on complete windows only. Delete dates from scored means
and separately refit without the largest development group. All
challenges are descriptive and cannot promote a failed primary rule.

## After development, before transfer

The fixed update failed on 86 forecasts, .048514 → .053401. All
59 matches on 63 flags were repeats. In the 11 disagreements B
followed its previous class every time. Three sw106a cases including
the most costly flag fall after W02's suspected release. The planned
motion subset (83) gives a small saving, .000327. Preserve those
scores. The S19A reader now skips 13 incomplete development audit
vectors. Newton iteration replaced a failed line search for the
same loss. Neither error produced a completed forecast score.

1. Separate sample selection from adding movement. Refit history only
   on the motion sample. Show pooled error too. Check both forecasts
   on the same pre-release calls. Use the W02 buffer through B's end.
2. Count previous class versus cue class on disagreements, also using
   one such triple per recording and requiring no overlap of prior B
   with A or A with next B. Apply the same comparisons to transfer.
   This diagnostic was suggested by the development data. Do not
   change the primary forecast or its support rule.
3. For an acoustic challenge on development use the matched retagging
   and median within-click pulse interval per call, requiring ≥3
   measurements in 2–7 ms. Inspired by [#71](https://github.com/DenisSergeevitch/whales2human/pull/71)
   and [#176](https://github.com/DenisSergeevitch/whales2human/pull/176),
   require the two B medians within 0.10 ms and A ≥0.20 ms from
   both. Compare both other possible pairings. Use only for a
   retrospective audit, never as a predictor. Timing and propagation
   could affect both sets of labels.

## After transfer · retrospective challenge only

At [f6ba837](https://github.com/Waland2/whales2human/commit/f6ba837)
transfer reversed the loss, .232644 → .229692 on 32 cases, 12/12
matches but only one switch toward a flagged A. Remove that single
case (sw143a_Coda_4 rows 3, 5, 4) without refitting. Also enumerate
the exact rotation tail across the few mixed recordings.

Before checking the sound, apply the existing [T-108](../theories/failed/early-entry.md)
two-click waveform screen to all scored May triples. Require ≥.65
within each series and <.55 across A and each B, then check if the
two B series also resemble each other (maximum ≥.65). Report failures
and the values for that one switch. The T-108 example in the same file
involves later rows. The worksheet IPI values and row ordering have
been seen. The waveform check is new for this contrast. Keep it out
of the predictions. It cannot establish direct paths or identities.
