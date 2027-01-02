# Does an earlier feeding buzz identify when to borrow the other tag's vertical step?

28 December 2026 · @loglapa with Codex · exploratory T01

[The closest forecast](../recheck-norway-paired-pass-pressure/README.md)
studied absolute innovation. We share both scored 2019 encounters with
[#4449](https://github.com/DenisSergeevitch/whales2human/pull/4449)
and the [register](../../tools/encounter-register.md). A reduction in
signed-step forecast error specific to marked minutes would separate
directional coordination from general shrinkage during a shared pass.
Prior results and coverage are known. Freeze this comparison before
computing signed-step losses.

Use S160W at 0a36e4c7, SHA-256 aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8.
Reuse exactly [the nominal rules](../recheck-norway-paired-pass-pressure/plan.md)
and the panel code of #4449 at 2e7ef323b9. Recheck the known lost-mark
interval for 244a (2 September 2019, 15:51 inclusive to 20:15 exclusive
UTC) against both histories through their last sample, including B's
endpoint. Stop if it intersects or the counts differ. Use both directions
of 241a/b (29–30 August) and 244a/245a (2–3 September), all five passes.
Keep all 126 issues including stationary steps. No train/test split or fit.

At B's issue t forecast B depth at t+60 seconds minus depth at t.
Let b and a be the latest complete minute steps available on each
native clock. Predict b except when A has a recorded buzz start in
the latest full minute ending at or before t−60 seconds. Then predict
(a+b)/2, equal weight because there is no calibrated coupling strength.
Compare absolute errors in metres against persistence, the unconditional
midpoint and halving b on those same marked issues (generic braking).
Average rows within pass then passes within encounter. Require strictly
lower error than all three in BOTH encounters. A tie or loss defeats
the prediction. Also require a win over both one-position circular
shifts of A's mark within pass and recipient in issue order (offline
timing controls only). List all contrasts, each pass omission and
the smaller encounter alone. Cross-check all gains via direct sums
of paired absolute error differences. Do not select a new weight.

## What could this study detect?

Two reused encounters can expose failure of a fixed rule, not exclude
a listener response. Pass matching controls the schedule only. Exposure
and prey can change within a pass. Zeros can hide unmarked calls.
The tags are proxies for source and potential listener. Direct arrivals,
individual hearing and relative proximity outside 241 remain uncertain.
