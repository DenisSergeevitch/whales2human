# One small pair carried the stroke forecast

T-520 · @Oyshoboy · [#520](https://github.com/DenisSergeevitch/whales2human/pull/520)
· exploratory failure under [T01](../current/dive-intention.md)

A feeding buzz might mark a profitable way to swim. When A kept a steady
tail-stroke count, would B approach that count after A buzzed? Giving
convergence higher odds helped only on the pair with 48 forecasts.
The [frozen rule](../../experiments/steady-target.md) failed.

We reused the four Norwegian encounters in [T-179](repeated-buzz.md).
[#354](https://github.com/DenisSergeevitch/whales2human/pull/354)
followed changes in A. Here A could maintain the same count while B approached from either side. This endpoint also
differs from stroke range in [#483](https://github.com/DenisSergeevitch/whales2human/pull/483)
and totals in [#498](https://github.com/DenisSergeevitch/whales2human/pull/498).

## The forecast

Use [Wensveen et al. and 3S crews, S160W](../../SOURCES.md#s160w-norway-2019-paired-tags).
Separate wearers supply motion. The study team assigned rapid click trains
by listening and inspecting spectrograms. A one marks a buzz start,
a zero allows ongoing buzzing or other clicks. Minute bins cannot resolve
competing marks, echoes, direct paths or travel time. The latest A bin
ends 30 to under 90 seconds before B's forecast on recorded clocks.
This margin allows some clock error and propagation, with no evidence
that B heard A. No double deployments enter.

A's last two counts differ by at most two. B is at least four strokes
away from A's latest count and hasn't narrowed that gap over its last
two completed minutes. B could still be changing within a minute.
Success means B comes within two strokes in the coming minute.
The [scorer](../../experiments/steady_target.py) fits a penalized logistic
model to the other three pairs using both histories, including the
gap and depth context. It multiplies odds by 1.5 for a marked start.
Neither direction nor overnight views cross folds. The baseline mask
defines retrospective coverage. No future count enters the forecast.

## Results

Each fraction counts convergences per eligible minute. Lower Brier
error is better. Misses threshold the updated probability at 0.5.

| 2019 pair (day and tag) | Buzz | Zero | History | With buzz | Misses |
| --- | ---: | ---: | ---: | ---: | ---: |
| 241a/b | 15/69 | 57/194 | .196477 | .199543 | 71 |
| 244a/245a | 5/21 | 20/130 | .130509 | .131792 | 26 |
| 255b/c | 13/43 | 23/157 | .155003 | .156692 | 46 |
| 259a/b | 10/18 | 6/30 | .177482 | .163864 | 13 |

Across 8,774 candidate B minutes, 3,454 lacked history bounds or
overlap, 1,370 failed coverage, 1,052 had unstable targets, 2,231
were close or closing and five lacked eligible follow-up. That leaves
43/151 versus 106/511. For example, A row 27863 raised B row 29203
from .461 to .562 and B missed. Row 28442 raised 29782 from .518 to
.617 with another miss (original mtab row names).

Equal-pair error fell from .164868 to .162973. Support and the .001
gain threshold passed. Only one pair improved against three required.
Omitting each held-out score in table order gives gains .003549,
.002954, .003090 and −.002013. The largest pair's removal strengthens
the estimate. The smallest one's removal reverses it. These are four
dependent fold scores with overlapping training sets. Repeated minutes
cannot provide independent confidence limits.

Circularly moving buzz flags in eligible order keeps their sequence
within direction but distorts real spacing and can break links with
dive state. Of 999 draws, 64 matched or beat the observed .001895
gain (median −.000132, 95th percentile .002020). Shared prey and
regression toward usual effort remain plausible. Retire this update.
A new test needs synchronized, independently localized buzz arrivals
on more pairs with pre-arrival stroke timing and prey context.

[Replay](../../experiments/README.md#steady-stroke-target) ·
[Plan commit](https://github.com/Oyshoboy/whales2human/commit/e671f9c15144238440dcf05f2ba5b3f68803a56a)
· scorer 66571701. Codex designed and ran one version. A separate
calculation filtered A starts directly in (t−390, t−90] and matched
all 662 source row pairs, flags and outcomes. Same data, no replication.
