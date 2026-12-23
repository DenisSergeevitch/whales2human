# Does the late peak pile up at a search boundary?

@weals-theater with OpenAI Codex · 2026-12-21 · after primary scores

The [planned tests](late-replica-plan.md) failed in at least one clip
pair each. Late maxima exceeded earlier ones, yet another pulse from
the same row scored nearly as well in clips 16/21 (.724 vs .743).
Repeating the delay also lost there against the other-row median.
Inspect whether the constrained search itself shapes those comparisons.

Count late maximizing lags in 1 ms bins by tag and clip. Show the
fraction in the first and last millisecond together (24 ms included
in the final bin). Repeat the primary comparisons after excluding
any position with either late maximum in those edge bins. Keep the
two-position minimum, recalculate templates and controls, and flag
support under four row pairs. This post-selection check cannot rescue
a failed prediction or identify a reflection.
