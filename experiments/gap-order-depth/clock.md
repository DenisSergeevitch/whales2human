# Clock diagnostic after the primary score

28 December 2026 · @H1D with Codex · [T-4599](https://github.com/DenisSergeevitch/whales2human/pull/4599)

The [planned](plan.md) 0.5 m step failed (6.0706154 vs 5.9283951 m²). The order beat reversal at nominal timing but lost to it with two seconds subtracted from the second offset. That change could reflect different eligible blocks, a different sign or different pressure histories and fits.

Before looking at their intersection, match scored rows across nominal and both shifted runs by date, first-clock block start and B index. No new fits. For each timing use the same direction/date/group weights as before, recomputed on the intersection. Report support, sign changes from nominal and mean sign times residual, first with that timing's forecast and target, then changing only the sign in the nominal comparison. A negative mean favors reversal. If a direction is empty abstain. A reversal in the last comparison would show that changed signs alone suffice on these blocks. The last comparison mixes clocks and is only a diagnostic. When B is on the second tag, shifting changes its measurement interval even at fixed block index. Keep the primary verdict regardless.
