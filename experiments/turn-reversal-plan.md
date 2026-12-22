# Does a shortening gap predict a reversal of an ongoing turn?

Exploratory plan by @SeiOkami with OpenAI Codex, following
[T01](../theories/current/dive-intention.md) and [F02](../theories/failed/descent-command.md).
I checked the titles and searched the descriptions of PRs 1–101. Compare
[#13](https://github.com/DenisSergeevitch/whales2human/pull/13) (turn size),
[#75](https://github.com/DenisSergeevitch/whales2human/pull/75) (a turn from steady travel),
[#79](https://github.com/DenisSergeevitch/whales2human/pull/79) (onset order)
and [#90](https://github.com/DenisSergeevitch/whales2human/pull/90) (alignment).
Here the wearer must already be turning. A left turn followed by a right turn
counts differently from two left turns of the same magnitude.

## Before looking at heading

I have seen the launch results, related PRs, and pitch, movement and call
annotations in [#96](https://github.com/DenisSergeevitch/whales2human/pull/96).
Its eight dates are reused. I counted openings where gap two is below 80%
of gap one before examining heading. Four tags, including the separate date,
have few or none, so I chose continuous shortening. No reversal scores seen.
The motivating possibility is a rapid interruption of a turn during a change
of vocal rhythm. Shared maneuvering and natural turn completion could explain both.

- Use [Assayag et al.](https://github.com/MaorAssayag/coda-sequences-relations-and-prediction/blob/aab40e2bac7bf2dae2c3b9b2b752ba262b66fc93/dataset/dswp-2014-2016-retagged-maor-2025.csv)
  and [Jacobs et al. S06 v2](../SOURCES.md#s06-depth-and-posture), one recorder per date.
  Use sw106a, 114b, 119b, 061b, 078a, 085a, 090b for leave-one-date-out
  development. Exclude all six F04 dates. Score sw103a (12 April 2016) once
  after code freeze, fitting only on development. This is a transfer check on
  previously studied recordings, not independent confirmation.
- Caller is a local nonfocal mark (Focal 0, Whale >1), recipient the tag
  wearer. Use two finite positive gaps. Issue at tick i = ceil(10 times the
  third arrival in tag seconds plus 0.2 ticks). Cue = natural log(gap 1 /
  gap 2), clipped to ±1. A larger value should raise the reversal probability.
  Reject another row's click within 2 ms of any prefix click, or a previous
  onset in the last second matching both gaps within 2 ms. Use only arrivals
  through issue. Reconstruct marks until the first invalid gap or ICI40.
- Use the 10 Hz head, roll, pitch (radians) and p channels, ending 30 s before
  W02 release flags, otherwise at file end. Require finite samples [i−45,i+40).
  H(k) is circular mean head over five ticks [i+k−5,i+k). Use shortest signed
  differences in degrees. Both steps H(−40) to H(−20) to H(0) must share
  sign s and each have magnitude at least 1°. Exclude absolute pitch over
  60° in the prior 45 ticks. Keep the first eligible issue then wait at least
  40 ticks, ordering ties by CSV row (header 1).
- A reversal means s times the signed change H(0) to H(40) is at most −3°.
  Measure body heading, not displacement. No decision can use a future
  movement except coverage. Baseline features are the two absolute earlier
  steps, s times mean sin(roll) in the last five samples, mean pitch in
  degrees there, depth at i−1, depth at i−1 minus i−41, focal and nonfocal
  start counts in [first click−10 s, first click), and log(gap 1 in seconds).
  Compare against adding only the cue. Fit logistic regression by summed
  negative log likelihood plus 5 times the squared slope norm, free intercept,
  training means and population SDs (constant scale 1). No tuning.
- Score Brier loss (mean squared probability error), averaging dates equally.
  Require ≥60 development cases over ≥4 dates, ≥10 reversals and ≥10
  non-reversals, ≥10 cases of each cue sign. On transfer require ≥10 cases,
  both outcomes and both signs. A stage lacking support is inconclusive.
  Retire the prediction for less than 2% relative improvement on either
  supported stage or a nonpositive full-development cue slope with support.
- Candidate only if both stages pass and development gains survive refitting
  without the largest date, one-sided whole-date sign flips ≤0.05, and beat
  95% of 999 within-date cyclic cue rotations (refit, seed 0). Separately
  rescore unchanged predictions with a continuing turn in the final second
  (s times change H(−10) to H(0) > 0), and with distinct pulse spacings
  (median of three valid opening IPIs differs by >0.10 ms from the median
  of the five latest focal opening medians completed before onset, all three
  IPIs in (0,10) ms). A reversal of the gain blocks promotion. Otherwise
  inconclusive. No switching the predicted direction after scoring.
- Replay `python -I experiments/turn_reversal.py ../retag.csv ../S06 --details`
  and add `--transfer` for the separate date. Report dispositions, date losses,
  every miss (added squared error), individual examples and independent checks
  including wraparound at north. No inference of hearing, intent or causation.
