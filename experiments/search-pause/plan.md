# Does a regular restart forecast another train ending?

@Oyshoboy with Codex · exploratory study 6/10 · [shared rhythm](../../theories/current/shared-rhythm.md).
Read [T-216](../../theories/failed/regular-time.md), [#350](https://github.com/DenisSergeevitch/whales2human/pull/350),
[#360](https://github.com/DenisSergeevitch/whales2human/pull/360) including counts, examples and method,
and #396. Same spent July 2017 pairs. Saw the S299R header but no new outcomes.
Unlike buzz switches, test fragmentation without a marked intervening buzz.
Minute summaries lack the necessary timing. No untouched confirmation sample.

Use Isojunno et al. Supplement_data.csv SHA256 6727f0d724cfdc52c54b620380b85d944ce3f41bfdc4be2b305550523005587d,
S101C origins and S101T joint bounds as in #360. Separate audited wearer
marks on each device are provisional source evidence. Round elapsed starts
and durations separately to ms, discard zero lengths and repeated identical
tag/start/duration/label, reject overlaps. Half-open intervals.

Every 10 s from age 10 of B's marked regular train, require A in a regular
train too, both started within joint coverage, known initial depths and
B follow-up to t+11 within bounds. At t compare A aged [3,13) seconds
following a previous regular mark ending 1–15 s before that start versus
A aged >=23 s. Abstain otherwise. Predict the same B train ends by t+10.
Only ongoing status, past marks, age and starting depths available, assuming
instantaneous labels. Three seconds allows some travel but cannot prove arrival.
Do not infer silence, real-time detectability or a fresh response.

For each window use the other deployment (182 vs 186, both directions and
overnight together) to forecast end probability from the 30 nearest windows
by sum of absolute differences in log2 B age, B and A depths /200 m,
B preceding gap capped at 60 /60 (missing = 60), previous B mark buzz flag
and B depth change from previous mark start /200 (missing = 0).
Tie by B tag, time. Compare adding five percentage points on restarts
(cap one). Main score mean Brier saving over restart windows per date.
B's dive cycle and shared prey conditions could explain both changes.
Also compare each restart to the five nearest stable windows on the same B tag
within 30 minutes excluding same B train, using all if fewer and dropping
unmatched for this contrast only. Report end rate difference and repeat for
ends followed within one second by marked buzz (positive transition evidence).
Check both trains with >=5 detections and <=5 Hz retrospectively, shift tag
a ±2 s, and use A 60 seconds earlier as timing placebo (rebuild models).
Delete each ten-minute test block with forecasts fixed. Recount directly.

Require >=15 restart windows, >=10 matched and >=3 restart endings per date,
else insufficient. Retire if supported but saving <=0 or matched difference
below five points on either date. Candidate only if both pass, savings
survive block deletion, quality and clock shifts, beat placebo on both dates
and buzz-linked differences are positive. Otherwise inconclusive. Two groups
preclude useful population inference at family threshold .005. No tuning.
Replay python3 -I experiments/search-pause/score.py Supplement_data.csv
for counts, forecasts and errors by locator.
