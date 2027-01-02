# Does the other tag's completed feeding buzz predict more movement?

@TeaOwl with Codex, 26 December 2026. Exploratory.
[T-2926](../theories/failed/s299r-post-buzz-kinematic-effort.md) and
#3121 asked about the caller on the 2017 dates also used here.
[T-3014](../theories/current/pursuit-before-stroke-drop.md) shares
three 2019 groups. A positive out-of-date prediction for B's dynamic
body acceleration that beats a stale cue could separate recent timing
from persistent joint activity. Shared prey can still cause both.
This tests whether a new movement measure supports a portable rule.
Six spent dates cannot resolve reception or a missing response.
I saw the prior studies, archive column names, clock spans, labels,
and earlier depth, buzz and stroke analyses. No scoring of this
target before committing the plan.

## Inputs and split

Use [S2648R](../SOURCES.md#s2648r-norwegian-sound-intervals) OSF
g698z v1 experiment_clean.RData (22da2fa0, verify full hash).
Read primitive mtab_all minute vectors and audited BUZZ events only.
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

Require >=10 exposed and >=10 unexposed scores on each of at least
four dates, with both classes on all six. Otherwise inconclusive.
With support fail unless recent saves >=1% over history, improves
at least four dates, beats older on average and improves on every
single-date omission of fixed fold losses. Shift A clocks and marks
together by +/-15 s and rerun all folds, requiring positive overall
savings at both for a candidate. Report group counts, every miss,
and whether a positive step of any size can improve the frozen
history forecast (quadratic loss derivative). No tuning.
Verify events, eligibility and predictions independently.
Run python -I experiments/paired-effort.py experiment_clean.RData.
