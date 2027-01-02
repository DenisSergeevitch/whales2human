# Could the correction simply be too large?

27 December 2026 · T-4059 · added after the first score, before this check

The [frozen rule](plan.md) added 3.30% to mean squared error (2054.489
to 2122.321) on 263 predictions. It lost on five of six groups, also
after every deletion. The primary decision stands. A useful objection
is that the timing information could work in the planned direction
while the fixed 10° step overshoots.

Keep the exact scored rows, held-out shared forecasts h and fitted
probabilities p. For **every** common multiplier a ≥ 0 the prediction
is clip(h + a(C − p), 0, 180). The next check gives this family access
to all the answers. Bound the largest possible percentage saving
against the shared forecast with equal group weights, and repeat for
each group alone. Report the bound, never promote a value chosen this
way. A small bound can exclude a size-only rescue for this family.
A large bound cannot support a new forecast.

Split the nonnegative axis at each first contact with 0 or 180.
Between contacts loss is quadratic. Check its endpoints and its
stationary point if inside. Beyond the last contact the loss is
constant. Include zero (the unchanged baseline). Cross-check the
bound with a second calculation. This diagnostic uses no new cue,
case selection, thresholds or test set.
