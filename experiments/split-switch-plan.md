# T02 plan: a split opening and the wearer's next rhythm

Owner: @storozhukkk. OpenAI Codex designs and executes the test. This is an
exploratory analysis of previously used development dates, with the protocol
frozen before inspecting the dialogue rows or calculating any outcomes.

## Question and prediction

[W03](../discoveries/paired-starts.md) observed joint switches after both voices
had entered. Does an incoming split-shaped five-click opening predict that the
tag wearer, which last made a regular opening, will switch to a split opening
on its next annotated call? Expect an increased probability. Forecast after
the fifth click arrives at the wearer's tag and before the next wearer start.
This tests vocal behavior. The alternative is shared local activity, tempo,
and persistence of the wearer's own repertoire. A call reaching a recorder
does not demonstrate attention or distinguish direct arrivals from echoes.

Related open PRs [#8](https://github.com/DenisSergeevitch/whales2human/pull/8),
[#9](https://github.com/DenisSergeevitch/whales2human/pull/9) and
[#12](https://github.com/DenisSergeevitch/whales2human/pull/12) examine first-gap,
tempo and duration forecasts, respectively. This uses the specific W03 shape
and transition from a known regular opening, with overlapping recordings.
The initial idea was to predict a tag wearer's body-axis turn from a split
opening using S06; the public file download returned HTTP 403 (challenge)
and the documented API returned 401. No movement outcomes were examined.

## Inputs and selection

[S01](../SOURCES.md#s01-dominica-dialogues), pinned bytes and role labels.
The CSV header and checksum, launch reports, and related PR summaries were
inspected. No new observations are claimed. Exclude the six spent later dates.
Use one tag per development date, fixed in advance: sw106a, sw114b, sw119a,
sw061b, sw078a, sw085a, sw090b. Role 1 denotes the tag wearer following W02;
other marks denote locally assigned voices and can pool animals. Use full REC
groups, never join histories across files. Sort by onset, then original CSV row.
Exclude ambiguous rows from opportunities if their starts coincide within 2 ms
in the same REC, or if different roles on that tag start within 1 s and have
equal click counts and all gaps within 2 ms. Also flag a wearer's local focal
call if another tag on that same day credits a matching equal-length gap
vector (at least four gaps, all within 2 ms) to its own wearer. These are
conservative screens, not an acoustic re-assignment. Check across all development
tags for the latter, then score only the primary tags.

- Regular: W03 first five span 360–600 ms, longest gap <= 1.5 times shortest.
- Split: W03 first two gaps 200–320 ms, last two 100–200 ms, first-pair sum at
  least 1.4 times last-pair sum. Use the first five clicks regardless of final
  call length, since the rest is unknown at the fifth arrival. Other valid
  five-click openings are the comparison, including regular ones.
- One opportunity per interval between consecutive annotated wearer starts.
  The preceding wearer call must be regular, have valid positive gaps and finish
  before the incoming call starts. Choose the earliest non-focal start with
  five positive observed clicks after that end and at most 16 s after the
  preceding wearer start. If tied or ambiguous, abstain; do not choose another
  cue. Its fifth arrival is the forecast time. Require the next wearer start
  strictly more than 250 ms and at most 8 s after that time. The prior wearer
  and target must themselves be unambiguous. Score only observed positive
  returns with at least five valid clicks; all other intervals are abstentions.
  No inference about missing codas or silence. Report exclusions by reason.
- Outcome 1 if the next wearer opening is split by the same first-five rule,
  0 for any other valid opening. Report every opportunity with row locators,
  cue, prediction and outcome, plus date and REC breakdowns. A return before
  the fifth arrival cannot respond to the fully defined opening.

## Comparison frozen before scoring

Leave one date out. Fit two ridge least-squares probability forecasts using
only the other dates. Standardize each feature using the training mean and
population standard deviation (constant scale 1), use an unpenalized intercept,
penalty 1 on each standardized slope, and clip predictions to [0, 1]. We use
this simple model as a forecast baseline, not a causal model. History features:
previous wearer opening span; elapsed time since previous wearer start at cue
onset; counts of earlier wearer and non-focal starts in the 16 s before cue
onset in REC; fractions of their valid five-click openings that were split in
that window (0 if none, with counts included); and current caller opening span
to control for tempo. The augmented model adds a binary split-opening cue.
Both predict the same observed returns. No fitting or feature selection on
test dates. Score Brier loss, averaging within dates then across dates.

Count the primary result as a candidate only if the gain is at least 0.01
Brier points (baseline minus augmented), the cue coefficient is positive in
the majority of held-date fits, gain remains positive after removing any one
date, and at least 30 exposed and 30 comparison returns on at least four dates
have both cue classes. Report the exact whole-date sign-flip tail for the mean
gain (descriptive under date exchangeability) and require <= .05. Failure to
meet these rules with support retires the specified forecast; insufficient
support is inconclusive, including when the observed forecast loses.

Challenge shared local state: cyclically rotate whole cue values in ordered
blocks of same REC, caller role and 200 ms cue-span bin (floor(span/0.2)). Do
not alter outcomes or histories. Compare real and 499 randomly rotated fits
with seed 13, scoring only blocks with both cue classes and at least two
opportunities, with the baseline fit on those same opportunities. If fewer
than two dates have movable cases, report this control as unavailable.
Require a positive real gain and a one-sided rotation tail <= .05 for a
candidate. Rotations are a stress test rather than a model of causal hearing.

Independently compare raw transition counts by reselecting from the source
rows and inspecting every split-after-split case and a contrary case. Report
date influence, counterexamples, alternative tag substitutions where possible
(same date never pooled) and the effect of raising receipt-to-return margin
to 1 s without tuning the main rule. These checks use already examined dates.
There is no reserved independent S01 date and no directly identified
unexamined recipient recording in hand. Further useful confirmation would
require independently assigned new encounters with sensor history and a
recording coverage audit. Do not use the spent dates or promote this as a
discovery.
