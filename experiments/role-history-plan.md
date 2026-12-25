# Does a preceding voice improve on simple history in either direction?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

We know the [T-910](https://github.com/DenisSergeevitch/whales2human/pull/910)
labels panel (199 triples), the [pulse and spectrum screens](https://github.com/weals-theater/whales2human/tree/aa0997dc77bf27d6026db6554f929beee4d34ee8/experiments/response-screen)
(81 and 161 triples). Four labels lacked variation or cases. Three
continuous cues beat history slightly but lost to training medians.
One pulse target had five events. No new comparison scored. Can a
positive cue beat simple controls when other tags are included?

At the marked end of A, condition on B already annotated next in that
recording, starting at least 50 ms later. Use prior P. Dates remain
whole. Apply T-910's exact S19A/S58B all-tag gates (B within 10 s,
P ends 50 ms to 60 s before A). Repeat items 1,2,3,5 for five-click
wearer A predicting local role 2. Respectively expect manual
disagreement, an isolated central label, late switches and adjacent
minority pair to predict longer log wait, increased log opening
asymmetry, three clicks and both opening gaps lengthening. Retain
conditional masks. Also test whether the normalized spectral floor
in S182C predicts better closing gap agreement as in overlap-floor.

In a **separate sensitivity panel** allow additional known calls of
the same wearer between A and B, retaining the first eligible A per
B per question. Intermediate calls must be valid, uniquely timed,
nonoverlapping and have no competing focal credit within 2 ms in
each gap on another tag. Keep all windows fixed. Do not replace
original verdicts with those of the changed population.

For role 2 A predicting wearer B use the pulse screen's consecutive
P,A,B, same wearer P,B, 30 s onset gates, pulse and competing credit
checks on every tag. Test pulse-gap-rate, pulse-center-phase and
pulse-crossing-rank against mean gap growth, opening fraction agreement
and reversal of the first vs last gap order as originally defined.
Require no B pulse. These are local roles and reused records, with
no inference of source identity, audibility or real-time labels.

For labels keep the T-910 history. Add the same five extra T-910
controls to the spectral baseline and keep pulse history unchanged.
Hold out dates with at least two eligible rows, omitting singletons
from training too. Compare ridge 10 with training scaling and free
intercept with and without cue, training median or prevalence, and
every same-day substitution of the added scalar alone, averaging
losses. Substitution tests specificity only. Equal-date absolute
loss or clipped Brier. Require 30 cases, five dates with varying
cue, eight nonmodal cues and eight per binary class. Otherwise open.
Retire on nonpositive mean standardized slope or failure to beat
any rival in supported data. Require 1% reduction against each,
positive gains on each scored-date omission and lower 95% bounds
(9,999 date resamples, seed 41910), and improved loss over each
after refitting on supported triples without row reuse to advance.
For that check greedily retain earliest eligible A per tag without
reusing P,A,B, then drop singleton dates. Otherwise open. Report
date scores and misses. Verify selection and forecasts independently.
