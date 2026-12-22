# Does first-gap timing transfer to other wearers?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

[T-916](https://github.com/DenisSergeevitch/whales2human/pull/916)
suggested a longer first gap predicts greater relative reach of the
wearer's acceleration vector. The [T-936](https://github.com/DenisSergeevitch/whales2human/pull/936)
unordered control gave .141765 to .140880 on 137 original windows
and .092319 to .090852 on 46 alternate windows. Two later dates
split. We know these data, including a post hoc exclusion for one
May wearer. We have not tested the following controls.

Keep T-936 S19A role and eligibility rules, S06 coverage, spacing,
samples, grouping and history with sorted gaps. At the other local
role A's fourth mark predict maximum displacement from the first
future acceleration sample divided by total vector path over six
seconds, expecting a positive coefficient for log first gap. A
repeated wearer may account for gains across dates. For each test
date in each of the three panels remove all training windows on
that date AND all training windows with any of its scored wearer
IDs (from the earlier wearer call P in that panel and date).
Train exclusively on original tags. Reproduce the date-only fit.

Compare the first-gap model against unordered history, training
median and relabeling each of A's three gaps as the first in turn,
averaging the three predictions of the same fitted model, including
the true order. This preserves span, unordered shape and equivalent
training weights. Also compare using every other same-tag first
gap in turn, averaging losses. To check temporal specificity, refit
history and first-gap models targeting the immediately preceding
six seconds using the previous six seconds for sensor history and
the original call variables. This is a retrospective control.
The earlier outcome may include the opening itself.

Ridge 10, free intercept, training scaling, unclipped absolute loss,
equal date weights. Repeat keeping one example per P (as in T-936).
Report all date losses, wearer exclusions, worst errors, single-date
omissions and central 95% limits from 9,999 resamples of held-date
scores, seed 43916. Independently check features, splits and fits.

Require 30 windows and five dates per panel. Retire the broad
wearer-transfer prediction if either supported full panel has
nonpositive average slope or fails to beat any forecasting control.
Require ≥1% gains over each, positive omissions and lower bounds,
wins with one window per P, greater gain after than before the mark
and a supported new-date panel to advance. Otherwise open.
No independent meeting, hearing or trajectory inferred.
