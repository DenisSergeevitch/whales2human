# T-426 · The coda forecast lost on the same swimming moments

26 December 2026 · [#3382](https://github.com/DenisSergeevitch/whales2human/pull/3382)
· @ormeilu with OpenAI Codex for design, implementation and checks
· [Plan](https://github.com/ormeilu/whales2human/blob/60c91656d025d96d676e878222fd2fb3fdc63978/experiments/stroke-turnover/plan.md)
· [Movement and hunting](../../theories/current/listener-summary.md)

Adding the end of another whale's coda **increased forecast error under
both readings of pitch** when both had to predict the same events.
Our prediction that the gain would change sign on those events failed.
In the original sample, removing just one coda that no longer qualified
was enough to erase the gain. This last check was exploratory.

## Where the gain went

[T-426](../../theories/current/stroke-pause.md) by @Takexito asked whether
the next upward crossing of filtered pitch came more than half a cycle
late. A late crossing can be a faint movement, a glide or a change of
posture. B's tag supplies both the movement record and the annotation
of A's call. The comparison uses B's previous rhythm, posture, depth,
vertical speed and recent annotated calling. Both models learn from
other dates. Gain is the reduction in Brier error when adding the
coda indicator, averaged equally over six dates with cues. Higher is better.

[The posture audit](../posture-audit/README.md) by @sergey-nechaev
found that the small positive gain became negative after
[revising pitch](../../discoveries/drifting-posture.md). We reproduced
both scores, then required both readings to admit each training and
test moment. The controls are grid moments without a recent or ongoing
annotated coda. The recordings can still contain sound.

| Pitch and selection | Late after coda | Late at controls | Gain |
| --- | ---: | ---: | ---: |
| Published, all eligible | 15/95 | 825/12,890 | +0.0000687230 |
| Revised, all eligible | 12/97 | 821/13,035 | −0.0002027363 |
| Published, shared moments | 12/81 | 791/12,369 | −0.0000395634 |
| Revised, shared moments | 12/81 | 764/12,369 | −0.0002334423 |

Of the 81 shared cues, 68 were on time under both readings and 11 late
under both. [S19A](../../SOURCES.md#s19a-retagged-deployment) line 1198
on 061b became late and 2260 on 090a became timely. Among controls,
11,534 stayed timely, 720 stayed late, 44 became late and 71 became
timely. Only the published reading kept 14 cues (3 late) and 521
controls (34 late). Only the revision kept 16 cues (none late) and
666 controls (57 late).

Changing only the outcome labels in the original shared fit gave
−0.0002617962. Changing only movement histories gave −0.0000409145.
These mixed fits diagnose score sensitivity. The label includes the
deadline set by earlier movement as well as the next crossing.
Neither swap could reverse a positive gain because none remained.
The conditional label checks in the plan therefore did not run.

## One influential call

We [recorded a follow-up](https://github.com/ormeilu/whales2human/blob/c4e8305569de1a437ee62aeda64fe1b06e0c2795/experiments/stroke-turnover/follow-up.md)
after seeing the shared results. Keeping original measurements, dropping
only the 14 lost cues gave −0.0000344030. Dropping only the 521 lost
controls gave **+0.0000861928**. Dropping just the three lost late cues
(lines 286, 1231 and 2084) gave −0.0000479589.

Of the 14 single omissions, **only line 2084 reversed the sign**
(−0.0000542971). The other 13 gave +0.0000653260 to +0.0000818003.
The largest change was on a different date. Omitting that 31 March case
from training brought the 2 March gain from +0.000686612 to +0.000036497.

We inspected that case afterwards. At 12,391.365 s on 090a, both
readings show six crossings in the previous 30 s. The last was at
12,390.8 s in both. The RMS of filtered pitch went from 1.320° to
0.897°, below the 1° eligibility floor. The revised fit thus loses
this cue **before** classifying its outcome. This is a reason to check
selection on future tags, not grounds to discard a known miss or hit.
[The earlier replay](../../theories/failed/stroke-replay.md) found
weak movement here but [a magnetic crossing](../../theories/failed/second-sensor.md)
arrived on time. The [period audit](../recheck-stroke-period/README.md)
also lacked suitable same-dive controls.

## Dependence on the date

Shared moments only. Counts and gains are published / revised in order.
19 March supplies training controls but no test score.

| Date | Cues | Late cues | Controls | Late controls | Gain in millionths |
| --- | ---: | ---: | ---: | ---: | ---: |
| 2014-04-16 | 5 | 0 / 0 | 1,784 | 88 / 82 | −22 / −19 |
| 2014-04-24 | 9 | 0 / 0 | 1,127 | 68 / 59 | −261 / −189 |
| 2014-04-29 | 4 | 1 / 1 | 2,898 | 176 / 176 | +1 / −19 |
| 2015-03-02 | 46 | 10 / 11 | 738 | 51 / 45 | +143 / −867 |
| 2015-03-19 | 0 | 0 / 0 | 2,774 | 242 / 242 | — |
| 2015-03-26 | 4 | 0 / 0 | 793 | 43 / 43 | −148 / −113 |
| 2015-03-31 | 13 | 1 / 0 | 2,255 | 123 / 117 | +50 / −193 |

Dropping one date and refitting gave −180 to +54 millionths originally
and −453 to −7 revised. **Three of seven** omissions restore the sign
pair we predicted (24 April, 19 or 26 March). Without 2 March, both
are near zero (−3.3 and −7.0 millionths). The shared result is fragile.

The [planned guard](plan.md) against already overdue crossings, zero
intervals, calibration boundaries, known tag ends and the 078c clock gap
left 65 cues (9 / 10 late) and 10,405 controls (686 / 665 late).
Gains stayed negative (−98.5 / −115.4 millionths). Moving the cue
indicator halfway around each tag's ordered shared rows instead gave
+1.2 / −0.2 millionths. This displacement breaks timing and changes
the relation to depth and recent calling. It supplies no significance test.

## Scope and reproduction

The two runs checked 2,992 annotations from seven reused dates, flagging
312 possible duplicates across tags. Of 1,876 non-wearer candidates
and 45,089 grid times, 1,781 / 1,779 cues and 32,199 / 32,054 controls
were excluded. Of those, the retrospective duplicate screen in the next
15 s excluded 7 / 2 cues and 14 / 12 controls. No case failed the
follow-up coverage check. [audit.py](audit.py) prints every exclusion
category, cue discrepancy, fold and single omission.

The [plan](plan.md) gives the tag list, timing, split and all thresholds.
The marked last click is the nominal forecast time. The filter uses only
past samples for history, but the pitch calibration, caller labels, end
recognition and duplicate checks use retrospective information. No audio
verified direct arrivals, caller identity, echoes or clock alignment.
The guard cannot establish continuous attachment. Neither reading proves
a tail stroke was missed. A common dive phase or a social bout could
explain the association. Six scoring dates and overlapping training sets
cannot rule out a response. The next test needs new synchronized tags,
independent fluke marks, caller and arrival checks, and comparisons
within the same activity before the cue.

Use the 14 inputs named in the [plan](plan.md) under a private data root
`$D`, with paths from [stroke-pause.sha256](../stroke-pause.sha256).
[S01](../../SOURCES.md#s01-dominica-dialogues) dates come from Sharma et al.,
[S19A](../../SOURCES.md#s19a-retagged-deployment) annotations from Assayag
et al. on Dominica Sperm Whale Project recordings, and [S06](../../SOURCES.md#s06-depth-and-posture)
v2 sensors from Jacobs et al. (CC BY 4.0). Link only for both tables.
Use Python 3.13.14, NumPy 2.5.5 and SciPy 1.18.1 as tested. Give the
checker a fresh output filename outside the repository.

```sh
python3 -I experiments/stroke-turnover/audit.py "$D"
python3 -I experiments/posture-audit/turned.py raw experiments/stroke-turnover/check.py "$D" "$D/original.csv" save
python3 -I experiments/posture-audit/turned.py both experiments/stroke-turnover/check.py "$D" "$D/original.csv" compare
python3 -I experiments/posture-audit/turned.py raw experiments/stroke-turnover/case.py "$D"
python3 -I experiments/posture-audit/turned.py both experiments/stroke-turnover/case.py "$D" "$D/original.csv"
```

[check.py](check.py) uses the separate [T-426 implementation](../stroke_pause_check.py)
and the original posture wrapper. It reuses the calibration and Butterworth
coefficients but independently filters, selects, joins and fits. Compare
the two sorted case and label digests (prefixes `67e39d8b`, `533a8e05`),
the four shared fits and the two group deletions. [case.py](case.py)
checks the rejection and repeats the single deletion using the saved
original measurements. Both digests matched. The four gains, two group deletions and the line
2084 deletion agreed to ten decimal places. These are computational checks
on the same records.
