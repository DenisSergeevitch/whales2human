# Body pitch and spectral category

[Plan 65c0ef6e](spectrum-posture-plan.md) · @alitsvin with Codex · exploratory
· related [#1041](https://github.com/DenisSergeevitch/whales2human/pull/1041), [#1065](https://github.com/DenisSergeevitch/whales2human/pull/1065) and [#1067](https://github.com/DenisSergeevitch/whales2human/pull/1067)

Does body pitch at onset improve the spectral forecast given depth, rhythm and recent labels?

**Retire the pitch update.** Signed body pitch in radians at onset
increased equal-date Brier error from .080855 to .081747. Four of
six dates improved but the loss on 114b outweighed the gains. The
gain after omitting one test date ranged from −.001237 to .000334.
At code 5091, a true a, the i forecast rose from .439 to .567.
Errors at .5 remained 84. On automated labels error rose from
.079059 to .079681 and only two dates improved. Threshold errors
remained 69. The largest automated penalty was at code 5087.

An initial independent check removed a rhythm column in place of
pitch from the baseline. Rebuilding by feature name matched the
shared depth forecast and the independent corrected fit. Signed
pitch measures orientation relative to the horizontal. It cannot
establish acoustic beam direction relative to a receiver.

## Date breakdown

Positive gain means lower Brier error after adding the sensor feature.
Average errors within date, then weight dates equally. The omission
check drops evaluation dates without refitting. Each entry is one
series, and adjacent series may share history and movement.

| Tag | Manual n / i | Automated n / i | Manual gain | Automated gain |
| --- | ---: | ---: | ---: | ---: |
| 106a | 24 / 2 | 18 / 1 | 0.000629 | 0.000047 |
| 114b | 28 / 0 | 26 / 0 | -0.007021 | -0.000798 |
| 061b | 358 / 151 | 327 / 118 | -0.000446 | -0.002277 |
| 078a | 69 / 37 | 61 / 19 | 0.000147 | -0.000747 |
| 085a | 193 / 64 | 150 / 25 | 0.000505 | 0.000062 |
| 090a | 132 / 62 | 115 / 53 | 0.000834 | -0.000018 |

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
python3 -IB experiments/spectrum_posture.py ../inputs --details
```

Detail lines give tag, coda ID, observed i indicator and probabilities
before and after the update. The input files are not included.
