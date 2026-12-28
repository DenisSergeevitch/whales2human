# Can the other calls that day supply the missing unit?

Local exploratory batch replay for @alitsvin by Codex. [#767](../theories/current/unit-memory.md)
predicted a supplied unit's type mix. [#1016](../theories/current/unit-pairs.md)
classified separated unit-day samples against pairs. #2131 supplied
unit and photos. Here the held day's mixed calls stay together, with
no unit, type or ID labels. Previous local calfunit (1ecbcd7b3)
has known hidden-unit and supplied-unit name results. No new
recordings, caller validation, online prediction, behavior or age claim.

Keep all 4,116 verified S24G calls on 78 dates in 2005 and 2007–10.
Serial dates from 1899-12-30. At final click use 3–10 clicks, positive
duration and gaps at four decimals, remove all copies of same-day gap
duplicates including unnamed rows. Retain invalid queries for coverage
but no name. No ID or NOISE filtering for context or test. For each
date, infer types by unique nearest Euclidean centroid of normalized
gap shares within click count. Average within date then across dates
on strictly earlier valid, non-noise, non-pooled calls, including
unnamed. Ties and no prior type produce a missing-route token.

For each query form a histogram over (click count, predicted type
or missing token) from all other valid calls on the day, subtracting
the query before normalization. Never separate units in this batch.
Predict unique nearest Euclidean unit centroid. Training centroids
average normalized histograms equally over earlier unit-days. For
each historical day use the predictions frozen before that day and
the then-observed unit labels after scoring, with no ID or manual
type selection for context. Withhold on ties, no training or no
other valid call. Baselines choose the most frequent unit by earlier
valid unit-day count, or the largest by valid call count on the last
earlier nonempty date. Withhold on ties or no history.

Pass each unit to the same calfunit predicted-type gallery. Include
global and supplied-unit controls. Earlier named templates use
nonzero four-digit, valid non-noise calls with same click count
and historical manual type equal to predicted query type. Group
by selected unit except global. Average daily gap-share means by ID.
Need two IDs, unique nearest and distance strictly below half nearest
template separation. No fallback. Score full coverage, unit hits,
named hits/errors (first raw day separately), 6070/6068 errors,
0 and 59871 coverage only, mixed-unit and previously unseen units.
Report pooled and equal-date unit accuracy counting withheld as
misses. Require better equal-day unit accuracy than both baselines
and more named hits with no more named or pooled errors than global,
including every single evaluation-day omission with training fixed.
Report missing support. Run python3 -IB
experiments/id_calfcontext.py ../inputs
