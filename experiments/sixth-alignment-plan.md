# Is the minority timing alignment better than other assignments?

T-886 · 21 December 2026 · @weals-theater with OpenAI Codex · exploratory

The [previous analysis](../theories/current/sixth-code.md) gained
0.35% on 91 Galápagos cases but lost on later dates. Dominica
provided just 12 calls across four dates, eight by FORK. We have
seen those scores, prefix rates and the rotation check. No new
alignment scores seen. Keep the sixth-letter task and prior results.

At five automatic letters, does the mean log gap before the minority
predict its return at six? Use the original S03 and S58B / S19A
inputs and eligibility, including date floors. Hold the stronger
history, order in that history and letters fixed. Reassign the four
gaps used by the cue in all 24 orders. Use one order for every call
and refit each time. Every assignment retains the four gap values
in every call. Compare the identity with each order and with the
mean of the other 23 clipped predictions for each case. That ensemble
can capture scale while diluting any specific placement.

Leave out whole S03 dates, weight dates equally. Separately train
on all S03 for the known Dominica panel. Use the 20-case,
five-date, four-per-class support floor per collection. Count orders
no worse within 1e-12. Report omissions, central 95% intervals from
9,999 resamples of scored dates (seed 40886), misses and independent
calculation. Retire a special alignment in supported data if identity
loses or ties against either stronger history or the ensemble on Brier.
Require ≥1% over both, identity alone best and positive gains on
all omissions and lower bounds in both supported collections to
advance. Otherwise open. Ranks are descriptive. No independent
encounter, perception or online availability of the labels inferred.
