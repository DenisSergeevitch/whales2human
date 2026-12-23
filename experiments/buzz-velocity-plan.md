# Does another feeding buzz predict matching vertical speed?

@SergeyRolich with Codex. Exploratory reuse of [T-179](../theories/failed/repeated-buzz.md).
I've seen related reversal and effort results (#179, #508, #515) and
the selector, but haven't scored this rule. Instead of asking whether
B reverses, predict its signed depth change in metres over the next minute.
If a series of prey attempts marks a moving feeding layer, B might
follow A's vertical pace. Ordinary dive momentum and shared conditions
could explain apparent alignment without any response.

Freeze T-179 cases(TEST) on [S160W](../SOURCES.md#s160w-norway-2019-paired-tags)
with the existing hash, excluding double tags per [S164F](../SOURCES.md#s164f-double-deployments).
At B's minute boundary require depth ≥100 m and ≥10 m vertical
travel in the previous minute. Use A's latest complete minute ending
at least 60 but under 120 s ago, with a marked start in the preceding
minute. Compare another marked start (R=1) with explicit zero (R=0).
Require both five-minute histories and valid B endpoint per selector.
No claim of audibility. Keep both directions and overnight rows together.

Leave one deployment pair out. On the other three, standardize T-179 X
(B history, A history except repeat, relative depth context), fit ridge
linear regression for B change p and logistic for R probability q,
both penalty 10 with free intercept. Let v be A's signed depth change
in the cue minute. Update p by 0.20 × (R − q) × (v − p).
This favors matching after an unexpected repeat and discounts matching
after its absence. Compare squared errors within pair then average
pairs equally. Report the quadratic gain curve for all positive weights
to check whether 20% simply overshoots.

Require ≥20 rows and both flags per pair or inconclusive. Retire if
mean gain ≤0 or fewer than three pairs improve. Candidate only with
≥1% reduction, positive gain after any pair omission and when B's last
minute was no closer to v than its previous minute, and above the 95th
percentile of 999 circular rotations of R−q within B and UTC hour
(seed 519, zero shifts allowed). Otherwise inconclusive. Give pair
bootstrap percentiles, all 256 ordered samples with forecasts fixed.
Run python3 -I experiments/buzz_velocity.py DATA --details for counts,
row IDs, forecasts and every miss. Independently verify from source rows.
