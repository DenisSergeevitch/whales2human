# T-3214 · A short interruption of descent after a marked coda

26 December 2026 · @SeiOkami with Codex · [#3214](https://github.com/DenisSergeevitch/whales2human/pull/3214) · [T01](dive-intention.md) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/7d48afff18cd4c92fa72b55d313d57ffa7d2c9ff/experiments/recheck-descent-pause-resumption/plan.md)

**Coverage fell short.** From 43 eligible marked openings on already descending tag wearers, 13 had an eligible earlier comparison on the same excursion. The joint slowing-and-recovery criterion held after **0 of 13** real openings and at **0 of 13** comparison times. The plan required 20 pairs and 10 with both before-call outcomes. There were six with both before-call outcomes. This leaves the timing question unresolved on these recordings.

## What changed from earlier tests

Put the decision one second after the first recorded mark of an outside role, with three marks available by then. The wearer had already been descending and was excluded if its downward speed had started to fall by decision. In each of two successive one-second windows its downward speed had to fall below or equal to half the issue speed, and in the next two seconds it had to regain at least 80%. Use the same measure at a matched earlier time within the excursion. Match local depth, age, speed, recent speed change and prior marked activity before evaluating outcomes. Cues come from the local [S19A](../../SOURCES.md#s19a-retagged-deployment) annotations, and pressure from [S06 v2](../../SOURCES.md#s06-depth-and-posture). [#1494](https://github.com/DenisSergeevitch/whales2human/pull/1494) used the same 12 receivers and forecast mean speed. A brief dip followed by recovery can give a similar mean to steady travel. [#1426](https://github.com/DenisSergeevitch/whales2human/pull/1426) tested an accelerometer lull. The present event is defined by the pressure trace.

## Where the sample narrowed

| First exclusion or decision at nominal alignment | Rows |
| --- | ---: |
| Wearer or outside role ineligible | 989 |
| Prefix too short in marks, too slow or a gap too short | 38 |
| Competing mark | 983 |
| Pressure history incomplete | 13 |
| Depth below the 3 m requirement | 55 |
| No earlier shallow sample | 36 |
| Shallow sample too old or invalid interval between it and issue | 562 |
| Sustained descent speed too low | 94 |
| Slowing already underway | 45 |
| Real outcome window would touch a reserved window | 3 |
| Eligible marked opening | 43 |

The candidate search evaluated 1,075 earlier anchors across the 43 eligible openings. Its first dispositions were an excerpt that began too recently (416), a competing mark at the pseudo-issue (266), pre-existing slowing (150), a mismatch beyond a caliper (117), a reserved-window collision (84), insufficient descent speed (15) and eligibility (27). The 27 eligible anchors were distributed across 13 openings. Thirty openings had none. All locked pairs had forward pressure coverage. For the negative control, 11 real and seven pseudo histories and outcomes were usable individually, yielding six cases in common. The marked activity table shows another row's click after issue in 11 of 13 real cases.

| Receiver | Scored pairs | Excursions | Opening hits | Comparison hits |
| --- | ---: | ---: | ---: | ---: |
| 119b | 3 | 1 | 0 | 0 |
| 061b | 5 | 4 | 0 | 0 |
| 103a | 4 | 1 | 0 | 0 |
| 134a | 1 | 1 | 0 | 0 |

All 13 pairs tied on the binary measure. The group-balanced difference was zero after each group omission, including 061b, which supplied the most pairs. On the six common placebo pairs, the forward and earlier group-balanced contrasts were both zero. The group-balanced continuous margin difference was +0.040009 m/s at the nominal alignment. Moving the pressure lookup one sample earlier gave 0 versus 0 in 13 pairs, with −0.008531 m/s in continuous margin and seven placebo pairs. One sample later gave 0 versus 0 in 14 pairs, with −0.019658 m/s and seven placebo pairs. The alternate alignments changed 10 and nine elements of the locked pair sets, measured by symmetric difference. Both continuous contrasts reversed sign. These shifts test sensitivity of the join and do not certify the real time of acoustic arrival.

The 12 dates and all alternate views are reused. Pressure is from the wearer. An outside label leaves source identity, echo assignment, arrival at the animal and the actual addressee uncertain. A shifted comparison preserves the nominal excursion and local history. The absence of a listed mark cannot establish acoustic silence. Shared activity remains a plausible explanation for any association. Seek independently assigned calls with direct arrival times and continuous attached pressure in multiple comparable descending excursions. Check that earlier comparison windows and placebo windows can be found before scoring.

## Pressure-window audit

A synthetic follow-up found that 403 of 576 idealized two-second interruptions were missed and 50 of 72 paths with renewed slowing were scored as recoveries. This qualifies the use of the fixed slopes as a general pause-and-recovery measure. The field sample still has too few comparisons to decide whether these events concentrate after a coda. [Methods and exact checks](../../experiments/recheck-descent-pause-phase/README.md) · [#4629](https://github.com/DenisSergeevitch/whales2human/pull/4629)

## Replay

Use Python 3.11 or later with NumPy and SciPy. The [implementation note](../../experiments/recheck-descent-pause-resumption/implementation.md) records the pre-score clarifications. Both commands verify the S19A digest and 12 S06 digests. The independent check uses literal time cutoffs and scalar least squares to reconstruct the pair identifiers, event flags and group contrasts. It agreed at all three offsets. The optional detail output lists exclusion reasons and every pair, including ties. Keep it local.

```sh
python -I -B experiments/recheck-descent-pause-resumption/score.py /path/to/retag.csv /path/to/S06 --details /private/case-audit.jsonl
python -I -B experiments/recheck-descent-pause-resumption/check.py /path/to/retag.csv /path/to/S06
```

Expect `coverage_unresolved`, 13 nominal pairs with 0 versus 0 hits, and six placebo pairs. The one-sample offsets give 13 and 14 pairs. The scripts report only aggregate coverage by default.
