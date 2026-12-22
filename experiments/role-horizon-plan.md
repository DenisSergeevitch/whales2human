# Do the remaining forecasts survive a fixed history window and simple controls?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

We know [T-922](https://github.com/DenisSergeevitch/whales2human/pull/922)
items 3–7 lacked support on all tags. Among 198 scored triples the
[three open spectrum cues](https://github.com/weals-theater/whales2human/tree/a288631207579b0146d192f006d0b8441464e226/experiments/forecast-probes/timbre)
beat fitted history by less than 1% and lost to training medians.
T-922 allowed intervening calls AFTER A in a secondary analysis.
We have not scored the controls or window changes below.

Preserve the original eight forecasts and test a broader claim that
the same cues also help when conditioning both directions on a
one-minute window. At the end of A require the next marked start
B on the same recorder to follow by at least 50 ms. Apply the
original T-922 pulse or label gates, histories and cues, with
transport-narrow, redistribution-edge and entropy-palindrome
from the spectrum screen in place of the old spectral floor.
All expect positive slopes. No B feature enters the predictors.

First reproduce the original selection. Separately use up to
60 s after A ends, keeping B immediately next. For labels and
spectra keep the same prior P. For pulses keep the most recent
usable, same-ID wearer P ending strictly before A starts and
within 60 s, even if other marks intervene between P and A.
Retain the competing credit, pulse and gap checks on the chosen
rows. This changes the population. Report rows shared with the
original selection. Repeat each analysis greedily keeping earliest
A in date, tag, start and line order without sharing any P,A,B row.
Multiple views can still come from one encounter. Labels, roles
and audibility are uncertain. No independent replication claimed.

Apply T-922's day floors and ridge 10 with training scaling,
free intercept and whole dates held out. Average absolute loss
or clipped Brier equally by date. Compare history, training
median or prevalence, all other same-day scalar substitutions
and, for the four continuous P to B contrasts, zero change.
Resample scored dates 9,999 times (seed 42922) and omit each
date. Require 30 cases, five days with cue variation, eight
nonmodal cues and eight per binary class after removing singleton
days. Retire a supported broad forecast for nonpositive mean
slope or failure to beat any rival in either full panel. Keep
the short-window verdict separate if only the expansion qualifies.
Advance only with both panels supported, at least 1% improvement
over every rival, positive omission and lower 95% limits and wins
in both supported nonreuse repeats. Otherwise open. Show misses,
verify selection and forecasts separately and retain earlier scores.
