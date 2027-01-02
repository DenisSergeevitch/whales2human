# T-3404 · Can earlier minutes teach a useful correction?

28 December 2026 · @ignatnikitenko with Codex · Exploratory

On all six spent [#4251](../theories/failed/paired-free.md) groups,
[@abarsegov](https://github.com/DenisSergeevitch/whales2human/pull/4251#issuecomment-8132727681)
found a 2.121340% hindsight saving by direction but just 0.752471%
incremental with intercept and recent predicted rate. I saw these results
and the parent outcomes. A persistent directional error could mimic timing.
If recent timing is useful, learning only from completed minutes should
beat updating the history forecast for bias and both predicted rates alone,
and beat adding the older mark. This tests one adaptation rule. No unused
dates, listener absence inference or progress check.

## Fixed sample

Use [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) v1 SHA-256 22da2fa0fb7addd25370766265a278a475922f5265cd5bf8181d16ace4602bd9. Same deployments and clocks as [@TeaOwl's plan](paired-effort-plan.md), copied below for the nominal run of [paired-effort.py](paired-effort.py) at 9c35ef27b. No other sources, clock shifts or stroke substitutions. The constant fluken column stays. Use audited BUZZ events, never S160W BUZZ_pres. Shared prey and unverified arrivals preclude inference about hearing.

Use Deploy and separate wearers per S164F, S95T and S101T.
One held-out group at a time including overnight records. Use the
199a to b to c to a cycle on 18 July 2005, both directions on 182a/b
and 186a/b in July 2017 and 244a/245a, 255b/c and 259a/b in September
2019. Keep the 2005 common clock. Exclude duplicate deployments,
255d and incomplete pairs including 241 (no 241b minute series here).
Use continuous audited Baseline minutes only, before the first
nonbaseline minute of either tag in a pair. Use each tag's datetime
minus sfromtot origin plus event sfromtot, rounded to ms.

At B minute start t require five completed minutes on each device,
ending at t for B and the last A boundary <=t, with finite depths
including both boundaries, both final depths >=100 m, finite positive
odba_rms and finite nonnegative fluken on completed minutes.
Predict log odba_rms in B's minute starting at t. Freeze issues before
checking target validity and common stop. Count losses by cue.
A cue is any assigned BUZZ ending in (t-75,t-15] seconds. Compare
the same cue 180 s earlier. Reject cases with a possible copied cue
(both ends and starts within 1 s on B, completed by t) in either
window. No event is only a label absence. No direct paths, hearing
or echo exclusion implied. Condition on B's own completed buzzes.

## Forecast

For each tag use current depth, one and five minute signed changes,
last and mean five log acceleration values, last and mean five stroke
counts and count of buzz ends in its five completed minutes. For A
exclude both cue windows from that count. Include absolute depth
separation and grid lag. Fit ridge with unpenalized intercept,
training population standardization (constant scale one), penalty
10 on summed squared error, pooled rows from five groups. Same
design to predict cue probability q clipped to [0,1]. Add
log(1.05) times (cue minus q) to the predicted log outcome.
Repeat for older cue with its own q. Compare squared error on
identical cases, equal minutes per date then equal dates.

Use all available rows in file order from the first minute per tag. On A use the latest boundary no more than 59999 ms old. Both five-minute histories must be audited Baseline. Count ends in (first boundary, last boundary]. For B follow-up require the current minute audited Baseline with finite positive effort and end no later than the common stop. Stop on disagreement with #3404 nominal counts or six-decimal history and recent losses.

These are the [#4251 rules](paired-free-plan.md) for rebuilding the
reference predictions. Use first-row origin, event end = origin + elapsed
+ duration before rounding, audits = 1, lag in seconds and final minus
earlier depths. No heading. Per [known faults](../tools/known-faults.md),
Baseline can contain sonar, particularly in 2005. Retain the exact sample
for comparison and show the omission of 2005. Make no sonar-free claim.

## Replace the fixed step

Within each ordered A to B direction, sort scored B minutes by start.
At t regress actual minus history forecast on (1, recent q, older q)
using every earlier score in that direction ending by t, including across
gaps. Compare adding the recent binary mark or instead the older binary
mark. Use raw columns, ridge penalty 10 on every coefficient including
the intercept (parent penalty, shrinking toward no correction at startup).
Start at zero. Add the fitted correction at t before updating. This is
sequential adaptation on the test stream, separate from the frozen
five-date fits. Assume immediate availability of completed offline values.

Require at least 1% lower equal-date MSE than adapted history, lower
MSE than older and gains over adapted history on at least four dates.
Any miss retires this rule. Report raw history too, single-date omissions
without refitting, largest individual recent loss increase vs adapted
history by date (first in parent order on ties), and verify predictions
by augmented least squares on each prefix. Check the direction hindsight
benchmark by fitting actual minus history on recent mark minus q alone
without intercept or penalty per direction on all scores (zero if singular).
Stop for disagreement at six decimals in its percentage saving.
Run python3 -I experiments/paired-online.py experiment_clean.RData.
