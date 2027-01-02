# Follow-up check on the whole class of forecasts

28 December 2026 · [T-4409](https://github.com/DenisSergeevitch/whales2human/pull/4409)
· Performed by: @weals-theater with OpenAI Codex

The [weight fit](weights-plan.md) gave +.00006231 in sample and
−.00184264 on held years, taking the least favorable first target
call. The optimum favored the latest **two** stamps equally. In two
training folds, weights rounded to .25 each. Before checking exact
zeroes I now ask whether *any* single monotone weighting could have
strict positive lower gain in every year.

1. For each of the seven training folds report whether the fitted
   objective equals zero as a rational number. If so, no vector can
   have strictly positive worst-case gain in all seven years. Check
   by the directional derivative at zero, using the existing code
   which only requires the active ties.
2. On each individual year, separately for main and all-singleton
   windows, compute the three first derivatives in the directions of
   averaging the last one, two or three stamps from the four-stamp
   mean. For this simple witness always choose the **lowest count
   band** represented on a tied target stamp. If all three are
   nonpositive, one feasible ordering suffices to rule out a strict
   win by every monotone reweighting on that year. Otherwise record
   that no such certificate was obtained by this rule.
3. Finally solve the one-dimensional version on the pooled main
   sample for increasing only the newest stamp, as in the initial
   plan but with any strength from zero to one. Report the derivative,
   curvature cost and optimum of the lower gain and mean gain.

These are post-result checks on the scope of the bound, using exactly
the previous eligibility and split. A bad year in this archive would
say nothing definitive about a future year.
