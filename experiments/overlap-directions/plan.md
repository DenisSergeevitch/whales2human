# How many distinct delay paths survive a simultaneous coda screen off Hawaii?

@eugeneasib with OpenAI Codex · 25 December 2026 · exploratory HEAR study

[T-1539](../hawaii-codas-card.md) groups clicks by delay.
[T-2686](../../discoveries/who-clicks.md) compares two alternatives.
Here ask how often *three* simultaneous catalogue rows require three
different delay groups in this representation after a copy veto.
Echoes and fragments can inflate raw counts. This audit on spent
[S08](../../SOURCES.md#s08-hawaiian-array) data cannot establish an
animal count. Verified trajectories, identified pulses and independently
timed reflections could distinguish these hypotheses.

Use only the five 2017 development encounters of hawaii-codas.csv
with matching hawaii-codas-noaa-times.csv (July 16/19/31, September
18, October 28). Use encounter key literally, no numbered continuations,
check field_encounter against hawaii-codas-encounters.csv. No split.
At start = midnight UTC of encounter date plus start seconds, require
a Sperm whale detection in the same encounter, start inclusive, end
exclusive. Negative and >24h times allowed. No clock adjustment.
Keep likely ≥.5. Offline only (score uses future marks). Pool all
such rows for a broad baseline. Then exclude any double, echo, endfire,
turning, loose or edge flag. Repeat strict analysis also excluding all
rows starting inside any other species' detection. Timestamp
uncertainty near detection edges and unknown species remain.

At each distinct start in the current panel, collect every active
[start,end) interval in that encounter, including the new row(s).
Count raw multiplicity. Search subsets for the maximum size whose
pairs differ by ≥1 ms in printed delay_ms (decimal arithmetic).
Further require each pair to pass both vetoes below. Do not mix
different starts into one clique. First lexicographic maximum by
input CSV line numbers wins ties. Show frequencies of 1/2/3+,
maxima and all surviving examples with ≥3 paths. Repeat at .5
and 2 ms. Starts sharing rows are correlated, so also report fields
and removal of each field. No division by time or claim of silence.

Rebuild click centers as start plus cumulative gaps_ms with a zero
first offset. Exclude a pair if **any** cross-row centers are ≤2 ms
apart, a conservative shared-mark screen. Also exclude it if ≥3
one-to-one click pairs share a signed lag to within a 2 ms total
spread. Test each distinct signed cross-difference as the low end
of a closed 2 ms band. In time order match the earliest available
partner in band, skipping too early marks. No fixed echo lag needed.
This can erase real rhythmic copying. Test the same overlap screen
without either veto. No direct arrival assumed.

Require a surviving three-path witness on at least two fields at
1 ms, still on ≥2 fields when excluding co-detections. Otherwise
retire the multi-field triple prediction for this panel. If it fails,
report surviving two-path examples as descriptive opportunities only.
The measured unit is a delay path active at a marked onset. Differences
of direction can arise from multipath and several animals can share
a direction. A labelled row is not continuous sound.

No listener, behaviour or causal forecast. No reserved recordings, new biological replication or progress change. Base revision `b0a7707034a45e5b70009126d512564daf532780`.
