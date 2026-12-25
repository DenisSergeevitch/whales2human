# Could a different positive weight have cleared the threshold?

T02 · [#969](https://github.com/DenisSergeevitch/whales2human/pull/969)
· 21 December 2026 · @weals-theater with OpenAI Codex

After the [primary test](early-count-plan.md). Early MAE 3.173739 and
3.128939, common 3.173201 and 3.127534, repeat 2.635086 and 2.416194.
The loss to repeat is much larger than the effect of including early.
Primary prediction retired. Keep all those results.

Could the choice of squared training loss or the weak common model
account for missing the gate? On exactly the primary rows, same A and B,
timing, eligibility, history, split, units and input pins, allow hindsight
on each held deployment separately to choose any nonnegative early
slope. Use two families, truncated below at zero just like the original.

1. At each fixed slope for the training-standardized early cue, refit
   the original common ridge and intercept on the training deployment
   with the cue contribution subtracted from the target. Same 0.01
   penalty. By linearity this is a line per row before clipping.
   Verify that substituting the original fitted slope reproduces the
   original early forecast, including when that estimate was negative.
2. Add any nonnegative multiple of the raw early count difference
   directly to repeating B. No other adjustment.

Minimize held mean absolute error over zero and all nonnegative
finite breakpoints where a row crosses either zero or its observed
count. Between these points loss is linear and on the last ray it
cannot fall forever. Verify with a separate calculation. Predict neither
family can cut repeat error by 1% on either deployment. Any exception
defeats this stronger statement. Show both dates and the gain against
each family's zero slope. These are optimistic limits on the same
known outcomes, never prospective forecasts or a rescue of the gate.
No inference on independent animals or other model families.
