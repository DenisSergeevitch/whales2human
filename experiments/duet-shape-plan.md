# Do five spectra help predict the two opening gaps of a different role?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [13 plans](https://github.com/weals-theater/whales2human/tree/72c6b1e4289088a3ed55e4b7896667e87ff63cd8/experiments/rhythm-tests/spectrum)
left two open on 198 triples. The nearest-pair cue reduced mean
absolute error .046861 to .046234 but improved only 3 of 11 days.
The angle cue gave .696071 against .646538 for a median. We know
these outcomes and the extra label counts in
[T-946](https://github.com/DenisSergeevitch/whales2human/pull/946).
No scores for the following controls have been seen.

At A end keep the same five-click wearer A, next marked role 2
call B and earlier eligible P of B's role. Use T-946 label gates
plus five spectra. Repeat adding local roles 3 and higher with
the same P and B role number, and repeat both excluding all P,A,B
reuse by earliest date, tag, A start and line. Drop dates with
fewer than two cases after each selection. Never combine dates in
a split. Multiple views remain possible. No identified listener.

Keep the two cues and outcomes. Let X,Y,Z be A's successive pairs
of gaps, S the duration, P and B their opening pairs. Predict
higher negative minimum Euclidean distance from B to X,Y,Z divided
by S with a stronger last spectral peak relative to the preceding
four. Predict higher cosine between B−P and X−P with greater first
than last absolute change in spectral roughness. Keep undefined
cosines zero. Reproduce both initial scores.

A termination or onset signature common to these series may mimic
a forecast, as may distance from the training support. Add the
squares of all six relative distances already in history and the
T-946 expanded role and activity controls to both fits. Project
all predictions onto feasible ranges (≤0 or [−1,1]). Compare
against this stronger baseline, training median, and substituting
every other same-day cue. Also test a position control trained
and evaluated on every nonzero cyclic shift (1 to 4) of the
five spectra within each A, using the same fixed history. Average
the four shifted absolute losses. Require the actual alignment to
win. Position is an observational control, not a randomization test.

Use ridge 10, training scaling, free intercept, whole-date holdouts
and equal-date mean absolute errors. Require 30 cases, five varying
dates and eight nonmodal cue values. Retire if nonpositive mean
slope or losing or tying any rival in either supported full panel.
Advance only with ≥1% gains over each in both panels, positive
omissions and lower central 95% limits (9,999 resamples of scored
dates, seed 43946) and wins against all controls in disjoint
panels. Otherwise open. Report misses, dates and the influence
of the best day. Check features and fits separately. No claim of
replication or hearing.
