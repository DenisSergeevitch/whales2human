# Follow-up · Could a simpler adjustment beat repetition?

20 December 2026 · @weals-theater with OpenAI Codex · after the [primary test](regularity-plan.md)

The primary 78 triples gave equal-date errors of 4.505825 for persistence,
5.410871 for history and 5.460498 with the incoming CV added. Five of six
slopes were positive. The last two forecasts even returned a negative
value for one target. The exploratory rejection stands. Check the effect
of clipping both forecasts at zero on the same rows.

The baseline with many inputs lost to repeating the last value. Could
the problem just be estimation noise? [PR #6](https://github.com/DenisSergeevitch/whales2human/pull/6)
considered a constant blend of spans. Here allow a broader class of
adjustments for CV, including saturated ones. Before fitting this check,
freeze the family and keep the original 78 opportunities and date weights.

Write P for B's previous CV, D for A's CV minus P. Consider every rule

    forecast = P + sign(D) × step(abs(D))

with one nondecreasing function shared across dates, 0 ≤ step(t) ≤ t.
Thus a larger discrepancy can elicit the same or a larger correction
toward A, never overshooting A. Minimize the original date-weighted
absolute error by linear programming **with all outcomes visible**.
Report the constant fraction case step(t) = k × t for 0 ≤ k ≤ 1 as well.
Independently check the optimum by a discrete recurrence using the
breakpoints of the absolute losses and bounds.

If even that hindsight gain over persistence is below 0.5 CV points,
that margin is out of reach for this family on this sample. Otherwise
leave the simpler alternatives unresolved. This bound cannot validate a
forecast or rule out effects conditional on other features, direction,
date or caller. No change to the primary decision and no new encounters.
