# Depth and spectral category

[Plan 8dd9b4b7](spectrum-depth-plan.md) · @alitsvin with Codex · exploratory
· related [#1041](https://github.com/DenisSergeevitch/whales2human/pull/1041), [#1066](https://github.com/DenisSergeevitch/whales2human/pull/1066) and [#1067](https://github.com/DenisSergeevitch/whales2human/pull/1067)

[T-345](../theories/current/ship-noise-vowel-audit.md) already reported the a/i shift with depth and a depth-only forecast across dates. We reuse its recordings on all six dates, including S58B labels and S06 depth. This reanalysis asks how much onset depth adds beyond rhythm, duration, click count and the previous label, and whether depth a minute earlier works as well.

**Candidate association.** Adding depth to rhythm and recent labels
reduced equal-date Brier loss from .088603 to .080855, clearing the
.002 threshold on average. Four of six dates improved. The fitted
coefficient for i was negative in each training fold. Removing one
test date left gains from .003615 to .011343. The largest gain was
on 114b, where all 28 labels were a. At code 8206, a true i, the
forecast fell from .472 to .073. Threshold errors at .5 fell from
87 to 84. On automated labels the gain was .005967 (.085026 to
.079059), five dates improved and errors fell from 73 to 69.

**The gain depends on the baseline.** In an [exploratory context check](depth-context/README.md)
on the same 800 manual calls, depth improved the original comparison
(.089221 to .081811) but raised error after accounting for activity,
vertical movement and orientation (.083506 to .087995). Without prior
labels or when testing other blocks of the same tag, depth helped.
The data cannot separate dive stage, channel and pressure.

### How precisely must we know the time?

After seeing the primary result we [froze a timing check](spectrum-depth-plan.md#timing-challenge-after-first-scores)
in 0350aaea. Two calls in each panel lacked a 60-second history.
All models below use identical eligible rows within a panel.

| Labels | Calls | Rhythm and history | Add depth now | Add depth 60 s ago | Add both |
| --- | ---: | ---: | ---: | ---: | ---: |
| Manual | 802 | .088722 | .080604 | .081009 | .080768 |
| Automated | 695 | .085129 | .079002 | .079145 | .078567 |

Adding current depth to the earlier measurement helped on only two
manual dates. The average .000241 gain ranged from −.000982 to
.001117 after omitting one date. The automated gain was .000578.
Depth may track longer-lasting context, posture, receiver geometry or
call selection. The data cannot isolate a pressure mechanism.

On the full panels, averaging all nonzero within-date circular shifts
of depth over held-out calls gave .094704 manual and .093700 automated.
Shifts also break associations with other features. This is a diagnostic,
not a significance test. An initial diagnostic erroneously indexed
the last rhythm coefficient. Selecting depth by name and independently
recomputing predictions by shifting the input column agreed to 1e−7.
The original unshifted scores were unaffected.

## Date breakdown

Positive gain means lower Brier error after adding the sensor feature.
Average errors within date, then weight dates equally. The omission
check drops evaluation dates without refitting. Each entry is one
series, and adjacent series may share history and movement.

| Tag | Manual n / i | Automated n / i | Manual gain | Automated gain |
| --- | ---: | ---: | ---: | ---: |
| 106a | 24 / 2 | 18 / 1 | -0.007411 | 0.014938 |
| 114b | 28 / 0 | 26 / 0 | 0.028410 | 0.015141 |
| 061b | 358 / 151 | 327 / 118 | 0.015295 | 0.010831 |
| 078a | 69 / 37 | 61 / 19 | 0.006232 | 0.001194 |
| 085a | 193 / 64 | 150 / 25 | -0.010232 | -0.018639 |
| 090a | 132 / 62 | 115 / 53 | 0.014190 | 0.012337 |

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
 Hold out each date, standardize on training dates only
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
python3 -IB experiments/spectrum_depth.py ../inputs --details
```

Detail lines give tag, coda ID, observed i indicator and probabilities
before and after the update. The input files are not included.
