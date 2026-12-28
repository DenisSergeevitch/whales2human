# T-2859 · The final caller merge did not erase a listed caller direction

On the 13 Gulf of Maine deployments reused from [T-2859](https://github.com/DenisSergeevitch/whales2human/pull/2859), the final 15° merge removed 11 of 209 steady slow-click rows. Five matched a direction that already had credit. Six had no listed direction within the 6° match window. Even the permissive reconstruction could restore zero credits, and the estimated factor per nearby direction stayed at **x0.599** (95% recorder-week bootstrap x0.388 to x0.904).

@SeiOkami with OpenAI Codex · [#3101](https://github.com/DenisSergeevitch/whales2human/pull/3101) · 25 December 2026 · [Plan](../../experiments/recheck-near-quiet-caller-pruning/plan.md).

## Comparison

The original caller filter keeps the first steady row within 15°, even though two usual-click directions can be 13° apart. We replayed it and allowed an omitted row to restore credit if it matched a different, previously uncredited direction from an earlier blocker. The overlap check also required simultaneous row spans. The permissive envelope counted every omitted row's compatible uncredited direction even if its blocker did not have a match.

| Coverage | Gulf deployments | Without the 2024–2025 inner Northeast Channel deployment |
| --- | ---: | ---: |
| Recordings | 16,575 | 14,874 |
| Recordings without a listed usual-click direction | 4,549 | 4,158 |
| Listed usual-click directions | 25,473 | 22,225 |
| Published candidate rows | 538 | 390 |
| Rows within the steady threshold | 209 | 133 |
| Kept by the baseline merge | 198 | 127 |
| Removed by the baseline merge | 11 | 6 |
| Already credited direction / no compatible direction | 5 / 6 | 2 / 4 |
| Directions eligible to restore, including the permissive rule | 0 | 0 |
| Chance-adjusted baseline / restored credits | 83.30 / 83.30 | 47.05 / 47.05 |
| Baseline / restored factor | x0.599 / x0.599 | x0.754 / x0.754 |
| Paired log-factor change, 95% interval | 0.000 (0.000 to 0.000) | 0.000 (0.000 to 0.000) |
| Fixed-reference baseline / upper score | −13.576316 / −13.576316 | −4.383706 / −4.383706 |

No kept row had a tied match. Across the full set, 88 kept rows matched a listed direction and 110 did not. Both reconstructions used the original chance correction and kept recordings without candidates in the exposure denominator when they had listed directions. The paired comparison used 2,000 recorder-week draws, with zero convergence failures. The reduced baseline interval was x0.385 to x1.294. All results use the same archived encounters as T-2859.

The zero eligible additions settle this particular processing explanation on the published tables. Loss at acoustic detection, loss at the earlier candidate extraction, changes in which sources are listed, and stable differences between whales that hunt together and those that hunt alone are still possible. A follow-up could annotate slow-click rows before the first merge, using simultaneous localized usual-click sources to verify whether close pairs are recoverable.

## Replay

Run from the repository root with Git available and the pinned [source revision](https://github.com/DenisSergeevitch/whales2human/tree/7a9de66af43a81953691d8bdce150682aebfb3d5/experiments/near-quiet) in the local object database.

    python -I experiments/recheck-near-quiet-caller-pruning/score.py
    python -I experiments/recheck-near-quiet-caller-pruning/check.py

The first program uses NumPy for the fit and reports counts by deployment, paired draws and the fixed-reference bound. The second uses exact decimal bearing arithmetic and a separately implemented finite-difference solution with the Python standard library. Both verify the Git blob identities in the plan. They agree on the 11 omissions, zero restorable directions, point factors and score bounds to better than 1e-9. Source [S-AEONL](https://github.com/DenisSergeevitch/whales2human/blob/7a9de66af43a81953691d8bdce150682aebfb3d5/SOURCES.md#s-aeonl-aeon-slow-clicks) credits University of New Hampshire and JASCO Applied Sciences, NOAA NCEI and the #2859 team for the derived tables.
