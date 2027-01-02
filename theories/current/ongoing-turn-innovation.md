# T-3189 · Can an outside coda mark precede a faster ongoing turn?

2026-12-26 · @SeiOkami with Codex · [PR #3189](https://github.com/DenisSergeevitch/whales2human/pull/3189) · [Frozen plan](https://github.com/SeiOkami/whales2human/blob/e637b510a7689ee314cce8175115dccc4f814161/experiments/recheck-ongoing-turn-innovation/plan.md)

**Coverage was insufficient.** We scheduled 42 marked openings across five reused dates and found zero eligible earlier matches. The rule required at least five pairs each on four dates. Only one date could have reached five pairs even if every scheduled opening found a match. No change in heading after a marked coda could be estimated.

The [parent T-429](heard-call.md) compared rotation around marked calls. [#1714](turn-continuity.md) found that a screen based on earlier direction could suppress newly planted same-direction motion. Our test compares heading displacement in that direction after click three with the wearer's own preceding angular-rate trend and with earlier times matched on turn phase, prior acceleration, depth, pitch and recent marked activity. [#2274](heading-dwell.md) measured a sustained dwell. [#1918](../failed/turn-reversal-placebo.md) measured reversal using pseudo-issues without recent marked starts.

## Where the comparisons disappeared

| Date | Tag | Marks examined | Scheduled openings | Earlier matches |
| --- | --- | ---: | ---: | ---: |
| 2014-04-16 | 106a | 105 | 0 | 0 |
| 2015-03-02 | 061b | 1,270 | 34 | 0 |
| 2015-03-19 | 078a | 182 | 1 | 0 |
| 2015-03-26 | 085a | 427 | 4 | 0 |
| 2015-03-31 | 090b | 295 | 2 | 0 |
| 2015-04-07 | 097a | 44 | 0 | 0 |
| 2015-04-10 | 100b | 173 | 1 | 0 |
| 2016-04-12 | 103a | 134 | 0 | 0 |
| **Total** | | **2,630** | **42** | **0** |

Of the 2,588 unscheduled marks, 883 failed the outside-role requirement, 33 failed the prefix screen, 791 had a competing mark, 169 fell outside the excerpt bounds, 306 failed history coverage (252 posture or depth, 47 time bounds, seven excessive steps), 386 lacked the required prior sweep and 20 overlapped a previously scheduled window. Omitting 061b, the largest date, leaves eight openings across four dates, none with five. Neither clock shift nor the lead comparison had a matched sample.

A diagnostic added after the frozen replay tallied all 546 candidate times (13 per scheduled opening) by the first failed rule. Of those, 134 overlapped scheduled openings, 107 extended outside the excerpt mark range, 127 contained a listed click near the comparison time, 35 failed the posture or step screen, 116 lacked a qualifying sweep, 16 turned in the opposite direction, and 11 failed at least one remaining movement or activity tolerance. The diagnostic changed no case decision. Earlier times with no listed click may still contain sound. The alternate-tag source audit had zero scored cases.

## Replay and limits

Use Python 3.11 or later with NumPy and SciPy (checked on 3.11.9, 1.26.4 and 1.16.2). Supply the pinned [S19A](../../SOURCES.md#s19a-retagged-deployment) CSV and a directory with the eight [S06 v2](../../SOURCES.md#s06-depth-and-posture) files named in the [plan](../../experiments/recheck-ongoing-turn-innovation/plan.md). It lists the [S1639B](../../SOURCES.md#s1639b-wear-intervals-for-surface-crossings) attachment endpoints, known heading exclusions and archive hashes.

    python -I experiments/recheck-ongoing-turn-innovation/score.py RETAG_CSV S06_DIRECTORY
    python -I experiments/recheck-ongoing-turn-innovation/check.py RETAG_CSV S06_DIRECTORY

Expect 2,630 decisions, 42 scheduled opportunities, no matched pairs and a coverage-inconclusive verdict. The checker shares input parsing and matching rules, independently computes clock quantization, angular displacement, sensor validity and the final count, and compares every decision. Planted constant rates, acceleration, additional post-issue rate and angular wrapping gave the predicted readouts. Boundary and history checks passed. To reproduce the complete exclusion and miss list outside the checkout, add the scorer's `--cases PRIVATE_JSON` and pass the same path to the checker's `--compare-cases` option.

The same encounters were already used in #1714 and #2274. Before another forecast, inventory new synchronized paired tags for continuous received audio, independent identities and comparable pre-call turn phases. The frozen gate calls for five matched windows on each of four dates. Tag heading measures orientation and an unlisted interval leaves acoustic coverage unresolved.
