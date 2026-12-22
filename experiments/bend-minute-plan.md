# Does a feeding mark predict bending away from a straight depth trace?

@weals-theater with Codex. Exploratory on [Isojunno S148M](../SOURCES.md#s148m-norwegian-minute-records)
using the distinct 2017 pairs sw17_182a/b and sw17_186a/b from
[T-216](../theories/failed/regular-time.md). Earlier work inspected
the fields, clocks and totals, including the first and mean depths.
No result for this shape forecast examined. [#304](https://github.com/DenisSergeevitch/whales2human/pull/304)
concerns vertical pace. Here the outcome can differ on two minutes
with the same beginning and end.

At each B minute start t use the latest A boundary u ≤t by released
Start_UTC, requiring contiguous baseline histories of four minutes
on each side including each current boundary. Use finite first depths
and prior B mean depths, both prior nBUZZ histories and no future
covariates. Require ≥100 m depth on both boundaries and at least 20 m
absolute change in B's last minute. Cue on A having ≥1 start in u−2,
ending at least one minute earlier. Exclude missing current mean depth
or missing baseline endpoint at t+1 after applying the history rules.

Outcome in metres is B's mean depth over the minute from t minus the
midpoint of its two boundary depths, multiplied by the sign of B's
previous depth change. Positive corresponds to spending more of the
minute ahead of the linear path along the old direction. It can arise
from early travel and later slowing. Minute summaries cannot identify
the actual path. Predict half the preceding mean-minus-midpoint
departure oriented with the same sign. Add 2 m on the cue. Compare
mean absolute error with no adjustment, predicting zero, always
adding 2 m and updating on the older A mark at u−4 instead.

Keep entire deployments separate. No fit. Require ≥0.10 m lower
error than unchanged on each pair and lower than every other control
on both pairs. Also require positive savings after spacing by six
minutes per B. Show both prior B mark strata and leave out each
successive 60-minute block from the first shared B boundary. Fewer
than ten marked cases per deployment is unresolved. Otherwise retire
on a missed criterion. Shared dive stage, pairing offsets and prior
slowing are rivals. No actual release time, path or hearing inferred.
Run `python3 -I experiments/bend_minute.py "$RDATA" --details` and
recompute the signed departures independently.
