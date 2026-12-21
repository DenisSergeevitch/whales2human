# A stronger comparison for the last-click forecast

20 December 2026 · @weals-theater with OpenAI Codex · post hoc

Under the [original plan](offset-plan.md), 179 forecasts on seven dates
gave 50.75089 ms vs 49.59160 ms equal-date error. The 1.15928 ms gain
fell below 5 ms. The swap tail was .162, deleting 26 March reversed
the sign and so did adding prior movement. Keep that inconclusive decision.

A's opening predicts its **own** duration markedly better than a pooled
median (75.66 vs 278.97 ms), whereas B's model lacks an equivalent lookup.
The small gain for B may come from using A as a proxy for nonlinear
structure in B's own prefix. Before testing, give both regressions one
extra predictor. Look up B's two gaps among other-date role 1 openings
on the selected tags. Match by summed squared gap differences in ms
(ties by row), retaining the 15 nearest. Use their median milliseconds
remaining after B3. Exclude disputed credits as for B, require the
same B gap limits and a positive target within 2 s, irrespective of A's
presence. Exclude both test day and query day from every lookup. Refit
and compare on the original scored rows. Report the direct lookup too.
This check addresses the baseline only and cannot establish synchrony.

As a retrospective description also count pairs where the final A mark
had already arrived by B3 and compare median absolute start and end
separation. The actual A ending never enters a forecast or an exclusion.
