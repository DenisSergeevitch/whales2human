# Does a change of rhythm predict coordinated movement on the wearer's tag?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Keep the [T-916](https://github.com/DenisSergeevitch/whales2human/pull/916)
wearer windows in [the vibration analysis](https://github.com/weals-theater/whales2human/tree/e95d72a36656e8cbc68e422e26636eca47f590e3/experiments/rhythm-tests/movement).
We know that analysis, the T-945 alternate sensors and the window
counts. No new observations. Here test paired activity across channels,
not the spectrum of one signal. The rival is persistence of the
wearer's current movement. Channels share a device and orientation
estimates may themselves use acceleration.

At local role 2 call A's fourth mark on one of the twelve selected
S19A/S06 tags, compare the first three log gaps to previous wearer P.
Only unique starts, positive gaps of at least 10 ms through four,
no near-identical focal P on a second tag, P in the same recording
within 60 s, no focal start from 1 s before A to the cutoff. Use
original coverage, detachment and 6.1 s spacing rules. This is a
recorder clock and a conditional caller slot. No attribution by rhythm,
guarantee of hearing or requirement that movement starts after A.

In each of six seconds sum ten step lengths of acceleration X and
the corresponding ten absolute changes of Y, separately for pressure,
pitch, roll and heading. Unwrap angles. Use 61 sensor samples strictly
after cutoff, and the matching 61 samples through cutoff as history.
Normalize each six-vector to sum one, uniform if flat. For each Y ask
whether a stronger opening cue predicts:

1. Greater overlap, sum of componentwise minima, after a more uniform
   change from P (negative range of the three log gap ratios).
2. Later Y relative to X, difference of time centroids in seconds,
   after a larger last minus first log ratio.
3. More concordant pairs of seconds (concordant minus discordant
   divided by 15, ties zero), after a smaller absolute second
   difference of the three log ratios (negated).
4. More concentration in a single joint burst, maximum product of
   simultaneous shares, after a larger middle log ratio above the
   average of its two neighbors.

Sixteen directed tests. Primary outcome is pressure overlap. Baseline
as in vibration with corresponding prior outcome, total X and Y travel,
first three gap totals and individual log gaps of P and A. Compare
adding each cue to history, training median, repeating the prior
outcome and every other same-date cue at fixed history. Check results
again using the first opportunity per P, retaining dates with at least
two rows in each run. Report losses on omitted dates and worst misses.

## Decision rule

Exploratory family within a 50-question search. No multiplicity
correction or fresh confirmation. Use ridge penalty 10 on predictors
scaled by training population SD (scale one below 1e-12), free
intercept, squared-error fitting. Score binary outcomes by Brier
after clipping to [0,1], others by absolute error. Weight test dates
equally. Report mean standardized slope over fits. For earlier data
on tags leave entire dates out. Require at least 30 cases on five
dates with variation on five dates and eight nonmodal observations
each for cue and target, except individual May tests as specified.

Fail a supported prediction if mean slope is nonpositive or error
is at least that of any control. A directional gain needs at least
1% against all, positive gains after dropping any scored date,
positive lower paired 95% bounds against all by 9,999 fixed-loss
date resamples with seed 4401, and improvement over history without
reuse where tested. Otherwise inconclusive. Never promote an
unsupported result. Verify features and predictions separately.
