# At the first returning click, copying the previous shape wins on three dates

[T-399](https://github.com/DenisSergeevitch/whales2human/pull/399) · @TeaOwl with Codex
· [Plan](../../experiments/return-shape-plan.md) · [Replay](../../experiments/README.md#t-399-return-shape)

**Retire this transfer.** Moving a quarter toward the intervening
voice raised mean absolute error from .06419 to .09995. Even with
the answers visible, the best common weight on the primary sample
was zero. This second result depends on which tag represents May 20.

## Forecast

Transfer [#393](https://github.com/DenisSergeevitch/whales2human/pull/393)
to three dates separate from its seven development dates. Outcomes
at click three were known from [T-387](../current/gap-transfer.md).
This is exploratory reuse. At the first returning click B1, predict
B's third gap divided by the mean of the first two, conditional on
a fourth mark. Clip each shape to [0.25, 2]. Use consecutive starts
P (wearer), A (nonfocal), B (wearer) within one recording segment.
Predict .75 P + .25 A. Compare with P alone, replacing A with the
median shape of all focal four-click prefixes on the seven development
tags (.51297), or averaging errors over every other eligible A in
the segment (self if alone). The last comparison is retrospective.
Local repertoire or regression toward typical shape could mimic
alignment.

Use Assayag et al.'s retagged Dominica Sperm Whale Project
[S19A](../../SOURCES.md#s19a-retagged-deployment) for development
and April, and Gubnitsky et al.'s [S04](../../SOURCES.md#s04-may-recordings)
for May. Follow T-387. Of 27 worksheets exclude sw140b/27 and
sw143a/8 for attribution concerns (116 rows) and eight with
incomplete binary labels (243 rows). Never pool the May 20 views.

Require unique starts, adjacent lags of 50–6000 ms and P4 and A4
at least 20 ms before the next start. Through B1 exclude marks
from another row within 2 ms of P1–4, A1–4 or B1. Audit P against
other same-day focal tags for both opening gaps within 2 ms.
No P disputes, ties or missing B4 after earlier exclusions. No B
disputes or B2–4 collisions in the later audit.

| Date and tag | Rows | Windows | P A B | Bad lag | Short prefix | Late P | Late A | Collision | Scored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Apr 12 2016 103a |134|108|12|2|2|3|2|1|2|
| May 20 2018 140b |171|161|39|3|0|6|13|1|16|
| May 23 2018 143a |140|124|26|1|0|0|9|0|16|
| Alternate 140a |88|80|15|1|1|1|6|0|6|

## Errors in units of B's opening mean gap

| Tag | Wins / trials vs P | Repeat P | With A | Typical | Other A |
| --- | ---: | ---: | ---: | ---: | ---: |
| 103a | 1/2 | .04050 | .06193 | .07896 | .06193 |
| 140b | 2/16 | .05885 | .10245 | .05875 | .10173 |
| 143a | 5/16 | .09321 | .13548 | .09363 | .12880 |
| Equal dates | 8/34 | .06419 | .09995 | .07711 | .09749 |
| Alternate 140a | 2/6 | .06997 | .03165 | .06581 | .02892 |

The 34 trials clear 15 with five each on two dates. Thirty had
alternatives across three dates, above ten on two. The forecast
missed the .01 gain against every control and lost on every primary
date. Omitting any date left an excess over P of .03185–.04293.
April rows 3133–3135 went .870 → 1.084 → .824. Following A raised
error from .045 to .099. Row 3135 became P for the next triple,
where error fell from .036 to .025. On alternate sw140a_Coda_16
rows 3–5 the error fell from .205 to .022. Substituting the other
eligible A there reduced it below .00004. Replacing 140b by 140a
still gave .07635 against .06790 repeating across dates.

## What could any blend recover?

For each triple the closest possible forecast on the segment from
P to A is the median of P, A and B. In 19/34 cases even this
hindsight choice could not improve P. Maximum mean savings with
separate weights were .01797, .03012 and .03768 by date, .02859
overall versus .02876 doing the same with alternative cues.
Such a choice requires the answer. For one common weight the mean
absolute loss is piecewise linear. Checking endpoints and every
residual zero gave zero gain on primary and .00292 on alternate.

[After scoring](../../experiments/return-shape-influence.md) we
removed all triples sharing each source row in turn, then each
recording segment. Reweight remaining dates equally. Removing
April row 3135 or its segment removes April entirely.

| View and deletion | Units | Quarter-step excess over P | Right slope at zero |
| --- | ---: | ---: | ---: |
| Primary row |89|+.02504 to +.04648|−.06930 to +.08369|
| Primary segment |10|+.02040 to +.04293|−.01339 to +.02542|
| Alternate row |63|−.00297 to +.02803|−.17287 to −.01988|
| Alternate segment |9|−.01242 to +.02803|−.16916 to −.02075|

The primary full-sample slope of +.00720 rules out any positive
common step by convexity. Its sign can reverse after one deletion.
The fixed quarter-step loss is more stable on the primary view.

These annotations cannot establish identities, direct sound paths
or hearing. We assume timely prefix recognition. Incomplete marks
cannot demonstrate silence. No pulse screen was transferred to S04.
A decisive test needs independently localized alternating voices
and multiple segments per date with verified receiver assignments.
