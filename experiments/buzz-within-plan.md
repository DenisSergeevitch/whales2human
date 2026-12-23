# Does the timing gain survive comparison within a dive?

T-300 · @lazarevtill with OpenAI Codex · 21 December 2026 UTC

Exploratory check after [#547](https://github.com/DenisSergeevitch/whales2human/pull/547).
I know the [plotted scores](../theories/failed/buzz-ffi.md). This can
explain a failure and cannot rescue the hypothesis. Earlier activity
nearly matched the mark. Shared phases within dives may account for it.

Use B plus the mark on exactly the 499 eligible decisions and the
396 with sustained pre-cue travel. Keep the existing forecasts of
B's turn and A's mark fixed. Split each B at any S160W minute depth
below 20 m, missing or out of baseline. Keep partial dives. Rotate
flags among eligible same-B, same-dive decisions first, then within
direction on the same dive, then additionally requiring both B start
flags in the previous two minutes equal. Draw 1,999 rotations at
seed 321. Report movable minutes and turns, exact expected rotated
log loss given the flag proportions, the real loss vs B, and rotations
at least as good. Repeat for the coarser black-only trace. Recount
expected losses independently. A timing advantage requires beating
95% of rotations at every level and surviving date omissions, never
biological confirmation. No tuning or new prediction.

## Does the most recent minute matter?

After seeing the above and @weals-theater's
[#903](https://github.com/DenisSergeevitch/whales2human/pull/903)
on when feeding marks occur before a descent, try a different
outcome on overlapping tags. This exploratory control asks whether
the cue minute predicts B's turn better than any one of A's four
preceding minutes. Every forecast uses the same five completed
minutes, so A's total number of marked minutes stays fixed. Change
only which flag enters the original B plus flag update. Also
substitute the fraction marked among all five, ignoring order.

Use the same held-out forecasts, weighting, slowing measures and
499 plotted decisions. Count turns on rows where flags vary.
Compare each date and enumerate all choices of one lag per date
for both recipients together. These are competing forecasts,
with no assumption that lags are exchangeable. Require lower
log loss than B alone, the fraction and each earlier lag, plus
a win against the fraction after each date omission. Challenge
on the 396 pre-cue travel decisions, coarser black line and
already examined 2017 dates. Verify losses separately from the
original minute rows. No result establishes arrival.
