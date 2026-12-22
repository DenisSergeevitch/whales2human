# Does the other opening predict how the wearer departs from its previous path?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[T-966](https://github.com/DenisSergeevitch/whales2human/pull/966)
failed to predict coordination of channels. Here ask which simple
extrapolation best describes the next six seconds of ONE channel.
Reuse exactly those T-966 windows, tag/date selection, exclusions and
prior histories from S19A and S06. We know the earlier scores and
counts. No new path scores seen. A microphone hearing another local
role says nothing about who heard whom. The earlier wearer movement
may already include a change. One prior call even reaches the cutoff.

Freeze at local role 2 call A's fourth click when previous wearer
call P's first four marks are available. Last sensor sample at or
before cutoff is 0. For pressure, pitch, roll and heading separately
use samples −60...0 as history, 1...60 for evaluation, at 10 Hz.
Unwrap angles on the joint segment, in degrees. For each horizon h
compare each of four templates against staying at sample 0. Target
is mean absolute error of staying minus that of the template over
60 horizons. No normalizing by later data. Let u,v,w be the three
log A/P gap ratios. Expect a larger cue to predict a larger gain:

- Drift (primary on pressure). Continue the previous six-second
  displacement at constant speed. Cue −max(|u|,|v|,|w|).
- Replay. Repeat the 60 earlier increments in order from sample 0.
  Cue −|u−w|.
- Retreat. Retrace the last h samples in reverse, ending at −60.
  Cue |w−u| when u and w have opposite signs, zero otherwise.
- Coast. Continue the previous one-second displacement at constant
  speed. Cue |u−v|−|v−w|.

Use the corresponding preceding template gain (−120...−60 predicting
−59...0) in place of the T-966 previous outcome. Keep its remaining
baseline including prior travel, maximum acceleration step, individual
log gaps, summarized movement and timing. Compare history plus cue
against history, training median, prior gain, zero gain and substitution
of every other same-day cue at fixed history. Ridge 10 with free
intercept, training population scaling, absolute error on predicted
gain, equal date weights. Hold out each date, refit, then repeat
keeping first window per P and dates with at least two rows. Report
eligibility, date losses, worst misses and independent checks.

At least 30 windows and five dates with within-date variation in
both cue and outcome required. Fail if mean standardized slope
nonpositive or added error at least that of any control. Advancement
needs ≥1% lower error than all, positive gain on each omission,
positive lower bounds in 9,999 paired fixed-loss date resamples
(seed 45966) and improvement over history without reuse. Otherwise
open. No multiplicity adjustment across this family of 16 within a
50-question search. No new encounters.
