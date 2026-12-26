# What survives hiding the query's unit as well as type?

Local exploratory replay for @alitsvin by Codex. [#2500](https://github.com/DenisSergeevitch/whales2human/pull/2500)
(local 542a32fab) hid type while keeping unit and has known outcomes.
[#1275](caller-by-type/plan.md) compared unit-restricted and wider
closed rosters, with supplied type. Here remove the unit filter at
fixed historical type routing on the same S24G queries. Local search
only. No new encounter, caller truth, listener, action or age claim.

Use all 4,116 Gero, Whitehead & Rendell S24G rows 2005 and 2007–10.
Day since Excel epoch 1899-12-30. At final click require 3–10 clicks,
positive duration and gaps at four decimals, no same-day gap-vector
copies including unnamed rows. Failures withhold. Never filter a
query by ID or noise label. Evaluate 15 four-digit nonzero labels,
first raw date per label separately, 6070/6068 separately, coverage
only for 0 and 59871. Score emitted names against retrospective
catalogue labels. A cross-unit error is an issued ID with training
unit different from the labelled query unit. Verify ID-unit constancy.
For unknown rows report mismatches as metadata only.

Keep #2500 history. Use strictly earlier dates, excluding all pooled
rows. Within click count, predict type from all non-noise earlier
calls (including unnamed) by unique nearest Euclidean centroid of
daily mean ordered gap shares, equally weighting dates. No fallback.
Contrast supplied type with noise abstention, predicted type without
manual labels, and no type (merge by count). For each mode compare
the same two galleries: eligible four-digit nonzero earlier names
with non-noise type, either in the supplied query unit or across all
units. Historical ID templates are means of daily mean gap shares.
At least two candidates, unique Euclidean nearest and distance strictly
below half that template's nearest-rival distance. No use of query
unit, ID, type or noise to form the global predicted-type decision.

Report named hits and errors within/across units, unknown and pooled
offers, no route, small roster, radius refusals, paired changes by
type mode and unit availability, and single evaluation-day omissions
with training fixed. Separate calls acquiring two candidates only by
pooling from those already competitive. Require at least as many
correct names with no more wrong named or pooled suggestions when
removing unit in predicted-type mode, overall and after each day
omission. No threshold changes. Reproduce all three restricted
baselines. Run python3 -IB experiments/id_calfunit.py ../inputs
