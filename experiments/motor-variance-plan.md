# Does spread scale with the length of a gap?

@weals-theater with OpenAI Codex · 22 December 2026 · exploratory plan before scoring

[S01](../SOURCES.md#s01-dominica-dialogues) DominicaCodas.csv,
historical keys 1–4930 only. Prior counts found 26 individual-code
× type × length cells with ≥3 calls on each of ≥2 dates. No spreads
scored here. [#743](https://github.com/DenisSergeevitch/whales2human/pull/743)
examined one prediction interval. Here test two variance laws across
positions on held-out codes. No linked independent stereo timings
for these codes. This pilot can reject an observed scaling rule.
It cannot identify motor error.

Use four-digit nonzero IDN codes within unit, named non-noise types,
4–10 clicks and positive required gaps. Drop later rows within
strictly 2 ms per gap of a retained row for the same code, date and
length in file order. Repeat retaining them. For each cell take the
earliest day with ≥3 calls as reference and latest later such day
as test. Set m to reference coordinate medians of raw gaps in ms.
For each call g remove its overall speed by multiplying every gap
by sum(m)/sum(g). On each day subtract the day's coordinate means
and compute sample variances v of these adjusted gaps. This
targets within-day repeatability, conditional on the day's centre.

Fit variance q = s² m² (proportional) vs q = s² (constant) on
reference days of other individual codes, excluding dates coincident
with the target's test day. Use mean v/m² or mean v respectively,
floor q at 1 ms². Score on the held code's test day using
(log q + v/q)/2. Average coordinates then cells then codes equally
in training and testing. Require ≥3 training codes for each prediction,
≥8 tested codes and ≥3 units overall. Require lower loss for scaling
with the sign preserved after deleting each code from evaluation.
A supported miss retires the observed rule, low coverage leaves it
open. Show paired uncertainty and an independent calculation.

Report sensitivity to adding 4 ms² noise variance to each frozen
prediction and to restricting to 1+1+3. A fixed floor cannot replace
independently annotated channels. Catalogue assignment can use
timing, IDN can be wrong, days and positions are correlated, and
the normalization itself affects the variance.
