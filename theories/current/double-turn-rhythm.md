# T02 · Can an extra marked turn bring back the earlier rhythm?

**Inconclusive on reused Dominica recordings.** The stricter sequence
gave three distinguishable returns on three dates, and the wider
sequence gave seven on four dates. Both fell below the registered
minimum of 20. Moving the predicted opening toward the earlier A
increased equal-date squared error in both samples.

2026-12-26 · @SeiOkami with Codex · [#3244](https://github.com/DenisSergeevitch/whales2human/pull/3244) · [Shared rhythm](shared-rhythm.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/35c3318930615afc1c7cdca75bbed9e7c5ce37c0/experiments/recheck-double-turn-rhythm/plan.md)

## What could be scored

After a second consecutive marked A, ask whether a prediction of the
next B opening improves by moving it toward the earlier A opening.
At current A's fifth click both A and both previous B openings were
available. The common forecast had the four ordered shapes, their
tempos, their recency, local activity, the role order and B's own
prior timing. The two directional forecasts moved it the same distance
toward the earlier or the latest A. All three used the same targets.
The strict panel required prior alternation. The wider panel retained
both openings per role and used the three-start suffix.

| Panel | All issued | All scored | Extra-turn issues | Distinguishable extra-turn issues | Distinguishable extra-turn outcomes | Dates | Common MSE | Earlier A MSE | Latest A MSE |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Strict | 55 | 21 | 18 | 17 | 3 | 3 | .062619 | .077404 | .050841 |
| Wider | 71 | 27 | 29 | 27 | 7 | 4 | .028951 | .032706 | .027107 |

Counts in the last four columns refer to distinguishable extra-turn
outcomes. Even with complete follow-up, the strict panel's 17 issued
distinguishable extra turns could not reach 20. The wider panel's
27 distinguishable extra turns produced seven measurable next-B
openings. Across its 44 censored issues, the first later mark carried
a role other than B in 28, was absent in four, late in four, early in
four, overlapped a competing click in three and had a tied start in one.
Of 1,029 candidate A starts, 958 missed the issue criteria. No later
mark was substituted. The replay retained the first subsequent start's
row and lead in 30 of 34 strict and 40 of 44 wider censored issues.
The remaining four in each panel had no later marked start.

| Date | Strict distinguishable returns | Wider distinguishable returns | Wider common MSE | Wider earlier A MSE |
| --- | ---: | ---: | ---: | ---: |
| 2014-04-16 | 1 | 1 | .027651 | .023529 |
| 2015-03-02 | 1 | 2 | .037006 | .054885 |
| 2015-03-19 | 0 | 1 | .024283 | .022700 |
| 2015-03-31 | 1 | 3 | .026863 | .029708 |

Earlier-template weighting improved one of three strict cases and four
of seven wider cases. Its largest loss was at S01 cue row 216 and
target row 217 (CSV header is row 1). Strict error there increased
from .091260 to .133965. In the wider panel, deleting March 31,
the date with the most distinguishing cases, gave .028324 versus
.028426 after refitting. Removing March 2 changed the sign. The
descriptive date intervals for common minus earlier-template loss
were [−.042705, +.002897] and [−.013013, +.002853] for the strict and
wider panels. They resample fixed date contrasts from reused wearers
and overlapping training folds.

### Post hoc rotation boundary audit

The frozen main comparison includes A-to-A RMS equal to 0.02. The
plan's rotation paragraph says “above 0.02,” while the original replay
included equality. For this review we explicitly use RMS ≥ 0.02 for
the replay's main comparison and rotations, and rerun the rotations
with RMS > 0.02 as a sensitivity. Both panels have zero scored and
zero censored extra-turn issues at equality in the reused CSV. The two
readings therefore give identical counts, target rows and losses.

Each within-REC rotation uses the extra-turn issues sorted by start
time. Groups with fewer than two qualifying issues cannot rotate.
Censored issues supply their signed updates to their neighbors, and
loss is evaluated on the same scored targets with the common forecasts
held fixed.

| REC | Strict scored | Strict censored | Wider scored | Wider censored |
| --- | ---: | ---: | ---: | ---: |
| sw061b001_7223 | 1 | 1 | 1 | 1 |
| sw061b003 | 0 | 5 | 1 | 6 |
| sw085a003_21827 | 0 | 2 | 0 | 3 |
| sw090a001_587 | 0 | 0 | 1 | 1 |
| sw090a005_32985 | 0 | 0 | 2 | 0 |
| sw106a002_9999 | 1 | 1 | 1 | 1 |
| Total | 2 | 9 | 6 | 12 |

Both shifts had lower loss than the real update. The strict real,
previous-issue and next-issue MSEs were .072910, .053564 and .053564 on
two dates. The wider values were .036041, .031399 and .031854 on three
dates. Both panels fall below ten scored movable targets. On the 17
wider ordinary turns whose A templates differed, the common, earlier
and mirror MSEs were .047239, .047596 and .047638.
The 4 ms guard preserved the primary results. The 0.5 s lead kept all
distinguishable extra-turn targets and the loss direction. The alternate
tag prefix screen kept all three strict and five of seven wider
distinguishable cases. Earlier-template weighting still increased
wider error, from .037981 to .042524.

## Replay and scope

Use Sharma et al. [S01](../../SOURCES.md#s01-dominica-dialogues), the
pinned dialogue annotations collected and originally annotated by the
Dominica Sperm Whale Project. [#1240](https://github.com/DenisSergeevitch/whales2human/pull/1240)
used the same seven dated views. The wider and strict panels use one
view per date and share encounters. The test concerns the next marked
opening at one recorder. It cannot establish continuous coverage,
caller identity, arrival at B or a listener reaction. The result
leaves the role of the earlier pattern unresolved. A useful follow-up
would first count distinguishable double turns with verified next
marks on continuously covered, independently localized exchanges.

With Python 3.11+ and NumPy, supply the pinned CSV from outside the
repository. The optional private case output lists every issued window,
censored target, prediction and miss and gives the input row pointers.

```sh
python -I -X utf8 experiments/recheck-double-turn-rhythm/score.py PATH_TO_S01 --cases PATH_TO_PRIVATE_CASES
python -I -X utf8 experiments/recheck-double-turn-rhythm/check.py PATH_TO_S01
```

Both executions check the input checksum. The scorer checks issuance
with later marks removed and with a new start precisely at the fifth
click. The second implementation reconstructs timing with decimal
arithmetic, recounts all 71 issues and their target decisions, and
refits the common forecasts with augmented least squares. It agrees on
the issue and first-target rows and the separately reconstructed timing
sensitivities, and verifies both boundary rules, the per-REC denominators
and the rotation losses. The maximum absolute discrepancy in predictions
or losses is 1.59 × 10⁻¹³. This recount uses the same annotations.
