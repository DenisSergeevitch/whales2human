# Can pulse-linked history reconstruct the missing direction of a coda?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

Use spent [S08](../../SOURCES.md#s08-hawaiian-array) measurements
from [T-1539](../hawaii-codas-card.md) and [T-2686](../../discoveries/who-clicks.md).
Take every zero-based data index in who-clicks/codas-voices.csv,
join to hawaii-codas.csv. Require likely ≥.5, quality ≥1.2 and
front/rear spacing differences ≤.100 ms. Drop flags double, endfire
and echo. No new audio. Work within literal encounter on the printed
start and end clock in seconds, no shift. Group omissions by
field_encounter in hawaii-codas-encounters.csv across continuations.
All 2017 files in the voice table are reused, including July 19 and
the seven prior test fields. Only rows selected for earlier comparisons
have pulse features. These are local delay groups, not permanent IDs.
No track interpolation across recordings.

[#2934](https://github.com/DenisSergeevitch/whales2human/pull/2934)
used direction to test pulse consistency. Reverse the task and mask
the query's far-minus-near arrival delay. [T-1905](../../theories/current/island-returns.md)
found six fragile returns. Here reconstruct a **one-dimensional delay**
along a moving array, without a return-pattern screen. The current
pulse spacing is available so this is offline imputation rather than
a forecast before a sound. A new synchronized second array or tags
are needed to resolve motion relative to the ship, depth and range.

Within the same encounter select past calls ending strictly before
query start, starting ≤60 s earlier with absolute spacing within
.050 ms of query. No use of query delay in ranking or prediction.
Choose most recent B then latest earlier A ending strictly before B
starts and starting ≥1 s before B. Use larger row index for equal
prior starts. Abstain with no B or no A. Do not filter A or B by
direction. Extrapolate dB + (dB−dA)(tQ−tB)/(tB−tA), where d is
delay in ms and t is start in seconds. No clipping. Baseline holds
B's delay. Strongest alternative is that histories mix paths and
velocity amplifies short-baseline noise. Also test **interpolation**:
for the same queries take first future clear row C within .050 ms of
Q's pulse spacing and ≤60 s from Q by start, starting strictly after
its end (earlier row index on ties). Use the straight line B to C,
compare holding B on this subset. C is never used for extrapolation.

For each absolute delay error report median, fraction ≤.300 ms from
T-2686 and errors >1 ms, physical excess of predicted magnitude above
absolute delay_full_ms from encounter table. Retain errors above the
bound. Primary extrapolation must beat hold by ≥5 percentage points
in pooled .300 ms hits with smaller median error, on ≥20 queries in
≥3 fields and with positive hit gain omitting each field. Otherwise
fail or inconclusive. Print query and reference IDs, age bands ≤5 s
vs >5 s since B, by field and omit-field totals. Repeat with all
turning/loose rows removed and at spacing radius .100 ms separately.
Geometry follows the printed table. No conversion of a projected
direction to a unique geographical trajectory. Clocks within a row
and pulse estimates may share tracking errors.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
