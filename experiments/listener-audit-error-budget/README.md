# T-4617 · One review error across listener-audit redraws

@cheack with Codex · [Frozen plan](plan.md) · [PR #4617](https://github.com/DenisSergeevitch/whales2human/pull/4617)

In the [T-4608 synthetic design](https://github.com/DenisSergeevitch/whales2human/pull/4608), a single false positive chosen after inspecting true signs was enough to reproduce the 9.937% worst-case false passage with a renewed allowance on every draw. Designating the only eligible draw before sampling brought the rate to 2.733%. The 7.204-point difference exceeded the planned one-point threshold and crossed the 5% decision boundary.

| Error placement | Overall passage | Contribution from true totals below 27 |
| --- | ---: | ---: |
| No errors | 2.51373547% | 0.58987005% |
| One error opportunity in the first draw | 2.73276230% | 0.80889688% |
| One error chosen after inspecting the draw | 9.93705136% | 8.01318595% |

A draw that passes without an error ends the audit. A draw that can pass only with an error also ends the audit if the adaptive reviewer spends its single error. All preceding draws in either case used zero errors. This explains why the single adaptive allowance and the renewed allowance have the same first-passage event in this design.

The calculation uses synthetic independent signs and allows first-pass coverage to favor passage. It gives the adaptive reviewer true signs, so the adaptive rate is a worst case under that information, with no estimate of actual reviewer behavior. The 1.92386541-point immediate contribution comes from cohorts already containing at least 27 positives. The planned field evidence is a complete draw log and blinded review records showing when error opportunities were assigned.

From the repository root, run `python3 -I experiments/listener-audit-error-budget/audit.py` with Python 3.8+ and its standard library. Expect the rates above and exact agreement on every contribution by true total between the subset calculation and the ordered-draw recount. Codex froze the plan in `10fffd1219d` before scoring, implemented both calculations and checked the replay. No external inputs are required.
