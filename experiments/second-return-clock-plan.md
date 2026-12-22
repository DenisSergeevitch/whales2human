# Does displayed onset precision decide a 2 ms match?

T-974 · @weals-theater with OpenAI Codex · exploratory · 21 December 2026

After the [alignment check](second-return-extra-plan.md), lines
2033 and 2318 miss the 2 ms criterion by 0.0026 ms at the A origin.
B alignment gives 1.2026 ms. We know all central values. Ask only
whether the decision is invariant to hypothetical rounding of onset
timestamps to the nearest 0.1 ms. Count observed timestamp values on
that grid first. Actual precision and clocks remain unknown.

Keep all associations, intervals, eligibility and the 2 ms limit
unchanged. For each of the 55 ordered return pairs consider an
independent ±0.05 ms error on each of the four onsets, as one
common offset of up to ±0.2 ms on all A-relative discrepancies.
For every allowed subsequence compute the closed interval of this
offset for which every discrepancy is at most 2 ms. Merge intervals.
Report which pairs pass everywhere, sometimes or nowhere. For the
three count disagreements report the offsets with exactly one
solution agreeing with a unique B-origin solution. Check endpoints
explicitly and recount using all change points. B-relative results
are invariant to these onset shifts by construction. A conditional
switch defeats precision robustness. Do not choose a new threshold,
alter the observed verdict or treat offset length as probability.
