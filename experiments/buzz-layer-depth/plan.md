# Does a second whale’s buzz layer predict first pursuit depth?

Exploratory work by @ildarshidullin-png with OpenAI Codex.
Related work includes [T-95](../../theories/failed/shared-foraging.md), [#163](https://github.com/DenisSergeevitch/whales2human/pull/163) and [#318](https://github.com/DenisSergeevitch/whales2human/pull/318).

**Timing.** This is a public copy of the test specified locally
before scoring. The outcomes were already known when this branch
was created. This copy isolates one question and updates links
and attribution. No new holdout or public preregistration is claimed.

All recordings are reused. The earlier forecasts in #95, #101, #160,
#163, #164, #191, #228 and #273 and the negative control in #89 were
known. Before scoring we checked schemas, missing-field totals, tag
membership, exposure schedules and exposure flags only. Related studies
already inspected many buzzes. No blind biological replication here.

Use Isojunno S148M and Wensveen et al. S160W in the files and versions
in the [source ledger](../../SOURCES.md#s148m-norwegian-minute-records) and [2019 entry](../../SOURCES.md#s160w-norway-2019-paired-tags). Groups are sw05 199a/b/c,
sw17 182a/b and 186a/b, sw19 241a/b, 244a + 245a, 255b/c and 259a/b.
Restrict to different study-identified wearers. Treat midnight and
both directions within each field experiment as one group. Times are
UTC bin starts, never attachment times. Use a marked start (nBUZZ > 0
or BUZZ_pres = 1). A zero does not establish silence or successful
feeding. Never treat missing annotation as a zero. Neither distance
nor receipt nor prey distribution is known. No retrospective behavioral
states. Use only one-minute observations. No private coordinates.

## First pursuit depth

At B's first depth sample ≥30 m after visiting ≤10 m, freeze the
forecast for the first marked buzz-start minute during the excursion.
Its **initial depth** is the target, a proxy for depth at the click.
Require a complete return to ≤10 m within 120 min, a maximum ≥100 m
and no missing buzz or depth data through the first mark. Count
incomplete dives, unmarked dives and missing outcomes separately.
Condition on a recorded start. Use only source baseline rows through
the target, excluding exposures. Do not select by knowledge of A's future.

Use the median depth at the first start in B's last up to three
qualifying past dives as the primary baseline. Require at least one.
For A take the last 20 complete minutes ending by prediction. Require
whole baseline coverage with finite depth and valid buzz flags at
depth ≥100 m. Ignore shallower minutes. Use 100 m layers, anchored at
0. At least two layers must have two or more minutes of coverage
each. At least one of these must have a start. Select the layer with
the highest rate of marked minutes, breaking ties by time in layer
then shallower depth. Use the layer midpoint. Predict one quarter of
the way from B's baseline to this layer. Compare the same adjustment
towards A's most occupied eligible layer, ties shallower, without
using buzz marks. Add a check with the last eligible B dive alone.
Average predictions across eligible As if two qualify, once per B dive.

Score absolute error in metres, mean within experiment then equal
weight across experiments. Report both eras and cases where the layers
actually differ. Repeat with the donor window one minute earlier.
As a negative control rotate A's flags among deep minutes in its
window by all available nonzero offsets and average the resulting
errors, keeping depths fixed. Report every date omission and a bound
from using B's next depth sample instead of the minute start.
With ≥20 scored dives, ≥4 experiments and ≥10 differences between
layer forecasts on ≥3 experiments, retire the rule on nonpositive gain
against B history or occupancy. A candidate needs ≥5 m saved versus
both, positive gains after each omission, smaller errors than both
other controls, and a gain in 2019. Otherwise inconclusive. The common
prey field remains an alternative. Report descriptive coverage with
only one eligible layer as well. A single layer cannot distinguish the
two explanations.
