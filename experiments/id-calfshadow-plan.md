# Does an earlier newcomer error set a useful peer radius?

Local exploratory reuse for @alitsvin. [#2198](https://github.com/alitsvin/whales2human/blob/bce7b181c5c73be828c843e850fdbc51d6ce5102/experiments/id-priorcut.md)
and prioroutside simulated missing names in audio verification.
Calfconsensus (416ed47a6) used agreement. Calfexternal (22a4a0519)
already counted errors on this panel. Test a single rule on the daily
S24G peer route using natural first-day errors. No tuning or claim
of independent validation. Novelty search limited to local studies.

Before each date freeze the minimum normalized distance among baseline
peer offers on all strictly earlier S24G four-digit names' first raw
dates including noise in determining first dates. Each such offer
must be wrong. Use distance divided by half the closest rival separation
from the chosen template. Retain only baseline offers strictly below
this minimum. Before any such calibration day withhold everything.
Always update from baseline, even on rejected offers, after the entire
day. Assume earlier labels become available. Never use current labels
or S01 for selection. Report zero, one and multiple previous error
dates separately. Count retained and lost matches and errors by day,
label, first vs later, pooled and additional S01 names. Leave remaining
unscored suggestions unresolved. Calendar days can share sources.
Use all 4,116 verified S24G calls. Link S24G zeros once to S01 by
calendar day (Excel epoch 1899-12-30), count, duration and all nine
ICIs at four decimals. Require one row on both sides, matching unit
(1–9 = A,D,F,J,N,R,T,U,V) and nonzero four-digit S01 ID. S01 is
used for scoring only. Contrast with every four-digit S24G name's
earliest raw date including noise. Exclude any extra
ID from calibration. Never attribute physical identity.
Valid calls require
3–10 clicks, positive duration and gaps at four decimals, no same-date
gap copies including unnamed rows. Invalid rows abstain. No test
type, ID, noise or unit filters. Predict type by unique nearest
Euclidean centroid of daily mean gap shares by count over strictly
earlier valid non-noise calls excluding pooled, including unnamed.
Freeze earlier training-day predictions from their own prior dates.
Unit profiles average earlier daily histograms of count and predicted
type or missing token. Route to unique nearest unit from normalized
other valid calls that day (peer).
No input, tie or absent history abstains.
Earlier valid four-digit nonzero ID templates
average daily gap-share means within unit, supplied
historical type matching query prediction and same count. Need two
names with unique closest strictly inside half nearest-rival distance.

Use the full date batch without temporal ordering. No physical caller
or real-time inference. Reproduce with
`python3 -IB experiments/id_calfshadow.py ../inputs`.
