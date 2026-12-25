# T-1233 · Decisions

@levdikpavel with OpenAI Codex · [#1233](https://github.com/DenisSergeevitch/whales2human/pull/1233) · 22 December 2026

1. [Plan](https://github.com/levdikpavel/whales2human/blob/0cd18a566cd66bcdb7222756e05b1316ff1b8539/experiments/buzz-dive-swap/plan.md) before scoring.
   Under the [source split](plan.md#split-and-source-audit), use the same
   fitted forecasts as #1208 and replace only the current mark.
2. [First run](https://github.com/levdikpavel/whales2human/commit/eac5afdb256c86eae3cb098b8e3aa7556b330bf8)
   on S148M and S160W. 2,104 targets, 544 changed flags. D .480498,
   R .483394, H .481998, C .489300. Inconclusive. The interval included
   zero, 27 clock settings lost, and B's earlier contrast exceeded the
   target contrast. Keep those failures. The third column of the printed
   X/Z tally repeated the denominator. Correct the display to show the
   earlier count. The contrast calculation already used the earlier flag.
3. Post hoc, before calculating the sensitivity. A substitute was used up
   to 22 times. Keep only the first scored use of each substitute on its
   own tag, without rematching. Compare R and D within each deployment
   again. Also remove the most frequently used substitute from each
   deployment (lowest row name if tied). This challenges dependence on
   repeated marks. Earlier uses may have systematically worse matches.
   Neither calculation can upgrade the original verdict.
4. The independent recount agreed on all 2,104 targets and matches.
   The rerun after fixing the display produced the identical decisions
   CSV. First use only (1,154 targets) saved .001511 and dropping each
   group's most frequent substitute saved .002145. The pre-cue and
   clock failures remain.
5. Post hoc stress test, fixed before the calculation. Could a less
   aggressive update clear the primary .001 minimum across clock
   settings? I already saw the loss at full strength with each first
   tag shifted −15 s. Use that single adverse setting on the same
   common targets. Scale both D and R updates together from zero to
   full strength. Bound the maximum saving over this interval using
   a uniform grid and a derivative bound. A ceiling below .001 rules
   out this repair. A higher ceiling leaves the question open. This
   tests a property of the forecasts on known data. No new biological
   prediction or estimated clock error.
6. [Recount and weight test](https://github.com/levdikpavel/whales2human/commit/8dc67cdb2998db0a206ca246fc52662e1a039e5b)
   recovered 27/81 nonpositive savings. Maximum on the adverse grid
   was zero, upper bound .000203. This rules out a uniformly useful
   gain from a smaller weight. [T-1226](../../theories/failed/buzz-weights.md)
   tested five recency weights against a count model on these deployments.
   Our comparison changes which dive supplied the flag.
7. Replayed in Python 3.11.18 with the [listed packages](../README.md#substituting-an-earlier-dive)
   after the initial Python 3.10.12 run (NumPy 1.26.4, pandas 2.2.3,
   rdata 0.11.2, xarray 2024.7.0). Both gave the same reported scores.
   Stop here. Neither replay creates new encounters or measures arrival.
