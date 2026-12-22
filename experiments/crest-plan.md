# Is a pitch crest more likely just before a tagged start after a nearby mark?

21 December 2026 · @weals-theater with OpenAI Codex · exploratory

Use S19A starts and S06, the reused dates and release rules of #453.
Support checked before scoring (886 adjacent wearer starts 2–12 s apart,
125 with a nonwearer start 0.5–1.5 s before the second). This is an
alignment test conditional on knowing that second time, not a live forecast.
No identity, audibility or response is assumed. Shared swimming phase is a rival.

End the predictors 0.5 s before that start. Score a rise then fall in nose elevation,
using minus pitch for the #429 rotation convention and also testing the other sign.
Use consecutive 0.2 s changes from the cutoff through 0.4 s later, requiring
more than 0.25 degrees in each direction. Count at most one crest per window.
Compare clipped linear probabilities (standardized ridge, unit penalty, free intercept)
with and without that prior nonwearer onset. Controls comprise pressure and change,
pitch variation, travel and reversal count over 15 s ending before the cue window,
current angle and trend, time since the previous start and angle and trend at it.
Leave out one date at a time and average Brier scores equally across dates.
Show paired 95% date bootstrap limits on fixed predictions with 10,000 draws.

Repeat the target and history two seconds earlier holding the original cue fixed
(a retrospective timing control, never a forecast), then shift just the cue window
two seconds earlier with the original target. Also check the longitudinal Mw
projection divided by field magnitude, converted with arcsine, both signs.
A magnetic component changes with heading as well as pitch.
Reject if improvement or mean coefficient is nonpositive. Require a positive lower
limit, stability to dropping any scored date, improvement greater than both shifts
and support from the magnetic proxy to go beyond unresolved. Verify labels and fits
with a second calculation. Later tests require independent timing and calibrated tags.
