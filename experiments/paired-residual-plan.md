# Can a learned timing correction travel between dates?

26 December 2026 · @loglapa with Codex · exploratory · 20 cycles

[The fixed paths in #3488](https://github.com/DenisSergeevitch/whales2human/pull/3488)
gave no stable gain on these three Dominica dates. A wrong sign,
size or latency could hide a useful cue. If a continuous timing
contrast predicts a repeatable path, a correction learned on two
dates should beat movement alone on the third, rotating through
all three dates. [T-2941](../theories/failed/paired-calibration.md)
learned reversal probabilities. Here the target is a vector of five
future depths. The rival is persistence plus a movement-dependent
error that transfers without sound. See the [listener guide](../theories/current/listener-summary.md).

## What could this study detect?

Past outcomes including #3488 known. No new fit scores seen. Dates
are folds, never untouched confirmation. Keep S01, S19A, sensor,
excerpt and simultaneous views together. Two training dates cannot
establish population stability. Three date signs give at best 1/8.
Before scoring, test a synthetic residual proportional to one
predictor on all dates. Require improvement and verify changing a
test date's outcomes cannot change predictions on that date.
This tests transport of an error correction only.

## Frozen cohort

Use [T-2670](paired-context-plan.md) and [helpers](paired_context.py)
with the same pinned S19A CSV and six S06 v2 prh10 files.
Copy [#436](paired-swing-plan.md) linkage. On 2015 March 19 (078a/c),
March 31 (090a/b), April 1 (091a/b), second minus first tag offsets
are −2466.838, −1449.715, −2000.202 s respectively. Use every S19A
row per tag across RECs. Start at TsTo, end after the first nClicks−1
ICIs. Require equal counts 3–41, positive gaps each agreeing within
.002000000001 s, and both endpoint differences within .5 s of offset.
Require degree one both ways across all roles. A has Focal 1 and Whale 1,
B Focal 0 and nonblank Whale other than 1. Both tags need an A credit
somewhere. Reject A matching any opposite wearer by count and gaps
even outside the clock window. Keep five clicks.

These are retrospective labels and whole-record clock screens. Neither
continuous paired audio nor independent verification of attachment,
speaker, direct arrivals, echoes, masking, drift or sensor delay is available.

Use repaired 10 Hz pressure via tools/s06.py (faults and end).
Keep half-open seconds from zero through upper bounds 35538, 36143,
36851, 32423, 31504, 29500 in listed tag order except 091b starts
at 5373. Mask tick 163460 on 078c and 64320 on 091a.

Use the #3488 cohort unchanged. For gaps a,b,c,d require both
annotations agree on the four booleans b>a, d>c, b+c>a+d, b+d>a+c.
Issue t=floor(10 × (B end + 1 s)). Require complete 50-tick
windows ending at t−100,t−50,t,t+50. Keep earliest eligible t then
t at least 50 ticks after last retained within B tag, ties by B line.
Verify histories cut at t. Record B starts in (t,t+50] separately.
Each window gives five successive one-second medians. Speed is last
minus first divided by four. Use v for speed ending t, u for t−50.
Positive down. Forecast future medians relative to the last median
at t. Persistence P at j=1…5 is jv. Residual Y is target minus P.

## Twenty frozen models

Use B gaps in seconds. In order take five scalar features x.

1. Duration log(a+b+c+d), distinguishing total tempo.
2. Opening log(b/a), testing initial slowing.
3. Closing log(d/c), testing final slowing.
4. Balance log((b+c)/(a+d)), testing middle emphasis.
5. Unevenness (max gap − min gap) / sum of gaps, testing dispersion.

For each feature in order try each response multiplier m in order.
Models 01–04 use duration, 05–08 opening, 09–12 closing, 13–16
balance, 17–20 unevenness. Within each group use 1 (a fixed depth
bias), sign(v) (along current travel), v (proportional to speed)
and v−u (modulating momentum). These are separate mechanisms.
Fit five coefficients per model, one for each future second.

For a test date give the two other dates half weight each, equal
calls within training date. Use training weighted means and population
SDs. Standardize x, clipping to [−3,3] after scaling, then multiply
by m. Use zero standardized values when SD ≤1e-10. Denote the product
by z. Estimate a common residual intercept Ybar and a ridge slope
beta = weighted covariance(z,Y) / (weighted variance(z)+.25).
Predict P+Ybar+(z−zbar)beta. Conditioning on training means keeps
the held date out of calibration. No tuning.

Against this compare P, intercept alone (P+Ybar), replacing z by
m alone, and replacing x by the absolute previous speed change
abs(v−u) through the same pipeline. Also shift x forward one scored
call within each tag with wrap, refitting the pipeline. For the
earlier control predict the window ending t from the two preceding
windows with the same cue and method. Its target includes the call.

## Challenges and decisions

Use mean absolute error over five seconds, then over calls within
date, then equally over dates. Gain = intercept-only error minus
model error. Log case times, lines, features, forecasts, errors,
exclusions, coefficients, date and tag gains, wins/ties/losses,
equal-call gain and omitted-date means of scored folds without
refitting. Rebuild and refit separately for A gaps, means, t ±5
ticks, .10 s link tolerance, spacing 100 ticks and ridge penalties
.05 and 1. Report membership changes and gains.

For 499 repetitions with NumPy default_rng(3488) draw one integer
uniform in [0,n) per sorted B tag in each repetition, roll the five
features jointly within tag, refit and retain maximum gain over 20.
Report (1 + number of maxima ≥ observed gain − 1e-10)/500 for each.
This selection check preserves cyclic order. It cannot remove dive
phase or prove exchangeability.

Insufficient if any of the three dates has fewer than two calls or
any training fold has constant x. Retire unless model beats intercept,
P, m alone and speed-change control. Candidate requires ≥5% gain
relative to intercept, above earlier gain, beating shifted, positive
each date, equal calls and each rerun, with rotation fraction ≤.05.
Otherwise inconclusive. Treat gains within 1e-10 of zero as ties.
Independent arithmetic check. Replay with python3 -I
experiments/paired_residual.py "$D". Seek confirmation on unused
paired dives with continuous raw sound, synchronized depth, verified
callers and arrivals on more dates.
