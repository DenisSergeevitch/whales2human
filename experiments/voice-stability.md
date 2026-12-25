# Prior dates did not reliably identify the next spectral category

[Plan de9193d7](voice-stability-plan.md). A retrospective forecast
conditioned on rhythm type and click count, with both histories
restricted to earlier dates. The forecast is the frequency of i.
Lower Brier error is better. Weight animal-days equally, then report
sensitivity to deleting each animal's test days. No fitting on targets.

| Test wearer and date | Hand trials | Own | Others |
| --- | ---: | ---: | ---: |
| Fork, 2015 day 085 | 164 | .260832 | .229136 |
| Fork, 2015 day 090 | 26 | .105843 | .104593 |
| TBB, 2015 day 091 | 13 | .294471 | .258837 |
| TBB, 2015 day 097 | 12 | .177160 | .036663 |
| Jocasta, 2016 day 133 | 27 | .259259 | .080975 |
| Laius, 2016 day 134 | 13 | .301775 | .248955 |
| Equal date average | 255 | .233223 | .159860 |

**Retire the manual-label forecast.** Of 3,933 entries, 1,066 had
eligible manual labels and 255 supported both histories. All six
date comparisons favored the other animals. Removing any one test
animal left an own-history penalty between .0524 and .1018.
On coda 8631 Jocasta had 0/19 earlier i labels versus 311/640
for others. The manual label was i and the automated label a.

With automated labels, 201 of 943 eligible calls supported both
histories. The own forecast narrowly won (.149543 vs .152212) but
lost after removing Laius (.141170 vs .120458). Panels differ in
both classification and coverage.

Post hoc, equalize sample counts for each trial by taking the
smaller pool size and computing expected squared error over uniform
samples without replacement. This adds the variance of the sample
mean. The manual result persists (.233395 vs .170250), as does
automated sensitivity to Laius. This balances counts only. Histories
may differ in number of bouts, dates, receiver placement and context.
No broad conclusion about individual voice follows. Contrast #215's
[recognition test](../theories/failed/spectral-change.md). Seek more
returning wearers on independent dates with stable receiver geometry.

## Replay

Use Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
at ../inputs/Assayag/roles.csv and Beguš et al.
[S58B](../SOURCES.md#s58b-spectral-labels) at ../inputs/S58B/codamd.csv
and ../inputs/S58B/codasp.csv. See [input commands](https://github.com/alitsvin/whales2human/blob/07c391cab9b3c21ecf8b2cf8a16fdcf5560e0bac/experiments/spectral-imitation.md#replay).
From this worktree use Python 3.11, NumPy 2.3.5 and SciPy 1.17.1.

```sh
../inputs/env/bin/python -IB experiments/voice_stability.py ../inputs --details
```

Exploratory work by @alitsvin with Codex. A subagent designed
and ran the test. The parent agent repeated the calculation on the
same previously studied data. No independent replication.
