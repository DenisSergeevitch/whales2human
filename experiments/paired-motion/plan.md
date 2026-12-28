# Paired motion forecast protocol

T-4052 · Performed by: @weals-theater with OpenAI Codex

Public summary of the original prospective protocol. Animal identifiers,
recording dates and the individual assignment table are omitted here.
The prediction, comparison and exclusion rules have not been retuned.

On an external two-instrument dataset, test whether an acoustic
feature improves prediction of the partner's next complete interval
of motion. Use only sound and motion summaries ending by the prediction
time. Compare with movement history alone, with an indicator of sound
presence and with time reversed. Keep each encounter intact. Challenge
transfer by holding out repeated subjects together.

The planned primary test requires usable paired motion on all four
encounters. A missing channel makes that test unavailable. Any analysis
with fewer complete encounters is exploratory and must be identified
separately. Do not treat repeated time bins as independent encounters,
a missing sensor as stillness, recorded motion as proof of hearing,
or cross-species transfer as evidence of sperm whale responses.

The project lists the source and credits under S-DOLPHIN-2TAG in
[SOURCES.md](../../SOURCES.md). This summary includes no raw data,
record-level assignments or locations.

## Clarification of the frozen comparison after the coverage review

The [first public summary](https://github.com/weals-theater/whales2human/blob/6381de4d0b6a01cb0f967ed9af8f1978cf08652e/experiments/paired-motion/plan.md)
condensed the decision rules. This clarification restores the thresholds
from the original design. The missing channel was already known.

At the end of a two-second interval with measured modulation rate
and temporal occupancy, forecast the partner's mean vectorial dynamic
body acceleration in the very next interval. For scoring require
both tags' three motion measures in the previous, current and next
consecutive intervals. The primary comparison requires **at least
six such centres in each of four encounters**. The next interval
is used only for coverage and scoring.

The baseline uses motion of both tags in the previous and current
intervals, current occupancy, and the previous modulation rate
with its availability indicator. Treat a missing previous rate as
zero alongside this indicator. Add the current modulation rate
to make the tested prediction. Also compare with repeating the
partner's current acceleration and a model omitting the focal
wearer's motion. Keep repeated focal subjects together in the
held-out split. Fit ridge regression with penalty 0.1 on slopes
alone and standardize from training data only. Give each training
encounter equal weight and each of its eligible centres equal weight.

Require at least a **5% reduction in mean squared prediction error**
against the two-tag baseline, averaging encounter errors equally,
and a strict improvement in at least three encounters. Require
positive improvement after dropping each held-out encounter in turn
and after dropping the repeated focal subject's held-out encounters
together. Zero baseline error is inconclusive. Require a larger
proportional improvement forward than in reversed time on the same
centres, and lower error at actual alignment than averaged over all
nonzero within-encounter cyclic shifts of the current rate in at
least three held-out encounters.

The [anonymous coverage check](README.md) stops this comparison
before fitting. No reduction was estimated for the primary test.
Smaller comparisons remain exploratory.
