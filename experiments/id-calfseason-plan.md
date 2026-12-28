# Does a first-day-of-season model transfer without current-year updates?

Local exploratory sensitivity for @alitsvin by Codex. [#1275](caller-by-type/plan.md)
held out years in a closed roster. [#1054](../theories/failed/fusion-across-years.md)
tested unit transfer across years. Known local calfcomposition
(e2a7e1447) and calfunit (1ecbcd7b3) update before each date.
Freeze exactly the model available on January 1 for every test
date in that year. No new recordings, online order or physical
caller claim. Local prior-work search only.

Use 4,116 S24G calls on 78 dates (Excel origin 1899-12-30). Report
2005 cold start separately, compare 2007–10 with past-year data
as primary, also all dates. No 2006 data. Each yearly snapshot
uses previous years only, including historical unit histograms
built from the predictions available before each historical day.
Daily snapshots use only earlier dates. The year model never updates
until next year. Held days use their own mixed batch without labels.
Valid inputs have 3–10 clicks, positive duration and gaps at four
decimals and no same-day gap-vector duplicates including unnamed
copies. Keep invalid queries for coverage. No filtering by ID or noise.

Each snapshot uses unique nearest Euclidean non-noise type centroid
within count (equal means of daily mean gap shares, earlier valid
calls excluding pooled, including unnamed). Unit profiles average
daily normalized histograms of count and predicted type or missing
token. Pick unique nearest Euclidean unit from other valid calls
that day (peer), or query token alone (own). Also compare global
and supplied unit. Keep mixed batches intact. No input, history
or tie gives abstention. Name galleries require same count, historical
non-noise type matching predicted query type, unit except global,
earlier valid four-digit nonzero IDs. Unique nearest daily-balanced
gap-share template must be strictly within half its nearest rival
distance, requiring at least two candidates.

Report correct and wrong named, pooled 6070/6068 errors, unknown
0/59871 offers only, unit history and name history availability,
missing route, small galleries and withheld decisions. By date,
year and label, compare on identical queries. Common support within
method requires two candidates after routing in both schedules.
Also show named rows with true ID present in both routed galleries
and stricter common support across all four methods and schedules.
These filters are scoring diagnostics only. Require yearly peer
to beat yearly own and global on named hits without more named or
pooled errors on 2007–10 and through each evaluation-year omission.
Report same-day clustering and limited support. Run
python3 -IB experiments/id_calfseason.py ../inputs
