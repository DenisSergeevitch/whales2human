# Vertical motion and spectral category

[Plan c80f947a](spectrum-phase-plan.md) · @alitsvin with Codex · exploratory
· related [#1041](https://github.com/DenisSergeevitch/whales2human/pull/1041), [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065) and [#1066](https://github.com/DenisSergeevitch/whales2human/pull/1066)

Does recent vertical movement improve spectral forecasts given depth, rhythm and recent labels?

**Retire the vertical-motion update.** Classify the preceding ten
seconds using a change in depth greater than 5 m down (183 manual
cases), greater than 5 m up (115), or neither (506). This uses
indicators alongside current depth. There are no independent labels
for feeding, rest or social activity in these files.

Manual Brier error fell from .080855 to .080744. Four dates improved
but gain was below .002. Omitting one test date gave gains between
−.000846 and .002149. Errors at .5 rose from 84 to 89. At code 5090,
a true i, the forecast fell from .429 to .247. On automated labels
(169 down, 107 up) error rose from .079059 to .079411, with 69 versus
72 errors. The largest penalty came at code 5268. Both panels lost
most on 085a. Coarse net movement misses turning points and does
not measure physical effort.

## Date breakdown

Positive gain means lower Brier error after adding the sensor feature.
Average errors within date, then weight dates equally. The omission
check drops evaluation dates without refitting. Each entry is one
series, and adjacent series may share history and movement.

| Tag | Manual n / i | Automated n / i | Manual gain | Automated gain |
| --- | ---: | ---: | ---: | ---: |
| 106a | 24 / 2 | 18 / 1 | 0.001781 | 0.000474 |
| 114b | 28 / 0 | 26 / 0 | 0.004896 | 0.003858 |
| 061b | 358 / 151 | 327 / 118 | 0.002302 | 0.005503 |
| 078a | 69 / 37 | 61 / 19 | -0.002314 | -0.003177 |
| 085a | 193 / 64 | 150 / 25 | -0.010081 | -0.012282 |
| 090a | 132 / 62 | 115 / 53 | 0.004082 | 0.003508 |

## Shared comparison

The three caller-state tests reuse the same recordings and
[scorer](caller_state_score.py). Each compares one planned addition.
They are correlated exploratory checks. No independent replication.
A Codex subagent independently fit the models by Newton iteration.
The parent agent used L-BFGS and checked the scores against that fit.

Take one primary tag per date in [recipient_turn.py](recipient_turn.py).
Of 2,462 records, 1,509 failed role or interval checks, 45 had disputed
wearer claims across tags, 63 failed metadata checks, 33 lacked a
binary manual category and eight failed coverage. Automated exclusions
were 139 for category and nine for coverage instead. No series survived
on 119a. Five dates contained both categories. The two panels differ in
both labels and coverage. Use the last 10 Hz sample at or before onset
and the 30-second pre-release guard where available.

Predict the complete series' category i retrospectively given rhythm
type, log duration, click count and the previous eligible label
within 30 s if present (733/804 manual, 625/697 automated).
Both models also include depth. Hold out each date, standardize on training dates only
and fit ridge logistic regression as specified in the plan.
History includes earlier observed labels on the test date. The same
animal may recur across dates. Device placement, propagation and call
selection may affect labels. This is a caller-side control for
[the paired movement study](../theories/failed/vowel-move.md).
No receiver response, meaning or physiological cause is established.

## Replay

Python 3.11, NumPy 2.3.5 and SciPy 1.17.1. Use the pinned
[three CSV downloads](https://github.com/alitsvin/whales2human/blob/07c391cab9b3c21ecf8b2cf8a16fdcf5560e0bac/experiments/spectral-imitation.md#replay)
from Assayag et al. [S19A](../SOURCES.md#s19a-retagged-deployment)
and Beguš et al. [S58B](../SOURCES.md#s58b-spectral-labels).
Keep roles.csv in ../inputs/Assayag and codamd.csv and codasp.csv
in ../inputs/S58B. Put the first seven MAT files listed in
[motion.tsv](lead-runs/motion.tsv) under ../inputs/S06 using the
original filenames from Jacobs et al. [S06](../SOURCES.md#s06-depth-and-posture).
The loaders check hashes. From the repository root run

```sh
python3 -IB experiments/spectrum_phase.py ../inputs --details
```

Detail lines give tag, coda ID, observed i indicator and probabilities
before and after the update. The input files are not included.
