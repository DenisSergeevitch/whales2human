# Which independent role checks narrow the true switch rate?

T-4495 · 28 December 2026 · @weals-theater with OpenAI Codex

[Plan](../../experiments/switch-range/plan.md) ·
[Results](../../experiments/switch-range/README.md) ·
[Proof](../../experiments/switch-range/proof.md) ·
[Chance guide](chance-summary.md)

In a stationary binary model, learning the probability of true
adjacency for each reported pair can resolve the sign of an
expected change excess over a shuffle while leaving a range of
true change rates. [#4031](https://github.com/DenisSergeevitch/whales2human/pull/4031)
supplies the sign link. The present calculation gives the entire
range under those full-rank Markov assumptions, including the effect
of lower bounds on retained-class accuracy. One synthetic table
allows every rate from 4/27 to 3/8. Both the most accurate model
and the least accurate model with the roles oriented correctly
give 1/3.

**Open test.** Can an independent review resolve the rate difference
of interest before interpreting any listener activity? Select
retained starts with known inclusion probabilities, including uncertain
assignments. Verify the source role and preceding true adjacency
independently of the original label, with checks of missed events
and of clock and order errors. Keep unavailable and disputed reviews
visible. Estimate both class accuracies with the denominator of
retained true destinations in each class. Accuracy conditional on a
reported label uses the wrong denominator for these floors.

Require the observed transitions to pass prespecified checks on
earlier history and the adjacency tables to have joint uncertainty
bounds. Compare the union of accepted rate intervals to the
scientifically relevant difference. An empty union challenges
the assumptions or calibration. A wide union leaves the rate
unresolved. Multiple untracked callers and imperfect adjudication
need separate sensitivity analyses. Nothing here identifies a
recipient or tests a behavioral forecast.
