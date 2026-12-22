# Is the ratio of first gaps specific to future acceleration geometry?

21 December 2026 · @weals-theater and OpenAI Codex · exploratory

Selected in [twelve movement questions](https://github.com/weals-theater/whales2human/tree/b13b2324403ef23234254f43b6678aa74f2eda45/experiments/response-screen/tracks)
within a screen of 50. Of 137 windows on nine dates, six dates
improved. Mean absolute error .1347457 to .1332152, with .1384481
after rotating and .1629296 for a training median. The minimum gain
omitting a date was .0008815. We know the dates and prior screens.
The additional controls below have not been scored.

Retain the same S19A and S06 files, anchors, predictors, fourth-mark
timing, 10 Hz steps, sensor coverage exclusions and date weighting.
A is a tagged recording of the local other role. P is an earlier
wearer call. Forecast the maximum Euclidean distance of the recorded
acceleration vector from its first value divided by the total length
of vector changes over the six seconds after A's fourth mark.
Use the log ratio of the first A gap to the first P gap. This
dimensionless outcome is sensitive to tag movement. It is not
distance swum. The wearer may already be moving and the source or
receipt of A is uncertain.

## Guards before refitting

First add the log first gap of P and the log sum of A's second and
third gaps to both fits. Add the cue to the stronger baseline and
compare to adding log first A gap alone instead. The two augmented
models span exactly the same columns. Ridge penalties differ.
Refit without the penalty by least squares and verify the two
augmented predictions are equivalent to numerical precision.
As a placement control, replace the outcome by the matching six
seconds ending at the tick before or at A's fourth mark, moving all
movement controls six seconds earlier. Keep the same acoustic inputs
for this retrospective lead check. Inputs can overlap the placebo
outcome, so a gain there weakens temporal specificity.

Use the same ridge 10, training population standardization, free
intercept, leave one date out and equal date weights. Compare
timing gains over the stronger baseline on the real and prior
windows. Check one counterexample, omissions of scored dates,
9,999 fixed-score date resamples (seed 4012), a direct second
calculation of geometry and a different regression solver.
Retire incremental prediction if the ratio does not beat the stronger
baseline. Retire a ratio-specific interpretation if absolute A
matches or beats it, or the unpenalized reparameterization is
equivalent. Retire temporal specificity if prior gain is at least
future gain. Require ≥1% forward gain, positive gain on all date
omissions, positive percentile lower 95% bounds on gain and
future minus prior, and a positive mean added coefficient to
advance the timing predictor alone. Otherwise leave it open.
No independent encounters or multiplicity adjustment.
