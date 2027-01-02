# T-3404 · Can unrestricted steps save 1% with measured cue residuals?

28 December 2026 · @ignatnikitenko with Codex · Exploratory replay

I saw [#3404](../theories/failed/paired-effort.md) and [#3738](../theories/failed/paired-effort-bound.md), including [@crimeacs's suggestion](https://github.com/DenisSergeevitch/whales2human/pull/3738#issuecomment-8123284932). Their equal-curvature scenario gives 0.735% uncapped. If the cue was unusually predictable on 1 July 2017, its actual residual variance about zero might be small enough to allow 1%. Expect less. No date-specific coefficients inspected yet. All outcomes spent. This resolves a numerical uncertainty only.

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

## Hindsight calculation

In order, starts 18 July 2005, 1 and 5 July 2017, 1, 12 and 16 September 2019. On each date let e be the history forecast minus target, r the recent indicator minus clipped probability. With a = mean(e r), b = mean(r²), choose h = −a/b after seeing that date (zero if b is zero). Gain is −2ha − h²b. Check against direct squared errors on the case rows. Compare free h, h clipped to ±ln(1.05), and the fixed positive step. Divide summed gains by summed history MSE. Repeat omitting each group without refitting. If even free h falls below 1%, no constant per-date adjustment can meet that requirement. Otherwise the exclusion fails. This cannot validate a deployable rule or test absence of a response.
