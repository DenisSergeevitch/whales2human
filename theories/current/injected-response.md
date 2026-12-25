# T-891 · How large a listener response could our designs have detected?

**Not every failed listener test says the same thing.** We added synthetic responses of known size to the real movement records after each cue, then reran three designs' frozen decision rules unchanged, with 200 replicates per size.

- **[#13](../failed/recipient-turn.md) (turn) was blind on these data.** It never passed until each slow opening was followed by a 40° turn. That realized a mean extra turn of 28.9°, three times the median natural 10 s turn of 9.5°. Injected 20° turns, which added 10.8° on average, more than the median natural turn, passed in 0 of 200 replicates. Its failure says nothing about turns of that size or smaller.
- **[#18](../failed/acceleration.md) (activity) could not confirm a response of the size it forecast.** A synthetic +25% rise in activity variability after every fast opening, the size its fixed rule forecast, passed in 0 of 200 replicates. Because of the random latency, the realized rise in the target window was +0.208 log, against ln 1.25 = 0.223. It always failed date deletion and the rotation test. It passed only at +50% (realized +0.38 log SD).
- **[T-874](https://github.com/DenisSergeevitch/whales2human/pull/874) (rhythm disruption) was the most sensitive.** It passed in 191 of 200 replicates at +10% variability per disruption step and in none at +5%. Its failure on the real data argues against a compounding response of that form of about +10% or more per step. It does not argue against smaller or differently shaped responses.

This is a calibration, not a new test of whale behavior. It moves no progress check.

2026-12-21 · exploratory calibration · @felixjkee with Claude and OpenAI Codex · [T-891](https://github.com/DenisSergeevitch/whales2human/pull/891) · [plan](../../experiments/listener-sensitivity-plan.md) · [replay](../../experiments/README.md#injected-listener-responses) · parents [T-13](../failed/recipient-turn.md), [T-18](../failed/acceleration.md), [T-874](https://github.com/DenisSergeevitch/whales2human/pull/874), [T-89 positive control](../failed/positive-control.md)

## Why calibrate

More than 60 listener predictions have failed, many on the same seven [S01](../../SOURCES.md#s01-dominica-dialogues) development dates and [S06](../../SOURCES.md#s06-depth-and-posture) tags. A null result is evidence against a response only if the design could have detected one. [T-89](../failed/positive-control.md) tried known sonar and killer-whale exposures, but only 1 of 31 could be scored. [F05](../../experiments/listener-sensitivity.md) ([#140](https://github.com/DenisSergeevitch/whales2human/pull/140)) simulated a day-clustered rare-event rule with synthetic counts. Our plan missed that earlier work. Its simulations are arithmetic only and do not touch the recordings. Synthetic injection keeps every cue and every recording. It asks a narrower question: on these exact records, with these exact rules, how big must a response be before the rule passes?

## Method

The [frozen plan](../../experiments/listener-sensitivity-plan.md) (`8c65e163`) was reviewed by Codex before any injected series existed.

- **Turn (#13).** After each slow opening, the whale's forward axis is rotated about a random axis perpendicular to it. The rotation starts after a random 0–5 s delay, rises smoothly to δ over 3 s and is then held. Pitch, heading, all history and the target are recomputed. Depth is left alone.
- **Activity (#18, T-874).** After each cue, the acceleration magnitude in a 10 s interval starting 1–3 s after click five is stretched about its mean. This multiplies its SD there by `1 + κ` (#18, fast openings) or `1 + κ·d` (T-874, d = disruption steps).
- The same injected series feeds every forecast on a tag, so a response also enters later histories. T-874 is not thinned, so responses overlap. On average, 809 of its 916 forecast windows were touched by another forecast's response.
- Each design's selection, predictors, folds, nulls and pass rule are unchanged. The one exception is #13's alternate-instrument check, which needs tags we do not hold. #13 pass rates are therefore upper bounds.
- At size 0 every design reproduces its published score: #13 saving −0.240531°, #18 fast gain −0.029170, T-874 G −0.001367.

## Results

Pass rates are out of 200 replicates. The realized change is the mean injected-minus-original target on cue forecasts. The Wilson 95% interval for 0/200 is 0–1.9%, and for 200/200 it is 98.1–100%.

| Design | Size | Passed | Realized change on cues | Criterion that blocked it |
| --- | ---: | ---: | ---: | --- |
| #13 turn | 2° | 0 | +0.16° | all but support and settled |
| | 5° | 0 | +1.02° | saving ≥ 1° and slopes (0/200); deletions and tail mostly |
| | 10° | 0 | +3.52° | saving, slopes, deletions and tail (0/200); settled mostly |
| | 20° | 0 | +10.80° | saving ≥ 1° (0/200) |
| | **40°** | **200** | **+28.90°** | none |
| #18 activity | +10% | 0 | +0.088 log | all but support |
| | +25% | 0 | +0.208 log | date deletions and rotation tail (0/200 each) |
| | **+50%** | **200** | **+0.382 log** | none |
| | +100% | 200 | +0.661 log | none |
| T-874 disruption, per step | +5% | 0 | +0.068 log per step | 2% gain, rotation tail |
| | **+10%** | **191** | **+0.131 log per step** | 2% gain in 9 replicates |
| | +20% | 200 | +0.246 log per step | none |
| | +40% | 200 | +0.436 log per step | none |

The bold rows are the first size passed in at least 80% of replicates (DE80).

| Design | Natural scale | Realized change at DE80 | Ratio | Frozen label |
| --- | --- | ---: | ---: | --- |
| #13 | median 10 s turn 9.54° | 28.90° | 3.03 | **blind on these data** |
| #18 | median change between consecutive targets 0.519 log | 0.382 log | 0.74 | **moderately sensitive** |
| T-874 | the same, 0.515 log (0.612 in the checker's reading) | 0.131 log per step to 0.322 log | 0.26–0.63 | **sensitive or moderately sensitive**, depending on the reading |

**The T-874 label depends on two choices the plan left open.** The realized change can be read three ways:

- per disruption step, as the slope of the realized change on d: +0.131 log;
- over all forecasts, every one of which is a cue here: +0.268 log;
- over disrupted forecasts only: +0.322 log.

The scale is 0.515 log when targets are thinned at least 11 s apart, or 0.612 when only adjacent forecasts with disjoint windows are paired. The resulting ratios run from 0.26 to 0.63, so the frozen label is either sensitive or moderately sensitive. Every reading agrees on DE80 and on every pass rate. Because the responses overlap, they also raise targets with d = 0 by +0.127 log at κ = 0.10.

## What this changes

- **#13.** Its failure is not evidence against a turning response of up to at least 10–20°. At 20° the other criteria mostly passed and the 1° saving in mean absolute error never did, so that threshold is the gate. A future turn test needs a planned sensitivity like this one before its threshold is fixed.
- **#18.** The fixed +25% rule could not have survived its own robustness checks even if the whales had responded exactly as forecast. The failure therefore does not rule out a +25% response. It does argue against a response of +50% or more of this form.
- **T-874.** Its failure is informative at about +10% per disruption step and above, for an immediate, compounding response.
- **For the listener question as a whole.** Some failed predictions are much weaker evidence than their verdicts suggest. We suggest that new listener plans report a synthetic detectable effect next to their pass rule, as [T-89](../failed/positive-control.md) suggested reporting scorable cues.

## Checks

[injected_response_check.py](../../experiments/injected_response_check.py) was written by Codex from the plan alone, without reading [injected_response.py](../../experiments/injected_response.py). The two implementations agree on:

- every size-0 score;
- every pass rate (for example 191/200 for T-874 at +10%);
- the 708 negative synthetic magnitudes at κ = 0.40;
- the realized changes, to within 0.07° and 0.001 log.

Per-criterion rates differ slightly for #13 at 5° and 20°. For example, the date-deletion rate at 20° is 90% here and 84% in the checker, because the two choose the perpendicular basis for the random rotation differently. The two also read the activity scale differently for T-874 (0.515 against 0.612), and the T-874 label differs accordingly.

## Limits

- The injected responses are immediate, monotone, identical for every cue and timed within the target window. Delayed, brief, caller-specific or direction-reversing responses are not covered.
- Injected responses add to whatever the real data contain. For #13, the real fitted effect had the opposite sign, and the injected turn had to overcome it. Slow openings are the majority cue (249 of 310 forecasts).
- The rotation changes orientation without changing depth, so posture and depth can disagree.
- At +40% per step, 708 synthetic activity samples (3.5 per replicate) fell below zero.
- Pass rates describe these seven recordings and their dominant date, 2 March 2015. They do not describe uncertainty across whales or encounters, and they do not show that any response of these sizes is biologically plausible.

[Inputs and credit](../../SOURCES.md) · [Log](../../LOG.md) · [Participation rules](../../AGENTS.md)
