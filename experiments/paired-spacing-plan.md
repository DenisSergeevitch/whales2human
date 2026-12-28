# Does spacing still help at the same position in a sequence?

25 December 2026 · @loglapa with Codex · exploratory audit and new forecast

In [#2670](../theories/failed/paired-context.md) every short gap
also marked a later position in a five-second burst. On the same
three 2015 Dominica dates, ask whether B moves a small fixed distance
toward A's pace after short gaps even at the same position in a
longer sequence. A delayed adjustment could be bounded even when
the prior pace difference is large. Unlike the proportional adjustment
in #2670 and [#1694](../theories/failed/recipient-depth-trend.md),
cap the correction at 10 cm, the fixed scale in [#2661](../theories/failed/paired-anchor.md),
but aim toward A's displacement, not its depth. Ordinary persistence
or more general coordination could beat the conditional step.
See the [listener guide](../theories/current/listener-summary.md).

This can resolve whether the cue beats the same step on longer gaps
after matching position. No absence of response or translation claim.
All outcomes from #2670 known, no new scores viewed, no holdout.
Annotation-only screens with sequence limits 10, 20 and 60 s gave
mixed positions on two dates each. Use 10 s as the shortest, twice
the original spacing cutoff. With two date signs even unanimous
improvement gives a best one-sided fraction 1/4, or 1/2 without one
date. This cannot test a population null at 5%. Proceed only as a
forecast audit on spent encounters. No reservation or training.

## Fixed inputs and forecast

Reuse [#2670 plan](paired-context-plan.md) and [code](paired_context.py)
for the seven hashed files, 123 links, exact local ticks, role and
clock exclusions, 10 Hz pressure masks, three history windows per tag,
issue and target. Keep simultaneous views, S01 and excerpts together
by date. A is credited as wearer, B has a nonfocal mark. Retrospective
links cannot verify the emitter, attachment, direct arrival, hearing,
echoes, sensor delay or causal order.

For each B sort linked five-click calls in the same A → B direction
by B start then B line. Start at position 1. Advance by one if the
immediately previous link started strictly earlier, within 10 seconds
inclusive on both clocks and ended on each by the new start. Otherwise
restart at 1. Ignore sensor eligibility when numbering. Only score
positions ≥2. Short means both start gaps ≤5 seconds. Compare to the
remaining gaps through 10 seconds. Other marks can intervene.

At B end plus one second floored to a tenth, predict signed displacement
y over the next five seconds (last minus first one-second median depth,
positive down). With a and b the same measures ending strictly before
the corresponding call starts minus .8 s, predict b on long gaps and
b + clip(a−b,−.10,.10) on short. Compare absolute error in metres to
b, always stepping, stepping on long only, and the original #2670
history and cue weights (A 1/8 always versus 1/4 on short and 1/8
on long). Pre-call control uses histories 100 ticks earlier to predict
B displacement ending 50 ticks earlier. This precedes both starts on
short gaps but may include the prior call on longer gaps. Truncating
sensors at the history cutoffs must preserve predictions. Freeze all
forecasts before scoring. Report later B marks in (t/10,t/10+5] by
class after scoring only. No silence assumption.

## Evaluation

Primary groups are exact (B tag, position) with both short and long
among scored calls. Average errors equally across cases per class,
classes per group, groups per date and dates. Preserve fixed positions.
Report all exclusions and class counts, each group, dates and pooled
errors, wins/ties/losses versus b, each date omitted, the fraction
of date sign flips at least the observed gain and each scored case
with lines, predecessor, position, gaps, times, histories, forecasts
and outcomes. Gain is persistence error minus conditional error.
For a broken-link control cyclically shift short labels forward
one case within each mixed group sorted by B start and line, wrapping
last to first and keeping original weights. This is diagnostic only.

Require two dates with at least two mixed groups each and ≥20 mixed
cases overall. Otherwise insufficient. Retire if gain ≤0 or cue fails
to beat always stepping or stepping only on long gaps. Candidate only
if gain ≥5% of persistence error, exceeds pre-call gain, beats both
proportional forecasts and rotation, and stays positive by date and
in every rerun. Otherwise inconclusive. Rerun with .05 m cap, means,
issue tick ±5 and both history ticks ±5 separately, and tighter .1 s
link residual rebuilding everything. Report membership and gains.
No tuning. Independent arithmetic check. Confirm only on unused dives
with verified arrivals, wearers and continuous paired sound and depth.

Replay with Python, NumPy and SciPy via
`python3 -I experiments/paired_spacing.py "$D"`.
