# Does an unusual last gap predict a longer wait?

Exploratory W04-4 proxy, @alitsvin with Codex. Before scoring I saw earlier
[clock results](../theories/failed/recipient-clock.md), loader code and
the first three S01 rows. These seven development dates are reused.
Use the [masked loader](masked.py) with transfer off and its pinned
[Sharma et al. S01](../SOURCES.md#s01-dominica-dialogues) and
[Assayag et al. S19A](../SOURCES.md#s19a-retagged-deployment) tables.

One good nonwearer coda A (role >1, at least four clicks) per opportunity.
Freeze 1.5 s after onset. Require its last click by 1.3 s and no
other marked series intersecting onset through freeze, including ties.
Within REC require a good wearer start in the previous 10 s before A
and reject bad marks from that lookback through the target. Score only
when a next wearer start is marked within 6 s after freeze. Report missing
follow-up separately. This conditional wait in seconds cannot measure
silence or show that the wearer heard A.

The wearer's own rhythm and ordinary call shape could explain the delay.
Use ridge regression (training z scores, penalty 10 on slopes in summed
squared error, free intercept, predictions clipped to 0–6 s). Baseline
uses age of last wearer start at freeze, preceding wearer period
(default 10 s if absent in lookback, plus missing flag), wearer and
other onset counts in lookback, A duration, click count, SD of log
gaps and sum of endpoint deviations. Deviations are absolute distances
from A's median log gap. Add last minus first deviation. Expect a positive
slope at fixed sum. As a decoy rotate the contrast one opportunity
within REC before fitting and testing, leaving singletons fixed.

Hold out each date. Compare equal-date mean squared error, show date
counts, worse predictions and range after dropping each date's score.
Fail if the real update does not beat both baseline and decoy or most
fold slopes are nonpositive. Otherwise require at least 1% improvement
over baseline and both gains positive under every date deletion.
Fewer than four scored dates or marginal evidence is inconclusive.
A pass needs new localized encounters. After failure test independently
marked departures from learned rhythms on new dates.

Replay with NumPy from the repository root using
`../inputs/env/bin/python -IB experiments/late_surprise.py ../inputs`.
